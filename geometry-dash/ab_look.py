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
from ab_enter import *  # noqa: F401,F403   (X, K y sec quedan en beats locales: ver ab_enter)
import ab_enter as EN
import ab_sync as SY

EASE_ID = {"in": EASE_IN, "out": SINE_OUT, "io": EASE_IN_OUT, "sine": SINE_IN_OUT}
_anim_groups: dict[tuple, tuple] = {}
EVENT_GROUP: dict[str, int] = {}
TOP = 330.0                         # hasta dónde se dibuja lo que cuelga del techo
C_PLANK, C_WHALEM = 42, 43          # tonos intermedios de la madera y del lomo de la ballena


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
    return (t - EN.ab_song.T0) / SPB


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
        if it.get("oculto"):                                 # copia de respaldo de un portal: funciona pero no se ve
            o[135] = 1
            if it.get("s"):
                o[128] = o[129] = it["s"]
        if it.get("oculto") or it.get("role") in ("jelly", "lily"):
            groups = groups + [hidden_pads]
        if oid == ph.COIN and SONG != "close":               # 12: cuál de las 3 es; sin eso el juego las confunde entre sí
            o[12], o[24], o[25] = it["coin"], B1, 12
            o[128] = o[129] = it["s"]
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
            if s["x1"] - s["x0"] >= 60 and rng.random() < .8:
                xx = rng.uniform(s["x0"] + 16, s["x1"] - 16)
                with grow(xx, y, slot(xx) + .5, .7, BACK_OUT, free=True, what="brote"):
                    growth(xx, y, hang)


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
def first_move(s):
    """Beat en que empieza a moverse la caja de choque (None si no se mueve)."""
    ks = [ph_k(a[0]) for a in s["anim"] or () if a[1] > 0 and a[5] is None]
    return min(ks) if ks else None


def lamp(x, y, k, kw, layer=B2, z=3):
    """Farol: la caja llega apagada y se prende titilando en el beat k."""
    rect(x - 5, y - 7, x + 5, y + 7, C_WARMD, layer=layer, z=z, **kw)
    rect(x - 7, y + 7, x + 7, y + 10, C_ROCKB, layer=layer, z=z + 2, **kw)
    rect(x - 7, y - 10, x + 7, y - 7, C_ROCKB, layer=layer, z=z + 2, **kw)
    with lit(k):
        rect(x - 5, y - 7, x + 5, y + 7, C_WARML, layer=layer, z=z + 1, **kw)
        glow(x, y, 120, 120, C_WARMG, layer=layer, z=z - 2, **kw)


def look_crate(s, y, kw):
    """Carga del muelle: cae revuelta, caja por caja."""
    for i in range(s["n"]):
        x, t = s["x0"] + 30 * i, (0, 1, 0, 2, 1, 0, 2, 0, 1, 0)[i % 10]
        with part(70, sky(y - 30), slot(x) + .25 * (i % 2), .95, BOUNCE_OUT, SINE_OUT, what="caja"):
            if t == 0:
                crate(x, y - 30, 30.3, C_ROCKM, C_ROCKL, C_ROCKD, layer=B1, z=2, **kw)
            elif t == 1:
                rect(x, y - 30, x + 30.3, y, C_ROCKD, layer=B1, z=1, **kw)
                disc(x + 15, y - 15, 15, C_ROCKM, layer=B1, z=2, **kw)
                ring(x + 15, y - 15, 15, C_ROCKL, oid=1836, layer=B1, z=3, **kw)
                oval(x + 15, y - 15, 9, 9, C_ROCKB, layer=B1, z=3, **kw)
            else:
                rect(x, y - 30, x + 30.3, y, C_LIFE2D, layer=B1, z=2, **kw)
                rect(x, y - 5, x + 30.3, y, C_LIFE2L, layer=B1, z=3, **kw)
                line([(x + 6, y - 26), (x + 12, y - 14), (x + 8, y - 6)], C_LIFE2L, w=1.6, layer=B1, z=3, **kw)


_piers = [0]


def look_pier(s, y, kw, broken=False):
    """Muelle: los postes brincan del agua con su tramo de viga y las tablas caen al ritmo, como teclas."""
    i = _piers[0]
    _piers[0] += 1
    x0, x1 = s["x0"], s["x1"]
    base = y - 175 if broken else -34
    n = max(1, round((x1 - x0 - 24) / 122))
    px = [x0 + 12 + (x1 - x0 - 24) * j / n for j in range(n + 1)]
    for j, x in enumerate(px):
        k = slot(x - 30)
        with part(0, -(y + 62), k, .8, BACK_OUT, what="poste"):
            post(x, base, y - 12, 13, C_ROCKD, C_ROCKM, layer=B1, z=0, **kw)
            rect(x - 9, y - 16, x + 9, y - 11, C_ROCKB, layer=B1, z=2, **kw)
            rect(px[j - 1] if j else x0, y - 30, x if j < n else x1, y - 12, C_ROCKD, layer=B1, z=1, **kw)
            rect(px[j - 1] if j else x0, y - 30, x if j < n else x1, y - 27, C_ROCKB, layer=B1, z=1, **kw)
            if y > 70 and j:                                 # crucetas entre postes
                a = px[j - 1]
                line([(a, y - 30), (x, max(18, y - 86))], C_ROCKB, w=4.5, layer=B2, z=-1, **kw)
                line([(a, max(18, y - 86)), (x, y - 30)], C_ROCKB, w=4.5, layer=B2, z=-1, **kw)
            if y > 50:                                       # marcas de marea
                rect(x - 7.5, 16 + (j % 2) * 7, x + 7.5, 21 + (j % 2) * 7, C_ROCKB, layer=B1, z=2, **kw)
        splash(x, k + .12, h=62)
    a0, b0 = x0 - 4, x1 + 4
    m = max(2, round((b0 - a0) / quarter(K(x0))))
    for q in range(m):                                       # una tabla por cada cuarto de beat
        a, b = a0 + (b0 - a0) * q / m, a0 + (b0 - a0) * (q + 1) / m
        tone = (C_ROCKM, C_ROCKM, C_PLANK, C_ROCKM, C_PLANK)[(q * 3 + i) % 5]
        with part((0, 14, -8)[q % 3], sky(y - 13), slot(a) + .35, .75, BOUNCE_OUT, what="tabla"):
            rect(a, y - 13, b + .4, y, tone, layer=B1, z=3, **kw)
            rect(a, y - 4, b + .4, y, C_ROCKL, layer=B1, z=4, **kw)
            rect(b - 1.7, y - 13, b + .2, y, C_ROCKD, layer=B1, z=5, **kw)
            oval(a + 5, y - 8, 2.8, 2.8, C_ROCKB, layer=B1, z=5, **kw)
    if i % 3 == 1:                                           # farol en la punta (no en todos)
        k = slot(x1) + .75
        with part(0, -74, k, .7, BACK_OUT, free=True, what="farol"):
            post(x1 - 10, y - 8, y + 44, 4.5, C_ROCKD, C_ROCKM, layer=B2, z=1, **kw)
            lamp(x1 - 10, y + 50, k + .8, kw)
    elif i % 3 == 2 and y > 50:                              # salvavidas y soga enrollada, colgados de la viga
        with part(0, sky(y - 40), slot(x0 + 70) + .75, .8, BOUNCE_OUT, free=True, what="salvavidas"):
            cx = x0 + 64
            ring(cx, y - 27, 13, C_LIFE, oid=1836, layer=B1, z=6, **kw)
            for t in (45, 135, 225, 315):
                oval(cx + 11 * math.cos(math.radians(t)), y - 27 + 11 * math.sin(math.radians(t)), 5, 5, C_LIFE2, layer=B1, z=7, **kw)


def look_roof(s, y, kw):
    """Toldo del mercado: los palos suben y las franjas se desenrollan una tras otra."""
    x0, x1 = s["x0"], s["x1"]
    w = x1 - x0
    for x in (x0 + 20, x1 - 20):
        with part(0, -(y + 30), slot(x0) + (.25 if x > x0 + 30 else 0), .7, BACK_OUT, free=x > x0 + 30, what="palo"):
            post(x, -34, y - 24, 9, C_ROCKB, C_ROCKD, layer=B2, z=0, **kw)
    n = max(4, round(w / quarter(K(x0)) * 1.5))
    for i in range(n):
        a, b = x0 + 2 + (w - 4) * i / n, x0 + 2 + (w - 4) * (i + 1) / n
        a2, b2 = x0 - 16 + (w + 32) * i / n, x0 - 16 + (w + 32) * (i + 1) / n
        ch = C_LIFE if i % 2 == 0 else C_LIFE2
        with part(26, sky(y - 46), grid(slot(x0) + .4 + i / 8, .125), .75, BACK_OUT, SINE_OUT, what="franja"):
            poly([(a2, y - 40), (a, y), (b + .4, y), (b2 + .4, y - 40)], ch, layer=B1, z=3, **kw)
            rect(a - (2 if i == 0 else 0), y - 31, b + (2 if i == n - 1 else .4), y, ch, layer=B1, z=3, **kw)
            oval((a2 + b2) / 2, y - 40, b2 - a2, 13, ch, layer=B1, z=3, **kw)
            rect(a, y - 4, b + .4, y, C_LIFEL, layer=B1, z=4, **kw)


def look_boat(s, y, kw):
    """Bote: sale a flote cabeceando, sube el palo y suelta la vela."""
    x0, x1, k = s["x0"], s["x1"], zone(K(s["x0"]))
    ks = slot(x0 - 12)
    with part(120, -(y + 70), ks, 1.25, BACK_OUT, SINE_OUT, what="casco"):
        rowboat(x0, x1, y, C_ROCKM, C_ROCKL, C_ROCKD, layer=B1, z=3, **kw)
        rect(x0, y - 30, x1, y - 4, C_ROCKM, layer=B1, z=2, **kw)
        for t in (.2, .5, .8):                               # cuadernas
            rect(x0 + (x1 - x0) * t - 1.4, y - 25, x0 + (x1 - x0) * t + 1.4, y - 5, C_ROCKD, layer=B1, z=4, **kw)
        for t in (.12, .88):                                 # defensas colgando
            oval(x0 + (x1 - x0) * t, y - 20, 10, 15, C_LIFE, layer=B1, z=5, **kw)
            rect(x0 + (x1 - x0) * t - .8, y - 14, x0 + (x1 - x0) * t + .8, y - 3, C_ROCKB, layer=B1, z=5, **kw)
    for t in (.05, .5):
        splash(x0 + (x1 - x0) * t, ks + .35 + t * .5, h=66)
    mx = (x0 + x1) / 2
    if s["anim"] and k < 32:                                 # el lomo de la ola que lo levanta
        pts = [(x0 - 190 + (x1 - x0 + 380) * i / 14, y - 26 - 74 * (abs(i - 7) / 7) ** 1.7) for i in range(15)]
        with part(0, -120, ks, 1.4, SINE_OUT, free=True, what="ola"):
            poly(pts + [(x1 + 190, y - 230), (x0 - 190, y - 230)], C_SEAD, layer=B2, z=-3, **kw)
            line(pts, C_SEAL, w=4, layer=B2, z=-2, **kw)
    elif s["anim"]:
        for xx in (x0 + 30, x1 - 30):
            rect(xx - 1.3, y, xx + 1.3, y + 330, C_ROCKB, layer=B2, z=-1, **kw)
            oval(xx, y + 8, 11, 11, C_ROCKB, layer=B2, z=0, **kw)
    if x1 - x0 > 350 and not (s["anim"] and k > 32):         # los grandes llevan vela
        s_ = min(1.25, (x1 - x0) / 420)
        km = slot(mx) + .25
        with part(0, -186 * s_, km, .8, BACK_OUT, free=True, what="palo"):
            post(mx, y - 6, y + 170 * s_, 6, C_ROCKB, C_ROCKD, layer=B2, z=1, **kw)
        with grow(mx, y + 164 * s_, km + .7, .9, BACK_OUT, free=True, groups=kw.get("groups"), what="vela"):
            poly(spline([(mx + 6, y + 164 * s_), (mx + 66 * s_, y + 100 * s_), (mx + 92 * s_, y + 26), (mx + 6, y + 22)], 3, False),
                 C_LIFE, layer=B2, z=0, **kw)
            poly(spline([(mx + 30 * s_, y + 128 * s_), (mx + 66 * s_, y + 100 * s_), (mx + 92 * s_, y + 26), (mx + 54 * s_, y + 24)], 3, False),
                 C_LIFED, layer=B2, z=0, **kw)
            poly([(mx - 6, y + 150 * s_), (mx - 62 * s_, y + 30), (mx - 6, y + 26)], C_LIFEL, layer=B2, z=0, **kw)
        with grow(mx, y + 164 * s_, km + 1.4, .5, BACK_OUT, free=True, groups=kw.get("groups"), what="banderín"):
            tri3((mx, y + 170 * s_), (mx, y + 158 * s_), (mx + 24, y + 164 * s_), C_LIFE2, layer=B2, z=2, **kw)
    elif k < 32:
        with part(0, -54, ks + 1.0, .6, BACK_OUT, free=True, what="farol"):
            post(x0 + 26, y - 6, y + 30, 4, C_ROCKB, C_ROCKD, layer=B2, z=1, **kw)
            lamp(x0 + 26, y + 38, ks + 1.7, kw)


_corals = [0]


def look_coral(s, y, kw):
    """Coral de mesa: brota del fondo cerrado y la losa se abre desde el centro, como una flor."""
    i = _corals[0]
    _corals[0] += 1
    x0, x1 = s["x0"], s["x1"]
    w, mx = x1 - x0, (x0 + x1) / 2
    a, l_, d_ = ((C_LIFE2, C_LIFE2L, C_LIFE2D), (C_LIFE, C_LIFEL, C_LIFED), (C_ROCKM, C_ROCKL, C_ROCKD))[i % 3]
    ka = first_move(s)
    k0 = slot(x0 - 12, .125) if ka is None else ka
    base = -34 if not s["anim"] else y - 230
    m = 3 if w < 170 else 5 if w < 320 else 7
    n = m * max(1, round(w / m / 26))
    sw = min(40, w * .2)

    def body():
        poly(spline([(mx - sw, base), (mx - sw * .5, y - 74), (mx - w * .16, y - 40), (mx - w * .3, y - 24), (mx + w * .3, y - 24), (mx + w * .16, y - 40),
                     (mx + sw * .5, y - 74), (mx + sw, base)], 2, False), d_, layer=B1, z=0, **kw)
        for sg, t in ((-1, .4), (1, .62)):                   # brazos del tallo
            line([(mx + sg * sw * .5, y - 40 - 50 * t), (mx + sg * (sw * .7 + w * .16), y - 34 - 20 * t), (mx + sg * w * .33, y - 22)], d_, w=9 - 2 * t, layer=B1, z=0, **kw)
        order = sorted(range(m), key=lambda q: abs(q - m // 2))
        for r, q in enumerate(order):                        # rebanadas: del centro hacia afuera
            xa, xb = x0 + w * q / m, x0 + w * (q + 1) / m
            off = abs(q - m // 2)

            def slab():
                rect(xa - .4, y - 30, xb + .4, y, a, layer=B1, z=2 + (off == 0), **kw)
                rect(xa - (5 if q == 0 else .4), y - 5, xb + (5 if q == m - 1 else .4), y, l_, layer=B1, z=4, **kw)
                for e, xe in ((0, x0), (m - 1, x1)):
                    if q == e:
                        for qd in ((0, 3) if e == 0 else (1, 2)):
                            ellipse_arc(xe + (.5 if e == 0 else -.5), y - 15, 13, 15, qd, a, oid=1837, layer=B1, z=2, **kw)
                for j in range(n * q // m, n * (q + 1) // m):   # pólipos por debajo del borde
                    xx = x0 + w * (j + .5) / n
                    oval(xx, y - 29, w / n * 1.05, 11 + 5 * math.sin(j * 1.9 + i), a, layer=B1, z=2, **kw)
            if off == 0:
                slab()
            else:
                with part((mx - (xa + xb) / 2) * .97, -26 * off, k0 + .35 + .15 * off, .75, SINE_OUT, BACK_OUT, what="losa"):
                    slab()
    if s["anim"]:
        body()
    else:
        with part(0, -(y + 40), k0, .85, BACK_OUT, what="coral"):
            body()
    for grp in (0, 1):                                       # puntitos que brotan ya abierto
        with grow(mx, y - 14, k0 + 1.05 + .25 * grp, .5, BACK_OUT, free=True, groups=kw.get("groups"), what="pólipos"):
            for j in range(grp, n, 2):
                if j % 3 != 2:
                    oval(x0 + w * (j + .5) / n, y - 15 + 3 * math.sin(j * 2.2), 7.5, 5.5, l_, layer=B1, z=5, **kw)
            if grp and i % 2 == 0:
                starfish(mx + w * .18, y - 16, 9, C_WARM, C_WARML, layer=B1, z=6, **kw)


def look_arch(s, y, kw):
    """Arco: suben las patas y la piedra clave cae y las cierra."""
    x0, x1 = s["x0"], s["x1"]
    k0 = slot(x0 - 110)
    # con la segunda canción pasas volando frente a las patas: van más pálidas, para que se vea que están al fondo
    leg, hole, edge = (C_L3, C_L4, C_L2) if SONG == "close" else (C_L2, C_L3, C_L1)
    with part(0, 330 - y + 70, k0 + .6, .9, BOUNCE_OUT, what="dintel"):
        rock_mass(x0, x1, y, y + 190, True, ROCK, seed=2, **kw)
        for xe, side in ((x0, "r"), (x1, "l")):              # orillas en chaflán, sin cortes a escuadra
            tri(*((xe - 34, y + 34, xe + .5, y + 96) if side == "r" else (xe - .5, y + 34, xe + 34, y + 96)), "t" + side, C_ROCKD, layer=B1, z=1, **kw)
            rect(*((xe - 34, y + 95, xe + .5, y + 190) if side == "r" else (xe - .5, y + 95, xe + 34, y + 190)), C_ROCKD, layer=B1, z=1, **kw)
    for q, (xx, dd) in enumerate(((x0, -1), (x1, 1))):       # las patas del arco, detrás
        with part(0, -(y + 90), k0 if q == 0 else slot(x1 - 40), 1.0, BACK_OUT, free=True, what="pata"):
            poly(spline([(xx - dd * 10, y + 70), (xx + dd * 40, y + 60), (xx + dd * 82, y - 30), (xx + dd * 96, y - 150),
                         (xx + dd * 118, -34), (xx + dd * 30, -34), (xx + dd * 44, y - 140), (xx + dd * 24, y - 40), (xx - dd * 10, y)], 2),
                 leg, layer=B2, z=-2, **kw)
            for t, r in ((0, 26), (.34, 18), (.62, 30)):     # huecos y musgo en la pata
                oval(xx + dd * (74 - 20 * t), y - 60 - (y - 40) * t, r, r * .6, hole, rot=dd * 20, layer=B2, z=-1, **kw)
            line(spline([(xx + dd * 44, y + 50), (xx + dd * 80, y - 30), (xx + dd * 94, y - 150), (xx + dd * 114, 0)], 3, False), edge, w=3.4,
                 layer=B2, z=-1, **kw)
    puff(x0 + 20, y + 6, k0 + 1.0, ch=C_BUB)
    if x1 - x0 > 200:                                        # corales que florecen colgados del dintel
        for q, t in enumerate((.16, .47, .8)):
            xx = x0 + (x1 - x0) * t
            with grow(xx, y + 2, slot(xx) + .9, .7, BACK_OUT, free=True, groups=kw.get("groups"), what="anémona"):
                anemone(xx, y + 2, .9, C_LIFE2 if q != 1 else C_LIFE, C_LIFE2L if q != 1 else C_LIFEL, n=5, up=False, layer=B1, z=5, **kw)


def look_island(s, y, kw):
    """Roca flotante: sube del fondo y sus piedritas la alcanzan."""
    x0, x1 = s["x0"], s["x1"]
    h = s["depth"] * 30
    w = x1 - x0
    k0 = slot(x0 - 14)
    with part(60, -(y + h * .4), k0, 1.25, BACK_OUT, SINE_OUT, what="isla"):
        pts = [(x0 - 13, y - h * .5), (x0 - 4, y - 2), (x0 + 6, y)] + [(x1 - 6, y), (x1 + 4, y - 2), (x1 + 13, y - h * .5), (x1 + 2, y - h - 2)]
        n = 7
        pts += [(x1 - 10 - (w - 20) * j / n, y - h - (2 + 26 * math.sin(math.pi * j / n) + 7 * abs(math.sin(j * 2.1)))) for j in range(1, n)]
        pts += [(x0 - 2, y - h - 2)]
        poly(pts, C_ROCKD, layer=B1, z=0, **kw)
        poly([(x0 - 8, y - 20), (x0, y), (x1, y), (x1 + 8, y - 20), (x1 - w * .3, y - 30), (x0 + w * .4, y - 22)], C_ROCKM, layer=B1, z=1, **kw)
        rect(x0, y - 5, x1, y, C_ROCKL, layer=B1, z=3, **kw)
        for t, r in ((.2, 24), (.55, 34), (.82, 20)):
            oval(x0 + w * t, y - h * .62, r, r * .6, C_ROCKB, layer=B1, z=2, **kw)
    for q, (t, dy, r) in enumerate(((.12, 26, 15), (.34, 46, 22), (.6, 54, 17), (.84, 34, 12)) if s["depth"] > 1 else ()):
        xx, yy = x0 + w * t, y - h - dy
        with part(rng.uniform(20, 60), under(yy + r), k0 + .75 + .25 * q, 1.0, SINE_OUT, BACK_OUT, free=True, what="piedra"):
            poly([(xx - r, yy + 4), (xx - r * .4, yy + r * .6), (xx + r * .7, yy + r * .5), (xx + r, yy - 2), (xx + r * .2, yy - r * .7)], C_ROCKD, layer=B2, z=1, **kw)
    with grow(x0 + w * .3, y - 2, k0 + 1.4, .7, BACK_OUT, free=True, what="coral"):
        tube_coral(x0 + w * .3, y, .7, C_WARM, C_WARMD, n=3, layer=B2, z=2, **kw)
    with grow(x0 + w * .72, y - 2, k0 + 1.9, .7, BACK_OUT, free=True, what="coral"):
        fan_coral(x0 + w * .72, y, .8, C_LIFE2, C_LIFE2D, layer=B2, z=2, **kw)


_decks = [0]


def look_deck(s, y, kw):
    """Cubierta del barco: las tablas sueltas llegan flotando desde todos lados y encajan."""
    i = _decks[0]
    _decks[0] += 1
    x0, x1 = s["x0"], s["x1"]
    k0 = slot(x0 - 6)
    a0, b0 = x0 - 6, x1 + 6
    m = max(3, round((b0 - a0) / quarter(K(x0))))
    for q in range(m):
        a, b = a0 + (b0 - a0) * q / m, a0 + (b0 - a0) * (q + 1) / m
        dx, dy = ((60, sky(y - 30)), (100, under(y)), (20, sky(y - 30)), (-30, under(y)))[(q + i) % 4]
        with part(dx, dy, slot(a) + .35 + .25 * (q % 2), .9, SINE_OUT, EXPO_OUT, what="tabla"):
            rect(a, y - 11, b + .4, y, C_ROCKM if (q + i) % 3 else C_PLANK, layer=B1, z=3, **kw)
            rect(a, y - 4, b + .4, y, C_ROCKL, layer=B1, z=4, **kw)
            rect(b - 1.7, y - 11, b + .2, y, C_ROCKD, layer=B1, z=5, **kw)
            rect(max(x0, a), y - 30, min(x1, b) + .4, y - 10, C_ROCKD, layer=B1, z=1, **kw)
    yy, inset, r = y - 30, 0, 0                              # costado del casco: tablones que se van perdiendo hacia el fondo
    while yy > 6:
        hh = min(24, yy)
        with part((50, -30)[r % 2], -(yy + 40), k0 + .2 + .2 * ((int(y) // 24) - r if r < 5 else 0), .9, BACK_OUT, SINE_OUT, free=True, what="tablón"):
            rect(x0 + inset, yy - hh - (30 if yy - hh < 7 else 0), x1 - inset * .6, yy - 1.6, C_ROCKD if int(yy / 24) % 2 else C_ROCKB, layer=B1, z=0, **kw)
            for xx in (x0 + inset + 7, x1 - inset * .6 - 7):
                oval(xx, yy - hh / 2, 3, 3, C_ROCKM, layer=B1, z=1, **kw)
        yy -= hh
        inset += 7
        r += 1
    if x1 - x0 > 110 and y > 80:                             # ojo de buey: se prende la luz de adentro
        px = (x0 + x1) / 2
        with part(0, -(y - 20), k0 + .6, .9, BACK_OUT, free=True, what="ojo de buey"):
            disc(px, y - 52, 13, C_ROCKB, layer=B1, z=2, **kw)
            ring(px, y - 52, 15, C_ROCKL, oid=1836, layer=B1, z=5, **kw)
            with lit(k0 + 1.8):
                disc(px, y - 52, 11, C_WARM, layer=B1, z=3, **kw)
                glow(px, y - 52, 84, 84, C_WARMG, layer=B1, z=6, **kw)
    with grow(x0 + 5, y - 8, k0 + 1.5, .9, BACK_OUT, free=True, what="alga"):
        kelp(x0 + 5, y - 10, min(80, y - 6), C_LIFED, C_LIFEB, leaf=15, up=False, layer=B1, z=5, **kw)
    if i % 2:
        with part(0, -44, k0 + 1.3, .7, BACK_OUT, free=True, what="barandal"):
            rope(x0 + 6, y + 26, x1 - 6, y + 26, 7, C_ROCKB, layer=B2, z=0, **kw)
            for xx in (x0 + 6, x1 - 6):
                post(xx, y - 6, y + 30, 5, C_ROCKD, C_ROCKM, layer=B2, z=1, **kw)


def look_mast(s, y, kw):
    """El palo mayor que se cae y queda de puente."""
    x0, x1 = s["x0"], s["x1"]
    rect(x0 - 40, y - 26, x1 + 30, y, C_ROCKM, layer=B1, z=3, **kw)
    rect(x0 - 40, y - 5, x1 + 30, y, C_ROCKL, layer=B1, z=4, **kw)
    rect(x0 - 40, y - 26, x1 + 30, y - 21, C_ROCKD, layer=B1, z=4, **kw)
    rect(x0, y - 30, x1, y - 24, C_ROCKD, layer=B1, z=3, **kw)
    for t in (.08, .5, .92):
        rect(x0 + (x1 - x0) * t - 5, y - 31, x0 + (x1 - x0) * t + 5, y + 1, C_WARMD, layer=B1, z=5, **kw)
    tri3((x0 - 40, y - 26), (x0 - 40, y), (x0 - 70, y - 9), C_ROCKD, layer=B1, z=3, **kw)
    kf = first_move(s) + s["anim"][0][1] / SPB               # cuando pega
    for q, (a, b) in enumerate(((20, 60), (60, 118))):       # vela rota: se sacude al caer
        g = L.new_group()
        pts = ([(x0 + 20, y - 26), (x0 + 60, y - 26), (x0 + 60, y - 92), (x0 + 42, y - 60)] if q == 0 else
               [(x0 + 60, y - 26), (x0 + 118, y - 26), (x0 + 104, y - 74), (x0 + 82, y - 58), (x0 + 60, y - 92)])
        poly(pts, C_LIFED if q else C_LIFE2B, layer=B1, z=1, **{**kw, "groups": kw["groups"] + [g]})
        move(g, 0, 34, .12, x=X(kf - .3), easing=SINE_OUT)
        move(g, 0, -34, .5, x=X(kf + .05), easing=BOUNCE_OUT)
    rope(x1 - 60, y - 26, x1 + 24, y - 26, 22, C_ROCKB, layer=B1, z=1, **kw)
    yl = y + sum(a[3] for a in s["anim"])
    for t in (.05, .5, .95):
        puff(x0 + (x1 - x0) * t, yl - 24, kf - .06 + .08 * t, n=4, r=(30, 80))


def look_plank(s, y, kw, lift=False):
    """Tabla que cuelga de cadenas. hang: se corre por debajo, así que el cuerpo va hacia arriba."""
    x0, x1 = s["x0"], s["x1"]
    if s["hang"]:
        y += 30
    k0 = slot(x0 - 5)

    def board():
        rect(x0 - 5, y - 30, x1 + 5, y, C_ROCKM, layer=B1, z=2, **kw)
        rect(x0 - 5, y - 5, x1 + 5, y, C_ROCKL if not s["hang"] else C_ROCKD, layer=B1, z=3, **kw)
        rect(x0 - 5, y - 30, x1 + 5, y - 25, C_ROCKD if not s["hang"] else C_ROCKL, layer=B1, z=3, **kw)
        for xx in (x0 + 18, x1 - 18):
            rect(xx - 6, y - 31, xx + 6, y + 1, C_WARMD, layer=B1, z=4, **kw)
            oval(xx, y - 15, 5, 5, C_ROCKB, layer=B1, z=5, **kw)
        for q in range(1, int((x1 - x0) // 62) + 1):         # vetas
            xx = x0 + 62 * q - 20
            line([(xx - 22, y - 13 - 2 * (q % 2)), (xx + 16, y - 16 + 3 * (q % 2))], C_ROCKD, w=1.6, layer=B1, z=3, **kw)
    if lift:                                                 # barriles que suben a flote uno por uno y luego les cae la tabla
        for q, t in enumerate((.18, .5, .82)):
            xx = x0 + (x1 - x0) * t
            with part(24, under(y - 28), k0 + .2 * q, .9, BACK_OUT, SINE_OUT, what="barril"):
                barrel(xx, y - 62, 38, 33, C_ROCKD, C_ROCKM, C_ROCKB, layer=B1, z=1, **kw)
                rope(xx - 19, y - 34, xx + 19, y - 34, -4, C_WARMD, n=4, w=2, layer=B1, z=3, **kw)
        with part(0, sky(y - 30), k0 + .55, .75, BOUNCE_OUT, what="tabla"):
            board()
        return
    with part(0, 330 - y + 70, k0 + .15, 1.05, BACK_OUT, what="tabla colgada"):
        board()
        for xx in (x0 + 18, x1 - 18):                        # cadenas hasta el techo del casco
            yy = y
            if SONG != "close":                              # aquí hay muchas tablas: cable con eslabones sueltos
                seg(xx, y, xx, 420, C_ROCKB, thick=1.5, layer=B2, z=1, **kw)
            while yy < 420:
                ring(xx, yy + 7, 5, C_ROCKB, oid=1836, layer=B2, z=1, **kw)
                yy += 13 if SONG == "close" else 52


def look_overhang(s, y, kw):
    """Losa que se desprende y queda trabada en el techo."""
    x0, x1 = s["x0"], s["x1"]
    k0 = slot(x0 - 20)
    with part(0, 330 - y + 60, k0, 1.0, BOUNCE_OUT, what="losa"):
        rock_mass(x0, x1, y, y + 90, True, ROCK, seed=5, **kw)
        ridge(ridge_noise(x0 - 10, x1 + 10, y + 96, 14, 30, seed=3), y + 80, C_ROCKD, layer=B1, z=0, **kw)
        for xx in (x0 - 9, x1 + 9):
            tri3((xx - 12, y + 50), (xx + 12, y + 50), (xx, y - 26), C_ROCKD, layer=B1, z=0, **kw)
    for t in (.1, .55):
        puff(x0 + (x1 - x0) * t, y - 4, k0 + .42 + t * .3, n=5, ch=C_ROCKL, size=(3, 8), rise=-30)


def look_vent(s, y, kw):
    """Chimenea submarina: el chorro la levanta contigo encima."""
    x0, x1 = s["x0"], s["x1"]
    low = y - 210
    with part(0, -(y + 40), slot(x0 - 26), 1.0, BACK_OUT, what="chimenea"):
        poly([(x0 - 26, low), (x1 + 26, low), (x1, y - 30), (x1, y), (x0, y), (x0, y - 30)], C_ROCKD, layer=B1, z=0, **kw)
        poly([(x0 - 8, low), (x0 + 30, low), (x0 + 34, y), (x0, y), (x0, y - 30)], C_ROCKM, layer=B1, z=1, **kw)
        with lit(slot(x0 - 26) + 1.1):
            rect(x0, y - 6, x1, y, C_WARM, layer=B1, z=3, **kw)
            glow((x0 + x1) / 2, y - 4, (x1 - x0) * 1.5, 60, C_WARMG, layer=B1, z=4, **kw)
            for j in range(3):
                xx = x0 + (x1 - x0) * (.3 + .22 * j)
                line([(xx, y - 6), (xx + 6, y - 34 - j * 9), (xx - 3, y - 60 - j * 12)], C_WARM, w=2.4, layer=B1, z=3, **kw)
        rect(x0, y - 6, x1, y, C_ROCKB, layer=B1, z=2, **kw)


def look_basalt(s, y, kw, glowing=True):
    """Columnas hexagonales que suben una por una, como los tubos de un órgano, y al final se prende la lava."""
    x0, n = s["x0"], s["n"] * 2
    k0 = slot(x0, .125)
    veins = []
    for i in range(n):
        a = x0 + 15 * i
        t = (i * 5 + int(x0)) % 7
        with part(0, -(y + 46 + 18 * (i % 3)), max(k0, slot(a, .125)) + .125 * (i % 4), .75, BACK_OUT, what="columna"):
            rect(a, -40, a + 15.4, y, (C_ROCKM, C_ROCKD, C_ROCKD, C_ROCKB, C_ROCKM, C_ROCKB, C_ROCKD)[t], layer=B1, z=1, **kw)
            rect(a, -40, a + 2.2, y, C_ROCKL if t % 3 == 0 else C_ROCKM, layer=B1, z=2, **kw)
            rect(a, y - 5, a + 15.4, y, C_ROCKL if t % 2 else C_ROCKM, layer=B1, z=3, **kw)
        if glowing and t in (2, 5) and y > 60:
            veins.append((a, 20 + 9 * (i % 4)))
    if glowing:
        with lit(slot(x0 + 7 * n) + 1.2):
            for a, h in veins:
                rect(a - 1, y - 24 - h, a + 1.6, y - 20, C_WARM, layer=B1, z=4, **kw)
            m = max(1, round(15 * n / 200))
            for q in range(m):
                glow(x0 + 15 * n * (q + .5) / m, y - 36, 15 * n / m + 60, 100, C_WARMB, layer=B1, z=5, **kw)


def stagger(s, i, n, amp=70.0, beats=.55, what="pieza", far=None):
    """Entrada de algo que sale del piso o del techo (d): lo que se mueve con su caja solo agrega el remate."""
    d = -1 if s["hang"] else 1
    ka = first_move(s)
    if ka is None:
        y = s["top"] * 30.0
        ln = (330 - y if d < 0 else y) + 74
        return part(0, -d * ln, slot(s["x0"] - 14, .125) + .15 * i, .8, BACK_OUT, what=what)
    return part(0, -d * amp, ka + .3 + .2 * i, .9, BACK_OUT, what=what)


def look_column(s, y, kw):
    """Pilares de basalto que se cierran: cada tubo por su cuenta, y el remate los sella con chispa."""
    x0, x1, hang = s["x0"], s["x1"], s["hang"]
    d = -1 if hang else 1
    far = (TOP + 160 if hang else -170) if s["anim"] else (TOP + 70 if hang else -80)
    n = s["n"] * 2
    for i in range(n):
        a = x0 + 15 * i
        with stagger(s, i % 3, n, amp=36, what="pilar"):
            rect(a, min(y, far), a + 15.4, max(y, far), (C_ROCKM, C_ROCKD, C_ROCKB, C_ROCKD)[(i + s["id"]) % 4], layer=B1, z=1, **kw)
            rect(a, min(y, far), a + 2, max(y, far), (C_ROCKL, C_ROCKM)[(i + s["id"]) % 2], layer=B1, z=2, **kw)
    with stagger(s, 1.5, n, amp=70, what="remate"):
        ya, yb = sorted((y, y - d * 13))
        rect(x0 - 5, ya, x1 + 5, yb, C_ROCKL, layer=B1, z=3, **kw)
        ya, yb = sorted((y - d * 13, y - d * 19))
        rect(x0 - 2, ya, x1 + 2, yb, C_ROCKB, layer=B1, z=3, **kw)
    ka = first_move(s)
    xx = x0 + (x1 - x0) * (.35 if s["id"] % 2 else .62)
    with lit((slot(x0, .125) + 1.0) if ka is None else ka + 1.2):
        line([(xx, y - d * 22), (xx + 6, y - d * 44), (xx - 4, y - d * 66), (xx + 3, y - d * 92)], C_WARM, w=3, layer=B1, z=4, **kw)
        glow(xx, y - d * 56, 60, 110, C_WARMG, layer=B1, z=5, **kw)


# ---- columnas con punta: cada columna de 30 es una pieza con su punta ----
def tip_columns(s, y):
    d = -1 if s["hang"] else 1
    return [(s["x0"] + 15 + 30 * i, y, y + d * 29) for i in range(s["n"])], d


def look_tentacle(s, y, kw, sway):
    """Tentáculo del pulpo: grueso en la raíz, se afina y termina en gancho. Llega estirándose."""
    cols, d = tip_columns(s, y)
    far = y - d * 420 if s["anim"] else (TOP + 80 if s["hang"] else -90)
    reach = abs(far - y)
    for i, (x, yb, tip) in enumerate(cols):
        a, l_, dk = (C_LIFE2, C_LIFE2L, C_LIFE2D)
        lean = 1 if (i + s["id"]) % 2 else -1
        zb = i % 2 * 4

        def edge(sg, t):                                     # medio ancho a la distancia t de la punta
            return x + sg * (15.6 + 9 * (t / 240) ** 1.2 + 2.2 * math.sin(t / 21 + (0 if sg > 0 else 2.2)) * min(1, t / 60)), yb - d * t
        ts = [0] + [t for t in range(30, int(min(reach, 330)), 34)] + [min(reach, 330)]

        def tip_at(sg, u):                                   # u: 0 en la base de la punta, 1 en la punta
            return x + lean * (9 * u ** 2.2 - 3 * math.sin(math.pi * u)) + sg * (15.6 * (1 - u) ** .62 + 1.2 * u), yb + d * 28 * u
        us = (.16, .34, .52, .7, .86, 1)
        hook = [tip_at(-1, u) for u in us] + [tip_at(1, u) for u in us[::-1]]
        with stagger(s, i, len(cols), amp=64, what="tentáculo"):
            poly([edge(-1, t) for t in ts[::-1]] + [edge(1, t) for t in ts], a, layer=B1, z=zb + 1, **kw)
            poly([edge(-1, 0)] + hook + [edge(1, 0)], a, layer=B1, z=zb + 1, grow=.4, **kw)
            oval(*tip_at(0, .98), 5, 5, a, layer=B1, z=zb + 1, **kw)
            poly([edge(-lean, t) for t in ts] + [((edge(-lean, t)[0] * .62 + x * .38), yb - d * t) for t in ts[::-1]], dk, layer=B1, z=zb + 2, **kw)
            yq, j = 2.0, 0
            while yq < min(250, reach - 8):                  # ventosas cada vez más grandes, en dos hileras
                r = min(13, 7.5 + j * .8)
                sx_ = x + lean * (3 if j % 2 else 9)
                oval(sx_, yb - d * yq, r, r * .86, l_, layer=B1, z=zb + 3, **kw)
                oval(sx_, yb - d * yq, r * .5, r * .42, dk, layer=B1, z=zb + 4, **kw)
                yq += r * .92 + 2
                j += 1


def look_anemone(s, y, kw, sway):
    """Tubo de roca con anémona: el tubo brota y la corona se abre al último."""
    cols, d = tip_columns(s, y)
    far = y - d * 420 if s["anim"] else (TOP + 80 if s["hang"] else -90)
    for i, (x, yb, tip) in enumerate(cols):
        ya, yy = sorted((yb, far))
        a, b = (C_ROCKM, C_ROCKD) if i % 2 == 0 else (C_ROCKD, C_ROCKM)
        with stagger(s, i, len(cols), amp=60, what="tubo"):
            rect(x - 15.5, ya, x + 15.5, yy, a, layer=B1, z=1, **kw)
            rect(x + 6, ya, x + 15.5, yy, b, layer=B1, z=2, **kw)
            yq = yb - d * 22
            while (yq - far) * d > 0 and abs(yq - yb) < 300:
                rect(x - 17, yq - 2.5, x + 17, yq + 2.5, C_ROCKL, layer=B1, z=3, **kw)
                yq -= d * 31
            for j in range(5):                               # la corona cerrada
                t = j / 4 - .5
                tri3((x + t * 24 - 4, yb), (x + t * 24 + 4, yb), (x + t * 10, yb + d * 22), C_LIFED, layer=B1, z=4, **kw)
            ka = first_move(s)
            with grow(x, yb, (slot(x - 14) + .7) if ka is None else ka + .9, .6, BACK_OUT, s0=.3, groups=kw.get("groups"), what="corona"):
                for j in range(7):                           # tentáculos cortos alrededor de la punta
                    t = j / 6 - .5
                    ln = 30 * (1 - .75 * t * t) - (0 if j != 3 else -1)
                    qx, qy = x + t * 36, yb + d * ln
                    seg(x + t * 24, yb - d * 2, qx, qy, C_LIFE, thick=1.6, layer=B1, z=4, **kw)
                    oval(qx, qy, 7, 7, C_LIFEL, layer=B1, z=5, **kw)
        glow(x, yb + d * 18, 76, 76, C_LIFEG, layer=B1, z=0, **kw)


def look_fang(s, y, kw, sway):
    """Colmillo curvo: primero se abulta la encía y luego salen de golpe."""
    cols, d = tip_columns(s, y)
    far = y - d * 420 if s["anim"] else (TOP + 60 if s["hang"] else -70)
    ka = first_move(s)
    for i, (x, yb, tip) in enumerate(cols):
        w = 16.5
        reach = abs(far - yb)
        rw = w + min(15, 4 + reach * .07)                    # raíz
        lean = (9 if (i + s["id"]) % 2 else -9) if len(cols) > 1 else 10
        tx, ty = x + lean * .6, tip + d * 2
        ym = yb - d * reach * .45

        def side(sg, t=1.0):                                 # orilla de la raíz a la punta; t: qué tan pegada al eje
            out = [(x + sg * rw * t, far), (x + sg * (w + (rw - w) * .34) * t, ym), (x + sg * w * t, yb)]
            return out + [(x + (tx - x) * u ** 1.5 + sg * w * t * (1 - u) ** .7, yb + (ty - yb) * u) for u in (.25, .5, .72, .9)]
        ln = (330 - y if d < 0 else y) + 70
        with (part(0, -d * ln, slot(x - 20, .125) + .45 + .125 * i, .5, EXPO_OUT, what="colmillo") if ka is None
              else part(0, -d * 80, ka + .55 + .2 * i, .6, BACK_OUT, what="colmillo")):
            zz = 1 + 3 * (i % 2)
            poly(side(-1) + [(tx, ty)] + side(1)[::-1], C_HAZ, layer=B1, z=zz, grow=.5, **kw)
            poly(side(-1, .96) + side(-1, .42)[::-1], C_HAZL, layer=B1, z=zz + 1, grow=.4, **kw)
            poly(side(1, .97) + side(1, .62)[::-1], C_HAZD, layer=B1, z=zz + 1, grow=.4, **kw)
            if i % 2 == 0:
                line([(x + 3, yb - d * 4), (x + 5, yb - d * 30), (x + 1, yb - d * 52)], C_HAZD, w=1.6, layer=B1, z=zz + 2, **kw)
    root = (TOP - 30 if s["hang"] else 24)                   # encía
    a, b = s["x0"] - 22, s["x1"] + 22
    n = max(2, int((b - a) / 26))
    with part(0, -d * 74, (slot(a, .125) if ka is None else ka - .1), .6, BACK_OUT, free=True, what="encía"):
        pts = [(a - 10, far)] + [(a + (b - a) * j / n, root + d * (7 if j % 2 else -5)) for j in range(n + 1)] + [(b + 10, far)]
        if s["anim"]:
            pts[0], pts[-1] = (a - 10, root - d * 90), (b + 10, root - d * 90)
        poly(spline(pts, 3, False), C_LIFE2D, layer=B1, z=7)
        line(spline(pts[1:-1], 3, False), C_LIFE2, w=2.4, layer=B1, z=8)


def look_shard(s, y, kw, sway):
    """Espina de cristal: dos mitades que chocan y se sueldan con un destello."""
    cols, d = tip_columns(s, y)
    far = y - d * 420 if s["anim"] else (TOP + 80 if s["hang"] else -90)
    ka = first_move(s)
    for i, (x, yb, tip) in enumerate(cols):
        ya, yy = sorted((yb, far))
        with stagger(s, i, len(cols), amp=90, what="cristal"):
            rect(x - 16, ya, x + 3.3, yy, C_ROCKM, layer=B1, z=1, **kw)
            tri3((x - 16, yb), (x + 3, yb), (x + (i % 2) * 4 - 2, tip + d * 2), C_ROCKL, layer=B1, z=2, **kw)
            seg(x - 9, yb - d * 4, x - 9, yb - d * (60 + 22 * (i % 3)), C_ROCKL, thick=1.6, layer=B1, z=2, **kw)
        with stagger(s, i + 1.2, len(cols), amp=120, what="cristal"):
            rect(x + 3, ya, x + 16, yy, C_ROCKD, layer=B1, z=1, **kw)
            tri3((x + 3, yb), (x + 16, yb), (x + (i % 2) * 4 - 2, tip + d * 2), C_ROCKM, layer=B1, z=2, **kw)
            line([(x - 16, yb - d * (84 + 20 * i)), (x + 3, yb - d * (104 + 20 * i)), (x + 16, yb - d * (92 + 20 * i))], C_ROCKL, w=2,
                 layer=B1, z=2, **kw)
    with lit((slot(s["x0"], .125) + 1.2) if ka is None else ka + 1.3, flicker=False):
        glow((s["x0"] + s["x1"]) / 2, y, (s["x1"] - s["x0"]) + 80, 120, C_LIFEG, layer=B1, z=0, **kw)


def look_crystal(s, y, kw):
    """Repisa de cristal: sus facetas llegan volando de todos lados y se arman, como un vidrio roto al revés."""
    x0, x1, hang = s["x0"], s["x1"], s["hang"]
    d = 1 if hang else -1                                    # hacia dónde crece el cuerpo
    yb = y + d * 30
    n = max(3, round((x1 - x0) / 40))
    k0 = slot(x0 - 10, .125)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        ang = (i * 2.399 + s["id"]) % (2 * math.pi)          # ángulo dorado: ninguna llega igual que su vecina
        r = 90 + 60 * ((i * 7 + s["id"]) % 5) / 4
        with part(abs(r * math.cos(ang)) * .8 + 20, d * abs(r * math.sin(ang)) + d * 60, max(k0, slot(a, .125)) + .1 * ((i * 3) % 4), .8, EXPO_OUT, what="faceta"):
            rect(a, min(y, yb), b + .4, max(y, yb), C_ROCKM, layer=B1, z=1, **kw)
            tri3((a, y), (b, y), ((a + b) / 2 + 5, yb), C_ROCKD if (i + s["id"]) % 2 else C_ROCKL, layer=B1, z=2, **kw)
            rect(a, min(y, y + d * 4), b + .4, max(y, y + d * 4), C_LIFE, layer=B1, z=4, **kw)
            for q, (xx, dd) in enumerate(((x0, -1), (x1, 1))):
                if i == (0 if q == 0 else n - 1):
                    tri3((xx, y), (xx, yb), (xx + dd * 17, (y + yb) / 2), C_ROCKD, layer=B1, z=1, **kw)
    m = max(1, int((x1 - x0) / 95))
    for i in range(m):
        cx = x0 + (x1 - x0) * (i + .5) / m + rng.uniform(-12, 12)
        with grow(cx, yb - d * 4, slot(cx) + .8 + .2 * (i % 2), .7, BACK_OUT, free=True, groups=kw.get("groups"), what="racimo"):
            crystal_cluster(cx, yb - d * 4, rng.uniform(.55, .95), C_ROCKM, C_ROCKL, C_ROCKD, up=hang, n=2 + (i + s["id"]) % 2, layer=B1, z=-4, **kw)
    with lit(k0 + 1.35, flicker=False):
        m = max(1, round((x1 - x0) / 190))
        for i in range(m):
            glow(x0 + (x1 - x0) * (i + .5) / m, y, (x1 - x0) / m + 60, 60, C_LIFEG, layer=B1, z=-5, **kw)


# ---- criaturas que se montan ----
STRUCTS: list = []


def look_turtle(s, y, kw, flap):
    x0, x1 = s["x0"], s["x1"]
    w = x1 - x0
    h = min(74, max(38, w * .27))
    base = kw.get("groups", [])
    row = sorted((o["x0"] for o in STRUCTS if o["role"] == "turtle"), reverse=True)
    zz = 8 + 9 * row.index(x0)                                # la de atrás va por delante: su cabeza nunca queda metida en la siguiente
    nxt = min((o for o in STRUCTS if o["role"] in RIDES and o["x0"] > x0), key=lambda o: o["x0"], default=None)

    def end_top(o):
        return o["top"] * 30 + sum(a[3] for a in o["anim"] or ())
    gap = 999 if nxt is None else nxt["x0"] - x1 - (56 if nxt["role"] == "whale" else 0)
    k = {"layer": B1}
    shell = [(x0 - 12, y - h * .72), (x0 - 8, y - h * .36), (x0 + 2, y - 6), (x0 + 10, y), (x1 - 10, y), (x1 - 2, y - 6), (x1 + 8, y - h * .36),
             (x1 + 12, y - h * .72), (x1 - w * .12, y - h * .98), (x0 + w * .12, y - h * .98)]
    poly(shell, C_LIFE2D, z=zz + 2, groups=base, **k)
    rect(x0, y - 30, x1, y, C_LIFE2D, z=zz + 2, groups=base, **k)
    rect(x0 + 2, y - 5, x1 - 2, y, C_LIFE2, z=zz + 4, groups=base, **k)
    m = max(3, int(w / 62))
    for i in range(m):                                       # placas del caparazón
        cx, r = x0 + w * (i + .5) / m, w / m * .37
        yy = y - h * .42
        hexa = [(-1, 0), (-.5, .24), (.5, .24), (1, 0), (.5, -.24), (-.5, -.24)]
        poly([(cx + a * r, yy + b * h) for a, b in hexa], C_LIFE2B, z=zz + 3, groups=base, **k)
        poly([(cx + a * r * .66, yy + b * h * .66 + 1.5) for a, b in hexa], C_LIFE2, z=zz + 4, groups=base, **k)
    seg(x0 - 6, y - h * .76, x1 + 6, y - h * .76, C_LIFE2, thick=1.7, z=zz + 3, groups=base, **k)
    poly([(x0 + w * .06, y - h * .9), (x1 - w * .06, y - h * .9), (x1 - w * .2, y - h * 1.18), (x0 + w * .2, y - h * 1.18)], C_LIFEL, z=zz + 1,
         groups=base, **k)
    hs = h / 44
    low = nxt is not None and end_top(nxt) - end_top(s) >= 30
    if gap < 56 * hs and not low and gap >= 36:               # hay poco lugar: cabeza más chica
        hs = (gap - 3) / 52
    hx, hy = x1 + 30 * hs, y - h * (.84 if low and gap < 56 * hs else .5)
    ga = base + [flap]
    fs = max(1.0, h / 40)
    for bx, q in ((x1 - w * .16, 1), (x0 + w * .16, .72)):
        poly(spline([(bx + 14 * fs * q, y - h * .86), (bx - 12 * fs * q, y - h * .9), (bx - 52 * fs * q, y - h * .9 - 40 * fs * q),
                     (bx - 40 * fs * q, y - h * .9 - 50 * fs * q), (bx - 4 * fs * q, y - h * .9 - 30 * fs * q)], 2), C_LIFE, z=zz, groups=ga, **k)
        for t in (.3, .55):
            oval(bx - 40 * fs * q * t, y - h * .92 - 34 * fs * q * t, 7 * fs * q, 5 * fs * q, C_LIFED, z=zz + 1, groups=ga, **k)
    if gap < 36 and not low:                                  # viene pegada a otra: se mete en su caparazón y solo asoma los ojos
        cx, cy = x1 - 13 * hs, y - h * .4
        ell(cx, cy, 34 * hs, 27 * hs, C_LIFE2B, z=zz + 5, groups=base, **k)
        ell(cx, cy - .5 * hs, 29 * hs, 22 * hs, C_INK, z=zz + 6, groups=base, **k)
        for dx in (-5.4, 6):
            oval(cx + dx * hs, cy + 1.5 * hs, 7.4 * hs, 8.4 * hs, C_WHITE, z=zz + 7, groups=base, **k)
            oval(cx + (dx + 1.2) * hs, cy + 1.5 * hs, 3.6 * hs, 5 * hs, C_INK, z=zz + 8, groups=base, **k)
        return
    poly(spline([(x1 - 16 * hs, hy + 8 * hs), (x1 + 10 * hs, hy + 7 * hs), (hx, hy + 14 * hs), (hx + 16 * hs, hy + 9 * hs), (hx + 21 * hs, hy - 1 * hs), (hx + 14 * hs, hy - 9 * hs),
                 (hx - 4 * hs, hy - 11 * hs), (x1 + 6 * hs, hy - 13 * hs), (x1 - 16 * hs, hy - 12 * hs)], 2), C_LIFE, z=zz + 1, groups=base, **k)
    for dx, dy, r in ((-24, 0, 7), (-14, -5, 6), (-6, 6, 6), (-16, 3.5, 4.5)):
        oval(hx + dx * hs, hy + dy * hs, r * hs, r * .75 * hs, C_LIFED, z=zz + 2, groups=base, **k)
    oval(hx + 8 * hs, hy + 5 * hs, 7.4 * hs, 8.2 * hs, C_WHITE, z=zz + 5, groups=base, **k)
    oval(hx + 9.2 * hs, hy + 5 * hs, 4.8 * hs, 6.2 * hs, C_INK, z=zz + 6, groups=base, **k)
    line([(hx + 2 * hs, hy + 8.6 * hs), (hx + 8 * hs, hy + 10.4 * hs), (hx + 13 * hs, hy + 8 * hs)], C_LIFED, w=2 * hs, z=zz + 7, groups=base, **k)
    line([(hx + 5 * hs, hy - 5.5 * hs), (hx + 13 * hs, hy - 4 * hs), (hx + 19 * hs, hy - 1 * hs)], C_LIFED, w=1.7 * hs, z=zz + 5, groups=base, **k)


def look_whale(s, y, kw, flap):
    """La ballena del viaje: el lomo es plano donde se corre; la cola cae por debajo para no cruzarse contigo."""
    x0, x1 = s["x0"], s["x1"]
    g = kw.get("groups", [])
    k = {"layer": B1}
    body = [(x0 - 52, y - 62), (x0 - 30, y - 30), (x0 - 12, y - 8), (x0 + 4, y), (x1 - 4, y), (x1 + 22, y - 9), (x1 + 62, y - 28), (x1 + 86, y - 56), (x1 + 82, y - 84),
            (x1 + 34, y - 112), (x1 - 120, y - 140), (x0 + 420, y - 144), (x0 + 240, y - 126), (x0 + 90, y - 100), (x0 - 30, y - 86)]
    poly(body, C_ROCKD, z=2, groups=g, **k)
    rect(x0, y - 30, x1, y, C_ROCKD, z=2, groups=g, **k)
    rect(x0, y - 5, x1, y, C_ROCKM, z=4, groups=g, **k)
    poly([(x0 + 60, y - 5), (x1 - 40, y - 5), (x1 - 180, y - 24), (x0 + 300, y - 20)], C_WHALEM, z=3, groups=g, **k)       # luz que resbala por el lomo
    belly = [(x1 + 84, y - 72), (x1 + 78, y - 88), (x1 + 34, y - 112.5), (x1 - 120, y - 140.5), (x0 + 420, y - 144.5), (x0 + 270, y - 131), (x0 + 420, y - 114),
             (x1 - 160, y - 106), (x1 - 20, y - 90)]
    poly(belly, C_LIFEL, z=3, groups=g, **k)
    for i in range(6):
        line([(x1 + 60 - i * 12, y - 86 - i * 4.4), (x1 - 40 - i * 10, y - 100 - i * 4.6), (x1 - 190 - i * 14, y - 112 - i * 4.4)], C_ROCKB, w=2, z=4, groups=g, **k)
    line([(x1 + 84, y - 66), (x1 + 30, y - 78), (x1 - 34, y - 76), (x1 - 62, y - 62)], C_ROCKM, w=3, z=4, groups=g, **k)
    oval(x1 - 74, y - 50, 24, 19, C_ROCKB, z=4, groups=g, **k)
    oval(x1 - 74, y - 50, 15, 12, C_INK, z=5, groups=g, **k)
    oval(x1 - 71, y - 47, 4.6, 4.6, C_WHITE, z=6, groups=g, **k)
    line([(x1 - 90, y - 38), (x1 - 74, y - 35), (x1 - 58, y - 41)], C_ROCKM, w=2.4, z=5, groups=g, **k)
    for px, py, r in ((.16, 34, 11), (.27, 22, 8), (.33, 44, 14), (.46, 28, 9), (.52, 60, 12), (.63, 36, 15), (.7, 22, 7), (.12, 52, 8)):
        oval(x0 + (x1 - x0) * px, y - py, r * 1.6, r, C_ROCKB, z=3, groups=g, **k)
    fg = g + [flap]
    poly(spline([(x1 - 200, y - 100), (x1 - 250, y - 104), (x1 - 330, y - 176), (x1 - 366, y - 190), (x1 - 318, y - 196), (x1 - 262, y - 158)], 2), C_ROCKB,
         z=5, groups=fg, **k)
    poly(spline([(x0 + 40, y - 40), (x0 - 40, y - 46), (x0 - 104, y - 92), (x0 - 142, y - 104), (x0 - 200, y - 96), (x0 - 168, y - 126), (x0 - 150, y - 176), (x0 - 122, y - 134),
                 (x0 - 60, y - 96), (x0 + 40, y - 92)], 2), C_ROCKD, layer=B2, z=-2, groups=fg)


def look_manta(s, y, kw, flap):
    x0, x1 = s["x0"], s["x1"]
    g = kw.get("groups", [])
    k = {"layer": B1}
    mx = (x0 + x1) / 2
    # entre las medusas el agua es morada: el borde va más claro y la panza no puede ser celeste (parecería el piso)
    top, belly = (C_ROCKL, C_ROCKM) if zone(K(x0)) < 128 else (C_ROCKM if SONG == "close" else C_ROCKL, C_LIFEL)
    poly([(x0 - 6, y - 16), (x0 + 6, y), (x1 - 6, y), (x1 + 6, y - 16), (x1 - 160, y - 34), (mx + 120, y - 62), (mx - 120, y - 62), (x0 + 160, y - 34)],
         C_ROCKD, z=2, groups=g, **k)
    rect(x0, y - 30, x1, y, C_ROCKD, z=2, groups=g, **k)
    rect(x0 + 2, y - 5, x1 - 2, y, top, z=4, groups=g, **k)
    poly([(mx - 118, y - 62.5), (mx + 118, y - 62.5), (mx + 230, y - 44), (mx + 90, y - 40), (mx - 90, y - 40), (mx - 230, y - 44)], belly, z=3, groups=g, **k)
    for i in range(-4, 5):
        oval(mx + i * 104 + 18 * math.sin(i), y - 15, 14 + 6 * (i % 3), 8, C_ROCKM, z=3, groups=g, **k)
        oval(mx + i * 104 + 52 + 9 * math.sin(i * 2), y - 20, 8, 5, C_ROCKB, z=3, groups=g, **k)
    for i in (-2, -1, 0, 1, 2):                              # branquias
        seg(mx + i * 22 - 5, y - 58, mx + i * 22 + 3, y - 46, C_ROCKB, thick=.8, z=4, groups=g, **k)
    fg = g + [flap]
    poly(spline([(x0 + 60, y - 6), (x0 + 6, y - 12), (x0 - 40, y - 52), (x0 - 92, y - 118), (x0 - 128, y - 142), (x0 - 70, y - 124), (x0 + 6, y - 62), (x0 + 90, y - 32)], 3), C_ROCKD, z=1, groups=fg, **k)
    poly(spline([(x1 - 30, y - 2), (x1 + 60, y + 6), (x1 + 150, y + 40), (x1 + 120, y - 4), (x1 + 30, y - 26), (x1 - 30, y - 28)], 2), C_ROCKD, z=1, groups=fg, **k)


def look_buoy(s, y, kw):
    """Boya: salta desde el fondo y se queda meciéndose."""
    x0, x1 = s["x0"], s["x1"]
    mx = (x0 + x1) / 2
    k0 = slot(x0 - 12)
    with part(0, -(y + 60), k0, 1.3, ELASTIC_OUT, what="boya"):
        poly([(x0 - 12, y - 48), (x1 + 12, y - 48), (x1 + .5, y), (x0 - .5, y)], C_LIFE2, layer=B1, z=2, **kw)
        poly([(x0 - 7, y - 30), (x1 + 7, y - 30), (x1 + 3, y - 14), (x0 - 3, y - 14)], C_LIFE, layer=B1, z=3, **kw)
        rect(x0 - 2, y - 5, x1 + 2, y, C_ROCKL, layer=B1, z=4, **kw)
        for t in (.12, .37, .63, .88):
            oval(x0 + (x1 - x0) * t, y - 38, 7, 7, C_LIFE2L, layer=B1, z=4, **kw)
        ell(mx, y - 50, min(190, x1 - x0 + 56), 20, C_ROCKD, layer=B1, z=3, **kw)
    for t in (.1, .5, .9):
        splash(x0 + (x1 - x0) * t, k0 + .1, h=84)


def look_lily(s, y, kw):
    """Salvavidas que hace de trampolín: alguien lo avienta desde la derecha."""
    mx = (s["x0"] + s["x1"]) / 2
    w = s["x1"] - s["x0"] + 6
    k0 = slot(s["x0"])
    with part(150, sky(y - 20), k0, .9, BOUNCE_OUT, SINE_OUT, what="salvavidas"):
        ell(mx, y - 9, w, 20, C_LIFE, layer=B1, z=2, **kw)
        for t in (-.36, 0, .36):
            oval(mx + w * t, y - 9 + (2 if t else -3), 15, 15 if t else 13, C_LIFE2, layer=B1, z=3, **kw)
        ell(mx, y - 7, w * .55, 7, C_ROCKD, layer=B1, z=4, **kw)
    splash(mx, k0 + .34, h=60)


LOOKS = {"crate": look_crate, "pier": look_pier, "pier2": look_pier, "roof": look_roof, "boat": look_boat, "coral": look_coral, "coral2": look_coral,
         "arch": look_arch, "arch2": look_arch, "island": look_island, "deck": look_deck, "mast": look_mast, "plank": look_plank, "overhang": look_overhang,
         "vent": look_vent, "basalt": look_basalt, "column": look_column, "crystal": look_crystal, "buoy": look_buoy,
         "sinkpier": lambda s, y, kw: look_pier(s, y, kw, broken=True), "lift": lambda s, y, kw: look_plank(s, y, kw, lift=True)}
TIPPED = {"tentacle": look_tentacle, "anemone": look_anemone, "coralgate": look_anemone, "fang": look_fang, "shard": look_shard}
RIDES = {"turtle": look_turtle, "whale": look_whale, "manta": look_manta}


def style_structs(c):
    STRUCTS[:] = c.structs
    EN.ANIMATED.update(g for g, _, _ in _anim_groups.values())
    terrain(c, ("reef",), reef_growth)
    terrain(c, ("reef2",), reef_growth)
    terrain(c, ("trench",), trench_growth)
    n0 = len(L.objects)
    i0, prev = n0, None
    for s in [*c.structs, None]:
        if prev is not None:
            SY.register(prev, i0)
        i0, prev = len(L.objects), s
        if s is None:
            break
        role = s["role"]
        kw, dy = {}, 0.0
        if s["anim"]:
            g, _, dy = anim_group(s["anim"])
            kw = {"groups": [g]}
        y = s["top"] * 30.0 + 30.0 * (s.get("shift") or 0) + dy
        if role in ("reef", "reef2", "trench"):
            if s["anim"]:
                hang = s["hang"]
                with part(0, (60 if hang else -60), first_move(s) + .35, .85, BACK_OUT, what="roca"):
                    rock_mass(s["x0"], s["x1"], y, y + (420 if hang else -420), hang, ROCK, seed=s["id"], holes=False, **kw)
                xm = (s["x0"] + s["x1"]) / 2
                with grow(xm, y, first_move(s) + 1.0, .5, BACK_OUT, free=True, groups=kw["groups"], what="coral"):
                    (anemone(xm, y, .8, C_LIFE2, C_LIFE2L, n=5, up=False, layer=B1, z=4, **kw) if hang else
                     fan_coral(xm, y, .55, C_LIFE2, C_LIFE2D, layer=B1, z=4, **kw))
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
            # llegan nadando en curva desde el fondo, cada una con su peso
            dx, dy, beats = {"turtle": (90, -(y + 60), 1.7), "whale": (150, -250, 3.0), "manta": (170, -230, 2.6)}[role]
            with part(dx, dy, slot(s["x0"] - 40), beats, SINE_OUT, BACK_OUT, what=role):
                RIDES[role](s, y, kw, flap)
        elif role == "clam":
            pass
        else:
            LOOKS[role](s, y, kw)
    return len(L.objects) - n0


_faces = [0]


def style_jelly(s, y):
    """Medusa trampolín: se hunde al pisarla, rebota y brilla."""
    k = s["k"] / EN.R
    ch, chg = JELLY_CH[s["pad"]]
    g, gt = L.new_group(), L.new_group()
    x = (s["x0"] + s["x1"]) / 2
    w = s["x1"] - s["x0"] + 46
    i = _faces[0]
    _faces[0] += 1
    h = w * .4
    n0 = len(L.objects)
    glow(x, y - h * .7, w * 1.8, w * 1.5, chg, layer=B1, z=-3, groups=[g])
    tentacles(x, y - h + 4, w * .76, 62 + 16 * (i % 3), 5, ch, layer=B1, z=-2, groups=[g, gt])
    ns = 18                                                  # campana redondeada (superelipse): llena hasta donde pisas
    bell = [(x + w / 2 * math.copysign(abs(math.cos(math.pi * j / ns)) ** .66, math.cos(math.pi * j / ns)),
             y - h + (h + 1) * math.sin(math.pi * j / ns) ** .66) for j in range(ns + 1)]
    poly(bell, ch, layer=B1, z=1, groups=[g])
    nb = 6
    for j in range(nb):
        oval(x - w / 2 + w * (j + .5) / nb, y - h, w / nb * 1.05, 9, ch, layer=B1, z=1, groups=[g])
    oval(x - w * .24, y - h * .42, w * .19, h * .24, C_WHITE, rot=-30, layer=B1, z=2, groups=[g])
    if i % 3 == 0:
        for d in (-1, 1):
            oval(x + d * w * .13, y - h * .66, 5, 7, C_INK, layer=B1, z=3, groups=[g])
    objs = [o for o in L.objects[n0:] if o.get(36) != 1]
    EN._keep(objs)
    kin = max(.1, min(grid(K(x - w / 2 - AHEAD), .5), K(x - w / 2) - 2.5))
    rise = min(y + 40, 190)
    for o in objs:                                           # espera abajo y sube en tres contracciones
        o[2], o[3] = round(o[2] + 36, 2), round(o[3] - rise, 2)
    for q, part_ in enumerate((.42, .33, .25)):
        move(g, -36 * part_, rise * part_ + 8, sec(.38), x=X(kin + .5 * q), easing=EXPO_OUT)
        move(g, 0, -8, sec(.12), x=X(kin + .5 * q + .38), easing=SINE_IN_OUT)
        move(gt, 0, -13, sec(.3), x=X(kin + .5 * q), easing=SINE_OUT)
        move(gt, 0, 13, sec(.2), x=X(kin + .5 * q + .3), easing=SINE_IN_OUT)
    xa = X(k)
    move(g, 0, -15, 0.09, x=xa, easing=SINE_OUT)
    move(g, 0, 21, 0.16, x=X(k + .2), easing=SINE_IN_OUT)
    move(g, 0, -6, 0.3, x=X(k + .56), easing=SINE_IN_OUT)
    move(gt, 0, 12, 0.12, x=X(k + .08), easing=SINE_OUT)
    move(gt, 0, -12, 0.5, x=X(k + .4), easing=SINE_IN_OUT)


# ============================== peligros ==============================
def urchin(x, y, r, ch, chl, chd, n=11 if SONG == "close" else 8, **kw):
    a0 = rng.uniform(0, 1)
    for i in range(n):
        a = a0 + 2 * math.pi * i / n
        ln = r * (1.0 if i % 2 else .82)
        ca, sa = math.cos(a), math.sin(a)
        tri3((x + ln * ca, y + ln * sa), (x - sa * 2.3, y + ca * 2.3), (x + sa * 2.3, y - ca * 2.3), ch, grow=.4, **kw)
    z = kw.pop("z", 0)
    oval(x, y, r * 1.02, r * 1.02, ch, z=z + 1, **kw)
    oval(x - r * .16, y + r * .18, r * .34, r * .3, chl, z=z + 2, **kw)


def spike_shape(kind, x, y, up, s, kw, simple=False):
    """(x, y) = centro del pico de 30x30; up: la punta apunta hacia arriba."""
    d = 1 if up else -1
    base = y - d * 15
    k = {"layer": B1, **kw}
    if kind == "urchin":
        urchin(x, base + d * 13 * s, 17 * s, C_HAZ, C_HAZL, C_HAZD, z=6, **k, **({"n": 6} if simple else {}))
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
        if simple:
            return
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


LAVA = (132.9, 137.3) if SONG == "close" else (226.4 / EN.R, 241.2 / EN.R)      # la fila de picos que es un río de lava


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
        nq = max(4, round((x1 - x0) / 170))
        for q in range(nq):
            xx = x0 + (x1 - x0) * (q * 3 + j + rng.uniform(.2, .8)) / (3 * nq)
            oval(xx, 20, rng.uniform(6, 13), rng.uniform(6, 11), C_WARML, layer=B1, z=7, groups=[g])
        scene_loop(lambda xk, g=g, j=j: rise_fade(g, 46, .8 + .23 * j, delay=.2 * j, kick_x=xk), LAVA[0] - 2.9, LAVA[1] + 1.7)
    n = int((x1 - x0) / 150)
    for q in range(n + 1):
        glow(x0 + (x1 - x0) * q / n, 24, 260, 150, C_WARMB, layer=B1, z=8)


def crab(x, y, **kw):
    """El primer obstáculo: un cangrejo."""
    k = {**kw, "layer": B1}
    # con la segunda canción es lo primero que ves: va de color vivo para que no se pierda en el agua
    cuerpo, claro = (C_HAZ, C_HAZL) if SONG == "close" else (C_LIFE, C_LIFEL)
    for d in (-1, 1):
        for i in range(3):
            line([(x + d * 9, y + 9 - i * 2), (x + d * (15 + i * 2), y + 11 - i * 3), (x + d * (17 + i * 3), y)], claro, w=2, z=6, **k)
        line([(x + d * 11, y + 13), (x + d * 17, y + 20)], claro, w=3, z=6, **k)
        poly([(x + d * 14, y + 19), (x + d * 13, y + 30), (x + d * 17, y + 25), (x + d * 22, y + 29), (x + d * 21, y + 19)], claro, z=7, **k)
        seg(x + d * 4, y + 15, x + d * 5, y + 24, claro, thick=.7, z=6, **k)
        oval(x + d * 5, y + 25, 6, 6, C_WHITE, z=8, **k)
        oval(x + d * 5.6, y + 25, 2.8, 3.2, C_INK, z=9, **k)
    ell(x, y + 11, 29, 17, cuerpo, z=7, **k)
    line([(x - 5, y + 8), (x, y + 6), (x + 5, y + 8)], claro, w=1.6, z=8, **k)


def style_spikes(c):
    """Cada zona tiene sus peligros; las filas largas mezclan formas y tamaños sin repetir en orden."""
    kinds = [(10, ("crab",)), (32, ("splinter", "urchin", "splinter")), (64, ("urchin", "firecoral", "urchin")), (80, ("splinter", "urchin")),
             (96, ("iron",)), (128, ("urchin", "firecoral")), (160, ("obsidian",)), (224, ("urchin", "firecoral", "urchin")), (256, ("gem",)),
             (290, ("urchin", "firecoral", "urchin")), (330, ("fin",) if SONG == "close" else ("fin", "urchin"))]
    prev, n_sp, sueltos = None, 0, []
    row = [i["x"] for i in c.world.items if i["id"] == ph.SPIKE and LAVA[0] < K(i["x"]) < LAVA[1] and not i.get("flip") and not i.get("role") and i.get("canto") is None]
    lava(min(row), max(row))
    def solo(it):                                            # punta pegada al piso o al techo, sin columna que la dibuje
        return not any(s["role"] == it["role"] and s["x0"] < it["x"] < s["x1"] and bool(s["hang"]) == bool(it.get("flip")) for s in c.structs)
    tips = [i for i in c.world.items if i["id"] in (ph.SPIKE, ph.SMALL)]
    con = [i for i in tips if i.get("role") not in TIPPED]
    sin = [i for i in tips if i.get("role") in TIPPED and solo(i)]
    juntos = {(round(i["fx"], 1), i["fy"]): i for i in con if i.get("cierre") == 2}
    for it in sorted(con, key=lambda i: i["x"]) + sorted(sin, key=lambda i: i["x"]):
        lk, x, y = K(it["x"]), it["fx"], it["fy"]
        k = zone(lk)
        kw = {"groups": it["fg"]} if it["fg"] else {}
        up = not it.get("flip")
        yb = y - (15 if up else -15)
        if it["id"] == ph.SMALL:
            with grow(x, y - (6 if up else -6), slot(x) + .75, .45, BACK_OUT, groups=it["fg"], what="percebe", settle=EN.PELIGRO):
                spike_shape("barnacle", x, y + (9 if up else -9), up, 1, kw)
            continue
        if LAVA[0] < lk < LAVA[1] and up and it.get("role") is None and it.get("canto") is None:
            continue                                         # esa fila es un río de lava (ver lava())
        if it.get("cierre") == 2:
            continue                                         # se dibuja con su pareja
        otro = juntos.get((round(x + 30, 1), y)) if it.get("cierre") else None
        opts = next(v for lim, v in kinds if k < lim)
        kind = rng.choice([o for o in opts if o != prev] or opts) if len(set(opts)) > 1 and rng.random() < .7 else rng.choice(opts)
        prev = kind
        if kind == "crab":                                   # el cangrejo sale caminando de lado y se asoma
            with part(74, -58, slot(x) + .25, 1.1, BACK_OUT, SINE_OUT, what="cangrejo", settle=None if SONG == "close" else .8):
                crab(x, y - 15, **kw)
            continue
        if not up and kind in ("urchin", "firecoral") and k < 64:
            kind = "stalactite"
        if it.get("canto") is not None:                      # en la punta de una plataforma: tablas rotas o coral, y se cae con ella
            s, objs = next(p for p in SY.PARTS if p[0]["id"] == it["canto"])
            if s["role"] == "turtle":                        # por delante de la aleta de la tortuga que sigue: siempre se ve
                kw = {**kw, "layer": T1}
            i0 = len(L.objects)
            forma = {"turtle": "firecoral", "coral2": "firecoral", "arch2": "stalactite", "arch": "stalactite", "coral": "urchin",
                     "plank": "iron", "basalt": "obsidian", "overhang": "obsidian"}.get(s["role"], "splinter")
            spike_shape(forma, x, y, up, 1, kw)
            if not EN.montar(L.objects[i0:], objs, x, yb, up):   # si su plataforma no viaja, brota en su lugar
                del L.objects[i0:]
                with grow(x, yb, slot(x, .125) + .7, .5, BACK_OUT, groups=it["fg"], what="pico", settle=EN.PELIGRO):
                    spike_shape(forma, x, y, up, 1, kw)
                sueltos.append((s["role"], round(lk, 1)))
            objs.extend(o for o in L.objects[i0:] if o.get(36) != 1)
            continue
        size = rng.uniform(.9, 1.5) if kind == "gem" else rng.uniform(.88, 1.1)
        if kind == "fin":                                    # la aleta llega cortando el agua
            with part(130, -8, slot(x) + .1, 1.2, SINE_OUT, what="aleta", settle=EN.PELIGRO):
                spike_shape(kind, x, y, up, size, kw)
            if otro:
                with grow(x + 30, yb, slot(x, .125) + .7, .5, BACK_OUT, what="pico", settle=EN.PELIGRO):
                    spike_shape("urchin", x + 30, y, up, .95, kw, simple=True)
            continue
        if it.get("cierre"):                                 # los que cierran atajos: más sencillos, y cada pareja entra junta
            kind = "firecoral" if kind == "urchin" and rng.random() < .5 and up else kind
            with grow(x + (15 if otro else 0), yb, slot(x, .125) + .7, .5, BACK_OUT, what="pico", settle=EN.PELIGRO):
                spike_shape(kind, x, y, up, size, kw, simple=True)
                if otro:
                    k2 = {"urchin": "firecoral" if up else "urchin", "firecoral": "urchin"}.get(kind, kind)
                    spike_shape(k2, x + 30, y, up, size * .92, kw, simple=True)
            continue
        with grow(x, yb, slot(x, .125) + .7 + .125 * (n_sp % 3), .5, BACK_OUT, groups=it["fg"], what="pico", settle=EN.PELIGRO):
            spike_shape(kind, x, y, up, size, kw)
        n_sp += 1
    print(f"  picos en las puntas que brotan solos (su plataforma no viaja): {sueltos}")


# ============================== monedas ==============================
def ruta(c, it):
    """Por dónde pasa el que va por la moneda: [(x, y)] desde que se separan los caminos hasta tocarla."""
    r = next(r for r in c.routes if it["coin"] in r["coins"])
    p, out = r["p0"].clone(), []
    for f in range(r["f0"], r["f1"]):
        p = ph.frame(p, f in r["holds"], c.world)
        if it["coin"] in p.coins:
            return out
        out.append((p.x, p.y))
    raise SystemExit(f"la moneda {it['coin']} no se alcanza por su camino")


def moneda(c, it, n=5, paso=30.0):
    """Medallón dorado con luces que giran y flechas que se encienden en fila por el camino que lleva a la moneda.
    Al tocarla todo revienta y se apaga. El dorado y el negro son fijos: se ve igual en cualquier escena."""
    X, K = EN.ab_song.X, EN.ab_song.K                        # aquí, en golpes de la canción
    x, y, kc = it["fx"], it["fy"], K(it["x"])
    g, luces, disco, flechas, ev = (L.new_group() for _ in range(5))
    ancla = L.new_group()
    kw = {"layer": B1}
    put(1764, x, y, C_HIDE, sx=.2, sy=.2, z=-9, groups=[ancla], **kw)
    glow(x, y, 250, 250, C_PYG, z=-8, groups=[g], **kw)
    for r, ch, z in ((45, C_INK, 5), (42, C_PY, 6), (35, C_INK, 7)):
        disc(x, y, r, ch, z=z, groups=[g, disco], **kw)
    glow(x, y, 96, 96, C_PYG, z=8, groups=[g], **kw)
    for i in range(12):
        a = 2 * math.pi * i / 12
        d = 9 if i % 3 == 0 else 5
        for ch, m, z in ((C_INK, 4, 3), (C_WHITE if i % 3 == 0 else C_PY, 0, 4)):
            put(1764, x + 56 * math.cos(a), y + 56 * math.sin(a), ch, sx=(d + m) / 8, sy=(d + m) / 8, z=z, groups=[g, luces], **kw)
    rotate(luces, ancla, 300, 3.0, x=max(P0, X(kc) - 640))
    # flechas: hacia atrás por el camino, a la misma distancia una de otra
    pts = ruta(c, it)
    lejos, i, puestas = 74.0, len(pts) - 1, []
    orbes = [o for o in c.world.items if o["id"] in ph.ORBS and "fx" in o and abs(o["fx"] - x) < 400]
    d = math.hypot(pts[-1][0] - x, pts[-1][1] - y)
    while i > 0 and len(puestas) < n:
        a, b = pts[i - 1], pts[i]
        d += math.hypot(b[0] - a[0], b[1] - a[1])
        if any(math.hypot(o["fx"] - a[0], o["fy"] - a[1]) < 38 for o in orbes):   # junto a una burbuja parecería que hay que tocarla
            break
        if d >= lejos:
            puestas.append((a[0], a[1], math.atan2(b[1] - a[1], b[0] - a[0])))
            lejos += paso
        i -= 1
    puestas.reverse()
    for j, (fx, fy, ang) in enumerate(puestas):
        q = L.new_group()
        u = (math.cos(ang), math.sin(ang))
        for ch, gr, z in ((C_INK, 2.7, 9), (C_PY, 1.5, 10)):
            for s in (1, -1):
                seg(fx + 6 * u[0], fy + 6 * u[1], fx - 6 * u[0] - s * 10 * u[1], fy - 6 * u[1] + s * 10 * u[0], ch, thick=gr, z=z,
                    groups=[flechas, q], **kw)
        for b in range(1, 6):                                # se encienden en fila, hacia la moneda, en cada golpe
            pulse(q, (255, 255, 255), .03, .05, .16, x=X(kc - b + .14 * j), is_group=True)
    for b in range(1, 5):                                    # y el medallón late con la canción
        scale(g, ancla, 1.12, .05, x=X(kc - b), easing=SINE_OUT)
        scale(g, ancla, round(1 / 1.12, 4), .2, x=X(kc - b) + 40, easing=SINE_OUT)
    # al tocarla
    t = spawn(ev, x=x)
    t[3], t[11], t[128], t[129] = round(y, 2), 1, 2.2, 2.2
    toggle(disco, False, group=ev)
    alpha(g, 0, .3, group=ev)
    alpha(flechas, 0, .22, group=ev)
    scale(g, ancla, 2.3, .32, group=ev, easing=SINE_OUT)     # las luces salen volando


# ============================== orbes, portales, pads ==============================
def style_orbs(c):
    """Cada orbe viaja dentro de una burbuja que revienta al tocarla."""
    for it in c.world.items:
        x, y = it["fx"], it["fy"]
        if it.get("oculto"):
            continue
        if it["id"] in ph.ORBS:
            g, gb = L.new_group(), L.new_group()
            extra = it["fg"]
            ring(x, y, 25, C_BUB, layer=B1, z=7, groups=[g] + extra)
            oval(x - 11, y + 12, 9, 5.5, C_WHITE, rot=-45, layer=B1, z=8, groups=[gb] + extra)
            glow(x, y, 92, 92, C_LIFEG if it["id"] != ph.ORB_ID["toggle"] else C_WARMG, layer=B1, z=-4, groups=[gb] + extra)
            x1 = it["x"] - 2
            anchor = L.new_group()
            put(1764, x, y, C_HIDE, sx=.2, sy=.2, layer=B1, z=-9, groups=[anchor] + extra)
            ki = min(slot(it["x"]) + .5, K(it["x"]) - 1.6)    # la burbuja se infla alrededor del orbe
            for o in L.objects:
                if g in o.get(57, ()) and o.get(36) != 1:
                    o[2], o[3] = round(x + (o[2] - x) * .1, 3), round(y + (o[3] - y) * .1, 3)
                    o[128], o[129] = round(o.get(128, 1) * .1, 4), round(o.get(129, 1) * .1, 4)
            scale(g, anchor, 10, sec(.7), x=max(P0, X(ki)), easing=BACK_OUT)
            scale(g, anchor, 1.9, .28, x=x1, easing=SINE_OUT)
            alpha(g, 0, .28, x=x1)
            alpha(gb, 0, .2, x=x1)
        elif it["id"] == ph.COIN and SONG != "close":
            moneda(c, it)
        elif it["id"] == ph.COIN:
            kw = {"groups": it["fg"]} if it["fg"] else {}
            ring(x, y, 28, C_BUB, layer=B1, z=2, **kw)
            glow(x, y, 120, 120, C_WARMG, layer=B1, z=-4, **kw)
        elif it["id"] in ph.PORTALS or it["id"] in ph.SPEED_IDS:
            glow(x, y, 130, 190, C_LIFEG, layer=B2, z=-5)
        elif it["id"] in ph.PADS and it.get("role") not in ("jelly", "lily"):
            glow(x, y + 6, 90, 60, C_WARMG, layer=B1, z=-4)
