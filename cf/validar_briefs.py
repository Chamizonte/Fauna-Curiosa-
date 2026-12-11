"""Control de calidad automático de los guiones escritos por Claude.

Comprueba cada brief de datos/shorts/pendientes/ antes de que llegue al montaje.
Los que fallan se mueven a datos/shorts/rechazados/ con el motivo, para que la
siguiente sala de redacción los corrija o los sustituya.

Uso: python -m cf.validar_briefs
"""
import json
import re
import shutil
from pathlib import Path

from .util import DATOS, leer_jsonl, log

PEND = DATOS / "shorts" / "pendientes"
RECH = DATOS / "shorts" / "rechazados"
FORMATOS = {"momento", "mito"}   # 2026-11-30: tarjeta, por_que y comparativa retirados
ESP_MINIMA = {"momento": 6, "mito": 5}   # espectacularidad mínima del clip que abre el short
CAMPOS = ["id", "formato", "animal", "gancho_pantalla", "datos", "planos", "titulo", "descripcion", "etiquetas"]


def texto_plano(t):
    """Texto de la tarjeta sin las marcas de resaltado **…**."""
    return re.sub(r"\*\*", "", t or "")


# La voz no puede señalar algo que no sale en la imagen («Mira cómo come…» sobre un
# cocodrilo tumbado). En las frases que señalan la imagen, cada acción nombrada tiene que
# estar en lo que la visión describió de los planos del short.
SENALA = re.compile(r"\b(mira|mirad|fíjate|fijaos|observa|observad|ves|veis|aquí|ahí)\b|en (pantalla|la imagen|este vídeo)")
ACCIONES = {  # acción: (cómo la dice el guion, raíces aceptadas en la descripción de la visión)
    "comer": (r"\b(come|comen|comiendo|devora\w*|engull\w*|mastica\w*|se zampa\w*)\b",
              ["come", "comer", "comiendo", "alimenta", "devor", "engull", "mastic"]),
    "cazar": (r"\b(caza|cazan|cazando|ataca\w*|atrapa\w*|captura\w*)\b", ["caz", "atac", "atrap", "captur", "presa"]),
    "saltar": (r"\bsalt(a|an|ando|o)\b", ["salt"]),
    "volar": (r"\b(vuela|vuelan|volando|planea\w*)\b", ["vuel", "volar", "volando", "plane"]),
    "nadar": (r"\b(nadan|nadando|bucea\w*)\b", ["nad", "bucea", "sumerg"]),
    "correr": (r"\b(corre|corren|corriendo)\b", ["corr", "carrera"]),
    "dormir": (r"\b(duerme|duermen|durmiendo)\b", ["duerm", "dorm"]),
    "pelear": (r"\b(pelea\w*|lucha\w*)\b", ["pele", "luch", "combat"]),
    "llorar": (r"\b(llora\w*|lágrima\w*)\b", ["llor", "lágrim"]),
    "beber": (r"\b(bebe|beben|bebiendo)\b", ["beb"]),
    "cambiar de color": (r"cambia\w* de color", ["color"]),
}


def senala_lo_que_no_se_ve(b, bib):
    vision = " ".join(
        " ".join([v.get("descripcion", ""), v.get("momento_destacado", ""), " ".join(v.get("acciones", []))])
        for v in ((bib.get(p.get("clave")) or {}).get("vision") or {} for p in b.get("planos", []))
    ).lower()
    texto = " ".join(texto_plano(b.get(c, "")) for c in ("guion", "texto_tarjeta", "gancho_pantalla"))
    e = []
    for frase in re.split(r"(?<=[.!?¿¡…])\s+", texto):
        f = frase.lower()
        if not SENALA.search(f):
            continue
        for accion, (dice, raices) in ACCIONES.items():
            if re.search(dice, f) and not any(r in vision for r in raices):
                e.append(f"la voz señala la imagen («{frase.strip()[:70]}») pero en los planos no se ve "
                         f"{accion}: o se elige un plano donde se vea, o se cuenta el dato sin señalar")
    return e


def texto_momento(t):
    """El texto de un «momento» se lee como una frase de verdad: empieza con la pregunta
    «¿Sabías que…?» que lleva el dato, y sigue con frases completas que lo explican."""
    e = []
    if not t.startswith("¿Sabías que "):
        e.append("momento: el texto debe empezar por «¿Sabías que …?» con el dato dentro de la pregunta")
    elif "?" not in t[:160]:
        e.append("momento: la pregunta «¿Sabías que …?» tiene que cerrarse (con «?») en la primera frase")
    frases = [f for f in re.split(r"(?<=[.?!])\s+", t.strip()) if f]
    if len(frases) < 2:
        e.append("momento: después de la pregunta va al menos una frase que explique el dato")
    cortas = [f for f in frases if len(f.split()) < 5]
    if cortas:
        e.append(f"momento: frase demasiado corta o suelta («{cortas[0]}»): junta las ideas en frases completas")
    if re.search(r"\b(un|el) estudio de \d{4} (analizó|estudió)\b[^.]*\.$", t, re.I) and len(frases[-1].split()) < 9:
        e.append("momento: no cierres con un dato de relleno sobre el estudio; cierra con lo más sorprendente")
    if not t.rstrip().endswith((".", "!", "?")):
        e.append("momento: el texto tiene que terminar en punto")
    return e


def errores(b, bib):
    tarjeta = b.get("formato") in ("tarjeta", "momento")   # sin voz: texto que se lee
    campos = CAMPOS + (["texto_tarjeta"] if tarjeta else ["guion"])
    e = [f"falta el campo {c}" for c in campos if not b.get(c)]
    if e:
        return e
    if b["formato"] not in FORMATOS:
        e.append(f"formato desconocido: {b['formato']}")
    if tarjeta:
        n = len(texto_plano(b["texto_tarjeta"]).split())
        lo, hi = (15, 40) if b["formato"] == "momento" else (30, 70)
        if not lo <= n <= hi:
            e.append(f"el texto de la {b['formato']} tiene {n} palabras ({lo}-{hi})")
        if b["formato"] == "momento":
            e += texto_momento(texto_plano(b["texto_tarjeta"]))
        if b["texto_tarjeta"].count("**") % 2:
            e.append("resaltado ** sin cerrar")
    else:
        n = len(b["guion"].split())
        if not 45 <= n <= 85:
            e.append(f"el guion tiene {n} palabras (45-85)")
    if b["formato"] == "mito":
        # pregunta abierta: el vídeo no responde; la respuesta va en la descripción
        if "respuesta" not in b["descripcion"].lower():
            e.append("mito: la descripción debe incluir «Respuesta: …»")
        if "comentario" not in b["guion"].lower():
            e.append("mito: el guion debe cerrar pidiendo el voto en comentarios")
        delata = re.search(r"\b(falso|mito|en realidad|la verdad es)\b", b["guion"].lower())
        if delata:
            e.append(f"mito: el guion delata la respuesta («{delata.group(1)}»)")
    if len(b["gancho_pantalla"].split()) > 7:
        e.append("gancho en pantalla de más de 7 palabras")
    if len(b["titulo"]) > 100:
        e.append("título de más de 100 caracteres")
    for d in b["datos"]:
        urls = [u for u in d.get("fuentes", []) if re.match(r"https?://", u)]
        dominios = {u.split("/")[2].removeprefix("www.") for u in urls}
        if len(dominios) < 2:
            e.append(f"dato con menos de 2 fuentes independientes: {d.get('afirmacion', '')[:60]}")
    lo, hi = {"momento": (1, 2), "tarjeta": (1, 4)}.get(b["formato"], (3, 8))
    if not lo <= len(b["planos"]) <= hi:
        e.append(f"{len(b['planos'])} planos ({lo}-{hi})")
    if b["formato"] == "momento":
        tramo = sum(p.get("hasta", 0) - p.get("desde", 0) for p in b["planos"])
        if not 5 <= tramo <= 12.5:
            e.append(f"momento: el clip dura {tramo:.1f} s en pantalla (6-12)")
    # vídeo primero: el short abre con un vídeo en el que pasa algo, nunca con una foto
    primero = bib.get((b["planos"] or [{}])[0].get("clave"))
    if primero:
        if primero.get("tipo") == "foto":
            e.append("el primer plano es una foto: el short tiene que abrir con un vídeo en el que pase algo")
        nota = (primero.get("vision") or {}).get("espectacularidad")
        minimo = ESP_MINIMA.get(b["formato"], 5)
        if nota is not None and nota < minimo:
            e.append(f"el primer plano es poco llamativo (espectacularidad {nota}, mínimo {minimo}): "
                     f"elige otro de trabajo/top_momentos.txt")
    # no repetir: el clip que abre no puede haber abierto otro short; el relleno, no en 30 días
    from .biblioteca import relleno_reciente, uso_clips
    aperturas, relleno = uso_clips(excluir_id=b.get("id"))
    claves = [p.get("clave") for p in b["planos"]]
    if claves and (claves[0] in aperturas or relleno_reciente(relleno, claves[0])):
        e.append(f"el clip que abre ({claves[0]}) ya se ha usado en otro short: elige uno sin usar de trabajo/top_momentos.txt")
    for c in set(claves[1:]):
        if c in aperturas or relleno_reciente(relleno, c):
            e.append(f"el clip {c} ya salió en otro short (abriéndolo o hace menos de 30 días): cámbialo")
    e += senala_lo_que_no_se_ve(b, bib)
    for p in b["planos"]:
        m = bib.get(p.get("clave"))
        if not m:
            e.append(f"clip que no está en la biblioteca: {p.get('clave')}")
            continue
        if m["animal"] != b["animal"]:
            e.append(f"clip de otro animal ({m['animal']}): {p['clave']}")
        if m.get("tipo") == "foto":
            # en una foto, desde/hasta solo indican cuántos segundos se ve
            if not 1.5 <= p.get("hasta", 0) - p.get("desde", 0) <= 12:
                e.append(f"foto {p['clave']}: duración en pantalla fuera de 1,5-12 s")
            continue
        if not (0 <= p.get("desde", -1) < p.get("hasta", 0) <= m["duracion"] + 0.5):
            e.append(f"tramo fuera del clip {p['clave']}: {p.get('desde')}-{p.get('hasta')} (dura {m['duracion']})")
        elif p["hasta"] - p["desde"] < 1.5:
            e.append(f"tramo de menos de 1,5 s en {p['clave']}")
    return e


def main():
    bib = {r["clave"]: r for r in leer_jsonl(DATOS / "biblioteca" / "momentos.jsonl")}
    RECH.mkdir(parents=True, exist_ok=True)
    ok = mal = 0
    for f in sorted(PEND.glob("*.json")):
        if f.name.startswith("prueba-"):
            continue
        try:
            b = json.loads(f.read_text(encoding="utf-8"))
            err = errores(b, bib)
        except Exception as ex:
            err = [f"JSON no válido: {ex}"]
        if err:
            mal += 1
            shutil.move(str(f), RECH / f.name)
            (RECH / f"{f.stem}.motivo.txt").write_text("\n".join(err), encoding="utf-8")
            log(f"❌ {f.name}: " + "; ".join(err))
        else:
            ok += 1
            log(f"✅ {f.name}")
    log(f"Válidos: {ok} | rechazados: {mal}")


if __name__ == "__main__":
    main()
