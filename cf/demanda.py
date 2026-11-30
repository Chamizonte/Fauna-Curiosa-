"""Qué busca la gente en YouTube sobre animales (para elegir el tema de los vídeos largos).

Usa las sugerencias del buscador de YouTube (lo que aparece al escribir), en español de
España: si una búsqueda sale como sugerencia es porque mucha gente la hace. Gratis y sin
clave. Para cada borrador de planes/ dice cuántas sugerencias tiene su animal.

Uso: python -m cf.demanda > trabajo/demanda.txt
"""
import json
import string
import time
from collections import Counter

import requests

from .util import RAIZ

URL = "https://suggestqueries.google.com/complete/search"
SEMILLAS = ["por qué los", "animales que", "el animal más", "cómo cazan los", "qué pasaría si",
            "la historia de los", "el animal que", "animales prehistóricos", "el depredador más",
            "animales en la guerra", "curiosidades de los"]
CON_LETRAS = ["animales que", "por qué los"]   # se amplían con a, b, c… para ver más


def sugerencias(q):
    try:
        r = requests.get(URL, params={"client": "firefox", "ds": "yt", "hl": "es", "gl": "es", "q": q},
                         timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        return [s for s in r.json()[1] if s.lower() != q.lower()]
    except Exception:
        return []
    finally:
        time.sleep(0.3)


def es_de_animales(texto):
    """Solo búsquedas que hablan de animales (las semillas «por qué los…» traen de todo)."""
    t = f" {texto.lower()} "
    if any(w in t for w in (" animal", " bicho", " depredador", " insecto", " fauna", " dinosaur")):
        return True
    return any(f" {n}" in t for n in NOMBRES)


def _nombres():
    try:
        cat = json.loads((RAIZ / "datos" / "animales.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    out = set()
    for a in cat:
        n = a["es"].lower()
        out |= {n, n + "s", n + "es"}
    out |= {"gato", "gatos", "perro", "perros", "caballo", "caballos", "loro", "loros", "vaca", "vacas"}
    return sorted(out)


NOMBRES = _nombres()


def main():
    consultas = SEMILLAS + [f"{s} {l}" for s in CON_LETRAS for l in string.ascii_lowercase if l not in "kwxy"]
    todas = []
    for q in consultas:
        todas += [s for s in sugerencias(q) if es_de_animales(s)]
    unicas = list(dict.fromkeys(todas))
    print("# Lo que busca la gente en YouTube (sugerencias del buscador, España)")
    print(f"{len(unicas)} búsquedas distintas. Las que más se repiten entre semillas, primero:")
    cuenta = Counter(todas)
    for s in sorted(unicas, key=lambda x: -cuenta[x])[:150]:
        print(f"- {s}")
    planes = sorted((RAIZ / "planes").glob("*.json"))
    if planes:
        print("\n# Borradores de planes/ y cuánta demanda tiene su tema")
        for p in planes:
            try:
                tema = json.loads(p.read_text(encoding="utf-8")).get("tema") or p.stem
            except ValueError:
                tema = p.stem
            clave = p.stem.split("_", 1)[-1].replace("_", " ")
            n = len(sugerencias(clave)) + len(sugerencias(f"{clave} curiosidades"))
            print(f"- {p.as_posix().split('/planes/')[-1]}: «{tema}» | sugerencias para «{clave}»: {n}")


if __name__ == "__main__":
    main()
