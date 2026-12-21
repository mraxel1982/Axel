"""Estilo del gameplay del remaster: bloques de neón con volumen, paredes suaves de la ola, picos,
orbes y portales.

Diferencias con la V3:
- Los contornos se dibujan por tramos (una línea por borde continuo, partida en pedazos de hasta
  240 unidades) y no por celda: muchos menos objetos con el mismo look.
- Cada tipo de obstáculo tiene su detalle (ventanas en las torres, franjas de peligro en las
  máquinas, bocinas en el escenario del robot, cristales en el swing...).
- La ola tiene paredes diagonales suaves que siguen su camino (la parte que se ve es un poco más
  grande que la que choca, nunca al revés).
"""
from __future__ import annotations

import bisect
import math

import physics as ph
from close_to_me import X, BEAT, K as K_OF
from remaster_kit import *  # noqa: F401,F403
import remaster_kit as RK

CHUNK = 240.0          # largo máximo de una pieza estirada (para que el juego no la deje de dibujar)
DX3, DY3 = 7.0, 7.0    # profundidad del volumen de los bloques (hacia arriba a la derecha)


def chunks(a, b, size=CHUNK):
    """Parte el tramo [a, b] en pedazos de hasta 'size'."""
    n = max(1, int(math.ceil((b - a) / size - 1e-6)))
    step = (b - a) / n
    return [(a + i * step, a + (i + 1) * step) for i in range(n)]


def hseg(x0, x1, y, ch, **kw):
    for a, b in chunks(x0, x1):
        seg(a, y, b, y, ch, **kw)


def vseg(x, y0, y1, ch, **kw):
    for a, b in chunks(y0, y1):
        seg(x, a, x, b, ch, **kw)


# ============================== ocupación ==============================
class Occupancy:
    """Dónde hay gameplay, para no tapar ni confundir."""

    def __init__(self, g):
        pts = sorted((it["x"], it["y"]) for it in g.items)
        self.xs = [p[0] for p in pts]
        self.ys = [p[1] for p in pts]

    def _range(self, x0, x1):
        return bisect.bisect_left(self.xs, x0), bisect.bisect_right(self.xs, x1)

    def free(self, x, margin):
        i, j = self._range(x - margin, x + margin)
        return i == j

    def max_y(self, x0, x1):
        i, j = self._range(x0, x1)
        return max(self.ys[i:j]) if j > i else -1e9

    def free_at(self, x, y, rx, ry):
        """¿No hay gameplay en la caja (x-rx..x+rx, y-ry..y+ry)? (cuenta el tamaño del bloque)"""
        i, j = self._range(x - rx - 15, x + rx + 15)
        return not any(abs(self.ys[t] - y) < ry + 15 for t in range(i, j))

    def clear_below(self, x, y, depth):
        i, j = self._range(x - 18, x + 18)
        return not any(y - depth - 15 < self.ys[t] < y for t in range(i, j))


# ============================== bloques ==============================
def _key(x, y):
    return (round(x, 1), int(round(y)))


def clusters(g):
    cells = {}
    for it in g.items:
        if it["kind"] == "block":
            cells[_key(it["x"], it["y"])] = (it["x"], it["y"], it.get("role", "solid"))
    parent = {c: c for c in cells}

    def find(c):
        while parent[c] != c:
            parent[c] = parent[parent[c]]
            c = parent[c]
        return c

    def nb(c, dx, dy):
        x, y, _ = cells[c]
        k = _key(x + dx, y + dy)
        return k if k in cells else None

    for c in cells:
        for dx, dy in ((30, 0), (0, 30)):
            n = nb(c, dx, dy)
            if n:
                parent[find(c)] = find(n)
    groups = {}
    for c in cells:
        groups.setdefault(find(c), []).append(c)
    return cells, nb, list(groups.values())


def _runs(vals, step=30.0):
    vals = sorted(vals)
    out = []
    s = p = vals[0]
    for v in vals[1:] + [None]:
        if v is not None and abs(v - p - step) < 0.6:
            p = v
            continue
        out.append((s, p))
        if v is not None:
            s = p = v
    return out


def row_runs(cl, cells):
    rows = {}
    for c in cl:
        x, y, _ = cells[c]
        rows.setdefault(int(round(y)), []).append(x)
    return [(a, b, y) for y, xs in rows.items() for a, b in _runs(xs)]


def edge_runs(cells_list, cells, nb, dx, dy):
    """Bordes expuestos hacia (dx,dy). Horizontales: (x0, x1, y_borde); verticales: (y0, y1, x_borde)."""
    exposed = [cells[c] for c in cells_list if not nb(c, 30 * dx, 30 * dy)]
    out = []
    if not exposed:
        return out
    if dy:
        rows = {}
        for x, y, _ in exposed:
            rows.setdefault(int(round(y)), []).append(x)
        for y, xs in rows.items():
            for a, b in _runs(xs):
                out.append((a - 15, b + 15, y + 15 * dy))
    else:
        cols = {}
        for x, y, _ in exposed:
            cols.setdefault(round(x, 1), []).append(y)
        for x, ys in cols.items():
            for a, b in _runs(ys):
                out.append((a - 15, b + 15, x + 15 * dx))
    return out


def neon_h(x0, x1, y, glow_side, strong=True):
    """Borde horizontal de neón: tubo + núcleo, luz que entra al bloque y brillo hacia afuera."""
    n = 0
    for a, b in chunks(x0, x1):
        w = b - a
        seg(a, y, b, y, C_LINE, layer=T1, z=5)
        seg(a, y, b, y, C_CORE, oid=1753, thick=1.1, layer=T1, z=6)
        n += 2
        if strong:
            glow((a + b) / 2, y + 3 * glow_side, w + 40, 46, C_GLOW, layer=B1, z=-2)
            put(1011, (a + b) / 2, y - 11 * glow_side, C_GLOW2, sx=w / 30, sy=22 / 29.5,
                fy=(glow_side > 0), layer=T1, z=1)
            n += 2
    return n


def neon_v(x, y0, y1, glow_side, strong=True):
    """Borde vertical: los cortos (escalones) solo llevan el tubo; el núcleo y el brillo se
    reservan para los bordes largos (así no se repiten cientos de brillos chiquitos)."""
    n = 0
    for a, b in chunks(y0, y1):
        seg(x, a, x, b, C_LINE, layer=T1, z=5)
        n += 1
        if b - a >= 59:
            seg(x, a, x, b, C_CORE, oid=1753, thick=1.1, layer=T1, z=6)
            n += 1
        if strong and b - a >= 89:
            glow(x + 3 * glow_side, (a + b) / 2, 34, b - a + 26, C_GLOW, layer=B1, z=-2)
            n += 1
    return n


def style_blocks(g, occ, groups):
    """groups: grupos de animación compartidos (ventanas, bocinas, flujo...)."""
    cells, nb, cls = clusters(g)
    wave_xs = sorted({v[0] for v in cells.values() if v[2] == "wave"})
    wave_ends = (wave_xs[0], wave_xs[-1]) if wave_xs else (None, None)
    n = 0
    for cl in cls:
        roles = {cells[c][2] for c in cl}
        wave = [c for c in cl if cells[c][2] == "wave"]
        rest = [c for c in cl if cells[c][2] != "wave"]
        # volumen: cara trasera desplazada, teñida con el neón de la escena (se lee como el lado
        # iluminado de un bloque en 3D). La ola no lleva: sus paredes diagonales la cubren.
        for xa, xb, y in row_runs(rest, cells) if rest else ():
            for a, b in chunks(xa - 15, xb + 15):
                rect(a + DX3, y - 15 + DY3, b + DX3, y + 15 + DY3, C_FACE_SIDE, layer=B1, z=-6)
                n += 1
        # contornos de neón (la ola los dibuja aparte, siguiendo su camino)
        for x0, x1, ye in edge_runs(rest, cells, nb, 0, 1):
            n += neon_h(x0, x1, ye, +1)
        for x0, x1, ye in edge_runs(rest, cells, nb, 0, -1):
            n += neon_h(x0, x1, ye, -1)
        for side in (-1, 1):
            for y0, y1, xe in edge_runs(rest, cells, nb, side, 0):
                n += neon_v(xe, y0, y1, side)
        if wave:
            n += wave_end_faces(wave, cells, nb, wave_ends)
        n += role_details(cl, cells, nb, roles, groups)
    return n


def wave_end_faces(wave, cells, nb, ends):
    """En la ola solo se dibujan con tramos los bordes de la entrada y la salida del pasillo (los
    demás bordes los dibujan las paredes diagonales)."""
    first, last = ends
    n = 0
    for side, xcol in ((-1, first), (1, last)):
        col = [c for c in wave if abs(cells[c][0] - xcol) < 0.5]
        for y0, y1, xe in edge_runs(col, cells, nb, side, 0):
            n += neon_v(xe, y0, y1, side)
    return n


def role_details(cl, cells, nb, roles, groups):
    """Detalle por dentro según el tipo de obstáculo (casi todo es 'High Detail')."""
    n = 0
    for c in cl:
        x, y, role = cells[c]
        up, dn, lf, rt = nb(c, 0, 30), nb(c, 0, -30), nb(c, -30, 0), nb(c, 30, 0)
        inner = up and dn and lf and rt
        if role == "tower":                      # ventanas de rascacielos
            put(917, x - 6, y + 4, C_WIN, sx=0.42, sy=0.62, layer=T1, z=3, hd=True,
                groups=[groups["win"][int(x + y) % 3]])
            put(917, x + 6, y + 4, C_WIN, sx=0.42, sy=0.62, layer=T1, z=3, hd=True,
                groups=[groups["win"][int(x + 2 * y + 1) % 3]])
            n += 2
        elif role == "machine":                  # franjas de peligro en diagonal
            seg(x - 9, y - 9, x + 9, y + 9, C_ACCD, oid=468, thick=1.6, layer=T1, z=3, hd=True)
            n += 1
        elif role == "stage":                    # bocinas que laten con el beat
            ring(x, y, 8.5, C_ACCD, oid=1836, layer=T1, z=3, groups=[groups["woof"]])
            dot(x, y, 4.5, C_ACCD, layer=T1, z=3, groups=[groups["woof"]])
            n += 5
        elif role == "moon":                     # remaches azules
            if (int(x / 30) + int(y / 30)) % 2 == 0:
                dot(x, y, 4, C_ACCD, layer=T1, z=3, hd=True)
                n += 1
        elif role == "orbital":                  # paneles con luz por debajo
            if not dn:
                put(1011, x, y - 6, C_ACCG, sx=1.0, sy=0.45, layer=T1, z=2, hd=True)
                n += 1
            elif inner:
                put(917, x, y, C_ACCD, sx=0.5, sy=0.5, rot=45, layer=T1, z=3, hd=True)
                n += 1
        elif role == "dimension":                # cristales: facetas cruzadas
            seg(x - 11, y - 11, x + 11, y + 11, C_ACCD, oid=1753, layer=T1, z=3, hd=True)
            seg(x - 11, y + 11, x + 11, y - 11, C_ACCD, oid=1753, layer=T1, z=3, hd=True)
            n += 2
        elif role == "hyper":                    # flechas hacia adelante
            put(460, x, y, C_ACCL, sx=0.45, sy=0.45, layer=T1, z=3, hd=True,
                groups=[groups["chev"][int(x / 30) % 3]])
            n += 1
        elif role == "tunnel":                   # tubo con luces que corren por dentro
            if lf and rt and int(x / 30) % 2 == 0:
                dot(x, y, 4, C_ACCL, layer=T1, z=3, hd=True, groups=[groups["flow"]])
                n += 1
        elif role in ("solid", "gate") and inner:
            dot(x, y, 4, C_ACCD, layer=T1, z=3, hd=True)
            n += 1
        elif role == "ceiling" and int(x / 30) % 3 == 0:
            put(917, x, y, C_ACCD, sx=0.4, sy=0.4, rot=45, layer=T1, z=3, hd=True)
            n += 1
    return n


# ============================== paredes suaves de la ola ==============================
def wave_walls(g):
    """Rellena los escalones del pasillo de la ola con triángulos para que las paredes se vean
    diagonales, y dibuja el neón siguiendo el camino. Lo que se ve queda del lado de la pared:
    la parte que choca es un poco más chica (nunca mueres donde se ve libre)."""
    pts = g.guides[160][1:-1]          # los vértices del camino (sin los puntos de entrada/salida)
    h = 58.0
    roof = 270.0                       # borde de abajo del techo de bloques (y=285)
    x_from, x_to = X(161) - 15, X(188.5) + 15
    n = 0
    path = [(x, y) for x, y in pts if x_from - 200 <= x <= x_to + 200]
    for (xa, ya), (xb, yb) in zip(path, path[1:]):
        a0, b0 = max(xa, x_from), min(xb, x_to)
        if b0 - a0 < 1:
            continue
        slope = (yb - ya) / (xb - xa)

        def line(x, sign):
            return ya + slope * (x - xa) + sign * h

        for sign in (-1, 1):                     # -1: pared de abajo, +1: pared de arriba
            lo_x, hi_x = a0, b0
            if sign > 0:   # donde la pared de arriba pasaría del techo, manda el techo
                ya_, yb_ = line(a0, 1), line(b0, 1)
                if ya_ >= roof and yb_ >= roof:
                    continue
                if (ya_ - roof) * (yb_ - roof) < 0:
                    xc = a0 + (roof - ya_) / (yb_ - ya_) * (b0 - a0)
                    lo_x, hi_x = (xc, b0) if ya_ > roof else (a0, xc)
            for a, b in chunks(lo_x, hi_x, 120):
                ta, tb = line(a, sign), line(b, sign)
                lo_s, hi_s = min(ta, tb), max(ta, tb)
                if sign < 0:   # pared de abajo: relleno bajo la línea (hasta tapar los escalones)
                    rect(a, lo_s - 46, b, lo_s, C_BFILL, layer=B1, z=-1)
                    tri(a, lo_s, b, hi_s, "br" if tb > ta else "bl", C_BFILL, layer=B1, z=-1)
                else:          # pared de arriba: relleno sobre la línea
                    rect(a, hi_s, b, hi_s + 46, C_BFILL, layer=B1, z=-1)
                    tri(a, lo_s, b, hi_s, "tl" if tb > ta else "tr", C_BFILL, layer=B1, z=-1)
                n += 2
            for a, b in chunks(lo_x, hi_x, 170):  # neón a lo largo de la diagonal
                ta, tb = line(a, sign), line(b, sign)
                seg(a, ta, b, tb, C_LINE, layer=T1, z=5)
                seg(a, ta, b, tb, C_CORE, oid=1753, thick=1.1, layer=T1, z=6)
                glow((a + b) / 2, (ta + tb) / 2 - sign * 6, 34, 34, C_GLOW, layer=B1, z=-2, hd=True)
                # tira de luz paralela por dentro de la pared (da volumen al pasillo)
                if sign < 0 or max(ta, tb) + 22 < roof:
                    seg(a, ta + sign * 20, b, tb + sign * 20, C_LINE2, oid=1753, thick=1.2, layer=T1,
                        z=4, hd=True)
                    n += 1
                n += 3
    return n


# ============================== picos, orbes y portales ==============================
def style_spikes(g):
    n = 0
    for it in g.items:
        if it["kind"] != "spike":
            continue
        dy = -4 if it.get("flip") else 4
        glow(it["x"], it["y"] + dy, 34, 34, C_ACCG, oid=1886, layer=B1, z=-1)
        n += 1
    return n


def style_orbs(g):
    n = 0
    for it in g.items:
        if it["kind"] == "orb":
            glow(it["x"], it["y"], 80, 80, C_HOTG, layer=B1, z=-3)
            ring(it["x"], it["y"], 27, C_HOTL, oid=1836, layer=B1, z=-2)
            n += 5
        elif it["kind"] == "pad":
            glow(it["x"], it["y"] + 6, 64, 28, C_HOTG, layer=B1, z=-3)
            n += 1
    return n


def portal_gates(g):
    """Aro alrededor de cada portal de modo: anillo fino fijo y dos anillos (puntos y rombos) que
    giran en sentidos contrarios (piezas de escala pareja: giran bien)."""
    stacks = {}
    for it in g.items:
        if it["kind"] == "portal" and it["id"] in ph.PORTAL_MODE:
            stacks.setdefault(round(it["x"], 1), []).append(it["y"])
    n = 0
    for x, ys in sorted(stacks.items()):
        cy = (min(ys) + max(ys)) / 2
        r = (max(ys) - min(ys)) / 2 + 50
        c = L.new_group()
        g1, g2 = L.new_group(), L.new_group()
        put(1764, x, cy, C_HIDE, sx=0.3, sy=0.3, layer=B2, z=-9, groups=[c])
        glow(x, cy, 1.9 * r, 1.9 * r, C_GLOW2, layer=B2, z=-8)
        thin_ring(x, cy, r, C_LINE2, n=24, thick=1.3, layer=B2, z=-7)
        for i in range(16):
            a = 2 * math.pi * i / 16
            dot(x + (r + 9) * math.cos(a), cy + (r + 9) * math.sin(a), 6 if i % 4 == 0 else 3.2,
                C_ACCL, layer=B2, z=-6, groups=[g1])
        for i in range(12):
            if i % 3 == 2:
                continue
            a = 2 * math.pi * i / 12
            put(917, x + (r - 9) * math.cos(a), cy + (r - 9) * math.sin(a), C_LINE, sx=0.45,
                sy=0.45, rot=45, layer=B2, z=-6, groups=[g2])
        kx = max(P0, x - 1000)
        loop(4.0, lambda gg, g1=g1, g2=g2, c=c: (rotate(g1, c, 90, 4.0, group=gg),
                                                 rotate(g2, c, -90, 4.0, group=gg)), kick_x=kx)
        n += 51
    return n


def place_gameplay(g):
    for it in g.items:
        if it["kind"] == "block":
            put(1, it["x"], it["y"], C_BFILL, layer=B1, z=0, solid=True)
        elif it["kind"] == "spike":
            put(8, it["x"], it["y"], C_SPIKE, layer=B1, z=2, fy=bool(it.get("flip")), solid=True)
        else:
            obj = {1: it["id"], 2: it["x"], 3: it["y"]}
            if it.get("flip"):
                obj[5] = 1
            L.add_obj(obj)
