"""Retención de los vídeos largos: en qué momento se va la gente y qué se veía entonces.

Lee la curva de retención de cada largo publicado (YouTube Analytics: qué parte del público
sigue viendo en cada punto del vídeo), busca las caídas más fuertes y las cruza con la escena
que sonaba en ese momento (narración y tipo de imagen: clip o animación). El resumen va a
datos/largos/retencion/<id>.txt y lo lee el guionista antes de escribir el siguiente largo.

Necesita que la cuenta del canal haya dado permiso de «ver estadísticas» (yt-analytics.readonly)
al token YOUTUBE_REFRESH_TOKEN. Si no lo tiene, lo dice y no falla.

Uso: python -m cf.retencion
"""
import datetime as dt
import json
import re
import sys

import requests

from .util import DATOS, log

PUBL = DATOS / "largos" / "publicados"
SALIDA = DATOS / "largos" / "retencion"
API = "https://youtubeanalytics.googleapis.com/v2/reports"
EDAD_MIN = dt.timedelta(days=3)


def _token():
    from .google import credenciales
    return credenciales("YOUTUBE_REFRESH_TOKEN", ["https://www.googleapis.com/auth/yt-analytics.readonly"]).token


def curva(tok, vid, desde):
    r = requests.get(API, timeout=60, headers={"Authorization": f"Bearer {tok}"}, params={
        "ids": "channel==MINE", "startDate": desde, "endDate": dt.date.today().isoformat(),
        "metrics": "audienceWatchRatio,relativeRetentionPerformance",
        "dimensions": "elapsedVideoTimeRatio", "filters": f"video=={vid}"})
    r.raise_for_status()
    return [(f[0], f[1], f[2]) for f in r.json().get("rows", [])]   # (fracción del vídeo, % que sigue, relativo)


def tiempos_escenas(b, duracion):
    """[ (ini, fin) ] de cada escena: los del montaje si se guardaron; si no, aproximados por palabras."""
    esc = b["escenas"]
    if all(s.get("t") for s in esc):
        return [tuple(s["t"]) for s in esc]
    pal = [max(1, len(s.get("narracion", "").split())) for s in esc]
    total, t, out = sum(pal), 0.0, []
    for n in pal:
        d = duracion * n / total
        out.append((t, t + d))
        t += d
    return out


def tipo_imagen(s):
    v = s.get("visual") or {}
    if v.get("tipo") == "grafico":
        return f"animación {v.get('grafico', {}).get('tipo', '')}"
    return "clip" if s.get("planos") else "respaldo (no había clip que encajara)"


def resumen(b, filas, duracion):
    tiempos = tiempos_escenas(b, duracion)

    def escena_en(seg):
        return next((i for i, (a, z) in enumerate(tiempos) if a <= seg < z), len(tiempos) - 1)

    lineas = [f"# Retención de «{b['titulo']}» ({b['id']})"]
    final = filas[-1][1] if filas else 0
    a30 = next((f[1] for f in filas if f[0] >= 30 / duracion), None)
    lineas.append(f"Duración {duracion / 60:.1f} min | siguen a los 30 s: {a30:.0%} | llegan al final: {final:.0%}"
                  if a30 is not None else f"Duración {duracion / 60:.1f} min | llegan al final: {final:.0%}")
    caidas = []
    for (r0, w0, _), (r1, w1, _) in zip(filas, filas[1:]):
        if w0 > 0:
            caidas.append(((w0 - w1) / w0, r1))
    lineas.append("\nCaídas más fuertes (dónde se va la gente):")
    for perdida, r in sorted(caidas, reverse=True)[:6]:
        seg = r * duracion
        i = escena_en(seg)
        s = b["escenas"][i]
        lineas.append(f"- {int(seg // 60)}:{int(seg % 60):02d} (−{perdida:.0%}) escena {i} [{tipo_imagen(s)}]: "
                      f"«{s.get('narracion', '')[:110]}»")
    # comparación por tipo de imagen: relativo > 1 = retiene mejor que vídeos parecidos de YouTube
    por_tipo = {}
    for r, _, rel in filas:
        t = tipo_imagen(b["escenas"][escena_en(r * duracion)]).split(" ")[0]
        por_tipo.setdefault(t, []).append(rel)
    lineas.append("\nRetención relativa por tipo de imagen (1 = como vídeos parecidos; más es mejor):")
    for t, v in sorted(por_tipo.items(), key=lambda x: -sum(x[1]) / len(x[1])):
        lineas.append(f"- {t}: {sum(v) / len(v):.2f}")
    return "\n".join(lineas) + "\n"


def main():
    largos = []
    for f in sorted(PUBL.glob("*.json")):
        b = json.loads(f.read_text(encoding="utf-8"))
        p = b.get("publicacion") or {}
        m = re.search(r"(?:v=|youtu\.be/)([\w-]{11})", p.get("url") or "")
        fecha = dt.date.fromisoformat(b["fecha_publicacion"])
        if m and dt.date.today() - fecha >= EDAD_MIN:
            largos.append((b, m.group(1), fecha))
    if not largos:
        log("No hay vídeos largos con al menos 3 días.")
        return
    try:
        tok = _token()
    except Exception as e:
        print(f"::warning::Sin permiso para leer estadísticas de YouTube ({type(e).__name__}). "
              "Hay que volver a autorizar la cuenta del canal con el permiso yt-analytics.readonly.")
        return
    SALIDA.mkdir(parents=True, exist_ok=True)
    for b, vid, fecha in largos:
        try:
            filas = curva(tok, vid, fecha.isoformat())
        except Exception as e:
            print(f"::warning::{b['id']}: no se pudo leer la retención ({str(e)[:150]})")
            continue
        if len(filas) < 10:
            log(f"{b['id']}: aún sin datos de retención suficientes")
            continue
        duracion = b.get("publicacion", {}).get("duracion") or sum(
            len(s.get("narracion", "").split()) for s in b["escenas"]) / 2.4   # ~2,4 palabras/s si no se guardó
        texto = resumen(b, filas, duracion)
        (SALIDA / f"{b['id']}.txt").write_text(texto, encoding="utf-8")
        print(texto)


if __name__ == "__main__":
    sys.exit(main())
