"""Animales, plantas y objetos de ABISMO. Todo son siluetas planas con dos o tres tonos.

Convención: (x, y) es el centro (o la base, en plantas), s la escala. kw lleva grupos y capa.
"""
from __future__ import annotations

import math

from ab_kit import *  # noqa: F401,F403
from ab_kit import rng


def Z(layer, z):
    return {"layer": layer, "z": z}


# ============================== peces y compañía ==============================
def fish(x, y, s, ch, chd, flip=False, eye=C_INK, belly=None, **kw):
    """Pez chico: cuerpo, cola, aleta y ojo (5 piezas)."""
    d = -1 if flip else 1
    z = kw.pop("z", 0)
    oval(x, y, 30 * s, 17 * s, ch, z=z, **kw)
    tri3((x - d * 11 * s, y), (x - d * 23 * s, y + 9 * s), (x - d * 23 * s, y - 9 * s), chd, z=z - 1, **kw)
    if belly:
        oval(x + d * 1 * s, y - 3.4 * s, 22 * s, 8 * s, belly, z=z + 1, **kw)
    oval(x + d * 8.5 * s, y + 2 * s, 3.4 * s, 3.4 * s, eye, z=z + 2, **kw)


def school(cx, cy, n, spread, ch, chd, s=(0.5, 0.9), flip=False, **kw):
    """Banco de peces en forma de gota (no en fila)."""
    pts = []
    tries = 0
    while len(pts) < n and tries < 600:
        tries += 1
        a, r = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random())
        px, py = cx + spread * r * math.cos(a), cy + spread * 0.42 * r * math.sin(a)
        if all(math.hypot(px - q[0], (py - q[1]) * 1.6) > 26 for q in pts):
            pts.append((px, py))
    for px, py in pts:
        fish(px, py, rng.uniform(*s), ch, chd, flip=flip, **kw)


JELLY_CH = {"yellow": (C_PY, C_PYG), "pink": (C_PP, C_PPG), "red": (C_PR, C_PRG)}


def tentacles(x, y, w, h, n, ch, thick=2.2, sway=6.0, **kw):
    for i in range(n):
        tx = x - w / 2 + w * (i + 0.5) / n
        L_ = h * (0.7 + 0.3 * math.sin(i * 2.1 + 1))
        pts = [(tx + sway * math.sin(j * 1.25 + i * 0.9) * j / 5, y - L_ * j / 5) for j in range(6)]
        for j, (a, b) in enumerate(zip(pts, pts[1:])):
            seg(a[0], a[1], b[0], b[1], ch, thick=thick * (1 - j * 0.13) / 3, **kw)


def jelly(x, y, w, ch, chg, chl=C_WHITE, tent=60, n=5, halo=True, face=False, **kw):
    """Medusa: y es la parte de ARRIBA de la campana."""
    z = kw.pop("z", 0)
    h = w * 0.5
    if halo:
        glow(x, y - h * 0.7, w * 2.0, w * 1.7, chg, z=z - 3, **kw)
    tentacles(x, y - h + 2, w * 0.78, tent, n, ch, z=z - 2, **kw)
    dome(x, y - h, w, h, ch, z=z, **kw)
    nb = max(3, int(w / 13))
    for i in range(nb):                       # borde ondulado
        oval(x - w / 2 + w * (i + 0.5) / nb, y - h, w / nb * 1.04, 8, ch, z=z, **kw)
    ellipse_arc(x - w * 0.02, y - h * 0.9, w * 0.33, h * 0.62, 0, chl, oid=1837, z=z + 1,
                ohsv=None, **{**kw, "extra": None}) if False else None
    oval(x - w * 0.22, y - h * 0.42, w * 0.2, h * 0.26, chl, rot=-35, z=z + 1, **kw)
    if face:
        for d in (-1, 1):
            oval(x + d * w * 0.13, y - h * 0.62, 4.4, 6, C_INK, z=z + 2, **kw)


TURTLE_SHELL = [(-34, 0), (-30, 9), (-20, 17), (-4, 21), (12, 19), (26, 11), (34, 1), (26, -5), (0, -8), (-26, -5)]


def turtle(x, y, w, shell, skin, dark, flip=False, flap=(None, None), pattern=True, **kw):
    """Tortuga vista de lado; y = parte de arriba del caparazón. w = largo del caparazón."""
    s = w / 68.0
    d = -1 if flip else 1
    z = kw.pop("z", 0)
    y0 = y - 21 * s
    g = kw.pop("groups", [])
    ga = g + ([flap[0]] if flap[0] else [])
    oval(x + d * 45 * s, y0 + 5 * s, 25 * s, 17 * s, skin, rot=-12 * d, z=z - 1, groups=g, **kw)
    oval(x + d * 34 * s, y0 + 1 * s, 24 * s, 11 * s, skin, z=z - 2, groups=g, **kw)
    oval(x + d * 50 * s, y0 + 8 * s, 4.2 * s, 4.6 * s, C_INK, z=z + 1, groups=g, **kw)
    poly(spline(shape(TURTLE_SHELL, x, y0, s, flip), 2), shell, z=z, groups=g, **kw)
    if pattern:
        for px, py, r in ((-16, 8, 11), (0, 11, 13), (16, 8, 11)):
            oval(x + d * px * s, y0 + py * s, r * s, r * 0.72 * s, dark, z=z + 1, groups=g, **kw)
        seg(x - 31 * s, y0 - 1.5 * s, x + 31 * s, y0 - 1.5 * s, dark, thick=1.0 * s, z=z + 1, groups=g, **kw)
    # aletas
    poly(shape([(16, 0), (24, -6), (14, -30), (4, -36), (6, -22)], x, y0, s, flip), skin, z=z - 2, groups=ga, **kw)
    poly(shape([(-22, -2), (-14, -6), (-26, -22), (-36, -26), (-32, -14)], x, y0, s, flip), skin, z=z - 2, groups=ga, **kw)


WHALE = [(-168, 14), (-150, 30), (-104, 44), (-40, 52), (40, 50), (100, 40), (140, 24), (160, 4), (156, -14), (128, -30),
         (70, -42), (0, -44), (-60, -34), (-120, -12), (-168, 2)]
WHALE_BELLY = [(158, -6), (150, -18), (126, -31), (70, -42.5), (4, -44.5), (-50, -36), (-20, -28), (50, -24), (110, -16)]
FLUKE = [(-160, 8), (-184, 14), (-206, 40), (-232, 46), (-216, 22), (-214, 8), (-226, -14), (-208, -8), (-184, 0)]


def whale(x, y, s, body, belly, dark, flip=False, tail=None, fin=None, detail=True, **kw):
    """Ballena; (x, y) es el centro del cuerpo. Mide unas 390 x 100 unidades por s."""
    z = kw.pop("z", 0)
    g = kw.pop("groups", [])
    d = -1 if flip else 1
    poly(spline(shape(FLUKE, x, y, s, flip), 2), body, z=z - 1, groups=g + ([tail] if tail else []), **kw)
    poly(spline(shape(WHALE, x, y, s, flip), 2), body, z=z, groups=g, **kw)
    poly(shape(WHALE_BELLY, x, y, s, flip), belly, z=z + 1, groups=g, **kw)
    if detail:
        for i in range(5):                     # surcos de la panza
            a = [(146 - i * 7, -15 - i * 3.2), (100 - i * 5, -22 - i * 3.6), (50 - i * 4, -27.5 - i * 3.0)]
            line(shape(a, x, y, s, flip), dark, w=1.4, z=z + 2, groups=g, **kw)
        line(shape([(159, -3), (138, -7), (112, -5), (98, 1)], x, y, s, flip), dark, w=2.0, z=z + 2, groups=g, **kw)
    ex, ey = shape([(100, 8)], x, y, s, flip)[0]
    oval(ex, ey, 9 * s, 8 * s, C_INK, z=z + 3, groups=g, **kw)
    oval(ex + d * 1.6 * s, ey + 1.6 * s, 2.8 * s, 2.8 * s, C_WHITE, z=z + 4, groups=g, **kw)
    poly(shape([(66, -22), (40, -20), (6, -58), (-14, -70), (2, -44)], x, y, s, flip), dark, z=z + 3,
         groups=g + ([fin] if fin else []), **kw)


MANTA_WING = [(0, 7), (-26, 15), (-70, 24), (-128, 20), (-98, 10), (-60, -3), (-24, -9), (0, -8)]


def manta(x, y, w, top, under, dark, wing=(None, None), **kw):
    """Manta raya de frente/arriba; y = lomo (parte plana de arriba). w = ancho total."""
    z = kw.pop("z", 0)
    g = kw.pop("groups", [])
    s = w / 256.0
    y0 = y - 12 * s
    for side in (0, 1):
        gg = g + ([wing[side]] if wing[side] else [])
        poly(spline(shape(MANTA_WING, x, y0, s, side == 1), 2), top, z=z, groups=gg, **kw)
    line([(x - 60 * s, y0 - 2 * s), (x - 150 * s, y0 - 12 * s), (x - 210 * s, y0 - 6 * s)], dark, w=3 * s, z=z - 2, groups=g, **kw)
    oval(x + 14 * s, y0 - 4 * s, 80 * s, 14 * s, under, z=z + 1, groups=g, **kw)
    for d in (0, 1):
        oval(x + (70 + d * 12) * s, y0 - (1 + 5 * d) * s, 26 * s, 7 * s, top, rot=18, z=z - 1, groups=g, **kw)
    oval(x + 58 * s, y0 + 2 * s, 5 * s, 5 * s, C_INK, z=z + 3, groups=g, **kw)


DOLPHIN = [(-62, 10), (-44, 14), (-16, 20), (14, 20), (38, 12), (52, 4), (70, 1), (69, -3), (50, -5), (34, -9), (8, -12),
           (-22, -6), (-48, 4)]


def dolphin(x, y, s, body, belly, rot=0.0, flip=False, **kw):
    z = kw.pop("z", 0)

    def P(pts):
        return shape(pts, x, y, s, flip, rot)
    poly(spline(P(DOLPHIN), 2), body, z=z, **kw)
    poly(P([(60, -2), (36, -8), (8, -12), (-20, -7), (4, -3), (38, -2)]), belly, z=z + 1, **kw)
    poly(P([(-6, 19), (-16, 36), (-24, 38), (-22, 18)]), body, z=z - 1, **kw)
    poly(P([(-56, 10), (-74, 22), (-86, 22), (-76, 9), (-84, -5), (-72, -2), (-58, 5)]), body, z=z - 1, **kw)
    poly(P([(16, -8), (4, -24), (-8, -28), (2, -8)]), body, z=z + 2, **kw)
    ex, ey = P([(38, 5)])[0]
    oval(ex, ey, 3.6 * s, 3.6 * s, C_INK, z=z + 3, **kw)


def octopus_arm(x, y, h, w, ch, chl, bend=30.0, up=True, **kw):
    """Tentáculo grueso que sale del piso (o del techo) y se curva; con ventosas."""
    z = kw.pop("z", 0)
    d = 1 if up else -1
    n = 9
    c = [(x + bend * math.sin(i / n * 2.6) ** 2 * (i / n), y + d * h * i / n) for i in range(n + 1)]
    lft, rgt = [], []
    for i, (px, py) in enumerate(c):
        t = w * (1 - i / n) ** 0.75 / 2 + 1.2
        lft.append((px - t, py))
        rgt.append((px + t, py))
    poly(lft + rgt[::-1], ch, z=z, **kw)
    for i in range(1, n - 1):
        t = w * (1 - i / n) ** 0.75 / 2
        oval(c[i][0] + t * 0.45, c[i][1], max(3, t * 0.7), max(3, t * 0.7), chl, z=z + 1, **kw)


# ============================== plantas y coral ==============================
def kelp(x, y, h, ch, chd, sway=(None, None, None), leaf=26, up=True, **kw):
    """Alga: tallo con hojas alternadas; los tercios de arriba se mecen más (grupos sway)."""
    z = kw.pop("z", 0)
    g = kw.pop("groups", [])
    d = 1 if up else -1
    n = max(3, int(h / 20))
    px, py = x, y
    for i in range(1, n + 1):
        third = min(2, int(3 * (i - 1) / n))
        gg = g + ([sway[third]] if sway[third] else [])
        nx, ny = x + 7 * math.sin(i * 0.8 + x), y + d * h * i / n
        seg(px, py, nx, ny, chd, thick=1.3, z=z - 1, groups=gg, **kw)
        s = 1 if i % 2 else -1
        lw = leaf * (1.1 - 0.5 * i / n)
        oval(nx + s * lw * 0.42, ny + d * 3, lw, 8.5 * (1.15 - 0.4 * i / n), ch, rot=-s * d * 32, z=z, groups=gg, **kw)
        px, py = nx, ny


def fan_coral(x, y, s, ch, chd, **kw):
    """Coral de abanico: ramas que salen de una base."""
    z = kw.pop("z", 0)

    def branch(px, py, ang, ln, w, depth):
        qx, qy = px + ln * math.cos(ang), py + ln * math.sin(ang)
        seg(px, py, qx, qy, ch if depth else chd, thick=w / 3, z=z + (1 if depth else 0), **kw)
        oval(qx, qy, w * 1.06, w * 1.06, ch if depth else chd, z=z + (1 if depth else 0), **kw)
        if depth < 2:
            for da in ((-0.5, 0.42) if depth else (-0.62, 0.02, 0.6)):
                branch(qx, qy, ang + da + rng.uniform(-.1, .1), ln * rng.uniform(.66, .82), w * .72, depth + 1)
    branch(x, y - 2, math.pi / 2, 20 * s, 9 * s, 0)


def tube_coral(x, y, s, ch, chd, n=4, **kw):
    z = kw.pop("z", 0)
    for i in range(n):
        w = rng.uniform(9, 13) * s
        h = rng.uniform(20, 46) * s * (1 - 0.18 * abs(i - (n - 1) / 2))
        tx = x + (i - (n - 1) / 2) * 11 * s
        rect(tx - w / 2, y - 2, tx + w / 2, y + h, ch if i % 2 else chd, z=z + i % 2, **kw)
        oval(tx, y + h, w * 1.16, 6 * s, ch if i % 2 else chd, z=z + i % 2, **kw)
        oval(tx, y + h + .5, w * .7, 3.2 * s, C_ROCKB, z=z + 2, **kw)


def brain_coral(x, y, s, ch, chd, **kw):
    z = kw.pop("z", 0)
    dome(x, y - 2, 44 * s, 24 * s, ch, z=z, **kw)
    for i in (-1, 0, 1):
        line([(x + i * 12 * s - 4 * s, y + 2 * s), (x + i * 12 * s + 2 * s, y + 9 * s), (x + i * 10 * s - 2 * s, y + 16 * s)], chd,
             w=2.2 * s, z=z + 1, **kw)


def anemone(x, y, s, ch, chl, n=7, up=True, **kw):
    z = kw.pop("z", 0)
    d = 1 if up else -1
    for i in range(n):
        t = i / (n - 1) - .5
        a = math.pi / 2 - t * 1.5
        ln = 24 * s * (1 - .3 * abs(t))
        qx, qy = x + t * 16 * s + ln * math.cos(a), y + d * ln * math.sin(a)
        seg(x + t * 16 * s, y, qx, qy, ch, thick=1.4 * s, z=z, **kw)
        oval(qx, qy, 6.4 * s, 6.4 * s, chl, z=z + 1, **kw)


def starfish(x, y, r, ch, chl, **kw):
    z = kw.pop("z", 0)
    for i in range(5):
        a = math.pi / 2 + i * 2 * math.pi / 5
        b = a + math.pi / 2
        tri3((x + r * math.cos(a), y + r * math.sin(a)), (x + r * .34 * math.cos(b), y + r * .34 * math.sin(b)),
             (x - r * .34 * math.cos(b), y - r * .34 * math.sin(b)), ch, z=z, **kw)
    oval(x, y, r * .5, r * .5, chl, z=z + 1, **kw)


def bubble(x, y, d, ch=C_BUB, **kw):
    """Burbuja: aro + reflejo."""
    z = kw.pop("z", 0)
    if d < 7:
        return oval(x, y, d, d, ch, z=z, **kw)
    ring(x, y, d / 2, ch, oid=1836, z=z, **kw)
    return oval(x - d * .17, y + d * .17, d * .22, d * .22, ch, z=z, **kw)


# ============================== roca, cristal ==============================
def crystal(x, y, h, w, ch, chl, chd, lean=0.0, up=True, **kw):
    """Cristal de tres caras; (x, y) = centro de la base."""
    z = kw.pop("z", 0)
    d = 1 if up else -1
    tx, ty = x + lean * h, y + d * h
    sh = .74                                  # donde empieza la punta
    lx, rx = x - w / 2, x + w / 2
    slx, srx, sy = lx + lean * h * sh, rx + lean * h * sh, y + d * h * sh
    mx, mtx = x + w * .12, x + w * .12 + lean * h * sh
    poly([(lx, y), (mx, y), (mtx, sy), (slx, sy)], ch, z=z, **kw)
    poly([(mx, y), (rx, y), (srx, sy), (mtx, sy)], chd, z=z, **kw)
    tri3((slx, sy), (mtx, sy), (tx, ty), chl, z=z, **kw)
    tri3((mtx, sy), (srx, sy), (tx, ty), ch, z=z, **kw)


def crystal_cluster(x, y, s, ch, chl, chd, up=True, n=3, **kw):
    z = kw.pop("z", 0)
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    for j, i in enumerate(order):
        t = i - (n - 1) / 2
        crystal(x + t * 15 * s, y, s * (52 - 14 * abs(t) + rng.uniform(-5, 5)), s * rng.uniform(14, 18), ch, chl, chd,
                lean=t * .22, up=up, z=z + j, **kw)


def rocks(x0, x1, y, h, ch, chl=None, up=True, step=46, **kw):
    """Perfil de rocas irregular entre x0 y x1."""
    z = kw.pop("z", 0)
    d = 1 if up else -1
    pts, x = [(x0, y)], x0
    while x < x1:
        x = min(x1, x + step * rng.uniform(.7, 1.3))
        pts.append((x, y + d * h * rng.uniform(.35, 1)))
    pts[-1] = (x1, y)
    for a, b in zip(pts, pts[1:]):
        base = y - d * 4
        poly([(a[0], base), (b[0], base), b, a], ch, z=z, **kw)
        if chl and b[1] * d > a[1] * d:
            tri3(a, b, ((a[0] + b[0]) / 2 + 6, (a[1] + b[1]) / 2 - d * h * .3), chl, z=z + 1, **kw)


def ridge(pts, y0, ch, **kw):
    """Silueta de horizonte: columnas entre los puntos (x, y) y la base y0."""
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        lo, hi = min(ya, yb), max(ya, yb)
        rect(xa - .3, y0, xb + .3, lo, ch, **kw)
        if hi - lo > .4:
            tri(xa - .3, lo - .3, xb + .3, hi, "br" if yb > ya else "bl", ch, **kw)


def ridge_noise(x0, x1, base, amp, step, seed=0):
    """Puntos de un horizonte natural (suma de ondas)."""
    out, x = [], x0
    while x <= x1 + step:
        t = x / 100.0 + seed
        out.append((x, base + amp * (.5 * math.sin(t * .9) + .32 * math.sin(t * 2.3 + 1) + .18 * math.sin(t * 5.1 + 2))))
        x += step
    return out


# ============================== barco, muelle ==============================
def planks(x0, x1, y, th, ch, chl, chd, w=30, **kw):
    """Tablas de un muelle: y = cara de arriba."""
    z = kw.pop("z", 0)
    rect(x0, y - th, x1, y, ch, z=z, **kw)
    rect(x0, y - 4, x1, y, chl, z=z + 1, **kw)
    x = x0 + w
    while x < x1 - 4:
        rect(x - .9, y - th, x + .9, y, chd, z=z + 2, **kw)
        x += w


def post(x, y0, y1, w, ch, chl, **kw):
    z = kw.pop("z", 0)
    rect(x - w / 2, y0, x + w / 2, y1, ch, z=z, **kw)
    rect(x - w / 2, y0, x - w / 2 + w * .28, y1, chl, z=z + 1, **kw)


def rope(x0, y0, x1, y1, sag, ch, n=6, w=2.0, **kw):
    pts = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n - sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    line(pts, ch, w=w, **kw)


def lantern(x, y, ch=C_WARM, **kw):
    z = kw.pop("z", 0)
    glow(x, y, 110, 110, C_WARMG, z=z - 2, **kw)
    rect(x - 5, y - 7, x + 5, y + 7, ch, z=z, **kw)
    rect(x - 7, y + 7, x + 7, y + 10, C_ROCKB, z=z + 1, **kw)
    rect(x - 7, y - 10, x + 7, y - 7, C_ROCKB, z=z + 1, **kw)


def crate(x0, y0, s, ch, chl, chd, **kw):
    z = kw.pop("z", 0)
    rect(x0, y0, x0 + s, y0 + s, ch, z=z, **kw)
    seg(x0 + 4, y0 + 4, x0 + s - 4, y0 + s - 4, chd, thick=1.2, z=z + 1, **kw)
    for a, b, c, d_ in ((0, 0, s, 4), (0, s - 4, s, s), (0, 0, 4, s), (s - 4, 0, s, s)):
        rect(x0 + a, y0 + b, x0 + c, y0 + d_, chl, z=z + 2, **kw)


def barrel(x, y, w, h, ch, chl, chd, **kw):
    z = kw.pop("z", 0)
    ell(x, y + h / 2, w * 1.12, h * 1.5, ch, z=z, **kw) if False else rect(x - w / 2, y, x + w / 2, y + h, ch, z=z, **kw)
    rect(x - w / 2, y, x - w / 4, y + h, chl, z=z + 1, **kw)
    for t in (.18, .82):
        rect(x - w / 2 - 1.5, y + h * t - 2, x + w / 2 + 1.5, y + h * t + 2, chd, z=z + 2, **kw)


HULL = [(-46, 0), (46, 0), (58, 22), (40, 20), (-40, 20), (-54, 24)]


def rowboat(x0, x1, y, ch, chl, chd, **kw):
    """Bote: la cubierta (y) es plana de x0 a x1; proa y popa sobresalen."""
    z = kw.pop("z", 0)
    w = x1 - x0
    poly([(x0 - 12, y + 9), (x0 + 4, y - 2), (x1 - 4, y - 2), (x1 + 22, y + 13), (x1 + 4, y - 18), (x1 - 20, y - 27), (x0 + 18, y - 27),
          (x0 - 2, y - 14)], ch, z=z, **kw)
    rect(x0 - 2, y - 5, x1 + 2, y, chl, z=z + 1, **kw)
    line([(x0 + 2, y - 15), (x1 + 6, y - 14)], chd, w=2.6, z=z + 1, **kw)
    return w
