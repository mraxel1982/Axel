"""Aspecto de todo lo que se toca en ABISMO: plataformas, paredes, criaturas, peligros y orbes.

Cada 'role' del recorrido tiene su propio dibujo (muelle, coral de mesa, medusa, ballena, costillas
de barco, basalto, colmillo, cristal...). Las cajas de choque van invisibles debajo y el dibujo
siempre las cubre completas: lo que se ve es lo que choca.
Lo que se mueve comparte grupo con su caja de choque, así dibujo y choque van siempre juntos.
"""
from __future__ import annotations

import math

import ab_physics as ph
from ab_art import *  # noqa: F401,F403
from ab_kit import *  # noqa: F401,F403
from ab_kit import rng

EASE_ID = {"in": EASE_IN, "out": SINE_OUT, "io": EASE_IN_OUT, "sine": SINE_IN_OUT}
_anim_groups: dict[tuple, tuple] = {}
EVENT_GROUP: dict[str, int] = {}
TOP = 330.0                         # hasta dónde se dibuja lo que cuelga del techo


def anim_group(anim):
    """(grupo, dx0, dy0) de una animación: lo que pasa antes de empezar se hornea en la posición."""
    key = tuple(tuple(a) for a in anim)
    if key not in _anim_groups:
        g = L.new_group()
        dx = dy = 0.0
        for t0, dur, mx, my, how, ev in anim:
            if ev is None and t0 < 0 and dur == 0:
                dx, dy = dx + mx, dy + my
            elif ev is None:
                move(g, mx, my, dur, x=X(ph_k(t0)), easing=EASE_ID[how])
            else:
                eg = EVENT_GROUP.setdefault(ev, L.new_group())
                move(g, mx, my, dur, group=eg, easing=EASE_ID[how])
        _anim_groups[key] = (g, dx, dy)
    return _anim_groups[key]


def ph_k(t):
    return (t - 0.280) / SPB


# ============================== choques ==============================
def place_items(c):
    """Pone lo jugable: cajas y picos invisibles (el dibujo va encima) y orbes, pads y portales."""
    want = set()
    hidden_pads = L.new_group()
    alpha(hidden_pads, 0, 0, x=P0)
    for it in c.world.items:
        groups, dx, dy = [], 0.0, 0.0
        if it.get("anim"):
            g, dx, dy = anim_group(it["anim"])
            groups = [g]
        oid, x, y = it["id"], round(it["x"] + dx, 2), round(it["y"] + dy, 2)
        it["fx"], it["fy"], it["fg"] = x, y, groups
        want.add((oid, x, y))
        if oid in (ph.BLOCK, ph.SPIKE, ph.SMALL):
            put(oid, x, y, C_HIDE, layer=B1, z=-9, solid=True, fy=bool(it.get("flip")), groups=groups)
            continue
        o = {1: oid, 2: x, 3: y}
        if it.get("flip"):
            o[5] = 1
        if oid in ph.PORTALS or oid in ph.SPEED_IDS or oid in (ph.GRAV_DOWN, ph.GRAV_UP, ph.NORMAL_SIZE, ph.MINI_SIZE):
            o[13] = 1
        if oid == ph.ORB_ID["dash"]:
            o[6] = -it.get("angle", 0)
        if oid == ph.ORB_ID["toggle"]:
            o[51] = EVENT_GROUP.setdefault(it["event"], L.new_group())
            o[56] = 1
        if it.get("role") in ("jelly", "lily"):
            groups = groups + [hidden_pads]
        if groups:
            o[57] = groups
        L.add_obj(o)
    return want


# ============================== roca ==============================
def rock_mass(x0, x1, y, base, hang, tones, z=0, cap=5.0, seed=0, holes=True, **kw):
    """Masa de roca de tres tonos con el borde de arriba (o de abajo si cuelga) redondeado."""
    lite, mid, dark, deep = tones
    d = -1 if hang else 1
    lo, hi = min(y, base), max(y, base)
    w = x1 - x0
    rect(x0, lo, x1, hi, dark, layer=B1, z=z, **kw)
    band = min(26.0, (hi - lo) * .6)
    # franja media con borde de abajo ondulado
    n = max(2, int(w / 44))
    pts = [(x0, y), (x1, y)]
    for i in range(n, -1, -1):
        pts.append((x0 + w * i / n, y - d * band * (.62 + .38 * math.sin(i * 2.4 + x0 * .05 + seed))))
    poly(pts, mid, layer=B1, z=z + 1, **kw)
    rect(x0, min(y, y - d * cap), x1, max(y, y - d * cap), lite, layer=B1, z=z + 3, **kw)
    x = x0 + 9
    while x < x1 - 6:                                       # borde suave con bultos de distinto tamaño
        ww = rng.uniform(13, 30)
        oval(min(x, x1 - 7), y - d * cap * .9, ww, rng.uniform(6, 10), lite, layer=B1, z=z + 3, **kw)
        x += ww * rng.uniform(1.0, 2.1)
    if holes and hi - lo > 70 and w > 50 and rng.random() < .6:
        hx, hy = rng.uniform(x0 + 20, x1 - 20), y - d * rng.uniform(46, min(110, hi - lo - 16))
        oval(hx, hy, rng.uniform(18, 34), rng.uniform(12, 20), deep, rot=rng.uniform(-20, 20), layer=B1, z=z + 1, **kw)
        oval(hx + 16, hy - 12, 11, 8, deep, layer=B1, z=z + 1, **kw)


ROCK = (C_ROCKL, C_ROCKM, C_ROCKD, C_ROCKB)


def terrain(c, roles, growth):
    """Paredes de las cuevas: une los escalones con rellenos en diagonal y les siembra vida."""
    sts = [s for s in c.structs if s["role"] in roles and s.get("terrain") and not s["anim"]]
    for hang in (False, True):
        row = sorted((s for s in sts if s["hang"] == hang), key=lambda s: s["x0"])
        for i, s in enumerate(row):
            y, d = s["top"] * 30.0, (-1 if hang else 1)
            base = TOP if hang else -6.0
            rock_mass(s["x0"], s["x1"], y, base, hang, ROCK, seed=i)
            for j, side in ((i - 1, 0), (i + 1, 1)):        # el vecino más bajo deja un hueco en escuadra
                nb = row[j] if 0 <= j < len(row) else None
                xe = s["x1"] if side else s["x0"]
                touch = nb is not None and abs((nb["x0"] if side else nb["x1"]) - xe) < 1
                yn = nb["top"] * 30.0 if touch else base
                rise = (y - yn) * d
                if rise > 20:
                    hh = min(rise, 64) if touch else min(rise, 46)
                    ww = hh * .5
                    xa, xb = (xe, xe + ww) if side else (xe - ww, xe)
                    ya, yb = (yn, yn + d * hh)
                    tri(xa, min(ya, yb), xb, max(ya, yb), ("b" if d > 0 else "t") + ("l" if side else "r"), C_ROCKD, layer=B1, z=1)
            if s["x1"] - s["x0"] >= 60 and rng.random() < .7:
                growth(rng.uniform(s["x0"] + 16, s["x1"] - 16), y, hang)


def reef_growth(x, y, hang):
    k = rng.random()
    kw = {"layer": B1, "z": 4}
    if hang:
        if k < .5:
            anemone(x, y, .8, C_LIFE2, C_LIFE2L, n=5, up=False, **kw)
        else:
            kelp(x, y + 3, rng.uniform(26, 40), C_LIFE, C_LIFED, leaf=15, up=False, **kw)
    elif k < .3:
        fan_coral(x, y, .62, C_LIFE2, C_LIFE2D, **kw)
    elif k < .55:
        tube_coral(x, y, .55, C_WARM, C_WARMD, n=3, **kw)
    elif k < .8:
        brain_coral(x, y, .75, C_LIFE, C_LIFED, **kw)
    else:
        anemone(x, y, .9, C_LIFE2, C_LIFE2L, **kw)


def trench_growth(x, y, hang):
    """En la cueva del cazador: huesos y ojitos que brillan."""
    if rng.random() < .55:
        d = -1 if hang else 1
        for i in (0, 1):
            oval(x + i * 8, y - d * 34, 4.2, 5.4, C_LIFE, layer=B1, z=5)
            oval(x + i * 8, y - d * 34, 1.8, 3.4, C_INK, layer=B1, z=6)
    else:
        d = -1 if hang else 1
        for i in range(3):
            tri3((x + i * 9 - 4, y - d * 2), (x + i * 9 + 4, y - d * 2), (x + i * 9 + 2, y + d * (9 - i * 2)), C_ROCKL,
                 layer=B1, z=4)


# ============================== plataformas ==============================
def look_crate(s, y, kw):
    i = 0
    while i < s["n"]:                                        # cajas, barriles acostados y costales, revueltos
        x, t = s["x0"] + 30 * i, (0, 1, 0, 2, 1, 0, 2, 0, 1, 0)[i % 10]
        if t == 0:
            crate(x, y - 30, 30, C_ROCKM, C_ROCKL, C_ROCKD, layer=B1, z=2, **kw)
        elif t == 1:
            rect(x, y - 30, x + 30, y, C_ROCKD, layer=B1, z=1, **kw)
            disc(x + 15, y - 15, 15, C_ROCKM, layer=B1, z=2, **kw)
            ring(x + 15, y - 15, 15, C_ROCKL, oid=1836, layer=B1, z=3, **kw)
            oval(x + 15, y - 15, 9, 9, C_ROCKB, layer=B1, z=3, **kw)
        else:
            rect(x, y - 30, x + 30, y, C_LIFE2D, layer=B1, z=2, **kw)
            rect(x, y - 5, x + 30, y, C_LIFE2L, layer=B1, z=3, **kw)
            line([(x + 6, y - 26), (x + 12, y - 14), (x + 8, y - 6)], C_LIFE2L, w=1.6, layer=B1, z=3, **kw)
        i += 1
    barrel(s["x1"] + 14, 0, 20, 26, C_ROCKD, C_ROCKM, C_ROCKB, layer=B2, z=2, **kw)


_piers = [0]


def look_pier(s, y, kw, broken=False):
    i = _piers[0]
    _piers[0] += 1
    x0, x1 = s["x0"], s["x1"]
    planks(x0 - 4, x1 + 4, y, 13, C_ROCKM, C_ROCKL, C_ROCKD, w=(26, 31, 22, 34)[i % 4], layer=B1, z=3, **kw)
    rect(x0, y - 30, x1, y - 12, C_ROCKD, layer=B1, z=1, **kw)
    n = max(1, int((x1 - x0) // 130))
    px = [x0 + 12 + (x1 - x0 - 24) * j / n for j in range(n + 1)]
    for j, x in enumerate(px):
        post(x, -8 if not broken else y - 150, y - 12, 12, C_ROCKD, C_ROCKM, layer=B1, z=0, **kw)
        if y > 70:
            rect(x - 8, 14 + (j % 2) * 9, x + 8, 19 + (j % 2) * 9, C_ROCKB, layer=B1, z=2, **kw)
    if y > 70:
        for a, b in zip(px, px[1:]):
            rope(a, y - 34, b, y - 34, 10, C_ROCKB, layer=B2, z=0, **kw)
    if i % 3 == 1:                                           # farol en la punta (no en todos)
        post(x1 - 10, y, y + 44, 4.5, C_ROCKD, C_ROCKM, layer=B2, z=1, **kw)
        lantern(x1 - 10, y + 50, layer=B2, z=3, **kw)
    elif i % 3 == 2:                                         # red secándose
        for j in range(4):
            rope(x0 + 14 + j * 9, y - 30, x0 + 52 - j * 3, y - 30, 9 + 3 * j, C_ROCKL, n=4, w=1.1, layer=B1, z=4, **kw)


def look_roof(s, y, kw):
    x0, x1 = s["x0"], s["x1"]
    w = x1 - x0
    for x in (x0 + 20, x1 - 20):
        post(x, -8, y - 24, 9, C_ROCKB, C_ROCKD, layer=B2, z=0, **kw)
    poly([(x0 - 16, y - 40), (x0 + 2, y), (x1 - 2, y), (x1 + 16, y - 40)], C_LIFE2, layer=B1, z=2, **kw)
    n = int(w // 26)
    for i in range(0, n, 2):                                 # toldo de franjas
        a, b = x0 + 2 + (w - 4) * i / n, x0 + 2 + (w - 4) * (i + 1) / n
        a2, b2 = x0 - 16 + (w + 32) * i / n, x0 - 16 + (w + 32) * (i + 1) / n
        poly([(a2, y - 40), (a, y), (b, y), (b2, y - 40)], C_LIFE, layer=B1, z=3, **kw)
    for i in range(n):
        a2, b2 = x0 - 16 + (w + 32) * i / n, x0 - 16 + (w + 32) * (i + 1) / n
        oval((a2 + b2) / 2, y - 40, b2 - a2, 13, C_LIFE if i % 2 == 0 else C_LIFE2, layer=B1, z=3 if i % 2 == 0 else 2, **kw)
    rect(x0, y - 4, x1, y, C_LIFEL, layer=B1, z=4, **kw)


def look_boat(s, y, kw):
    x0, x1, k = s["x0"], s["x1"], K(s["x0"])
    rowboat(x0, x1, y, C_ROCKM, C_ROCKL, C_ROCKD, layer=B1, z=3, **kw)
    rect(x0, y - 30, x1, y - 4, C_ROCKM, layer=B1, z=2, **kw)
    mx = (x0 + x1) / 2
    if s["anim"] and k < 32:                                 # el lomo de la ola que lo levanta
        pts = [(x0 - 190 + (x1 - x0 + 380) * i / 14, y - 26 - 74 * (abs(i - 7) / 7) ** 1.7) for i in range(15)]
        poly(pts + [(x1 + 190, y - 230), (x0 - 190, y - 230)], C_SEAD, layer=B2, z=-3, **kw)
        line(pts, C_SEAL, w=4, layer=B2, z=-2, **kw)
    elif s["anim"]:
        for xx in (x0 + 30, x1 - 30):
            rect(xx - 1.3, y, xx + 1.3, y + 330, C_ROCKB, layer=B2, z=-1, **kw)
            oval(xx, y + 8, 11, 11, C_ROCKB, layer=B2, z=0, **kw)
    if x1 - x0 > 350 and not (s["anim"] and k > 32):                                        # los grandes llevan vela
        s_ = min(1.25, (x1 - x0) / 420)
        post(mx, y, y + 170 * s_, 6, C_ROCKB, C_ROCKD, layer=B2, z=1, **kw)
        poly(spline([(mx + 6, y + 164 * s_), (mx + 66 * s_, y + 100 * s_), (mx + 92 * s_, y + 26), (mx + 6, y + 22)], 3, False),
             C_LIFE, layer=B2, z=0, **kw)
        poly([(mx - 6, y + 150 * s_), (mx - 62 * s_, y + 30), (mx - 6, y + 26)], C_LIFEL, layer=B2, z=0, **kw)
        tri3((mx, y + 170 * s_), (mx, y + 158 * s_), (mx + 22, y + 164 * s_), C_LIFE2, layer=B2, z=1, **kw)
    elif k < 32:
        post(x0 + 26, y, y + 30, 4, C_ROCKB, C_ROCKD, layer=B2, z=1, **kw)
        lantern(x0 + 26, y + 38, layer=B2, z=3, **kw)


_corals = [0]


def look_coral(s, y, kw):
    """Coral de mesa: losa plana sobre un tallo ramificado que llega al fondo."""
    i = _corals[0]
    _corals[0] += 1
    x0, x1 = s["x0"], s["x1"]
    w, mx = x1 - x0, (x0 + x1) / 2
    a, l_, d_ = ((C_LIFE2, C_LIFE2L, C_LIFE2D), (C_LIFE, C_LIFEL, C_LIFED), (C_ROCKM, C_ROCKL, C_ROCKD))[i % 3]
    rect(x0, y - 30, x1, y, a, layer=B1, z=2, **kw)
    ellipse_arc(x0 + .5, y - 15, 13, 15, 0, a, oid=1837, layer=B1, z=2, **kw)
    ellipse_arc(x0 + .5, y - 15, 13, 15, 3, a, oid=1837, layer=B1, z=2, **kw)
    ellipse_arc(x1 - .5, y - 15, 13, 15, 1, a, oid=1837, layer=B1, z=2, **kw)
    ellipse_arc(x1 - .5, y - 15, 13, 15, 2, a, oid=1837, layer=B1, z=2, **kw)
    rect(x0 - 5, y - 5, x1 + 5, y, l_, layer=B1, z=4, **kw)
    n = max(3, int(w / 24))
    for j in range(n):                                       # pólipos por debajo del borde
        xx = x0 + w * (j + .5) / n
        oval(xx, y - 29, w / n * 1.05, 11 + 5 * math.sin(j * 1.9 + i), a, layer=B1, z=2, **kw)
        if j % 2 == i % 2:
            oval(xx, y - 15, 7.5, 5.5, l_, layer=B1, z=3, **kw)
    base = -8 if not s["anim"] else y - 190
    sw = min(46, w * .22)
    poly([(mx - sw * .8, base), (mx + sw * .8, base), (mx + sw * .32, y - 54), (mx + w * .34, y - 28), (mx - w * .34, y - 28),
          (mx - sw * .32, y - 54)], d_, layer=B1, z=0, **kw)
    if i % 2 == 0 and not s["anim"]:
        starfish(mx + w * .18, y - 16, 9, C_WARM, C_WARML, layer=B1, z=5, **kw)


def look_arch(s, y, kw):
    x0, x1 = s["x0"], s["x1"]
    rock_mass(x0, x1, y, y + 66, True, ROCK, seed=2, **kw)
    ridge(ridge_noise(x0, x1, y + 74, 16, 30, seed=1), y + 60, C_ROCKD, layer=B1, z=0, **kw)
    for xx, dd in ((x0, -1), (x1, 1)):                       # las patas del arco, detrás
        poly(spline([(xx - dd * 10, y + 70), (xx + dd * 40, y + 60), (xx + dd * 82, y - 30), (xx + dd * 96, y - 150),
                     (xx + dd * 118, -10), (xx + dd * 30, -10), (xx + dd * 44, y - 140), (xx + dd * 24, y - 40), (xx - dd * 10, y)], 2),
             C_L3, layer=B2, z=-2, **kw)
        for t, r in ((0, 26), (.34, 18), (.62, 30)):         # huecos y musgo en la pata
            oval(xx + dd * (74 - 20 * t), y - 60 - (y - 40) * t, r, r * .6, C_L4, rot=dd * 20, layer=B2, z=-1, **kw)
        line(spline([(xx + dd * 44, y + 50), (xx + dd * 80, y - 30), (xx + dd * 94, y - 150), (xx + dd * 114, 0)], 3, False), C_L2, w=3.4,
             layer=B2, z=-1, **kw)
    if x1 - x0 > 200:
        for t in (.16, .47, .8):
            fan_coral(x0 + (x1 - x0) * t, y + 68, .9, C_LIFE2 if t != .47 else C_LIFE, C_LIFE2D if t != .47 else C_LIFED,
                      layer=B1, z=-1, **kw)


def look_island(s, y, kw):
    x0, x1 = s["x0"], s["x1"]
    h = s["depth"] * 30
    w = x1 - x0
    pts = [(x0 - 13, y - h * .5), (x0 - 4, y - 2), (x0 + 6, y)] + [(x1 - 6, y), (x1 + 4, y - 2), (x1 + 13, y - h * .5), (x1 + 2, y - h - 2)]
    n = 7
    pts += [(x1 - 10 - (w - 20) * j / n, y - h - (2 + 7 * abs(math.sin(j * 2.1)))) for j in range(1, n)]
    pts += [(x0 - 2, y - h - 2)]
    poly(pts, C_ROCKD, layer=B1, z=0, **kw)
    poly([(x0 - 8, y - 20), (x0, y), (x1, y), (x1 + 8, y - 20), (x1 - w * .3, y - 30), (x0 + w * .4, y - 22)], C_ROCKM, layer=B1, z=1, **kw)
    rect(x0, y - 5, x1, y, C_ROCKL, layer=B1, z=3, **kw)
    for t, r in ((.2, 24), (.55, 34), (.82, 20)):
        oval(x0 + w * t, y - h * .62, r, r * .6, C_ROCKB, layer=B1, z=2, **kw)
    tube_coral(x0 + w * .3, y, .7, C_WARM, C_WARMD, n=3, layer=B2, z=2, **kw)
    fan_coral(x0 + w * .72, y, .8, C_LIFE2, C_LIFE2D, layer=B2, z=2, **kw)


_decks = [0]


def look_deck(s, y, kw):
    i = _decks[0]
    _decks[0] += 1
    x0, x1 = s["x0"], s["x1"]
    planks(x0 - 6, x1 + 6, y, 11, C_ROCKM, C_ROCKL, C_ROCKD, w=36, layer=B1, z=3, **kw)
    # costado del casco: tablones horizontales que se van perdiendo hacia el fondo
    rect(x0, y - 30, x1, y - 10, C_ROCKD, layer=B1, z=1, **kw)
    yy, inset = y - 30, 0
    while yy > 6:
        hh = min(24, yy)
        rect(x0 + inset, yy - hh, x1 - inset * .6, yy - 2, C_ROCKD if int(yy / 24) % 2 else C_ROCKB, layer=B1, z=0, **kw)
        yy -= hh
        inset += 7
    for xx in (x0 + 8, x1 - 8):
        for j in (0, 1):
            oval(xx, y - 16 - j * 9, 3.4, 3.4, C_ROCKB, layer=B1, z=2, **kw)
    if x1 - x0 > 110 and y > 80:                             # ojo de buey con luz
        px = (x0 + x1) / 2
        ring(px, y - 52, 13, C_ROCKL, oid=1836, layer=B1, z=3, **kw)
        dot(px, y - 52, 20, C_WARM, layer=B1, z=2, **kw)
        glow(px, y - 52, 76, 76, C_WARMG, layer=B1, z=4, **kw)
    kelp(x0 + 5, y - 10, min(80, y - 6), C_LIFED, C_LIFEB, leaf=15, up=False, layer=B1, z=5, **kw)
    if i % 2:
        rope(x0 + 6, y + 26, x1 - 6, y + 26, 7, C_ROCKB, layer=B2, z=0, **kw)
        for xx in (x0 + 6, x1 - 6):
            post(xx, y, y + 30, 5, C_ROCKD, C_ROCKM, layer=B2, z=1, **kw)


def look_mast(s, y, kw):
    """El palo mayor que se cae y queda de puente."""
    x0, x1 = s["x0"], s["x1"]
    rect(x0 - 40, y - 26, x1 + 30, y, C_ROCKM, layer=B1, z=3, **kw)
    rect(x0 - 40, y - 5, x1 + 30, y, C_ROCKL, layer=B1, z=4, **kw)
    rect(x0, y - 30, x1, y - 24, C_ROCKD, layer=B1, z=3, **kw)
    for t in (.08, .5, .92):
        rect(x0 + (x1 - x0) * t - 5, y - 31, x0 + (x1 - x0) * t + 5, y + 1, C_WARMD, layer=B1, z=5, **kw)
    tri3((x0 - 40, y - 26), (x0 - 40, y), (x0 - 70, y - 9), C_ROCKD, layer=B1, z=3, **kw)
    poly([(x0 + 20, y - 26), (x0 + 118, y - 26), (x0 + 104, y - 74), (x0 + 82, y - 58), (x0 + 60, y - 92), (x0 + 42, y - 60)],
         C_LIFED, layer=B1, z=1, **kw)                       # vela rota
    line([(x0 + 60, y - 28), (x0 + 60, y - 76)], C_LIFE, w=1.6, layer=B1, z=2, **kw)
    rope(x1 - 60, y - 26, x1 + 24, y - 26, 22, C_ROCKB, layer=B1, z=1, **kw)


def look_plank(s, y, kw, lift=False):
    x0, x1 = s["x0"], s["x1"]
    rect(x0 - 5, y - 30, x1 + 5, y, C_ROCKM, layer=B1, z=2, **kw)
    rect(x0 - 5, y - 5, x1 + 5, y, C_ROCKL, layer=B1, z=3, **kw)
    rect(x0 - 5, y - 30, x1 + 5, y - 26, C_ROCKD, layer=B1, z=3, **kw)
    for xx in (x0 + 18, x1 - 18):
        rect(xx - 6, y - 31, xx + 6, y + 1, C_WARMD, layer=B1, z=4, **kw)
        oval(xx, y - 15, 5, 5, C_ROCKB, layer=B1, z=5, **kw)
    line([(x0 + 30, y - 14), (x1 - 30, y - 17)], C_ROCKD, w=1.6, layer=B1, z=3, **kw)
    if lift:                                                 # barriles amarrados que la hacen flotar
        for t in (.25, .5, .75):
            barrel(x0 + (x1 - x0) * t, y - 62, 34, 32, C_ROCKD, C_ROCKM, C_ROCKB, layer=B1, z=1, **kw)
    else:                                                    # cadenas al techo del casco
        for xx in (x0 + 18, x1 - 18):
            yy = y
            while yy < 236:
                ring(xx, yy + 7, 5, C_ROCKB, oid=1836, layer=B2, z=1, **kw)
                yy += 13


def look_overhang(s, y, kw):
    rock_mass(s["x0"], s["x1"], y, y + 90, True, ROCK, seed=5, **kw)
    ridge(ridge_noise(s["x0"] - 10, s["x1"] + 10, y + 96, 14, 30, seed=3), y + 80, C_ROCKD, layer=B1, z=0, **kw)
    for xx in (s["x0"] - 9, s["x1"] + 9):
        tri3((xx - 12, y + 50), (xx + 12, y + 50), (xx, y - 26), C_ROCKD, layer=B1, z=0, **kw)


def look_vent(s, y, kw):
    """Chimenea submarina: el chorro la levanta contigo encima."""
    x0, x1 = s["x0"], s["x1"]
    low = y - 210
    poly([(x0 - 26, low), (x1 + 26, low), (x1, y - 30), (x1, y), (x0, y), (x0, y - 30)], C_ROCKD, layer=B1, z=0, **kw)
    poly([(x0 - 8, low), (x0 + 30, low), (x0 + 34, y), (x0, y), (x0, y - 30)], C_ROCKM, layer=B1, z=1, **kw)
    rect(x0, y - 6, x1, y, C_WARM, layer=B1, z=3, **kw)
    glow((x0 + x1) / 2, y - 4, (x1 - x0) * 1.5, 60, C_WARMG, layer=B1, z=4, **kw)
    for j in range(3):
        xx = x0 + (x1 - x0) * (.3 + .22 * j)
        line([(xx, y - 6), (xx + 6, y - 34 - j * 9), (xx - 3, y - 60 - j * 12)], C_WARM, w=2.4, layer=B1, z=3, **kw)


def look_basalt(s, y, kw, glowing=True):
    """Columnas hexagonales de distinto tono."""
    x0, n = s["x0"], s["n"] * 2
    base = -8.0
    for i in range(n):
        a = x0 + 15 * i
        t = (i * 5 + int(x0)) % 7
        rect(a, base, a + 15.4, y, (C_ROCKM, C_ROCKD, C_ROCKD, C_ROCKB, C_ROCKM, C_ROCKB, C_ROCKD)[t], layer=B1, z=1, **kw)
        rect(a, y - 5, a + 15.4, y, C_ROCKL if t % 2 else C_ROCKM, layer=B1, z=3, **kw)
        if glowing and t in (2, 5) and y > 60:
            h = 20 + 9 * (i % 4)
            rect(a - 1, y - 24 - h, a + 1.2, y - 20, C_WARM, layer=B1, z=4, **kw)
    if glowing:
        glow(x0 + 7.5 * n, y - 36, 15 * n + 40, 100, C_WARMB, layer=B1, z=5, **kw)


def look_column(s, y, kw):
    """Pilares de basalto que se apartan: con remate y vetas de lava."""
    x0, x1, hang = s["x0"], s["x1"], s["hang"]
    d = -1 if hang else 1
    far = (TOP + 160 if hang else -170) if s["anim"] else (TOP if hang else -8)
    n = s["n"] * 2
    for i in range(n):
        a = x0 + 15 * i
        rect(a, min(y, far), a + 15.3, max(y, far), (C_ROCKM, C_ROCKD, C_ROCKB, C_ROCKD)[(i + s["id"]) % 4], layer=B1, z=1, **kw)
    ya, yb = sorted((y, y - d * 13))
    rect(x0 - 5, ya, x1 + 5, yb, C_ROCKL, layer=B1, z=3, **kw)
    ya, yb = sorted((y - d * 13, y - d * 19))
    rect(x0 - 2, ya, x1 + 2, yb, C_ROCKB, layer=B1, z=3, **kw)
    xx = x0 + (x1 - x0) * (.35 if s["id"] % 2 else .62)
    line([(xx, y - d * 22), (xx + 6, y - d * 44), (xx - 4, y - d * 66), (xx + 3, y - d * 92)], C_WARM, w=3, layer=B1, z=4, **kw)
    glow(xx, y - d * 56, 60, 110, C_WARMG, layer=B1, z=5, **kw)


# ---- columnas con punta: cada columna de 30 es una pieza con su punta ----
def tip_columns(s, y):
    d = -1 if s["hang"] else 1
    return [(s["x0"] + 15 + 30 * i, y, y + d * 29) for i in range(s["n"])], d


def look_tentacle(s, y, kw, sway):
    cols, d = tip_columns(s, y)
    far = y - d * 420 if s["anim"] else (TOP if s["hang"] else -8)
    for i, (x, yb, tip) in enumerate(cols):
        a, l_ = (C_LIFE2D, C_LIFE2) if i % 2 == 0 else (C_LIFE2, C_LIFE2L)
        ya, yy = sorted((yb, far))
        rect(x - 15.5, ya, x + 15.5, yy, a, layer=B1, z=1, **kw)
        poly(spline([(x - 15.5, yb), (x - 12, yb + d * 14), (x - 2, tip), (x + 4, tip - d * 2), (x + 13, yb + d * 12), (x + 15.5, yb)], 2, False),
             a, layer=B1, z=1, **kw)
        rect(x - 15.5, ya, x - 10, yy, l_, layer=B1, z=2, **kw)
        yq, j = yb - d * 4, 0
        while abs(yq - yb) < min(260, abs(far - yb)):        # ventosas cada vez más grandes
            r = min(12, 7 + j)
            oval(x + 6, yq, r, r * .9, l_, layer=B1, z=2, **kw)
            oval(x + 6, yq, r * .45, r * .4, C_LIFE2D, layer=B1, z=3, **kw)
            yq -= d * (r + 7)
            j += 1


def look_anemone(s, y, kw, sway):
    cols, d = tip_columns(s, y)
    far = y - d * 420 if s["anim"] else (TOP if s["hang"] else -8)
    for i, (x, yb, tip) in enumerate(cols):
        ya, yy = sorted((yb, far))
        a, b = (C_ROCKM, C_ROCKD) if i % 2 == 0 else (C_ROCKD, C_ROCKM)
        rect(x - 15.5, ya, x + 15.5, yy, a, layer=B1, z=1, **kw)
        rect(x + 6, ya, x + 15.5, yy, b, layer=B1, z=2, **kw)
        yq = yb - d * 22
        while (yq - far) * d > 0 and abs(yq - yb) < 300:
            rect(x - 17, yq - 2.5, x + 17, yq + 2.5, C_ROCKL, layer=B1, z=3, **kw)
            yq -= d * 31
        for j in range(7):                                   # tentáculos cortos alrededor de la punta
            t = j / 6 - .5
            ln = 30 * (1 - .75 * t * t) - (0 if j != 3 else -1)
            qx, qy = x + t * 36, yb + d * ln
            seg(x + t * 24, yb - d * 2, qx, qy, C_LIFE, thick=1.6, layer=B1, z=4, **kw)
            oval(qx, qy, 7, 7, C_LIFEL, layer=B1, z=5, **kw)
        glow(x, yb + d * 18, 76, 76, C_LIFEG, layer=B1, z=0, **kw)


def look_fang(s, y, kw, sway):
    """Colmillo: ancho en la encía y curvo hacia la punta (no un poste con punta)."""
    cols, d = tip_columns(s, y)
    far = y - d * 420 if s["anim"] else (TOP if s["hang"] else -8)
    for i, (x, yb, tip) in enumerate(cols):
        w = 16.5
        reach = abs(far - yb)
        rw = w + min(15, 4 + reach * .07)                    # raíz
        lean = (9 if (i + s["id"]) % 2 else -9) if len(cols) > 1 else 10
        tx, ty = x + lean * .6, tip + d * 2
        ym = yb - d * reach * .45

        def side(sg, t=1.0):
            return [(x + sg * rw * t, far), (x + sg * (w + (rw - w) * .34) * t, ym), (x + sg * w * t, yb), (x + sg * w * .7 * t + lean * .22, yb + d * 13)]
        poly(spline(side(-1) + [(tx, ty)] + side(1)[::-1], 2, False), C_HAZ, layer=B1, z=1 + i % 2, **kw)
        poly(spline(side(-1, .97) + [(tx, ty - d * 3)] + side(-1, .42)[::-1], 2, False), C_HAZL, layer=B1, z=1 + i % 2, **kw)
        poly(spline(side(1, .98) + [(tx, ty - d * 2)] + side(1, .62)[::-1], 2, False), C_HAZD, layer=B1, z=1 + i % 2, **kw)
        if i % 2 == 0:
            line([(x + 3, yb - d * 4), (x + 5, yb - d * 30), (x + 1, yb - d * 52)], C_HAZD, w=1.6, layer=B1, z=3, **kw)
    root = (TOP - 30 if s["hang"] else 24)                   # encía
    if not s["anim"]:
        a, b = s["x0"] - 22, s["x1"] + 22
        n = max(2, int((b - a) / 26))
        pts = [(a - 10, far)] + [(a + (b - a) * j / n, root + d * (7 if j % 2 else -5)) for j in range(n + 1)] + [(b + 10, far)]
        poly(spline(pts, 2, False), C_LIFE2D, layer=B1, z=4)
        line(spline(pts[1:-1], 2, False), C_LIFE2, w=2.4, layer=B1, z=5)


def look_shard(s, y, kw, sway):
    cols, d = tip_columns(s, y)
    far = y - d * 420 if s["anim"] else (TOP if s["hang"] else -8)
    for i, (x, yb, tip) in enumerate(cols):
        ya, yy = sorted((yb, far))
        rect(x - 16, ya, x + 3, yy, C_ROCKM, layer=B1, z=1, **kw)
        rect(x + 3, ya, x + 16, yy, C_ROCKD, layer=B1, z=1, **kw)
        tri3((x - 16, yb), (x + 3, yb), (x + (i % 2) * 4 - 2, tip + d * 2), C_ROCKL, layer=B1, z=2, **kw)
        tri3((x + 3, yb), (x + 16, yb), (x + (i % 2) * 4 - 2, tip + d * 2), C_ROCKM, layer=B1, z=2, **kw)
        seg(x - 9, yb - d * 4, x - 9, yb - d * (60 + 22 * (i % 3)), C_ROCKL, thick=1.6, layer=B1, z=2, **kw)
        line([(x - 16, yb - d * (84 + 20 * i)), (x + 3, yb - d * (104 + 20 * i)), (x + 16, yb - d * (92 + 20 * i))], C_ROCKL, w=2,
             layer=B1, z=2, **kw)
    glow((s["x0"] + s["x1"]) / 2, y, (s["x1"] - s["x0"]) + 80, 120, C_LIFEG, layer=B1, z=0, **kw)


def look_crystal(s, y, kw):
    """Repisa de cristal: facetas alternadas y puntas del lado donde no corre la araña."""
    x0, x1, hang = s["x0"], s["x1"], s["hang"]
    d = 1 if hang else -1                                    # hacia dónde crece el cuerpo
    yb = y + d * 30
    n = max(2, int((x1 - x0) / 34))
    rect(x0, min(y, yb), x1, max(y, yb), C_ROCKM, layer=B1, z=1, **kw)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        tri3((a, y), (b, y), ((a + b) / 2 + 5, yb), C_ROCKD if (i + s["id"]) % 2 else C_ROCKL, layer=B1, z=2, **kw)
    rect(x0, min(y, y + d * 4), x1, max(y, y + d * 4), C_LIFE, layer=B1, z=4, **kw)
    for xx, dd in ((x0, -1), (x1, 1)):
        tri3((xx, y), (xx, yb), (xx + dd * 17, (y + yb) / 2), C_ROCKD, layer=B1, z=1, **kw)
    m = max(1, int((x1 - x0) / 95))
    for i in range(m):
        crystal_cluster(x0 + (x1 - x0) * (i + .5) / m + rng.uniform(-12, 12), yb - d * 4, rng.uniform(.55, .95), C_ROCKM, C_ROCKL, C_ROCKD,
                        up=hang, n=2 + (i + s["id"]) % 2, layer=B1, z=-4, **kw)
    glow((x0 + x1) / 2, y, (x1 - x0) + 50, 60, C_LIFEG, layer=B1, z=-5, **kw)


# ---- criaturas que se montan ----
STRUCTS: list = []


def look_turtle(s, y, kw, flap):
    x0, x1 = s["x0"], s["x1"]
    w = x1 - x0
    h = min(74, max(38, w * .27))
    base = kw.get("groups", [])
    shell = [(x0 - 12, y - h * .72), (x0 - 8, y - h * .36), (x0 + 2, y - 6), (x0 + 10, y), (x1 - 10, y), (x1 - 2, y - 6), (x1 + 8, y - h * .36),
             (x1 + 12, y - h * .72), (x1 - w * .12, y - h * .98), (x0 + w * .12, y - h * .98)]
    poly(shell, C_LIFE2D, layer=B1, z=3, groups=base)
    rect(x0 + 8, y - 5, x1 - 8, y, C_LIFE2, layer=B1, z=5, groups=base)
    m = max(3, int(w / 62))
    for i in range(m):                                       # placas del caparazón
        cx, r = x0 + w * (i + .5) / m, w / m * .37
        yy = y - h * .42
        poly([(cx - r, yy), (cx - r * .5, yy + h * .24), (cx + r * .5, yy + h * .24), (cx + r, yy), (cx + r * .5, yy - h * .24), (cx - r * .5, yy - h * .24)],
             C_LIFE2B, layer=B1, z=4, groups=base)
    seg(x0 - 6, y - h * .76, x1 + 6, y - h * .76, C_LIFE2, thick=1.7, layer=B1, z=4, groups=base)
    poly([(x0 + w * .06, y - h * .9), (x1 - w * .06, y - h * .9), (x1 - w * .2, y - h * 1.18), (x0 + w * .2, y - h * 1.18)], C_LIFEL, layer=B1, z=2,
         groups=base)
    hs = h / 44
    hx, hy = x1 + 26 * hs, y - h * .5
    hz = -8 if any(o is not s and o["role"] == "turtle" and abs(o["x0"] - x1) < 5 for o in STRUCTS) else 0   # asoma detrás de su vecina
    oval(x1 + 8 * hs, hy - 5 * hs, 36 * hs, 20 * hs, C_LIFED, layer=B1, z=1 + hz, groups=base)
    oval(hx, hy + 2 * hs, 38 * hs, 26 * hs, C_LIFE, rot=-10, layer=B1, z=2 + hz, groups=base)
    oval(hx + 7 * hs, hy + 6 * hs, 6 * hs, 7 * hs, C_INK, layer=B1, z=4 + hz, groups=base)
    oval(hx + 8.2 * hs, hy + 7.4 * hs, 2 * hs, 2 * hs, C_WHITE, layer=B1, z=5 + hz, groups=base)
    seg(hx + 6 * hs, hy - 5 * hs, hx + 18 * hs, hy - 3 * hs, C_LIFED, thick=.6 * hs, layer=B1, z=4 + hz, groups=base)
    ga = base + [flap]
    fs = max(1.0, h / 40)
    for bx, k in ((x1 - w * .16, 1), (x0 + w * .16, .72)):
        poly(spline([(bx + 14 * fs * k, y - h * .86), (bx - 12 * fs * k, y - h * .9), (bx - 52 * fs * k, y - h * .9 - 40 * fs * k),
                     (bx - 40 * fs * k, y - h * .9 - 50 * fs * k), (bx - 4 * fs * k, y - h * .9 - 30 * fs * k)], 2), C_LIFE, layer=B1, z=1, groups=ga)
        for t in (.3, .55):
            oval(bx - 40 * fs * k * t, y - h * .92 - 34 * fs * k * t, 7 * fs * k, 5 * fs * k, C_LIFED, layer=B1, z=2, groups=ga)


def look_whale(s, y, kw, flap):
    """La ballena del viaje: el lomo es plano donde se corre."""
    x0, x1 = s["x0"], s["x1"]
    g = kw.get("groups", [])
    body = [(x0 - 60, y - 40), (x0 - 24, y - 14), (x0 + 6, y), (x1 - 30, y), (x1 + 10, y - 7), (x1 + 58, y - 26), (x1 + 86, y - 56), (x1 + 82, y - 84),
            (x1 + 34, y - 112), (x1 - 120, y - 140), (x0 + 420, y - 144), (x0 + 240, y - 122), (x0 + 90, y - 84), (x0 - 50, y - 58)]
    poly(body, C_ROCKD, layer=B1, z=2, groups=g)
    rect(x0, y - 5, x1 - 26, y, C_ROCKM, layer=B1, z=4, groups=g)
    belly = [(x1 + 84, y - 72), (x1 + 78, y - 88), (x1 + 34, y - 112.5), (x1 - 120, y - 140.5), (x0 + 420, y - 144.5), (x0 + 270, y - 127), (x0 + 420, y - 114),
             (x1 - 160, y - 106), (x1 - 20, y - 90)]
    poly(belly, C_LIFEL, layer=B1, z=3, groups=g)
    for i in range(6):
        line([(x1 + 60 - i * 12, y - 86 - i * 4.4), (x1 - 40 - i * 10, y - 100 - i * 4.6), (x1 - 190 - i * 14, y - 112 - i * 4.4)], C_ROCKB, w=2, layer=B1, z=4,
             groups=g)
    line([(x1 + 84, y - 66), (x1 + 30, y - 78), (x1 - 34, y - 76), (x1 - 62, y - 62)], C_ROCKM, w=3, layer=B1, z=4, groups=g)
    oval(x1 - 74, y - 50, 15, 12, C_INK, layer=B1, z=5, groups=g)
    oval(x1 - 71, y - 47, 4.6, 4.6, C_WHITE, layer=B1, z=6, groups=g)
    line([(x1 - 90, y - 40), (x1 - 74, y - 38), (x1 - 60, y - 43)], C_ROCKM, w=2, layer=B1, z=5, groups=g)
    for px, py, r in ((.16, 34, 11), (.27, 22, 8), (.33, 44, 14), (.46, 28, 9), (.52, 60, 12), (.63, 36, 15), (.7, 22, 7), (.12, 52, 8)):
        oval(x0 + (x1 - x0) * px, y - py, r * 1.6, r, C_ROCKB, layer=B1, z=3, groups=g)
    fg = g + [flap]
    poly(spline([(x1 - 200, y - 100), (x1 - 250, y - 104), (x1 - 330, y - 176), (x1 - 366, y - 190), (x1 - 318, y - 196), (x1 - 262, y - 158)], 2), C_ROCKB,
         layer=B1, z=5, groups=fg)
    poly(spline([(x0 - 40, y - 34), (x0 - 86, y - 28), (x0 - 134, y + 14), (x0 - 176, y + 22), (x0 - 150, y - 16), (x0 - 146, y - 46), (x0 - 170, y - 84),
                 (x0 - 130, y - 78), (x0 - 88, y - 58), (x0 - 40, y - 62)], 2), C_ROCKD, layer=B1, z=1, groups=fg)


def look_manta(s, y, kw, flap):
    x0, x1 = s["x0"], s["x1"]
    g = kw.get("groups", [])
    mx = (x0 + x1) / 2
    poly([(x0 - 6, y - 16), (x0 + 12, y), (x1 - 12, y), (x1 + 6, y - 16), (x1 - 160, y - 34), (mx + 120, y - 62), (mx - 120, y - 62), (x0 + 160, y - 34)],
         C_ROCKD, layer=B1, z=2, groups=g)
    rect(x0, y - 30, x1, y, C_ROCKD, layer=B1, z=2, groups=g)
    rect(x0 + 8, y - 5, x1 - 8, y, C_ROCKM, layer=B1, z=4, groups=g)
    poly([(mx - 118, y - 62.5), (mx + 118, y - 62.5), (mx + 230, y - 44), (mx + 90, y - 40), (mx - 90, y - 40), (mx - 230, y - 44)], C_LIFEL, layer=B1, z=3, groups=g)
    for i in range(-4, 5):
        oval(mx + i * 104 + 18 * math.sin(i), y - 15, 14 + 6 * (i % 3), 8, C_ROCKM, layer=B1, z=3, groups=g)
    for i in (-2, -1, 0, 1, 2):                              # branquias
        seg(mx + i * 22 - 5, y - 58, mx + i * 22 + 3, y - 46, C_ROCKB, thick=.8, layer=B1, z=4, groups=g)
    fg = g + [flap]
    poly(spline([(x0 + 10, y - 2), (x0 - 60, y + 6), (x0 - 150, y + 40), (x0 - 120, y - 4), (x0 - 30, y - 26)], 2), C_ROCKD, layer=B1, z=1, groups=fg)
    poly(spline([(x1 - 10, y - 2), (x1 + 60, y + 6), (x1 + 150, y + 40), (x1 + 120, y - 4), (x1 + 30, y - 26)], 2), C_ROCKD, layer=B1, z=1, groups=fg)


def look_buoy(s, y, kw):
    x0, x1 = s["x0"], s["x1"]
    mx = (x0 + x1) / 2
    poly([(x0 - 12, y - 48), (x1 + 12, y - 48), (x1, y), (x0, y)], C_LIFE2, layer=B1, z=2, **kw)
    poly([(x0 - 7, y - 30), (x1 + 7, y - 30), (x1 + 3, y - 14), (x0 - 3, y - 14)], C_LIFE, layer=B1, z=3, **kw)
    rect(x0 - 2, y - 5, x1 + 2, y, C_ROCKL, layer=B1, z=4, **kw)
    ell(mx, y - 50, x1 - x0 + 56, 20, C_ROCKD, layer=B1, z=3, **kw)


def look_lily(s, y, kw):
    """Salvavidas que hace de trampolín."""
    mx = (s["x0"] + s["x1"]) / 2
    w = s["x1"] - s["x0"] + 6
    ell(mx, y - 9, w, 20, C_LIFE, layer=B1, z=2, **kw)
    for t in (-.36, 0, .36):
        oval(mx + w * t, y - 9 + (2 if t else -3), 15, 15 if t else 13, C_LIFE2, layer=B1, z=3, **kw)
    ell(mx, y - 7, w * .55, 7, C_ROCKD, layer=B1, z=4, **kw)


LOOKS = {"crate": look_crate, "pier": look_pier, "pier2": look_pier, "roof": look_roof, "boat": look_boat, "coral": look_coral, "coral2": look_coral,
         "arch": look_arch, "arch2": look_arch, "island": look_island, "deck": look_deck, "mast": look_mast, "plank": look_plank, "overhang": look_overhang,
         "vent": look_vent, "basalt": look_basalt, "column": look_column, "crystal": look_crystal, "buoy": look_buoy,
         "sinkpier": lambda s, y, kw: look_pier(s, y, kw, broken=True), "lift": lambda s, y, kw: look_plank(s, y, kw, lift=True)}
TIPPED = {"tentacle": look_tentacle, "anemone": look_anemone, "fang": look_fang, "shard": look_shard}
RIDES = {"turtle": look_turtle, "whale": look_whale, "manta": look_manta}


def style_structs(c):
    STRUCTS[:] = c.structs
    terrain(c, ("reef",), reef_growth)
    terrain(c, ("reef2",), reef_growth)
    terrain(c, ("trench",), trench_growth)
    n0 = len(L.objects)
    for s in c.structs:
        role = s["role"]
        kw, dy = {}, 0.0
        if s["anim"]:
            g, _, dy = anim_group(s["anim"])
            kw = {"groups": [g]}
        y = s["top"] * 30.0 + 30.0 * (s.get("shift") or 0) + dy
        if role in ("reef", "reef2", "trench"):
            if s["anim"]:
                hang = s["hang"]
                rock_mass(s["x0"], s["x1"], y, y + (420 if hang else -420), hang, ROCK, seed=s["id"], holes=False, **kw)
                reef_growth((s["x0"] + s["x1"]) / 2, y, hang) if False else None
            elif role == "reef2" and not s.get("terrain"):
                rock_mass(s["x0"], s["x1"], y, TOP if s["hang"] else -8, s["hang"], ROCK)
            continue
        if role in ("jelly",):
            style_jelly(s, y)
        elif role == "lily":
            look_lily(s, y, kw)
        elif role in TIPPED:
            TIPPED[role](s, y, kw, None)
        elif role in RIDES:
            flap = L.new_group()
            k0, k1 = K(s["x0"]) - 3, K(s["x1"]) + 4
            amp = {"turtle": 13, "whale": 24, "manta": 26}[role]
            scene_loop(lambda x: bob(flap, amp, 0.95 if role != "turtle" else 0.72, kick_x=x), k0, k1)
            RIDES[role](s, y, kw, flap)
        elif role == "clam":
            pass
        else:
            LOOKS[role](s, y, kw)
    return len(L.objects) - n0


_faces = [0]


def style_jelly(s, y):
    """Medusa trampolín: se hunde al pisarla, rebota y brilla."""
    k = s["k"]
    ch, chg = JELLY_CH[s["pad"]]
    g, gt = L.new_group(), L.new_group()
    x = (s["x0"] + s["x1"]) / 2
    w = s["x1"] - s["x0"] + 46
    i = _faces[0]
    _faces[0] += 1
    h = w * .4
    glow(x, y - h * .7, w * 1.8, w * 1.5, chg, layer=B1, z=-3, groups=[g])
    tentacles(x, y - h + 4, w * .76, 62 + 16 * (i % 3), 5, ch, layer=B1, z=-2, groups=[g, gt])
    n = 18                                                   # campana redondeada (superelipse): llena hasta donde pisas
    bell = [(x + w / 2 * math.copysign(abs(math.cos(math.pi * j / n)) ** .66, math.cos(math.pi * j / n)),
             y - h + (h + 1) * math.sin(math.pi * j / n) ** .66) for j in range(n + 1)]
    poly(bell, ch, layer=B1, z=1, groups=[g])
    nb = 6
    for j in range(nb):
        oval(x - w / 2 + w * (j + .5) / nb, y - h, w / nb * 1.05, 9, ch, layer=B1, z=1, groups=[g])
    oval(x - w * .24, y - h * .42, w * .19, h * .24, C_WHITE, rot=-30, layer=B1, z=2, groups=[g])
    if i % 3 == 0:
        for d in (-1, 1):
            oval(x + d * w * .13, y - h * .66, 5, 7, C_INK, layer=B1, z=3, groups=[g])
    xa = X(k)
    move(g, 0, -15, 0.09, x=xa, easing=SINE_OUT)
    move(g, 0, 21, 0.16, x=X(k + .2), easing=SINE_IN_OUT)
    move(g, 0, -6, 0.3, x=X(k + .56), easing=SINE_IN_OUT)
    move(gt, 0, 12, 0.12, x=X(k + .08), easing=SINE_OUT)
    move(gt, 0, -12, 0.5, x=X(k + .4), easing=SINE_IN_OUT)


# ============================== peligros ==============================
def urchin(x, y, r, ch, chl, chd, n=11, **kw):
    a0 = rng.uniform(0, 1)
    for i in range(n):
        a = a0 + 2 * math.pi * i / n
        ln = r * (1.0 if i % 2 else .82)
        ca, sa = math.cos(a), math.sin(a)
        tri3((x + ln * ca, y + ln * sa), (x - sa * 2.3, y + ca * 2.3), (x + sa * 2.3, y - ca * 2.3), ch, grow=.4, **kw)
    z = kw.pop("z", 0)
    oval(x, y, r * 1.02, r * 1.02, ch, z=z + 1, **kw)
    oval(x - r * .16, y + r * .18, r * .34, r * .3, chl, z=z + 2, **kw)


def spike_shape(kind, x, y, up, s, kw):
    """(x, y) = centro del pico de 30x30; up: la punta apunta hacia arriba."""
    d = 1 if up else -1
    base = y - d * 15
    k = {**kw, "layer": B1}
    if kind == "urchin":
        urchin(x, base + d * 13 * s, 17 * s, C_HAZ, C_HAZL, C_HAZD, z=6, **k)
    elif kind == "firecoral":                                # ramas afiladas
        for dx, h, lean in ((-9, 20, -5), (0, 30, 1), (9, 23, 6)):
            tri3((x + dx - 5, base), (x + dx + 5, base), (x + dx + lean, base + d * h * s), C_HAZ, z=6, **k)
        tri3((x - 1, base), (x + 4, base), (x + 1, base + d * 26 * s), C_HAZL, z=7, **k)
    elif kind == "splinter":                                 # tablas rotas
        poly([(x - 13, base), (x - 2, base), (x - 1, base + d * 15), (x - 5, base + d * 26 * s), (x - 9, base + d * 13)], C_HAZL, z=6, **k)
        poly([(x - 3, base), (x + 12, base), (x + 9, base + d * 16), (x + 5, base + d * 31 * s), (x + 1, base + d * 14)], C_HAZ, z=7, **k)
    elif kind == "iron":                                     # púa de hierro con remache
        tri3((x - 11, base), (x + 1, base), (x, base + d * 30), C_HAZL, z=6, **k)
        tri3((x + 1, base), (x + 11, base), (x, base + d * 30), C_HAZD, z=6, **k)
        rect(x - 14, min(base, base + d * 6), x + 14, max(base, base + d * 6), C_WARMD, z=7, **k)
        oval(x - 8, base + d * 3, 3, 3, C_ROCKB, z=8, **k)
        oval(x + 8, base + d * 3, 3, 3, C_ROCKB, z=8, **k)
    elif kind == "obsidian":
        for dx, h, lean, c1 in ((-8, 21, -4, C_HAZD), (7, 24, 5, C_HAZD), (0, 31, 0, C_HAZ)):
            tri3((x + dx - 6, base), (x + dx + 6, base), (x + dx + lean, base + d * h * s), c1, z=6, **k)
        tri3((x - 2, base), (x + 2.5, base), (x, base + d * 24), C_HAZL, z=8, **k)
        glow(x, base + d * 6, 56, 44, C_WARMG, z=5, **k)
    elif kind == "gem":
        crystal(x, base, 31 * s, 17, C_HAZ, C_HAZL, C_HAZD, up=up, z=7, **k)
        crystal(x - 9, base, 19, 10, C_HAZ, C_HAZL, C_HAZD, lean=-.3, up=up, z=5, **k)
        crystal(x + 9, base, 22, 10, C_HAZ, C_HAZL, C_HAZD, lean=.28, up=up, z=5, **k)
    elif kind == "barnacle":
        tri3((x - 9, base), (x + 9, base), (x, base + d * 17), C_HAZ, z=8, **k)
        tri3((x - 9, base), (x - 2, base), (x - 1, base + d * 16), C_HAZL, z=9, **k)
    elif kind == "fin":                                      # aleta de tiburón
        poly(spline([(x - 17, base - 3), (x - 6, base + 14), (x + 9, base + 32), (x + 8, base + 16), (x + 15, base - 3)], 3, False), C_ROCKB, z=6, **k)
        line([(x + 6, base + 24), (x + 5, base + 14), (x + 9, base + 3)], C_ROCKD, w=2.2, z=7, **k)
        ell(x, base + 1, 46, 7, C_FOAM, z=8, **k)
    elif kind == "stalactite":
        tri3((x - 14, base), (x + 14, base), (x + 2, base + d * 31), C_HAZ, z=6, **k)
        tri3((x - 14, base), (x - 4, base), (x + 1, base + d * 29), C_HAZL, z=7, **k)


def lava(x0, x1):
    """Río de lava: el peligro es la superficie completa."""
    pts, i, x = [], 0, x0 - 22
    while x < x1 + 22:
        pts.append((x, 25 + 5 * math.sin(i * 1.7) + 2 * math.sin(i * .6)))
        x += 26
        i += 1
    pts = [(x0 - 34, -4)] + pts + [(x1 + 34, -4)]
    for a, b in zip(pts, pts[1:]):
        poly([(a[0], -6), (b[0], -6), b, a], C_WARM, layer=B1, z=6)
        seg(a[0], a[1], b[0], b[1], C_WARML, thick=1.4, layer=B1, z=7)
    gs = [L.new_group() for _ in range(3)]
    for j, g in enumerate(gs):
        for q in range(4):
            xx = x0 + (x1 - x0) * (q * 3 + j + rng.uniform(.2, .8)) / 12
            oval(xx, 20, rng.uniform(6, 13), rng.uniform(6, 11), C_WARML, layer=B1, z=7, groups=[g])
        scene_loop(lambda xk, g=g, j=j: rise_fade(g, 46, .8 + .23 * j, delay=.2 * j, kick_x=xk), 130, 139)
    n = int((x1 - x0) / 150)
    for q in range(n + 1):
        glow(x0 + (x1 - x0) * q / n, 24, 260, 150, C_WARMB, layer=B1, z=8)


def crab(x, y, **kw):
    """El primer obstáculo: un cangrejo."""
    k = {**kw, "layer": B1}
    for d in (-1, 1):
        for i in range(3):
            line([(x + d * 9, y + 9 - i * 2), (x + d * (15 + i * 2), y + 11 - i * 3), (x + d * (17 + i * 3), y)], C_HAZL, w=2, z=6, **k)
        line([(x + d * 11, y + 13), (x + d * 17, y + 20)], C_HAZL, w=3, z=6, **k)
        poly([(x + d * 14, y + 19), (x + d * 13, y + 30), (x + d * 17, y + 25), (x + d * 22, y + 29), (x + d * 21, y + 19)], C_HAZL, z=7, **k)
        seg(x + d * 4, y + 15, x + d * 5, y + 24, C_HAZL, thick=.7, z=6, **k)
        oval(x + d * 5, y + 25, 6, 6, C_WHITE, z=8, **k)
        oval(x + d * 5.6, y + 25, 2.8, 3.2, C_INK, z=9, **k)
    ell(x, y + 11, 29, 17, C_HAZ, z=7, **k)
    line([(x - 5, y + 8), (x, y + 6), (x + 5, y + 8)], C_HAZL, w=1.6, z=8, **k)


def style_spikes(c):
    """Cada zona tiene sus peligros; las filas largas mezclan formas y tamaños sin repetir en orden."""
    kinds = [(10, ("crab",)), (32, ("splinter", "urchin", "splinter")), (64, ("urchin", "firecoral", "urchin")), (80, ("splinter", "urchin")),
             (96, ("iron",)), (128, ("urchin", "firecoral")), (160, ("obsidian",)), (224, ("urchin", "firecoral", "urchin")), (256, ("gem",)),
             (290, ("urchin", "firecoral", "urchin")), (330, ("fin",))]
    prev = None
    row = [i["x"] for i in c.world.items if i["id"] == ph.SPIKE and 132.9 < K(i["x"]) < 137.3 and not i.get("flip") and not i.get("role")]
    lava(min(row), max(row))
    for it in sorted((i for i in c.world.items if i["id"] in (ph.SPIKE, ph.SMALL)), key=lambda i: i["x"]):
        if it.get("role") in TIPPED:
            continue
        k, x, y = K(it["x"]), it["fx"], it["fy"]
        kw = {"groups": it["fg"]} if it["fg"] else {}
        up = not it.get("flip")
        if it["id"] == ph.SMALL:
            spike_shape("barnacle", x, y + (9 if up else -9), up, 1, kw)
            continue
        if 132.9 < k < 137.3 and up:
            continue                                         # esa fila es un río de lava (ver lava())
        opts = next(v for lim, v in kinds if k < lim)
        kind = rng.choice([o for o in opts if o != prev] or opts) if len(set(opts)) > 1 and rng.random() < .7 else rng.choice(opts)
        prev = kind
        if kind == "crab":
            crab(x, y - 15, **kw)
            continue
        if not up and kind in ("urchin", "firecoral") and k < 64:
            kind = "stalactite"
        spike_shape(kind, x, y, up, rng.uniform(.9, 1.5) if kind == "gem" else rng.uniform(.88, 1.1), kw)


# ============================== orbes, portales, pads ==============================
def style_orbs(c):
    """Cada orbe viaja dentro de una burbuja que revienta al tocarla."""
    for it in c.world.items:
        x, y = it["fx"], it["fy"]
        if it["id"] in ph.ORBS:
            g, gb = L.new_group(), L.new_group()
            extra = it["fg"]
            ring(x, y, 25, C_BUB, layer=B1, z=7, groups=[g] + extra)
            oval(x - 11, y + 12, 9, 5.5, C_WHITE, rot=-45, layer=B1, z=8, groups=[gb] + extra)
            glow(x, y, 92, 92, C_LIFEG if it["id"] != ph.ORB_ID["toggle"] else C_WARMG, layer=B1, z=-4, groups=[gb] + extra)
            x1 = it["x"] - 2
            anchor = L.new_group()
            put(1764, x, y, C_HIDE, sx=.2, sy=.2, layer=B1, z=-9, groups=[anchor] + extra)
            scale(g, anchor, 1.9, .28, x=x1, easing=SINE_OUT)
            alpha(g, 0, .28, x=x1)
            alpha(gb, 0, .2, x=x1)
        elif it["id"] == ph.COIN:
            kw = {"groups": it["fg"]} if it["fg"] else {}
            ring(x, y, 28, C_BUB, layer=B1, z=2, **kw)
            glow(x, y, 120, 120, C_WARMG, layer=B1, z=-4, **kw)
        elif it["id"] in ph.PORTALS or it["id"] in ph.SPEED_IDS:
            glow(x, y, 130, 190, C_LIFEG, layer=B2, z=-5)
        elif it["id"] in ph.PADS and it.get("role") not in ("jelly", "lily"):
            glow(x, y + 6, 90, 60, C_WARMG, layer=B1, z=-4)
