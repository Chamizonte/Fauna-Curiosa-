"""Explorador por catálogo: recorre TODO el material de animales de cada fuente y se queda
con los momentos que enganchan, sea cual sea el animal.

Antes se buscaba animal por animal (y se acababa en la beluga y el sapo, sin vídeos buenos).
Ahora el sistema:
1. Recorre por páginas los catálogos de animales de Pixabay (categoría oficial «animals»),
   Pexels y Vecteezy (búsquedas amplias por grupos: mamíferos, aves, mar, insectos…).
   Guarda por dónde va en datos/biblioteca/cursores.json: cada noche sigue donde lo dejó y
   nunca vuelve a mirar un vídeo ya visto.
2. Criba rápida: Gemini mira la miniatura de cientos de vídeos (12 por llamada, en mosaico) y
   puntúa si promete un momento llamativo. Los descartados se apuntan en criba.jsonl.
3. Análisis completo (hoja de contacto, nota de espectacularidad, especie, problemas) solo de
   los mejores de la criba, con el mismo juez de visión que el resto del sistema.
4. Entra en la biblioteca todo lo que saque espectacularidad 5 o más: la sala usa después los
   mejores que aún no se han usado (ranking), así nunca se queda a cero.
5. Cuenta cuántos clips buenos sin usar quedan y para cuántos días dan (a 2 shorts al día).
   Si quedan para menos de una semana, esa noche analiza más.

Uso: python -m cf.catalogo [--max-analisis 150] [--max-criba 360]
"""
import argparse
import base64
import io
import json
import shutil
import tempfile
import time
from pathlib import Path

import requests

from . import fuentes
from .biblioteca import stock
from .explorador import DESCARTES, MOMENTOS, examinar
from .util import DATOS, anadir_jsonl, env, leer_jsonl, log
from .vision import API, MODELOS, PAUSA_S

BIB = DATOS / "biblioteca"
CURSORES = BIB / "cursores.json"
CRIBA = BIB / "criba.jsonl"
NOTA_CRIBA = 5          # mínimo en la criba para pasar al análisis completo
ESP_MINIMA = 5          # mínimo de espectacularidad para entrar en la biblioteca
SHORTS_DIA = 2
DIAS_OBJETIVO = 7       # si el material bueno sin usar da para menos días, se analiza más

# Canales del catálogo: grupos amplios de animales, no ejemplos de momentos.
# (fuente, consulta, extra). Pixabay tiene una categoría oficial de animales.
CANALES = [
    ("pixabay", "", {"categoria": "animals"}),
    ("pixabay", "wildlife", {"categoria": "animals"}),
    ("pexels", "animals", {}), ("pexels", "wildlife", {}), ("pexels", "pets", {}),
    ("pexels", "birds", {}), ("pexels", "marine life", {}), ("pexels", "insects", {}),
    ("pexels", "reptiles", {}), ("pexels", "farm animals", {}),
    ("vecteezy", "animals", {}), ("vecteezy", "wildlife", {}), ("vecteezy", "pets", {}),
    ("vecteezy", "birds", {}), ("vecteezy", "underwater animals", {}),
]
POR_PAGINA = {"pixabay": 100, "pexels": 80, "vecteezy": 100}

CUALQUIERA = {"es": "cualquier animal (dinos cuál es en especie_vista)", "en": "animal", "cientifico": ""}

ESQUEMA_CRIBA = {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "n": {"type": "INTEGER"}, "nota": {"type": "INTEGER"}},
    "required": ["n", "nota"]}}
PROMPT_CRIBA = """Son {k} miniaturas numeradas de vídeos de stock. Buscamos clips para Shorts de animales
que hagan PARAR EL DEDO: un animal grande en el plano haciendo algo (cazar, saltar, pelear, comer,
cuidar a una cría, jugar, algo raro o gracioso). Para cada miniatura da una nota de 1 a 10:
- 8-10: animal en primer plano en plena acción o algo muy llamativo.
- 5-7: animal bien visible, parece que pasa algo.
- 1-4: paisaje, animal diminuto o quieto, personas en primer plano, texto, ilustración o 3D.
Responde con un objeto por miniatura: n (su número) y nota."""


def _cursores():
    return json.loads(CURSORES.read_text(encoding="utf-8")) if CURSORES.exists() else {}


def _guardar_cursores(c):
    CURSORES.write_text(json.dumps(c, indent=1, ensure_ascii=False), encoding="utf-8")


def _pagina(fuente, consulta, extra, pagina):
    fn = getattr(fuentes, fuente)
    if fuente == "pixabay":
        return fn(consulta, POR_PAGINA[fuente], pagina=pagina, categoria=extra.get("categoria"))
    return fn(consulta, POR_PAGINA[fuente], pagina=pagina)


def recoger(objetivo, vistos):
    """Candidatos nuevos de todos los canales, por turnos, hasta tener `objetivo`."""
    cur = _cursores()
    out, vacias = [], 0
    while len(out) < objetivo and vacias < len(CANALES):
        vacias = 0
        for fuente, consulta, extra in CANALES:
            if len(out) >= objetivo:
                break
            k = f"{fuente}|{consulta}|{extra.get('categoria', '')}"
            pag = cur.get(k, 1)
            try:
                res = _pagina(fuente, consulta, extra, pag)
            except Exception as e:
                log(f"  [{fuente} «{consulta}» pág. {pag}] no disponible: {type(e).__name__}")
                vacias += 1
                continue
            if not res:          # fin del catálogo: se vuelve a empezar (habrá vídeos nuevos arriba)
                cur[k] = 1
                vacias += 1
                continue
            cur[k] = pag + 1
            nuevos = [c for c in res if c.clave not in vistos and c.tipo == "video" and c.miniatura]
            vistos.update(c.clave for c in nuevos)
            out += nuevos
    _guardar_cursores(cur)
    return out[:objetivo]


def _mosaico(imagenes):
    """12 miniaturas en una sola imagen (4x3) con su número."""
    from PIL import Image, ImageDraw
    W, H = 320, 180
    lienzo = Image.new("RGB", (W * 4, H * 3), "black")
    d = ImageDraw.Draw(lienzo)
    for i, im in enumerate(imagenes):
        x, y = (i % 4) * W, (i // 4) * H
        if im is not None:
            lienzo.paste(im.convert("RGB").resize((W, H)), (x, y))
        d.rectangle([x, y, x + 34, y + 26], fill="yellow")
        d.text((x + 8, y + 6), str(i + 1), fill="black")
    buf = io.BytesIO()
    lienzo.save(buf, "JPEG", quality=80)
    return buf.getvalue()


def _gemini(jpg, prompt, esquema):
    clave = env("GEMINI_API_KEY")
    if not clave:
        return None
    cuerpo = {"contents": [{"parts": [{"text": prompt},
                                      {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(jpg).decode()}}]}],
              "generationConfig": {"responseMimeType": "application/json", "responseSchema": esquema, "temperature": 0}}
    for modelo in MODELOS:
        for intento in range(2):
            try:
                r = requests.post(f"{API}/{modelo}:generateContent", json=cuerpo, timeout=90,
                                  headers={"x-goog-api-key": clave, "Content-Type": "application/json"})
            except requests.RequestException:
                time.sleep(5)
                continue
            time.sleep(PAUSA_S)
            if r.status_code == 429:
                time.sleep(15 * (intento + 1))
                continue
            if r.status_code != 200:
                break
            try:
                return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
            except (KeyError, IndexError, ValueError):
                break
    return None


def cribar(cands):
    """Nota rápida 1-10 de cada candidato mirando solo su miniatura. Devuelve [(nota, cand)]."""
    from PIL import Image
    notas = []
    for i in range(0, len(cands), 12):
        lote = cands[i:i + 12]
        imgs = []
        for c in lote:
            try:
                r = requests.get(c.miniatura, timeout=30, headers={"User-Agent": "curiosa-fauna/1.0"})
                r.raise_for_status()
                imgs.append(Image.open(io.BytesIO(r.content)))
            except Exception:
                imgs.append(None)
        res = _gemini(_mosaico(imgs), PROMPT_CRIBA.format(k=len(lote)), ESQUEMA_CRIBA) or []
        por_n = {x.get("n"): x.get("nota", 0) for x in res if isinstance(x, dict)}
        for k, c in enumerate(lote, 1):
            nota = por_n.get(k)
            if nota is None or imgs[k - 1] is None:
                continue          # sin respuesta: no se apunta, se mirará otra noche
            notas.append((nota, c))
    return notas


def analizar(c):
    """Análisis completo con el juez de visión; el animal es el que se vea."""
    tmp = Path(tempfile.mkdtemp())
    try:
        reg, _ = examinar(c, CUALQUIERA, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    v = reg.get("vision") or {}
    if not v:
        return reg, False
    especie = (v.get("especie_vista") or "").strip().lower()
    reg["animal"] = especie or "animal"
    apto = bool(v.get("apto_para_short") and especie and especie != "ninguno"
                and v.get("confianza", 0) >= 0.6 and (v.get("espectacularidad") or 0) >= ESP_MINIMA)
    if not apto and not reg.get("motivo"):
        reg["motivo"] = (f"visión: espectacularidad {v.get('espectacularidad')}" if v.get("apto_para_short")
                         else "visión: " + (", ".join(v.get("problemas") or []) or "no apto"))
    reg.pop("motivo", None) if apto else None
    return reg, apto


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-analisis", type=int, default=150)
    ap.add_argument("--max-criba", type=int, default=360)
    a = ap.parse_args()

    s = stock(SHORTS_DIA)
    log(f"Material bueno sin usar: {s['buenos']} clips (espectacularidad ≥7: {s['top']}) → {s['dias']:.1f} días a {SHORTS_DIA} shorts/día")
    max_analisis, max_criba = a.max_analisis, a.max_criba
    if s["dias"] < DIAS_OBJETIVO:
        max_analisis, max_criba = int(max_analisis * 1.6), int(max_criba * 1.6)
        log(f"  queda poco material: esta noche se analiza más ({max_analisis})")

    vistos = {r["clave"] for r in leer_jsonl(MOMENTOS) + leer_jsonl(DESCARTES) + leer_jsonl(CRIBA)}
    cands = recoger(max_criba, vistos)
    log(f"Candidatos nuevos del catálogo: {len(cands)}")
    notas = cribar(cands)
    pasan = sorted([x for x in notas if x[0] >= NOTA_CRIBA], key=lambda x: -x[0])
    for nota, c in notas:
        if nota < NOTA_CRIBA:
            anadir_jsonl(CRIBA, {"clave": c.clave, "nota": nota})
    log(f"Criba rápida: {len(notas)} miradas, {len(pasan)} pasan (nota ≥{NOTA_CRIBA})")

    aptos = examinados = 0
    for nota, c in pasan[:max_analisis]:
        try:
            reg, apto = analizar(c)
            examinados += 1
        except Exception as e:
            log(f"  ⚠️ {c.fuente} {c.titulo[:50]} | {type(e).__name__}: {str(e)[:120]}")
            continue
        reg["criba"] = nota
        anadir_jsonl(MOMENTOS if apto else DESCARTES, reg)
        aptos += apto
        v = reg.get("vision") or {}
        log(f"  {'✅' if apto else '❌'} {c.fuente} esp={v.get('espectacularidad')} {reg.get('animal')} | "
            f"{(v.get('que_pasa') or reg.get('motivo') or '')[:90]}")
    s = stock(SHORTS_DIA)
    log(f"\nResumen: analizados {examinados}, aptos {aptos} | material bueno sin usar: {s['buenos']} "
        f"→ {s['dias']:.1f} días")
    if s["dias"] < 3:
        print(f"::warning::Solo queda material bueno para {s['dias']:.1f} días de shorts")


if __name__ == "__main__":
    main()
