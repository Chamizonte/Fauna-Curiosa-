"""Resumen compacto de la biblioteca de momentos, pensado para que Claude la lea
gastando pocos tokens (una línea por clip, sin URLs ni metadatos largos).

Uso:
  python -m cf.biblioteca --resumen                 # recuento por animal
  python -m cf.biblioteca --animal pulpo            # clips de un animal (los más espectaculares primero)
  python -m cf.biblioteca --top 40                  # los mejores momentos que aún se pueden usar
  python -m cf.biblioteca --stock                   # cuánto material bueno sin usar queda

Reglas de uso (no repetir):
- El clip que ABRE un short (primer plano) no vuelve a abrir otro nunca.
- Un clip puede volver a salir como RELLENO (planos de después) en otro short pasados 30 días.
"""
import argparse
import datetime as dt
import json
from collections import Counter

from .util import DATOS, leer_jsonl

MOMENTOS = DATOS / "biblioteca" / "momentos.jsonl"


def esp(r):
    """Nota de espectacularidad (1-10); 0 si aún no tiene."""
    return (r.get("vision") or {}).get("espectacularidad") or 0


DIAS_RELLENO = 30


def uso_clips(excluir_id=None):
    """(aperturas, relleno): claves que ya abren un short (pendiente o publicado) y, para el
    resto de planos, la fecha más reciente en que salieron. `excluir_id` no cuenta un guion
    (para validar ese mismo guion)."""
    hoy = dt.date.today().isoformat()
    aperturas, relleno = set(), {}
    for d in ("pendientes", "publicados"):
        for f in (DATOS / "shorts" / d).glob("*.json"):
            try:
                b = json.loads(f.read_text(encoding="utf-8"))
            except ValueError:
                continue
            if excluir_id and b.get("id") == excluir_id or f.name.startswith("prueba-"):
                continue
            planos = b.get("planos") or []
            if not planos:
                continue
            fecha = ((b.get("publicacion") or {}).get("fecha") or hoy)[:10]
            aperturas.add(planos[0].get("clave"))
            for p in planos[1:]:
                c = p.get("clave")
                if c and fecha > relleno.get(c, ""):
                    relleno[c] = fecha
    return aperturas, relleno


def relleno_reciente(relleno, clave):
    """True si el clip salió como relleno hace menos de DIAS_RELLENO días."""
    lim = (dt.date.today() - dt.timedelta(days=DIAS_RELLENO)).isoformat()
    return relleno.get(clave, "") > lim


def usados():
    """Clips que ya no pueden abrir un short (ya abrieron uno, o salieron de relleno hace poco)."""
    aperturas, relleno = uso_clips()
    return aperturas | {c for c in relleno if relleno_reciente(relleno, c)}


def stock(shorts_dia=2):
    """Material bueno sin usar para abrir shorts y para cuántos días da."""
    ya = usados()
    libres = [r for r in leer_jsonl(MOMENTOS) if r.get("tipo") != "foto" and r["clave"] not in ya]
    buenos = [r for r in libres if esp(r) >= 6]
    top = [r for r in libres if esp(r) >= 7]
    return {"buenos": len(buenos), "top": len(top), "dias": len(buenos) / max(1, shorts_dia)}


def linea(r):
    v = r.get("vision") or {}
    escenas = " ".join(f"{e['ini']:.0f}-{e['fin']:.0f}s" for e in (r.get("tecnico") or {}).get("escenas", [])[:6])
    probl = ",".join(v.get("problemas") or []) or "-"
    if r.get("tipo") == "foto":
        return (f"{r['clave']} | FOTO {r['ancho']}x{r['alto']} | esp={esp(r) or '?'} cal={v.get('calidad_visual')} | "
                f"{r.get('titulo', '')[:40]} | {v.get('descripcion', '')} | problemas: {probl}")
    return (f"{r['clave']} | {r['duracion']:.0f}s {r['ancho']}x{r['alto']} | esp={esp(r) or '?'} "
            f"«{v.get('que_pasa', '')}» | cal={v.get('calidad_visual')} "
            f"mov={(r.get('tecnico') or {}).get('movimiento')} | escenas {escenas} | "
            f"{v.get('descripcion', '')} | destacado: {v.get('momento_destacado', '')} | problemas: {probl}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resumen", action="store_true")
    ap.add_argument("--animal")
    ap.add_argument("--top", type=int)
    ap.add_argument("--stock", action="store_true")
    a = ap.parse_args()
    if a.stock:
        s = stock()
        print(f"Material bueno sin usar: {s['buenos']} clips (≥7: {s['top']}) → {s['dias']:.1f} días a 2 shorts/día")
        return
    regs = sorted(leer_jsonl(MOMENTOS), key=esp, reverse=True)
    if a.top:
        ya = usados()
        mejores = [r for r in regs if r.get("tipo") != "foto" and r["clave"] not in ya][: a.top]
        for r in mejores:
            print(f"{r['animal']} | " + linea(r))
    elif a.animal:
        for r in regs:
            if r["animal"] == a.animal:
                print(linea(r))
    else:
        for animal, n in Counter(r["animal"] for r in regs).most_common():
            fotos = sum(1 for r in regs if r["animal"] == animal and r.get("tipo") == "foto")
            print(f"{animal}: {n - fotos} vídeos, {fotos} fotos")


if __name__ == "__main__":
    main()
