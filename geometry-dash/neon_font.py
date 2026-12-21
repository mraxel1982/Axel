"""Letra de neón propia (estilo arcade retro-futurista) para letreros y el logo.

Cada letra es una lista de trazos sobre una cuadrícula de 4 de ancho x 6 de alto (con esquinas
cortadas a 45 grados, como los letreros de neón). Un trazo se dibuja como tubo: color, núcleo
blanco y brillo. Todo es estático (lleva piezas estiradas), así que no se gira con triggers; para
animarlo se mueve, se escala o se le cambia la opacidad al grupo.
"""
from __future__ import annotations

import math

import remaster_kit as K

W, H = 4.0, 6.0
GAP = 1.4   # espacio entre letras (en unidades de la cuadrícula)

# trazos: listas de puntos (x, y) unidos por líneas
GLYPHS = {
    "A": [[(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)], [(0, 3), (4, 3)]],
    "B": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 4), (3, 3), (0, 3)], [(3, 3), (4, 2), (4, 1), (3, 0), (0, 0)]],
    "C": [[(4, 6), (1, 6), (0, 5), (0, 1), (1, 0), (4, 0)]],
    "D": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 1), (3, 0), (0, 0)]],
    "E": [[(4, 6), (0, 6), (0, 0), (4, 0)], [(0, 3), (3, 3)]],
    "F": [[(4, 6), (0, 6), (0, 0)], [(0, 3), (3, 3)]],
    "G": [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (4, 0), (4, 3), (2, 3)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(1, 6), (3, 6)], [(2, 6), (2, 0)], [(1, 0), (3, 0)]],
    "K": [[(0, 0), (0, 6)], [(4, 6), (1, 3), (4, 0)], [(0, 3), (1, 3)]],
    "L": [[(0, 6), (0, 0), (4, 0)]],
    "M": [[(0, 0), (0, 6), (2, 3), (4, 6), (4, 0)]],
    "N": [[(0, 0), (0, 6), (4, 0), (4, 6)]],
    "O": [[(1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0)]],
    "P": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 4), (3, 3), (0, 3)]],
    "R": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 4), (3, 3), (0, 3)], [(2, 3), (4, 0)]],
    "S": [[(4, 6), (1, 6), (0, 5), (0, 4), (1, 3), (3, 3), (4, 2), (4, 1), (3, 0), (0, 0)]],
    "T": [[(0, 6), (4, 6)], [(2, 6), (2, 0)]],
    "U": [[(0, 6), (0, 1), (1, 0), (3, 0), (4, 1), (4, 6)]],
    "V": [[(0, 6), (0, 2), (2, 0), (4, 2), (4, 6)]],
    "W": [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    "X": [[(0, 6), (4, 0)], [(0, 0), (4, 6)]],
    "Y": [[(0, 6), (2, 3), (4, 6)], [(2, 3), (2, 0)]],
    "Z": [[(0, 6), (4, 6), (0, 0), (4, 0)]],
    "0": [[(1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0)], [(1, 1), (3, 5)]],
    "1": [[(1, 5), (2, 6), (2, 0)], [(1, 0), (3, 0)]],
    "2": [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 4), (0, 0), (4, 0)]],
    "3": [[(0, 6), (4, 6), (2, 3.5), (3, 3.5), (4, 2.5), (4, 1), (3, 0), (0, 0)]],
    "4": [[(3, 0), (3, 6), (0, 2), (4, 2)]],
    "5": [[(4, 6), (0, 6), (0, 3.5), (3, 3.5), (4, 2.5), (4, 1), (3, 0), (0, 0)]],
    "6": [[(4, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)]],
    "7": [[(0, 6), (4, 6), (1, 0)]],
    "8": [[(1, 3), (0, 4), (0, 5), (1, 6), (3, 6), (4, 5), (4, 4), (3, 3), (1, 3), (0, 2), (0, 1),
           (1, 0), (3, 0), (4, 1), (4, 2), (3, 3)]],
    "9": [[(4, 3), (1, 3), (0, 4), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (0, 0)]],
    "!": [[(2, 6), (2, 2)], [(2, 0.6), (2, 0)]],
    "-": [[(0.8, 3), (3.2, 3)]],
    ".": [[(1.7, 0), (2.3, 0)]],
    "/": [[(0, 0), (4, 6)]],
    "%": [[(0, 0), (4, 6)], [(0, 5), (1, 5)], [(3, 1), (4, 1)]],
    " ": [],
}


def advance(ch: str) -> float:
    return (2.0 if ch == " " else W) + GAP


def text_width(s: str, size: float) -> float:
    """Ancho del texto en unidades del juego (size = alto de una letra)."""
    u = size / H
    return (sum(advance(c) for c in s) - GAP) * u


def strokes(s: str, x0: float, y0: float, size: float, slant: float = 0.0):
    """Trazos del texto ya colocados: abajo-izquierda en (x0, y0)."""
    u = size / H
    out = []
    cx = 0.0
    for ch in s.upper():
        for st in GLYPHS.get(ch, []):
            out.append([(x0 + (cx + px + slant * py) * u, y0 + py * u) for px, py in st])
        cx += advance(ch)
    return out


def neon_text(s, cx, cy, size, tube=K.C_ACCL, core=K.C_CORE, halo=K.C_ACCG, thick=1.0,
              layer=K.B2, z=0, slant=0.18, groups=None, fixed=False, glow_pts=True, hd_glow=True,
              shadow=None, shadow_off=(3.0, -3.0)):
    """Texto de neón centrado en (cx, cy): tubo de color, núcleo blanco y halo en cada vértice.
    shadow: canal para una sombra desplazada (da volumen, como letras en relieve).
    Regresa el número de objetos."""
    wdt = text_width(s, size) + slant * size
    x0, y0 = cx - wdt / 2, cy - size / 2
    kw = {"groups": groups, "fixed": fixed}
    n = 0
    sts = strokes(s, x0, y0, size, slant)
    if shadow is not None and layer > K.B5:
        # la sombra no tiene blending: va una capa abajo para no tapar el tubo (el juego dibuja lo
        # normal encima de lo que tiene blending dentro de la misma capa)
        for st in sts:
            pts = [(x + shadow_off[0], y + shadow_off[1]) for x, y in st]
            K.polyline(pts, shadow, thick=thick * 1.25, layer=layer - 2, z=60, **kw)
            n += len(pts) - 1
    for st in sts:
        K.polyline(st, tube, thick=thick, layer=layer, z=z, **kw)
        K.polyline(st, core, oid=1753, thick=thick * 0.9, layer=layer, z=z + 1, **kw)
        n += 2 * (len(st) - 1)
    if glow_pts and halo is not None:
        u = size / H
        # brillos a lo largo de los trazos (cada ~1.5 de cuadrícula) para el halo del neón
        for st in sts:
            for (xa, ya), (xb, yb) in zip(st, st[1:]):
                L_ = math.hypot(xb - xa, yb - ya)
                m = max(1, int(L_ / (1.6 * u)))
                for i in range(m):
                    t = (i + 0.5) / m
                    K.glow(xa + (xb - xa) * t, ya + (yb - ya) * t, 3.2 * u, 3.2 * u, halo,
                           oid=1886, layer=layer, z=z - 2, hd=hd_glow, **kw)
                    n += 1
    return n


def neon_box(x0, y0, x1, y1, tube, core=K.C_CORE, cut=6.0, thick=1.0, layer=K.B2, z=0,
             groups=None, fixed=False):
    """Marco de neón con esquinas cortadas a 45 grados (el marco típico de los letreros)."""
    pts = [(x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut), (x1 - cut, y1),
           (x0 + cut, y1), (x0, y1 - cut), (x0, y0 + cut), (x0 + cut, y0)]
    kw = {"groups": groups, "fixed": fixed}
    K.polyline(pts, tube, thick=thick, layer=layer, z=z, **kw)
    K.polyline(pts, core, oid=1753, thick=thick * 0.85, layer=layer, z=z + 1, **kw)
    return 16
