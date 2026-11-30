"""Relieve real para los mapas de los vídeos largos.

Usa la «Blue Marble» de la NASA (dominio público, alojada en Wikimedia Commons): una foto de
toda la Tierra en proyección equirectangular. Para cada mapa se recorta la zona que se va a
ver (con margen) y la animación (remotion/src/Graficos.tsx, tipo «mapa») la coloca debajo de
las fronteras con la misma proyección, así que encaja al píxel.
"""
from .util import descargar

# 24000x12000 (20 MB) para mapas de una región; 8192x4096 para el mundo entero
MUNDO_GRANDE = "https://upload.wikimedia.org/wikipedia/commons/8/8f/Whole_world_-_land_and_oceans_12000.jpg"
MUNDO_PEQUENO = "https://upload.wikimedia.org/wikipedia/commons/4/4d/Whole_world_-_land_and_oceans.jpg"
MARGEN = 2.4   # se recorta bastante más que la caja de los puntos: la proyección enseña más de un lado
_cache = {}


def caja(g):
    """La misma caja que usa la animación: centro de los puntos y medio ancho/alto mínimos."""
    lons = [p["lon"] for p in g["puntos"]]
    lats = [p["lat"] for p in g["puntos"]]
    cx, cy = (min(lons) + max(lons)) / 2, (min(lats) + max(lats)) / 2
    dx = max(30, (max(lons) - min(lons)) * 1.6) / 2
    dy = max(18, (max(lats) - min(lats)) * 1.6) / 2
    return cx, cy, dx, dy


def _mundo(url, tmp):
    if url not in _cache:
        dst = tmp / ("mundo_grande.jpg" if url == MUNDO_GRANDE else "mundo.jpg")
        descargar(url, dst, max_mb=40)
        _cache[url] = dst
    return _cache[url]


def recorte(g, i, publico, tmp):
    """Recorta la zona del mapa y devuelve {src, oeste, este, norte, sur}."""
    if g.get("mundo") or not g.get("puntos"):
        oeste, este, norte, sur = -180.0, 180.0, 90.0, -90.0
    else:
        cx, cy, dx, dy = caja(g)
        oeste, este = max(-180.0, cx - dx * MARGEN), min(180.0, cx + dx * MARGEN)
        sur, norte = max(-90.0, cy - dy * MARGEN), min(90.0, cy + dy * MARGEN)
    grande = (este - oeste) < 120
    src = _mundo(MUNDO_GRANDE if grande else MUNDO_PEQUENO, tmp)
    W, H = (24000, 12000) if grande else (8192, 4096)
    x0, x1 = int((oeste + 180) / 360 * W), int((este + 180) / 360 * W)
    y0, y1 = int((90 - norte) / 180 * H), int((90 - sur) / 180 * H)
    dst = publico / f"relieve{i}.jpg"
    # ffmpeg no abre imágenes de más de 16.384 px: se recorta con Pillow
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(src) as im:
        trozo = im.crop((x0, y0, x1, y1))
        if trozo.width > 3600:
            trozo = trozo.resize((3600, round(trozo.height * 3600 / trozo.width)), Image.LANCZOS)
        trozo.convert("RGB").save(dst, quality=90)
    return {"src": f"render/{dst.name}", "oeste": oeste, "este": este, "norte": norte, "sur": sur}
