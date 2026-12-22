"""Los mundos de ABISMO: qué hay detrás (y a veces delante) del recorrido, y los momentos especiales.

Cada escena es un lugar distinto con sus propias capas de profundidad y su propia vida:
  muelle al atardecer -> el agua sube y te traga -> arrecife -> barco hundido -> medusas y el pulpo
  -> fosa -> el cazador -> ballenas -> el ojo -> cristales -> ascenso -> amanecer.
Las animaciones son pocas y con intención: cada criatura entra en un momento de la canción.
"""
from __future__ import annotations

import math

from ab_art import *  # noqa: F401,F403
import ab_kit as AK
from ab_kit import *  # noqa: F401,F403
from ab_kit import rng
from ab_enter import part, splash  # noqa: F401
from gdlevel import T4

# ------------------------------ tiempo: aquí todo está en "beats de escena" (ver ab_song.M) ------------------------------
CTX: dict = {}                      # el recorrido ya armado: de aquí salen los lugares de géiseres, almeja y muelle final


def X(k):
    return AK.ab_song.X(M(k))


def sec(beats):
    """Duración de un movimiento suelto: lo mismo que en la primera canción."""
    return beats * SCENE_SPB


def mus(beats):
    """Periodo de un bucle que late con la música: en la de 190 BPM, 1 = dos beats (0.63 s)."""
    return AK.sec(beats) if SONG == "close" else AK.sec(2 * beats)


def scene_loop(maker, k0, k1):
    return AK.scene_loop(maker, M(k0), M(k1))


class Layer(AK.Layer):
    def __init__(self, name, k0, k1, *a, enter_beats=2.0, exit_beats=1.0, **kw):
        u = AK.ab_song.U if SONG != "close" else 1.0
        super().__init__(name, M(k0), M(k1), *a, enter_beats=enter_beats * u, exit_beats=exit_beats * u, **kw)


SPARE = 340.0                       # fondo de sobra a la derecha, por si la cámara del juego va un poco distinta
HD = {"hd": True}                   # detalle que el modo de bajo detalle puede quitar


# ============================== ayudas ==============================
def curtain_setup():
    lay = Layer("cortina", 0, 330, enter="none", exit="stay", drop=0)
    out = {}
    for name, ch, z in (("dark", C_CURTAIN, 60), ("flash", C_FLASH, 61)):
        g = L.new_group()
        rect(lay.bx(-260), -420, lay.bx(1060), 760, ch, layer=T4, z=z, groups=[lay.g, g], fixed=True)
        alpha(g, 0, 0, x=P0)
        out[name] = g
    return out


CURT: dict = {}


def fade(name, k, val, beats):
    alpha(CURT[name], val, sec(beats), x=X(k))


def flash(k, val=.5, beats=1.2):
    if SONG != "close":
        val *= .6                       # aquí el siguiente salto llega antes: el destello no puede taparte
    fade("flash", k, val, 0)
    fade("flash", k + .06, 0, beats)


def move_at(g, k, dx, dy, beats, easing=SINE_IN_OUT):
    """Los movimientos cortos duran lo mismo en cualquier canción; los largos, lo que dure su tramo de escena."""
    dur = sec(beats) if SONG == "close" or beats < 6 else AK.T(M(k + beats)) - AK.T(M(k))
    move(g, dx, dy, dur, x=X(k), easing=easing)


def bubbles(lay, spots, k0, k1, dy=330, n=5, size=(4, 13), layer=B2, z=4, speed=(2.6, 4.2)):
    """Columnas de burbujas: cada una es un grupo que sube y se desvanece."""
    for i, (rel, y) in enumerate(spots):
        g = L.new_group()
        for j in range(n):
            bubble(lay.bx(rel) + rng.uniform(-16, 16), y + rng.uniform(0, 90), rng.uniform(*size), C_BUB, layer=layer, z=z,
                   **lay.plane(g).kw(), hd=j % 2 == 1)
        p = rng.uniform(*speed)
        scene_loop(lambda x, g=g, p=p, i=i: rise_fade(g, dy, p, delay=.4 * i, kick_x=x, dx=rng.uniform(-18, 18)), k0, k1)


def plankton(lay, k0, k1, n=26, y=(10, 420), ch=C_BUB, d=(2, 5), layer=B4, groups=3, span=None):
    a, b = span or lay.span(0)
    gs = [L.new_group() for _ in range(groups)]
    for i in range(n):
        dot(lay.bx(rng.uniform(a, b)), rng.uniform(*y), rng.uniform(*d), ch, layer=layer, z=-2, **lay.plane(gs[i % groups]).kw(), hd=i % 2 == 0)
    for i, g in enumerate(gs):
        p = 1.3 + .5 * i
        scene_loop(lambda x, g=g, p=p, i=i: pingpong(p, lambda q: alpha(g, .15, p * .8, group=q), lambda q: alpha(g, 1, p * .8, group=q), kick_x=x,
                                                     kick_delay=.3 * i), k0, k1)


def rays(lay, k0, k1, xs, H=560, top=470, ch=C_RAY):
    """Rayos de sol que se mecen despacio."""
    for i, (rel, w, lean) in enumerate(xs):
        g = L.new_group()
        x = lay.bx(rel)
        for ww in (w, w * .45):
            poly([(x - ww * .22, top), (x + ww * .22, top), (x + lean + ww * .6, top - H), (x + lean - ww * .6, top - H)], ch, layer=B4, z=6, grow=0,
                 **lay.plane(g).kw(), **HD)
        p = 2.8 + .7 * i
        scene_loop(lambda q, g=g, p=p, i=i: bob(g, 0, p, dx=22 if i % 2 else -26, kick_x=q), k0, k1)


def silhouette(lay, base, amp, ch, step=48, seed=0.0, layer=B5, z=-10, y0=-120, extra=None):
    a, b = lay.span()
    pts = ridge_noise(a, b + SPARE, base, amp, step, seed)
    with whole(ground=True):
        ridge([(lay.bx(x), y) for x, y in pts], y0, ch, layer=layer, z=z, **lay.plane(extra).kw())
        if lay.exit == "lift":                               # se va hacia arriba: por debajo es roca rota, no un corte recto
            low = ridge_noise(a, b + SPARE, y0 - 46, 58, step * .8, seed + 4)
            for (xa, ya), (xb, yb) in zip(low, low[1:]):
                hi = max(ya, yb)
                rect(lay.bx(xa) - .3, hi, lay.bx(xb) + .3, y0 + 1, ch, layer=layer, z=z, **lay.plane(extra).kw())
                tri(lay.bx(xa) - .3, min(ya, yb), lay.bx(xb) + .3, hi + .3, "tr" if yb < ya else "tl", ch, layer=layer, z=z, **lay.plane(extra).kw())
    return pts


def height(pts, x):
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if xa <= x <= xb:
            return ya + (yb - ya) * (x - xa) / (xb - xa)
    return pts[-1][1]


def ground_detail(k0, k1, kind):
    """Detalle del suelo (debajo de la línea): arena con conchas, tablas, grietas... nada que estorbe."""
    x, xe = X(k0) + 40, X(k1) - 40
    while x < xe:
        y = -rng.uniform(16, 62)
        kw = {"layer": T1, "z": -20, **HD}
        r = rng.random()
        if kind == "sand":
            if r < .6:
                oval(x, y, rng.uniform(40, 90), rng.uniform(4, 8), C_LINEL, **kw)
            elif r < .8:
                starfish(x, y, rng.uniform(7, 10), C_LIFED, C_LIFE, **kw)
            else:
                dome(x, y, 15, 10, C_ROCKM, **kw)
                for d in (-4, 0, 4):
                    seg(x + d * .4, y, x + d, y + 8, C_ROCKD, thick=.5, layer=T1, z=-19, **HD)
        elif kind == "rock":
            poly([(x - 20, y), (x - 6, y + 9), (x + 16, y + 6), (x + 26, y - 4), (x + 4, y - 11)], C_LINEL, **kw)
        elif kind == "wave":
            line([(x - 34, y), (x - 17, y + 5), (x, y), (x + 17, y + 5), (x + 34, y)], C_LINEL, w=2.4, **kw)
        x += rng.uniform(70, 170)


C_LINEL = 41                        # tono claro del suelo


def gull(x, y, s, ch, pl, k0, k1, delay=0.0):
    """Gaviota de dos cuadros: alas arriba / alas abajo."""
    up, dn = L.new_group(), L.new_group()
    for g, tip in ((up, 11), (dn, -5)):
        for d in (-1, 1):
            line([(x, y), (x + d * 9 * s, y + (tip * .8 + 3) * s), (x + d * 21 * s, y + tip * s)], ch, w=2.8 * s, layer=B3, z=2, **pl.plane(g).kw())
    toggle(dn, False, x=P0)
    p = .26
    scene_loop(lambda q: pingpong(p, lambda a: (toggle(up, False, group=a), toggle(dn, True, group=a)),
                                  lambda a: (toggle(up, True, group=a), toggle(dn, False, group=a)), kick_x=q, kick_delay=delay), k0, k1)


STROKES = {
    "A": [[(0, 0), (15, 44), (30, 0)], [(6, 15), (24, 15)]],
    "B": [[(2, 0), (2, 44)], "s", [(2, 44), (17, 43), (23, 34), (16, 24), (2, 23)], "s", [(2, 23), (19, 22), (27, 12), (18, 1), (2, 0)]],
    "I": [[(4, 0), (4, 44)]],
    "S": ["s", [(26, 37), (18, 44), (6, 42), (2, 33), (10, 25), (21, 19), (26, 10), (18, 1), (7, 0), (1, 7)]],
    "M": [[(0, 0), (4, 44), (19, 14), (34, 44), (38, 0)]],
    "O": ["s", [(18, 44), (6, 39), (1, 22), (6, 5), (18, 0), (30, 5), (35, 22), (30, 39), (18, 44)]],
}
WIDTH = {"A": 30, "B": 28, "I": 8, "S": 28, "M": 38, "O": 36}


def letters(lay, text, rel, y, s, ch, shade, w=7.6, gap=15, layer=B3, z=6):
    """Título dibujado con trazos gruesos de puntas redondas y su sombra. Regresa el grupo de cada letra."""
    total = sum(WIDTH[c] for c in text) + gap * (len(text) - 1)
    x = rel - total * s / 2
    out = []
    for c in text:
        g = L.new_group()
        kw = lay.plane(g).kw()
        for col, ox, oy, zz in ((shade, 2.6, -3.4, z - 2), (ch, 0, 0, z)):
            smooth = False
            for st in STROKES[c]:
                if st == "s":
                    smooth = True
                    continue
                pts = [(lay.bx(x + a * s) + ox, y + b * s + oy) for a, b in (spline(st, 7, False) if smooth else st)]
                for a, b in zip(pts, pts[1:]):
                    bar(a, b, w * s, col, layer=layer, z=zz, **kw)
                for p in pts:
                    oval(p[0], p[1], w * s * 1.02, w * s * 1.02, col, layer=layer, z=zz, **kw)
                smooth = False
        out.append(g)
        x += (WIDTH[c] + gap) * s
    return out


def bar(a, b, w, ch, **kw):
    """Tramo recto de grosor w hecho con un bloque liso (bordes nítidos aunque sea grueso)."""
    ln = math.dist(a, b)
    put(211, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ch, sx=ln / 30, sy=w / 30, rot=-math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), **kw)


def title(lay, y, ch, shade, ks_, k1=None):
    """ABISMO: cada letra sube del agua en su golpe (ks_), se mece como boya y (si k1) se vuelve a hundir."""
    # con la segunda canción brincas mientras salen las letras: van delante de ti, no encima
    for i, g in enumerate(letters(lay, "ABISMO", 392 if SONG == "close" else 475, y, 1.45, ch, shade)):
        for o in L.objects:
            if g in o.get(57, ()) and o.get(36) != 1:
                o[3] = round(o[3] - 260, 2)
        ks = ks_[i]
        move_at(g, ks, 0, 260, 1.5, BACK_OUT)
        scene_loop(lambda q, g=g, i=i: bob(g, 5 if i % 2 else -5, mus(1), kick_x=q), ks + 1.75, (k1 + .25 * i) if k1 else 318)
        if k1:
            move_at(g, k1 + .25 * i + .05, 0, 16, .5, SINE_OUT)
            move_at(g, k1 + .25 * i + .55, 0, -300, 1.6, EASE_IN)


# ============================== cielo / agua de todo el nivel ==============================
def backdrop():
    """Color liso + un degradado que baja desde la superficie; cambia de color con cada escena."""
    lay = Layer("agua", 0, 330, enter="none", exit="stay", drop=0)
    kw = lay.plane().kw()
    rect(lay.bx(-230), -420, lay.bx(1030), 760, C_MASK, layer=B5, z=-60, **kw)
    put(1011, lay.bx(400), 330, C_TOPG, sx=1260 / 30, sy=560 / 30, fy=True, layer=B5, z=-59, **kw)
    put(1011, lay.bx(400), 470, C_TOPS, sx=1260 / 30, sy=300 / 30, fy=True, layer=B5, z=-58, **kw)


# ============================== 0-32: el muelle al atardecer ==============================
def sun(lay, rel, y, r, extra=None):
    kw = lay.plane(extra).kw()
    x = lay.bx(rel)
    glow(x, y, r * 7, r * 6, C_WARMB, layer=B5, z=-40, **kw)
    glow(x, y, r * 3.3, r * 3.3, C_WARMG, layer=B5, z=-39, **kw)
    disc(x, y, r, C_WARML, layer=B5, z=-38, oid=1837, **kw)
    return x


def cloud(lay, rel, y, s, ch, extra=None, z=-30, shade=None):
    """Nube de colores lisos: panza en sombra y copos de una sola pieza (sin costuras)."""
    kw = lay.plane(extra).kw()
    x = lay.bx(rel)
    if shade:
        for dx, dy, w, h in ((-54, -6, 104, 17), (10, -7, 146, 19), (70, -5, 84, 14)):
            oval(x + dx * s, y + dy * s, w * s, h * s, shade, layer=B5, z=z - 1, **kw)
    for dx, dy, w, h in ((-62, 0, 96, 20), (0, 0, 146, 26), (66, -1, 92, 18), (-24, 11, 74, 32), (24, 15, 62, 34), (-2, 20, 44, 30)):
        oval(x + dx * s, y + dy * s, w * s, h * s, ch, layer=B5, z=z, **kw)


def sea_band(lay, k0, k1, y1=58, shine=None):
    kw = lay.plane().kw()
    rect(lay.bx(-230), -120, lay.bx(1030), y1, C_SEA, layer=B5, z=-25, **kw)
    rect(lay.bx(-230), y1 - 3, lay.bx(1030), y1, C_SEAL, layer=B5, z=-24, **kw)
    gs = [L.new_group() for _ in range(3)]
    for i in range(20):                                      # reflejos: más juntos y cortos cerca del horizonte
        t = rng.random() ** 1.4
        yy = y1 - 6 - (y1 - 2) * t
        near = shine is not None and i < 12
        xx = shine + rng.uniform(-1, 1) * (20 + 60 * t) if near else rng.uniform(-60, 820)
        seg(lay.bx(xx) - 12 - 22 * t, yy, lay.bx(xx) + 12 + 22 * t, yy, C_WARML if near else C_SEAL, thick=.5 + .5 * t, layer=B5, z=-23,
            **lay.plane(gs[i % 3]).kw())
    for i, g in enumerate(gs):
        scene_loop(lambda q, g=g, i=i: bob(g, 0, .9 + .3 * i, dx=14 if i % 2 else -12, kick_x=q), k0, k1)


def house(x, y, w, h, roof, ch, lay, extra=None, lit=True):
    kw = lay.plane(extra).kw()
    rect(x, y - 18, x + w, y + h, ch, layer=B4, z=-6, **kw)
    if roof:
        poly([(x - 5, y + h), (x + w + 5, y + h), (x + w * .5, y + h + roof)], ch, layer=B4, z=-6, **kw)
    if lit:
        n = max(1, int(w / 20))
        for i in range(n):
            if rng.random() < .75:
                xx = x + w * (i + .5) / n
                rect(xx - 3, y + h * .45, xx + 3, y + h * .45 + 8, C_WARM, layer=B4, z=-5, **kw)


def boat_far(lay, rel, y, s, ch, extra=None):
    kw = lay.plane(extra).kw()
    x = lay.bx(rel)
    poly([(x - 26 * s, y + 4 * s), (x + 28 * s, y + 5 * s), (x + 18 * s, y - 7 * s), (x - 18 * s, y - 7 * s)], ch, layer=B4, z=-3, **kw)
    poly([(x + 1, y + 6 * s), (x + 1, y + 54 * s), (x + 22 * s, y + 10 * s)], ch, layer=B4, z=-3, **kw)
    poly([(x - 2, y + 8 * s), (x - 2, y + 46 * s), (x - 17 * s, y + 10 * s)], ch, layer=B4, z=-3, **kw)


def scene_muelle():
    lay = Layer("cielo del muelle", 0, 32, enter="none", exit="cut", drop=0)
    g_sun = L.new_group()
    sun(lay, 470, 88, 58, g_sun)
    move_at(g_sun, 1, 0, -46, 27)                            # el sol se mete mientras avanzas
    gc = L.new_group()
    for rel, y, s in ((90, 214, .8), (350, 250, 1.05), (610, 196, .7), (820, 238, 1.0)):
        cloud(lay, rel, y, s, C_CLD, gc, shade=C_CLDS)
    move_at(gc, .2, -90, 0, 31, EASE_NONE)
    sea_band(lay, 0, 32, shine=470)
    # con la segunda canción cada letra cae en una nota del riff del inicio
    title(lay, 122, C_WHITE, C_TSH, [at(.25 + .5 * i, k) for i, k in enumerate((-2.6, 0, 1.4, 2.9, 4.4, 5.4))], at(7, 10.0))
    far = Layer("costa", 0, 32, mod=.93, enter="none", exit="cut", drop=0)
    silhouette(far, 78, 24, C_COAST, step=60, seed=4, layer=B5, z=-20, y0=56)
    town = Layer("pueblo", 0, 32, mod=.82, enter="none", exit="cut", drop=0)
    a, b = town.span()
    x = a
    while x < b:                                             # casitas en grupos, con huecos de mar entre ellas
        xa = x
        for _ in range(rng.randint(3, 6)):
            w, h = rng.uniform(26, 52), rng.uniform(22, 62)
            house(town.bx(x), 58, w, h, rng.choice((0, 14, 20)), C_TOWN, town)
            x += w + rng.uniform(-3, 3)
        kq = {"layer": B4, "z": -4, **town.plane().kw()}
        rect(town.bx(xa - 12), 34, town.bx(x + 12), 43, C_L4, **kq)
        xp = xa
        while xp < x + 6:
            rect(town.bx(xp - 2.5), -6, town.bx(xp + 2.5), 36, C_L4, **kq)
            xp += 34
        x += rng.uniform(130, 330)
    # faro con su haz
    fx_ = town.bx(980)
    kw = town.plane().kw()
    poly([(fx_ - 15, 20), (fx_ + 15, 20), (fx_ + 9, 168), (fx_ - 9, 168)], C_L4, layer=B4, z=-4, **kw)
    for y in (58, 104, 146):
        rect(fx_ - 13 + (y - 58) * .03, y, fx_ + 13 - (y - 58) * .03, y + 13, C_L2, layer=B4, z=-3, **kw)
    rect(fx_ - 11, 168, fx_ + 11, 186, C_WARML, layer=B4, z=-3, **kw)
    poly([(fx_ - 14, 186), (fx_ + 14, 186), (fx_, 200)], C_L4, layer=B4, z=-3, **kw)
    glow(fx_, 177, 150, 150, C_WARMG, layer=B4, z=-2, **kw)
    for i, d in enumerate((-1, 1)):
        gb = L.new_group()
        for q in range(9):
            t = (q + .7) / 9
            glow(fx_ + d * 620 * t, 177 + 14 * t, 90 + 150 * t, 34 + 170 * t, C_WARMB, layer=B4, z=-1, **town.plane(gb).kw())
        alpha(gb, .1, 0, x=P0)
        scene_loop(lambda q, gb=gb, i=i: pingpong(1.4, lambda a_: alpha(gb, 1, 1.0, group=a_), lambda a_: alpha(gb, .05, 1.0, group=a_), kick_x=q,
                                                  kick_delay=1.4 * i), 0, 31)
    for rel, y, s in ((420, 46, .9), (1250, 48, .7), (1700, 45, .85)):
        gg = L.new_group()
        boat_far(town, rel, y, s, C_L4, gg)
        scene_loop(lambda q, gg=gg: bob(gg, 4, 1.5, kick_x=q), 0, 31)
    # gaviotas
    fl = L.new_group()
    birds = Layer("gaviotas", 0, 31, mod=1, enter="none", exit="cut", drop=0)
    for rel, y, s, dl in ((560, 210, .8, 0), (600, 224, .65, .1), (640, 206, .7, .18)):
        gull(birds.bx(rel), y, s, C_L4, _with(birds, fl), 0, 31, dl)
    move_at(fl, 10, -620, 40, 16, EASE_NONE)
    # tira de agua frente a los pilotes (tapa la base de los erizos, no las puntas)
    for j, (dy, ch, z, amp) in enumerate(((9, C_SEAL, 11, 16), (4, C_SEA, 12, -20))):
        g = L.new_group()
        x, xe = X(10.8), X(32.3)
        while x < xe:
            ww = rng.uniform(48, 84)
            ell(x, dy - 8, ww * 1.25, 14, ch, layer=B1, z=z, groups=[g])
            x += ww
        scene_loop(lambda q, g=g, amp=amp, j=j: bob(g, 2, 1.0 + .25 * j, dx=amp, kick_x=q), 8, 32)
    # 28-32: el agua sube por detrás de ti (solo la espuma pasa por delante: nada tapa al jugador)
    wat = Layer("el agua sube", 28, 32.05, enter="cut", exit="cut")
    gw = L.new_group()
    pts = [(wat.bx(-230 + 1260 * i / 56), -104 + 9 * math.sin(i * .62) + 2.5 * math.sin(i * 1.7)) for i in range(57)]
    for a, b in zip(pts, pts[1:]):
        lo, hi = min(a[1], b[1]), max(a[1], b[1])            # agua transparente: piezas justas, sin encimarse, para que no salgan rayas
        rect(a[0], -118, b[0], lo, C_RISE, layer=B2, z=60, **wat.plane(gw).kw())
        tri(a[0], lo, b[0], hi, "br" if b[1] > a[1] else "bl", C_RISE, layer=B2, z=60, **wat.plane(gw).kw())
        seg(a[0], a[1], b[0], b[1], C_FOAM, thick=1.5, layer=T3, z=21, **wat.plane(gw).kw())
    rect(wat.bx(-230), -318, wat.bx(1030), -118, C_RISE, layer=B2, z=60, **wat.plane(gw).kw())
    rect(wat.bx(-230), -618, wat.bx(1030), -318, C_RISE, layer=B2, z=60, **wat.plane(gw).kw())
    move_at(gw, 28.3, 0, 130, 1.7)
    move_at(gw, 30, 0, 330, 2.0, EASE_IN)


class _Sub:
    """Un plano con un grupo extra fijo (para que varias piezas viajen juntas)."""

    def __init__(self, lay, *extra):
        self.lay, self.extra = lay, extra

    def plane(self, *more):
        return self.lay.plane(*self.extra, *more)

    def bx(self, r):
        return self.lay.bx(r)


def _with(lay, *extra):
    return _Sub(lay, *extra)


# ============================== 32-64: el arrecife ==============================
def dive():
    """Entrada al agua: destello suave y una nube de burbujas que se abre."""
    flash(32, .45, 1.6)
    lay = Layer("burbujas de la entrada", 32, 36, enter="cut", exit="cut")
    for i in range(5):
        g = L.new_group()
        for _ in range(8):
            bubble(lay.bx(280 + rng.uniform(-170, 230)), rng.uniform(-60, 210), rng.uniform(6, 24), C_BUB, layer=T1, z=8, **lay.plane(g).kw())
        alpha(g, 0, .9, x=X(32.5 + .22 * i))
        move(g, rng.uniform(-90, 60), rng.uniform(150, 260), 1.6, x=X(32.02), easing=SINE_OUT)


def coral_forest(lay, pts, n, tones, s=(1.2, 2.3), layer=B5, z=-9, kinds=("fan", "tube", "brain")):
    a, b = lay.span()
    for i in range(n):
        x = a + (b - a) * (i + rng.uniform(.15, .85)) / n
        y = height(pts, x) - 8
        kind, sc = kinds[(i * 2 + i // 3) % len(kinds)], rng.uniform(*s)
        kw = {"layer": layer, "z": z, **lay.plane().kw()}
        with whole():
            if kind == "fan":
                fan_coral(lay.bx(x), y, sc, tones, tones, **kw)
            elif kind == "tube":
                for j in range(4):
                    w, h = 11 * sc, rng.uniform(26, 60) * sc
                    rect(lay.bx(x) + j * 13 * sc, y - 44, lay.bx(x) + j * 13 * sc + w, y + h, tones, **kw)
                    oval(lay.bx(x) + j * 13 * sc + w / 2, y + h, w * 1.3, 7 * sc, tones, **kw)
            else:
                dome(lay.bx(x), y, 70 * sc, 38 * sc, tones, **kw)
                rect(lay.bx(x) - 34 * sc, y - 60, lay.bx(x) + 34 * sc, y + .5, tones, **kw)    # raíz: que no quede hueco en los valles


def swim(lay, g, k, dx, dy, beats):
    move_at(g, k, dx, dy, beats, EASE_NONE)


def kelp_wall(lay, pts, n, h, ch, chd, k0, k1, layer=B3, z=-6, lo=30):
    sway = [L.new_group() for _ in range(3)]
    a, b = lay.span()
    for i in range(n):
        x = a + (b - a) * (i + rng.uniform(.1, .9)) / n
        with whole():
            kelp(lay.bx(x), height(pts, x) - lo, rng.uniform(*h), ch, chd, sway=sway, leaf=30, layer=layer, z=z, **lay.plane().kw())
    for i, g in enumerate(sway):
        amp = (5, 12, 21)[i]
        scene_loop(lambda q, g=g, amp=amp, i=i: bob(g, 0, 1.55, dx=amp, delay=.12 * i, kick_x=q), k0, k1)


def scene_arrecife():
    dive()
    fijo = Layer("rayos", 32, 66, enter="cut", exit="sink", exit_beats=3)
    rays(fijo, 32, 66, ((120, 120, -150), (330, 170, -120), (560, 110, -170), (740, 150, -140)))
    lejos = Layer("arrecife lejano", 32, 65, mod=.94, enter="wave", enter_beats=2.2, order="center", exit="sink", exit_beats=3)
    p1 = silhouette(lejos, 128, 52, C_L1, step=52, seed=2)
    coral_forest(lejos, p1, 9, C_L1, s=(1.2, 2.0), z=-11)
    medio = Layer("arrecife medio", 32, 65, mod=.82, enter="wave", enter_beats=3, order="right", ease=BACK_OUT, exit="sink", exit_beats=2.5)
    p2 = silhouette(medio, 66, 34, C_L2, step=46, seed=7, layer=B5, z=-6)
    coral_forest(medio, p2, 15, C_L2, s=(1.0, 1.9), z=-7)
    cerca = Layer("algas", 32, 64.5, mod=.62, enter="wave", enter_beats=3.6, order="mix", ease=BACK_OUT, exit="sink", exit_beats=2)
    p3 = silhouette(cerca, 20, 20, C_L3, step=44, seed=11, layer=B4, z=-4)
    kelp_wall(cerca, p3, 17, (90, 210), C_L3, C_L4, 32, 65, layer=B4, z=-5)
    # vida: un banco que cruza en el primer golpe, una tortuga y un tiburón a lo lejos
    a = L.new_group()
    school(fijo.bx(900), 190, 13, 120, C_LIFE, C_LIFED, flip=True, layer=B3, z=2, **fijo.plane(a).kw())
    swim(fijo, a, 33, -1250, 40, 13)
    b = L.new_group()
    school(fijo.bx(-190), 260, 9, 80, C_LIFE2, C_LIFE2D, s=(.6, 1.0), layer=B3, z=2, **fijo.plane(b).kw())
    swim(fijo, b, 40, 1200, -70, 14)
    t, tf = L.new_group(), L.new_group()
    turtle(fijo.bx(940), 250, 92, C_L4, C_L3, C_L3, flip=True, flap=(tf, tf), layer=B4, z=1, **fijo.plane(t).kw())
    swim(fijo, t, 46, -1250, 50, 16)
    scene_loop(lambda q: bob(tf, 9, .7, kick_x=q), 45, 63)
    s = L.new_group()
    shark(fijo.bx(-230), 170, 1.15, C_L2, _with(fijo, s))
    swim(fijo, s, 52, 1250, 30, 11)
    bubbles(cerca, [(260, 20), (1100, 20), (1900, 24), (2700, 20)], 32, 64)
    plankton(fijo, 32, 65, n=22)
    ground_detail(32.5, 64, "sand")


def shark(x, y, s, ch, pl, flip=False):
    body = [(-92, 4), (-40, 14), (10, 20), (52, 15), (88, 2), (78, -7), (30, -14), (-34, -8)]
    kw = pl.plane().kw()
    poly(spline(shape(body, x, y, s, flip), 2), ch, layer=B5, z=0, **kw)
    poly(shape([(6, 18), (-8, 46), (-22, 48), (-22, 15)], x, y, s, flip), ch, layer=B5, z=0, **kw)
    poly(shape([(-86, 4), (-124, 40), (-116, 8), (-120, -22), (-90, -2)], x, y, s, flip), ch, layer=B5, z=0, **kw)
    poly(shape([(30, -8), (4, -36), (-6, -38), (6, -10)], x, y, s, flip), ch, layer=B5, z=0, **kw)


# ============================== 64-96: el barco hundido ==============================
def shipwreck(lay, rel, y, s, ch, chd, extra=None):
    """Silueta de galeón inclinado con los mástiles rotos."""
    pl = lay.plane(extra).kw()
    x = lay.bx(rel)

    def P(pts):
        return shape(pts, x, y, s, rot=-7)
    poly(P([(-260, 92), (-236, 54), (-180, 40), (120, 34), (196, 60), (262, 112), (232, 6), (180, -52), (-150, -60), (-222, -6)]), ch, layer=B5, z=-6, **pl)
    poly(P([(-262, 92), (-262, 150), (-196, 146), (-182, 40), (-236, 52)]), ch, layer=B5, z=-6, **pl)
    for mx, h in ((-90, 250), (60, 176)):
        poly(P([(mx - 7, 36), (mx + 7, 36), (mx + 4, h), (mx - 4, h)]), ch, layer=B5, z=-6, **pl)
        poly(P([(mx - 74, h * .72), (mx + 74, h * .72), (mx + 74, h * .72 + 6), (mx - 74, h * .72 + 6)]), ch, layer=B5, z=-6, **pl)
        poly(P([(mx - 66, h * .72), (mx - 20, h * .72), (mx - 30, h * .5), (mx - 50, h * .4)]), chd, layer=B5, z=-7, **pl)
        poly(P([(mx + 6, h * .72), (mx + 66, h * .72), (mx + 52, h * .36), (mx + 30, h * .52)]), chd, layer=B5, z=-7, **pl)
    line(P([(262, 112), (330, 150)]), ch, w=7 * s, layer=B5, z=-6, **pl)
    for i in range(5):
        px, py = P([(-150 + i * 66, -8)])[0]
        dot(px, py, 15 * s, C_WARM if i in (1, 3) else chd, layer=B5, z=-5, **pl)
        if i in (1, 3):
            glow(px, py, 90 * s, 90 * s, C_WARMG, layer=B5, z=-4, **pl)


def scene_naufragio():
    lejos = Layer("naufragio", 64, 80, mod=.9, enter="wave", enter_beats=5, order="right", exit="sink", exit_beats=1.5)
    silhouette(lejos, 58, 26, C_L1, step=56, seed=21, z=-14)
    with whole():
        shipwreck(lejos, 560, 96, 1.15, C_L3, C_L2)
    medio = Layer("restos", 64, 80, mod=.7, enter="wave", enter_beats=4, order="mix", ease=BACK_OUT, exit="sink", exit_beats=1)
    p = silhouette(medio, 16, 16, C_L3, step=48, seed=5, layer=B4, z=-6)
    kelp_wall(medio, p, 7, (60, 150), C_L3, C_L4, 64, 81, layer=B4, z=-7)
    # ancla con cadena
    x = medio.bx(980)
    kw = {"layer": B4, "z": -3, **medio.plane().kw()}
    with whole():
        ring(x, 172, 13, C_L4, oid=1836, **kw)
        rect(x - 6, 40, x + 6, 160, C_L4, **kw)
        rect(x - 34, 138, x + 34, 148, C_L4, **kw)
        line(spline([(x - 58, 74), (x - 40, 44), (x, 32), (x + 40, 44), (x + 58, 74)], 3, False), C_L4, w=13, **kw)
        for d in (-1, 1):
            tri3((x + d * 70, 66), (x + d * 46, 70), (x + d * 62, 98), C_L4, **kw)
        for i in range(12):
            ring(x + 10 + i * 13, 188 + i * 12, 7, C_L4, oid=1836, **kw)
    fijo = Layer("peces del barco", 64, 81, enter="cut", exit="cut")
    a = L.new_group()
    school(fijo.bx(930), 210, 10, 100, C_LIFE, C_LIFED, flip=True, layer=B3, z=2, **fijo.plane(a).kw())
    swim(fijo, a, 66, -1250, -30, 13)
    plankton(fijo, 64, 81, n=24, ch=C_WARM, d=(2, 4))
    bubbles(medio, [(520, 20), (1250, 20)], 65, 80)
    ground_detail(64.5, 80, "sand")


def scene_bodega():
    """80-96: dentro del casco. Costillas curvas, ojos de buey con luz, faroles que se mecen."""
    pared = Layer("casco por dentro", 80, 96, mod=.8, enter="wave", enter_beats=2.2, order="center", exit="sink", exit_beats=1.2)
    a, b = pared.span()
    kw = pared.plane().kw()
    for i, y in enumerate(range(-60, 350, 34)):
        rect(pared.bx(a), y, pared.bx(b), y + 32, C_L2 if i % 2 else C_L3, layer=B5, z=-12, **kw)
        for q in range(4):
            x = pared.bx(rng.uniform(a, b))
            rect(x, y, x + 2.2, y + 32, C_L4, layer=B5, z=-11, **kw, **HD)
    x, i = a + 70, 0
    while x < b:
        xx = pared.bx(x)
        with whole():
            poly(spline([(xx - 14, 340), (xx + 6, 250), (xx + 14, 150), (xx + 4, 50), (xx - 22, -40), (xx + 6, -40), (xx + 32, 46), (xx + 42, 150), (xx + 34, 250), (xx + 14, 340)], 2),
                 C_L4, layer=B5, z=-9, **kw)
            if i % 2 == 0:                                       # ojo de buey: entra la luz de afuera
                px, py = xx + 118, 166
                disc(px, py, 27, C_LIFEL, layer=B5, z=-8, **kw)
                ring(px, py, 33, C_ROCKM, layer=B5, z=-7, **kw)
                poly([(px - 24, py + 10), (px + 24, py - 10), (px - 62, -8), (px - 158, -8)], C_RAY, layer=B4, z=3, grow=0, **kw)
                poly([(px - 14, py + 4), (px + 14, py - 6), (px - 84, -8), (px - 134, -8)], C_RAY, layer=B4, z=3, grow=0, **kw)
        x += 236
        i += 1
    for j, rel in enumerate((200, 640, 1080, 1420)):         # faroles colgados
        g = L.new_group()
        k = pared.plane(g).kw()
        px = pared.bx(rel)
        with whole(top=True):
            rect(px - 1.2, 236, px + 1.2, 470, C_ROCKB, layer=B4, z=0, **pared.plane().kw())
            lantern(px, 226, layer=B4, z=2, **k)
        scene_loop(lambda q, g=g, j=j: bob(g, 0, 1.1, dx=9 if j % 2 else -9, kick_x=q), 80, 96)
    piso = Layer("cosas flotando", 80, 96, mod=.62, enter="wave", enter_beats=3, order="mix", ease=BACK_OUT, exit="sink", exit_beats=1)
    for j, rel in enumerate((330, 900, 1500, 2050)):
        g = L.new_group()
        k = {"layer": B3, "z": -2, **piso.plane(g).kw()}
        px, py = piso.bx(rel), (96, 60, 120, 78)[j]
        with whole():
            if j % 2 == 0:
                barrel(px, py, 40, 46, C_L4, C_L3, C_L3, **k)
            else:                                                # cofre con brillo adentro
                rect(px - 34, py, px + 34, py + 26, C_L4, **k)
                poly([(px - 34, py + 30), (px + 34, py + 30), (px + 24, py + 58), (px - 24, py + 58)], C_L4, **k)
                rect(px - 30, py + 25, px + 30, py + 31, C_WARM, **k)
                glow(px, py + 30, 130, 90, C_WARMG, **{**k, "z": -1})
        scene_loop(lambda q, g=g, j=j: bob(g, 13, 1.4 + .2 * j, kick_x=q), 80, 96)
    fijo = Layer("polvo", 80, 96, enter="cut", exit="cut")
    plankton(fijo, 80, 96, n=20, ch=C_WARM, d=(2, 4))


# ============================== 96-128: jardín de medusas y el pulpo ==============================
def scene_medusas():
    flash(96, .3, 1.0)
    fijo = Layer("medusas lejanas", 96, 128, enter="wave", enter_beats=5, order="mix", ease=SINE_OUT, exit="lift", exit_beats=3)
    # la medusa gigante respira con la música
    big, bt = L.new_group(), L.new_group()
    x, y = fijo.bx(520), 268
    kw = fijo.plane(big).kw()
    with whole():
        glow(x, y - 80, 640, 520, C_LIFE2G, layer=B5, z=-20, **kw)
        dome(x, y - 112, 300, 130, C_L1, layer=B5, z=-16, **kw)
        for i in range(9):
            oval(x - 150 + 300 * (i + .5) / 9, y - 112, 36, 24, C_L1, layer=B5, z=-16, **kw)
        oval(x - 66, y - 46, 60, 24, C_L1G, rot=-24, layer=B5, z=-15, **kw)
        oval(x - 24, y - 26, 20, 11, C_L1G, rot=-10, layer=B5, z=-15, **kw)
        rim = [(x + 150 * math.cos(math.radians(a)), y - 112 + 130 * math.sin(math.radians(a))) for a in range(0, 73, 9)]
        core = [(x - 8 + 112 * math.cos(math.radians(a)), y - 112 + 126 * math.sin(math.radians(a))) for a in range(70, -1, -10)]
        poly(rim + core, C_L2, layer=B5, z=-15, grow=.6, **kw)      # sombra que sigue la curva de la campana
        tentacles(x, y - 116, 250, 270, 9, C_L1, thick=5, sway=26, layer=B5, z=-17, **fijo.plane(big, bt).kw())
    scene_loop(lambda q: bob(big, 26, mus(4), kick_x=q), 96, 127)
    scene_loop(lambda q: bob(bt, -14, mus(2), kick_x=q), 96, 127)
    move_at(big, at(106, 176.5), -900, 60, 7, EASE_IN)                   # se va antes de que llegue el pulpo
    for i, (rel, yy, w, ch) in enumerate(((90, 170, 74, C_L1), (250, 300, 50, C_L1), (720, 130, 92, C_L1), (160, 90, 40, C_L2))):
        g, gt = L.new_group(), L.new_group()
        with whole():
            jelly(fijo.bx(rel), yy, w, ch, C_LIFE2G if i % 2 else C_LIFEG, C_TOPS, tent=w * 1.1, layer=B5, z=-19, **fijo.plane(g).kw())
        scene_loop(lambda q, g=g, i=i: bob(g, 18 + 5 * i, 1.4 + .35 * i, kick_x=q), 96, 128)
    plankton(fijo, 96, 129, n=44, ch=C_LIFE, d=(2, 5), groups=4)
    suelo = Layer("jardín", 96, 128, mod=.8, enter="wave", enter_beats=4, order="center", ease=BACK_OUT, exit="lift", exit_beats=2.5)
    p = silhouette(suelo, 34, 24, C_L2, step=50, seed=31, layer=B5, z=-9)
    a, b = suelo.span()
    for i in range(12):                                      # tallos con punta que brilla
        x = a + (b - a) * (i + rng.uniform(.2, .8)) / 12
        y0, h = height(p, x), rng.uniform(40, 110)
        xx = suelo.bx(x)
        with whole():
            line(spline([(xx, y0 - 8), (xx + 10, y0 + h * .5), (xx - 4, y0 + h)], 3, False), C_L2, w=6, layer=B5, z=-10, **suelo.plane().kw())
            dot(xx - 4, y0 + h + 4, 13, C_LIFE if i % 3 else C_LIFE2, layer=B5, z=-8, **suelo.plane().kw())
            glow(xx - 4, y0 + h + 4, 70, 70, C_LIFEG if i % 3 else C_LIFE2G, layer=B5, z=-7, **suelo.plane().kw())
    ground_detail(97, 128, "rock")


OCT_ARMS = [                       # recorrido de cada brazo desde el centro del pulpo (y es altura en pantalla) y grosor
    ([(-50, 146), (-146, 128), (-246, 146), (-330, 200), (-394, 226), (-446, 200), (-446, 162), (-414, 152), (-398, 174)], 50, -38),
    ([(-46, 132), (-132, 88), (-226, 72), (-316, 96), (-378, 92), (-408, 62), (-392, 38), (-366, 48)], 46, -36),
    ([(-32, 122), (-78, 66), (-150, 30), (-232, 28), (-286, 48), (-300, 78), (-276, 92), (-258, 76)], 44, -26),
    ([(-12, 118), (-26, 66), (-66, 20), (-104, -26)], 42, -24),
    ([(50, 146), (122, 132), (178, 160), (212, 214), (198, 262), (164, 266), (154, 240), (172, 228)], 50, -38),
    ([(46, 132), (112, 90), (182, 78), (236, 104), (282, 96)], 46, -36),
    ([(32, 122), (76, 64), (138, 28), (196, 30), (222, 56), (206, 80), (184, 70)], 44, -26),
    ([(12, 118), (30, 62), (66, 18), (98, -26)], 42, -24),
]


def octo_arm(lay, cx, pts, w0, z, base, gs, w1=7.0):
    """Brazo de pulpo: cuerpo que se afina, lomo con luz, panza con ventosas. gs: grupos de sus tramos móviles."""
    c = spline(pts, 8, False)
    cum = [0.0]
    for a, b in zip(c, c[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    ln = cum[-1]
    n = max(8, round(ln / 23))
    q, i = [], 0
    for j in range(n + 1):                                   # puntos parejos a lo largo del brazo
        t = ln * j / n
        while i < len(c) - 2 and cum[i + 1] < t:
            i += 1
        f = (t - cum[i]) / max(1e-6, cum[i + 1] - cum[i])
        q.append((lay.bx(cx + c[i][0] + (c[i + 1][0] - c[i][0]) * f), c[i][1] + (c[i + 1][1] - c[i][1]) * f))
    nor = []
    for j in range(n + 1):
        a, b = q[max(0, j - 1)], q[min(n, j + 1)]
        d = math.dist(a, b) or 1
        nor.append((-(b[1] - a[1]) / d, (b[0] - a[0]) / d))
    up = 1 if pts[1][0] > pts[0][0] else -1                  # el lomo va hacia arriba, las ventosas hacia abajo
    wd = [w1 + (w0 - w1) * (1 - j / n) ** .85 for j in range(n + 1)]

    def at(j, s_):
        return q[j][0] + nor[j][0] * wd[j] * s_ * up, q[j][1] + nor[j][1] * wd[j] * s_ * up
    for j in range(n):
        g = [None, *gs][min(len(gs), int((len(gs) + 1) * j / n))]
        kw = {"layer": B5, **lay.plane(*base, *([g] if g else [])).kw()}
        poly([at(j, .5), at(j + 1, .5), at(j + 1, -.5), at(j, -.5)], C_OCT, z=z, **kw)
        oval(*q[j + 1], wd[j + 1] * 1.02, wd[j + 1] * 1.02, C_OCT, z=z, **kw)
        poly([at(j, .44), at(j + 1, .44), at(j + 1, .2), at(j, .2)], C_OCTL, z=z + 1, grow=.8, **kw)
        poly([at(j, -.2), at(j + 1, -.2), at(j + 1, -.5), at(j, -.5)], C_OCTD, z=z + 1, grow=.8, **kw)
        r = wd[j] * .36
        if r > 3:
            for s_ in ((-.36,) if j % 2 else (-.2,)):
                oval(*at(j, s_), r, r * .9, C_OCTS, z=z + 2, **kw)
                if r > 6:
                    oval(*at(j, s_), r * .5, r * .45, C_OCTD, z=z + 3, **kw, **HD)


def scene_pulpo():
    """112-128: los tentáculos del recorrido son de alguien. Se asoma, te mira, sale entero y al final huye en su tinta."""
    lay = Layer("pulpo", at(111.5, 190), at(130.5, 226), enter="cut", exit="cut")
    CX = 486
    g, head, lid, pup = (L.new_group() for _ in range(4))
    wave = [[L.new_group() for _ in range(6)] for _ in range(2)]
    x = lay.bx(CX)

    def kw(*gs, z=0):
        return {"layer": B5, "z": z, **lay.plane(g, *gs).kw()}
    # brazos: cada uno termina de estirarse por su cuenta
    for i, (pts, w0, z) in enumerate(OCT_ARMS):
        ga = L.new_group()
        i0 = len(L.objects)
        octo_arm(lay, CX, pts, w0, z, (g, ga), wave[i % 2])
        sg = -1 if pts[-1][0] < 0 else 1
        dx, dy = -sg * 34, -46 - 14 * (i % 3)
        for o in L.objects[i0:]:
            o[2], o[3] = round(o[2] + dx, 2), round(o[3] + dy, 2)
        kk = at(116.0 + .5 * ((i * 3) % 8) / 2, 197.4 + .5 * ((i * 3) % 8))
        move_at(ga, kk, -dx, 0, 1.6, SINE_OUT)
        move_at(ga, kk, 0, -dy, 1.6, BACK_OUT)
    for w_, gs in enumerate(wave):                           # la onda corre de la raíz a la punta
        for q, gg in enumerate(gs):
            sg = 1 if w_ else -1
            scene_loop(lambda a, gg=gg, q=q, sg=sg: bob(gg, sg * (1.4, 3.2, 5.2, 7.4, 9.8, 12.4)[q], mus(2), dx=(.5, 1.1, 1.8, 2.6, 3.5, 4.5)[q], delay=sec(.09) * q, kick_x=a), at(112, 191), at(127.5, 223))

    def P(pts):
        return [(x + a, b) for a, b in pts]
    # membrana entre los brazos
    poly(spline(P([(-60, 152), (-104, 134), (-112, 116), (-90, 104), (-70, 84), (-48, 84), (-24, 66), (0, 60), (24, 66), (48, 84), (70, 84), (90, 104), (112, 116), (104, 134), (60, 152)]), 4), C_OCTD,
         **kw(z=-30))
    # manto: bulbo con arrugas, luz de un lado y sombra del otro
    mantle = [(-52, 122), (-84, 136), (-100, 164), (-92, 190), (-104, 214), (-116, 246), (-104, 282), (-68, 308), (-10, 320), (50, 312), (94, 286), (112, 248), (102, 214), (92, 190),
              (100, 164), (84, 136), (52, 122), (0, 112)]
    poly(spline(P(mantle), 3), C_OCT, **kw(head, z=-22))
    poly(spline(P([(40, 312), (92, 287), (112, 248), (102, 214), (92, 190), (100, 164), (84, 136), (52, 122), (80, 146), (88, 172), (86, 204), (92, 236), (76, 274)]), 3), C_OCTD, **kw(head, z=-21))
    poly(spline(P([(-104, 244), (-94, 276), (-62, 298), (-14, 309), (-34, 290), (-66, 272), (-82, 238), (-90, 216)]), 3), C_OCTL, **kw(head, z=-21))
    for dx, dy, r in ((-40, 268, 22), (-8, 284, 14), (22, 262, 26), (-62, 240, 12), (-16, 244, 17), (48, 288, 12), (60, 252, 13), (4, 236, 9), (0, 196, 7)):
        oval(x + dx, dy, r, r * .8, C_OCTD if dx < 30 else C_OCTX, rot=dx * .4, **kw(head, z=-20))
        oval(x + dx - r * .14, dy + r * .14, r * .5, r * .34, C_OCTL if dx < 30 else C_OCT, rot=dx * .4, **kw(head, z=-19))
    for d in (-1, 1):
        ex, ey = x + d * 52, 172
        disc(ex, ey - 3, 36, C_OCTL, parts=(2, 3), **kw(head, z=-18))      # bulto del ojo: luz solo en el borde de abajo
        disc(ex, ey - 1, 33, C_OCT, **kw(head, z=-17))
        disc(ex, ey, 24.5, C_OCTX, **kw(head, z=-16))
        disc(ex, ey, 21, C_WARM, **kw(head, z=-15))
        disc(ex, ey, 15, C_WARML, **kw(head, z=-14))
        rect(ex - 11, ey - 4.5, ex + 11, ey + 4.5, C_INK, **kw(head, pup, z=-13))    # pupila acostada, como la de un pulpo de verdad
        for e in (-11, 11):
            oval(ex + e, ey, 10, 11, C_INK, **kw(head, pup, z=-13))
        oval(ex - 6, ey + 9, 7, 6, C_WHITE, **kw(head, z=-12))
        # párpado del color de la piel: en reposo tapa el borde de arriba con gesto de pocos amigos
        lo, hi = (9, 20) if d < 0 else (20, 9)
        poly([(ex - 27, ey + 64), (ex + 27, ey + 64), (ex + 27, ey + lo), (ex, ey + 12), (ex - 27, ey + hi)], C_OCT, **kw(head, lid, z=-11))
        line([(ex - 26, ey + hi), (ex, ey + 12), (ex + 26, ey + lo)], C_OCTX, w=3.6, **kw(head, lid, z=-10))
        line(spline(P([(d * 52 - 30, 196), (d * 52 - 14, 207), (d * 52 + 6, 209), (d * 52 + 28, 200)]), 3, False), C_OCTD, w=2.6, **kw(head, z=-9))    # arruga
    with_glow = L.new_group()
    for d in (-1, 1):
        glow(x + d * 52, 172, 170, 130, C_WARMG, **kw(head, with_glow, z=-8))
    alpha(with_glow, 0, 0, x=P0)
    # --- actuación ---
    for o in L.objects:
        gs = o.get(57, ())
        if g in gs and o.get(36) != 1:
            o[3] = round(o[3] - 430, 2)
        if lid in gs and o.get(36) != 1:
            o[3] = round(o[3] - 32, 2)                       # empieza con los ojos cerrados
    move_at(g, at(111.8, 190.5), 0, 235, 3.0 if SONG == "close" else 1.8, BACK_OUT)                 # primero solo la coronilla
    move_at(g, at(116, 197.4), 0, 195, 1.8, BACK_OUT)                   # y de pronto sale entero
    abre = at(118, 201.4)
    move_at(lid, abre, 0, 32, .35, BACK_OUT)                  # abre los ojos con la frase
    alpha(with_glow, 1, .2, x=X(abre + .05))
    shake(2.5, .3, X(abre))
    for k, dx, dy in ((at(118.7, 203), -7, -2), (at(121.0, 206), 12, 0), (at(122.5, 211.4), -12, 3), (at(124.6, 215.4), 7, -1)):    # te sigue con la mirada
        move_at(pup, k, dx, dy, .4, SINE_OUT)
    for k in (at(120.5, 205), at(124, 217.4), at(124.5, 218.4)):                            # parpadea
        move_at(lid, k, 0, -32, .16, EASE_IN)
        move_at(lid, k + .2, 0, 32, .22, SINE_OUT)
    ac = L.new_group()
    put(1764, x, 190 - 430, C_HIDE, sx=.2, sy=.2, layer=B5, z=-59, **lay.plane(g, ac).kw())
    scene_loop(lambda a: pingpong(mus(1), lambda q: scale(head, ac, 1.045, mus(1), group=q, easing=SINE_IN_OUT),
                                  lambda q: scale(head, ac, 1 / 1.045, mus(1), group=q, easing=SINE_IN_OUT), kick_x=a), at(112, 191), at(126, 219))
    # se encoge, dispara y deja su tinta
    huye = at(127.0, 221.0)
    move_at(lid, huye - 1.0, 0, -14, .3)
    move_at(g, huye - 1.0, 0, -44, 1.0, SINE_IN_OUT)
    move_at(g, huye, 60, 620, 1.3, EASE_IN)
    for i in range(7):
        gi, gc = L.new_group(), L.new_group()
        a = i * .9
        ix, iy = x + 92 * math.cos(a) * (.4 + .1 * i), 150 + 60 * math.sin(a)
        k_ = {"layer": B5, **lay.plane(gi).kw()}
        for q in range(3):
            oval(ix + 26 * math.cos(q * 2.1 + i), iy + 18 * math.sin(q * 2.1 + i), 78 - 10 * q, 62 - 6 * q, C_INKC, z=-6, **k_)
        put(1764, ix, iy, C_HIDE, sx=.2, sy=.2, layer=B5, z=-59, **lay.plane(gc).kw())
        for o in L.objects:
            if gi in o.get(57, ()) and o.get(36) != 1:
                o[2], o[3] = round(ix + (o[2] - ix) * .1, 3), round(iy + (o[3] - iy) * .1, 3)
                o[128], o[129] = round(o[128] * .1, 4), round(o[129] * .1, 4)
        alpha(gi, 0, 0, x=P0)
        alpha(gi, 1, .02, x=X(huye + (.15 + .06 * i)))
        scale(gi, gc, 14, .55, x=X(huye + (.15 + .06 * i)), easing=EXPO_OUT)
        move(gi, 50 * math.cos(a), 30 * math.sin(a) - 20, 1.3, x=X(huye + (.2 + .06 * i)), easing=SINE_OUT)
        alpha(gi, 0, .8, x=X(huye + (1.3 + .1 * i)))


# ============================== 128-160: la fosa ==============================
def canyon(lay, ch, base, amp, seed, z, top=True, step=54):
    silhouette(lay, base, amp, ch, step=step, seed=seed, z=z)
    if top:
        a, b = lay.span()
        pts = ridge_noise(a, b + SPARE, 330 - base * .35, amp * .9, step, seed + 9)
        with whole(top=True, ground=True):
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                hi = max(ya, yb)
                rect(lay.bx(xa) - .3, hi, lay.bx(xb) + .3, 520, ch, layer=B5, z=z, **lay.plane().kw())
                tri(lay.bx(xa) - .3, min(ya, yb), lay.bx(xb) + .3, hi + .3, "tr" if yb < ya else "tl", ch, layer=B5, z=z, **lay.plane().kw())


def vent_plume(lay, rel, y, s, k0, k1, i):
    """Chimenea con humo que sale a bocanadas."""
    x = lay.bx(rel)
    kw = lay.plane().kw()
    poly([(x - 40 * s, -60), (x + 40 * s, -60), (x + 15 * s, y), (x - 15 * s, y)], C_L4, layer=B4, z=-5, **kw)
    rect(x - 15 * s, y - 5, x + 15 * s, y, C_WARM, layer=B4, z=-4, **kw)
    glow(x, y, 170 * s, 130 * s, C_WARMG, layer=B4, z=-3, **kw)
    for j in range(2):
        g = L.new_group()
        for dx, dy, r in ((0, 14, 26), (9, 34, 34), (-8, 56, 40)):
            oval(x + dx * s, y + dy * s, r * s, r * .85 * s, C_L3, layer=B4, z=-6, **lay.plane(g).kw())
        scene_loop(lambda q, g=g, j=j: rise_fade(g, 150 * s, 2.4, delay=1.2 * j + .3 * i, kick_x=q, dx=22), k0, k1)


def scene_fosa():
    lejos = Layer("cañón lejano", 128, 160, mod=.93, enter="wave", enter_beats=4, order="out", exit="cut")
    canyon(lejos, C_L1, 120, 56, 2, -14)
    # costillar de una ballena de hace mucho
    x, y = lejos.bx(840), 108
    kw = {"layer": B5, "z": -12, **lejos.plane().kw()}
    with whole():
        line(spline([(x - 250, y + 6), (x - 100, y + 66), (x + 70, y + 74), (x + 200, y + 40)], 4, False), C_L2, w=14, **kw)
        for i in range(9):
            px = x - 190 + i * 40
            py = y + 30 + 42 * math.sin((i + 1) / 10 * math.pi)
            h = 60 + 66 * math.sin((i + 1.5) / 11 * math.pi)
            line(spline([(px, py), (px + 26, py - h * .4), (px + 14, py - h)], 3, False), C_L2, w=8, **kw)
        poly(spline([(x + 190, y + 58), (x + 260, y + 70), (x + 350, y + 26), (x + 372, y - 4), (x + 280, y - 2), (x + 200, y + 14)], 2), C_L2, **kw)
        oval(x + 236, y + 38, 22, 18, C_L1, **{**kw, "z": -11})
    medio = Layer("cañón", 128, 160, mod=.8, enter="wave", enter_beats=3.4, order="right", ease=BACK_OUT, exit="cut")
    canyon(medio, C_L3, 50, 38, 6, -7, top=False)
    for i, (rel, y, s) in enumerate(((330, 84, .9), (960, 118, 1.15), (1560, 90, .8), (2250, 120, 1.1))):
        with whole():
            vent_plume(medio, rel, y, s, 128, 160, i)
    fijo = Layer("chispas", 128, 160, enter="cut", exit="cut")
    plankton(fijo, 128, 160, n=26, ch=C_WARM, d=(2, 5), groups=3)
    # chorros que levantan las rocas
    for k, x in ((131.75, X(132)), (135.3, X(135.35))) if SONG == "close" else [
            (at(0, s["geyser"]), (s["x0"] + s["x1"]) / 2) for s in CTX["c"].structs if s.get("geyser")]:
        for j in range(4):
            g = L.new_group()
            for _ in range(5):
                bubble(x + rng.uniform(-60, 70), rng.uniform(-6, 26), rng.uniform(6, 17), C_BUB, layer=B1, z=-2, groups=[g])
            alpha(g, 0, 0, x=P0)
            alpha(g, 1, .03, x=X(k + .1 * j))
            move(g, rng.uniform(-14, 14), rng.uniform(120, 230), .7, x=X(k + .1 * j), easing=SINE_OUT)
            alpha(g, 0, .5, x=X(k + .55 + .1 * j))
    ground_detail(128.5, 160, "rock")
    # la lucecita: alguien te sigue desde la oscuridad
    luz = Layer("lucecita", 148, 160, enter="cut", exit="cut")
    g = L.new_group()
    glow(luz.bx(690), 236, 60, 60, C_LURE, layer=B4, z=5, **luz.plane(g).kw())
    dot(luz.bx(690), 236, 7, C_WHITE, layer=B4, z=6, **luz.plane(g).kw())
    alpha(g, 0, 0, x=P0)
    alpha(g, 1, sec(3), x=X(148.5))
    move_at(g, 149, -260, 34, 9)
    fade("dark", 158.6, .45, 1.0)                            # se oscurece, pero siempre ves por dónde vas
    fade("dark", 160.05, 0, .5)


# ============================== 160-192: el cazador ==============================
def scene_cazador():
    lejos = Layer("garganta", 160, 191, mod=.88, enter="wave", enter_beats=1.6, order="center", exit="sink", exit_beats=1.3)
    canyon(lejos, C_L1, 96, 50, 14, -14, step=60)
    # el pez abisal: medio cuerpo fuera de la pantalla, mandíbula que abre y cierra con el beat
    lay = Layer("cazador", 160, 193.5, enter="cut", exit="cut")
    body, jaw, lure = L.new_group(), L.new_group(), L.new_group()
    ox = -40
    kb, kj = {"layer": B2, **lay.plane(body).kw()}, {"layer": B2, **lay.plane(body, jaw).kw()}

    def P(pts):
        return [(lay.bx(ox + a), 150 + b) for a, b in pts]
    poly(spline(P([(-230, 190), (-60, 176), (60, 140), (140, 84), (186, 34), (176, 14), (90, 8), (10, -8), (-60, -40), (-230, -60)]), 3), C_FISH, z=-6, **kb)
    poly(spline(P([(-230, -30), (-40, -20), (30, -40), (120, -62), (190, -58), (204, -78), (150, -116), (40, -152), (-90, -170), (-230, -176)]), 3), C_FISH, z=-6, **kj)
    poly(P([(-60, 4), (20, 2), (120, 8), (170, 18), (130, -50), (30, -44), (-40, -28)]), C_MOUTH, z=-8, **kb)
    line(spline(P([(-230, 188), (-60, 174), (60, 138), (140, 82), (184, 34)]), 4, False), C_FISHR, w=3.4, z=-5, **kb)
    line(spline(P([(-40, -22), (30, -42), (120, -64), (188, -60)]), 4, False), C_FISHR, w=3, z=-5, **kj)
    for i in range(3):                                       # espinas del lomo
        px, py = P([(-150 + i * 62, 184 - i * 6)])[0]
        poly([(px - 24, py - 8), (px + 24, py - 12), (px - 22, py + 44 - 8 * i)], C_FISH, z=-7, **kb)
    for i in range(8):                                       # dientes de arriba y de abajo, desiguales
        t = i / 7
        bx, by = -10 + 178 * t, 2 + 14 * t * t
        h = (34, 24, 46, 30, 52, 28, 38, 24)[i]
        tri3(P([(bx - 7, by + 4)])[0], P([(bx + 8, by + 4)])[0], P([(bx + 6, by - h)])[0], C_HAZ, z=-5, **kb)
        bx2, by2 = 6 + 184 * t, -36 - 24 * t
        h2 = (22, 40, 26, 46, 28, 50, 30, 36)[i]
        tri3(P([(bx2 - 7, by2 - 6)])[0], P([(bx2 + 8, by2 - 6)])[0], P([(bx2 + 7, by2 + h2)])[0], C_HAZL, z=-7, **kj)
    ex, ey = P([(66, 96)])[0]
    glow(ex, ey, 150, 150, C_LUREG, z=-4, **kb)
    oval(ex, ey, 44, 40, C_LURE2, z=-3, **kb)
    oval(ex + 5, ey, 11, 31, C_INK, z=-2, **kb)
    poly(P([(34, 124), (100, 118), (98, 108), (36, 106)]), C_FISH, z=-1, **kb)    # ceño
    for dx, dy, r in ((-60, 120, 22), (-10, 60, 16), (-110, 60, 26), (-50, 34, 12), (10, 128, 12)):
        px, py = P([(dx, dy)])[0]
        oval(px, py, r, r * .7, C_FISHD, z=-4, **kb)
    # antena con la luz
    line(spline(P([(20, 140), (70, 206), (170, 214), (246, 168)]), 5, False), C_FISH, w=5, z=-5, **{"layer": B2, **lay.plane(body, lure).kw()})
    lx, ly = P([(248, 158)])[0]
    kl = {"layer": B2, **lay.plane(body, lure).kw()}
    glow(lx, ly, 260, 260, C_LUREG, z=-4, **kl)
    dot(lx, ly, 24, C_LURE2, z=-3, **kl)
    dot(lx, ly, 13, C_WHITE, z=-2, **kl)
    move(body, -300, 0, 0, x=P0)
    move_at(body, 160.1, 250, 0, 3)                          # entra
    move_at(body, 176, 56, 0, 2)                             # acelera: casi te alcanza
    ult = at(191.2, 289.3)                                    # último mordisco... falla
    move_at(body, ult - .6, 70, 0, .8, EASE_IN)
    move_at(body, ult + .3, -520, -60, 2, EASE_IN)
    scene_loop(lambda q: bob(body, 14, mus(2), kick_x=q), 163, 190)
    scene_loop(lambda q: bob(lure, -16, mus(1.5), dx=10, kick_x=q), 160.5, 191)
    for k in (list(range(162, 176, 2)) + list(range(177, 190)) if SONG == "close" else      # muerde en cada golpe del bombo
              [at(0, q) for q in (*range(262, 274, 2), *range(276, 284, 2), *range(284, 289))]):
        move(jaw, 0, 52, .1, x=X(k - .22), easing=EASE_IN)
        move(jaw, 0, -52, .24, x=X(k + .08), easing=SINE_OUT)
    move(jaw, 0, 60, .1, x=X(ult), easing=EASE_IN)
    for k, st, d in ((160.1, 4, .5), (176, 5, .5), (ult + .2, 6, .35)):
        shake(st, d, X(k))
    # el agua pasa volando
    for i in range(4):
        g = L.new_group()
        for _ in range(5):
            y, w = rng.uniform(12, 300), rng.uniform(50, 130)
            xx = lay.bx(860 + rng.uniform(0, 300))
            seg(xx, y, xx + w, y, C_BUB, thick=.35, layer=B2, z=-9, **lay.plane(g).kw(), **HD)
        scene_loop(lambda q, g=g, i=i: flow(g, -1500, 0, .95, delay=.24 * i, kick_x=q), 160.5, 192)


# ============================== 192-224: ballenas, y el ojo ==============================
def scene_ballenas():
    fijo = Layer("rayos de luna", 192.5, 221, enter="cut", exit="cut")
    rays(fijo, 193, 219, ((200, 150, -110), (430, 210, -150), (690, 130, -120)))
    lejos = Layer("montes", 192.5, 221.5, mod=.93, enter="wave", enter_beats=4, order="center", exit="sink", exit_beats=2)
    silhouette(lejos, 86, 40, C_L1, step=58, seed=41, z=-14)
    medio = Layer("montes cercanos", 192.5, 221.5, mod=.8, enter="wave", enter_beats=4, order="left", ease=BACK_OUT, exit="sink", exit_beats=2)
    p = silhouette(medio, 28, 22, C_L2, step=50, seed=45, layer=B5, z=-8)
    kelp_wall(medio, p, 5, (60, 130), C_L2, C_L3, 193, 221, layer=B5, z=-9)
    # la familia: tres ballenas a lo lejos, cada una a su paso
    for i, (rel, y, s, dx, k, dur) in enumerate(((860, 250, .62, -700, 195, 24), (1010, 196, .4, -640, 197, 22), (-300, 292, .8, 900, 204, 17))):
        g, t = L.new_group(), L.new_group()
        whale(fijo.bx(rel), y, s, C_L1, C_TOPS, C_L2, flip=dx < 0, tail=t, fin=t, detail=False, layer=B5, z=-6, **fijo.plane(g).kw())
        swim(fijo, g, k, dx, 26 if i % 2 else -14, dur)
        alpha(g, 0, sec(1.6), x=X(217.6))
        scene_loop(lambda q, t=t, i=i: bob(t, 11, 1.2 + .15 * i, kick_x=q), 194, 221)
    plankton(fijo, 193, 220, n=34, ch=C_LIFE, d=(2, 4), groups=4)
    bubbles(medio, [(420, 20), (980, 20), (1500, 20)], 194, 219)
    # la almeja del camino de abajo
    x = X(205.75) if SONG == "close" else next(i["x"] for i in CTX["c"].world.items if i.get("event") == "perla") - 4
    kw = {"layer": B2, "z": 1}
    dome(x + 34, 0, 86, 26, C_ROCKM, **kw)
    poly(spline([(x - 8, 6), (x - 6, 34), (x + 22, 58), (x + 58, 60), (x + 78, 36), (x + 76, 10)], 2), C_ROCKD, **{**kw, "z": 0})
    for d in (-.6, -.2, .2, .6):
        seg(x + 35 + d * 16, 10, x + 35 + d * 52, 50, C_ROCKM, thick=1.1, layer=B2, z=1)
    ground_detail(193, 223, "sand")


def scene_ojo():
    """219-224: casi silencio. Algo enorme abre un ojo en la oscuridad y te mira pasar."""
    lay = Layer("el ojo", at(219, 312.5), 224, enter="cut", exit="cut")
    all_, up, dn, iris = (L.new_group() for _ in range(4))
    x, y = lay.bx(430), 160
    kw = {"layer": B5, **lay.plane(all_).kw()}
    glow(x, y, 720, 460, C_LUREG, z=-9, **kw)
    ell(x, y, 320, 148, C_EYE, z=-8, **kw)
    ki = {"layer": B5, **lay.plane(all_, iris).kw()}
    disc(x, y, 74, C_IRIS, z=-7, **ki)
    disc(x, y, 58, C_IRIS2, z=-6, **ki)
    for i in range(18):
        a = 2 * math.pi * i / 18
        seg(x + 40 * math.cos(a), y + 40 * math.sin(a), x + 70 * math.cos(a), y + 70 * math.sin(a), C_IRIS, thick=.9, z=-5, **ki)
    ell(x, y, 40, 104, C_INK, z=-4, **ki)
    ell(x - 28, y + 34, 30, 20, C_WHITE, z=-3, **ki)
    for g, d in ((up, 1), (dn, -1)):                         # párpados del color de la oscuridad
        k_ = {"layer": B5, **lay.plane(all_, g).kw()}
        n = 12
        edge = [(x - 200 + 400 * i / n, y - d * 6 + d * 22 * math.cos((i / n - .5) * math.pi)) for i in range(n + 1)]
        for a, b in zip(edge, edge[1:]):
            poly([(a[0], y + d * 190), (b[0], y + d * 190), b, a], C_LID, z=-2, grow=.4 if SONG == "close" else 1.6, **k_)
        line(edge, C_L1, w=4, z=-1, **k_)
    alpha(all_, 0, 0, x=P0)
    abre, cierra = at(220.3, 314.5), at(223.25, 318.8)        # con la segunda canción se abre en la última nota y todo se calla
    alpha(all_, 1, sec(.8 if SONG == "close" else .25), x=X(abre - (1.0 if SONG == "close" else .3)))
    move_at(up, abre, 0, 76, .8, SINE_OUT)
    move_at(dn, abre, 0, -66, .8, SINE_OUT)
    move_at(iris, at(221.3, 316), -52, 0, .35, SINE_IN_OUT)    # te busca
    move_at(iris, at(222.2, 317.4), 66, -4, .4, SINE_IN_OUT)
    move_at(up, cierra, 0, -76, .35, EASE_IN)
    move_at(dn, cierra, 0, 66, .35, EASE_IN)
    alpha(all_, 0, .08, x=X(cierra + .5))


# ============================== 224-256: la caverna de cristal ==============================
def sparkle(x, y, r, ch, **kw):
    for a, b in ((r, r * .16), (r * .16, r)):
        poly([(x - a, y), (x, y + b), (x + a, y), (x, y - b)], ch, grow=.2, **kw)


def scene_cristal():
    flash(224, .5, 1.4)
    shake(4, .35, X(224))
    lejos = Layer("cristales gigantes", 224, 256, mod=.92, enter="wave", enter_beats=2.4, order="mix", ease=BACK_OUT, exit="sink", exit_beats=2)
    a, b = lejos.span()
    lit = [L.new_group() for _ in range(3)]
    x, i = a, 0
    while x < b:                                             # racimos enormes que salen de esquinas distintas
        up = i % 2 == 0
        y = -110 if up else 430
        with whole(top=not up):
            for j in range(3):
                h, w, lean = rng.uniform(210, 360), rng.uniform(48, 86), rng.uniform(-.32, .32)
                crystal(lejos.bx(x + j * 58), y, h * (1 - .22 * abs(j - 1)), w, C_L1, C_L1G, C_L2, lean=lean + (j - 1) * .16, up=up, layer=B5, z=-14 + (j == 1),
                        **lejos.plane().kw())
            gx, gy = x + 58, y + (190 if up else -190)
            glow(lejos.bx(gx), gy, 230, 230, C_LIFEG if i % 3 else C_LIFE2G, layer=B5, z=-10, **lejos.plane(lit[i % 3]).kw())
        x += rng.uniform(190, 290)
        i += 1
    for i, g in enumerate(lit):
        alpha(g, .25, 0, x=P0)
    notas = list(range(225, 256)) if SONG == "close" else [at(0, p + 1.5 + j) for p in (320, 336) for j in (*range(10), 12.5)]
    for q, k in enumerate(notas, 225):                       # la luz corre de un racimo a otro, nota por nota
        g = lit[q % 3]
        alpha(g, 1, .05, x=X(k))
        alpha(g, .25, sec(1.6), x=X(k + .12))
    medio = Layer("cristales", 224, 256, mod=.7, enter="wave", enter_beats=2.4, order="center", ease=BACK_OUT, exit="sink", exit_beats=1.5)
    a, b = medio.span()
    x, i = a, 0
    while x < b:
        up = (i * 7) % 5 < 3
        with whole(top=not up):
            crystal_cluster(medio.bx(x), -20 if up else 352, rng.uniform(1.3, 2.1), C_L3, C_L2, C_L4, up=up, n=3 + i % 2, layer=B4, z=-6, **medio.plane().kw())
        x += rng.uniform(170, 420)
        i += 1
    fijo = Layer("destellos", 224, 256, enter="cut", exit="cut")
    gs = [L.new_group() for _ in range(4)]
    for i in range(16):
        sparkle(fijo.bx(rng.uniform(0, 780)), rng.uniform(20, 330), rng.uniform(7, 17), C_WHITE if i % 3 else C_LIFE, layer=B4, z=3, **fijo.plane(gs[i % 4]).kw())
    for i, g in enumerate(gs):
        alpha(g, 0, 0, x=P0)
        scene_loop(lambda q, g=g, i=i: pingpong(mus(1), lambda a_: alpha(g, 1, .12, group=a_), lambda a_: alpha(g, 0, .4, group=a_), kick_x=q,
                                                kick_delay=mus(.5) * i), 224, 256)
    ground_detail(224.5, 256, "rock")


# ============================== 256-288: el ascenso ==============================
def scene_ascenso():
    flash(256, .35, 1.0)
    fijo = Layer("luz de arriba", 256, 288, enter="cut", exit="cut")
    rays(fijo, 256, 288, ((60, 150, -130), (250, 210, -160), (470, 160, -120), (690, 220, -170)))
    lejos = Layer("laderas", 256, 288, mod=.93, enter="wave", enter_beats=3, order="left", exit="cut")
    gl = L.new_group()
    a, b = lejos.span()
    for base, amp, ch, seed, z in ((210, 60, C_L1, 51, -14), (120, 46, C_L2, 55, -10)):
        pts = ridge_noise(a, b, base, amp, 54, seed)
        with whole(ground=True):
            ridge([(lejos.bx(x), y) for x, y in pts], -160, ch, layer=B5, z=z, **lejos.plane(gl).kw())
        coral_forest(_Sub2(lejos, gl), pts, 7, ch, z=z - 1)
    move_at(gl, 258, 0, -230, 28, EASE_NONE)                  # todo va quedando abajo
    corr = Layer("corrientes", 256, 288, mod=.6, enter="cut", exit="cut")
    a, b = corr.span()
    spots = [(a + (b - a) * (i + .5) / 9, -40) for i in range(9)]
    bubbles(corr, spots, 256, 287, dy=460, n=7, size=(5, 17), speed=(1.3, 2.0))
    # peces, y los delfines que te acompañan en la carrera final
    g = L.new_group()
    school(fijo.bx(-200), 90, 15, 130, C_LIFE, C_LIFED, layer=B3, z=2, **fijo.plane(g).kw())
    swim(fijo, g, 259, 1250, 210, 11)
    for i, (rel, y, s, rot) in enumerate(((560, 96, .95, 10), (450, 60, .75, 6), (640, 226, .7, -4))):
        d = L.new_group()
        dolphin(fijo.bx(rel - 900), y, s, C_L4, C_L1, rot=rot, layer=B3, z=2, **fijo.plane(d).kw())
        move_at(d, 272.3 + .6 * i, 900, 0, 3.5, SINE_OUT)
        scene_loop(lambda q, d=d, i=i: bob(d, 44 - 6 * i, mus(1) * (1.5 if SONG == "close" else 1) + .06 * i, kick_x=q), 273 + i * .4, 286.5)
        move_at(d, 286, 300, 260, 2.2, EASE_IN)
    # la superficie, vista desde abajo, se acerca
    sup = Layer("superficie", 270, 288, enter="cut", exit="cut")
    gs = L.new_group()
    pts = [(sup.bx(-230 + 1260 * i / 24), 420 + 9 * math.sin(i * 1.4)) for i in range(25)]
    for p, q in zip(pts, pts[1:]):
        lo, hi = min(p[1], q[1]), max(p[1], q[1])            # luz lisa de la superficie: columnas empalmadas, sin rendijas
        rect(p[0] - .5, hi - .5, q[0] + .5, 445, C_TOP, layer=B5, z=-3, **sup.plane(gs).kw())
        tri(p[0] - .5, lo, q[0] + .5, hi, "tr" if q[1] < p[1] else "tl", C_TOP, layer=B5, z=-3, **sup.plane(gs).kw())
        seg(p[0], p[1], q[0], q[1], C_WHITE, thick=1.6, layer=B5, z=-2, **sup.plane(gs).kw())
    rect(sup.bx(-230), 440, sup.bx(1030), 1150, C_TOP, layer=B5, z=-3, **sup.plane(gs).kw())
    move_at(gs, 272, 0, -120, 14, EASE_NONE)
    move_at(gs, 286, 0, -330, 2, EASE_IN)
    ground_detail(256.5, 272, "sand")


class _Sub2(_Sub):
    def span(self, margin=120.0):
        return self.lay.span(margin)


# ============================== 288-318: el amanecer ==============================
def scene_amanecer():
    flash(288, .55, 1.5)
    lay = Layer("cielo del amanecer", 288, 330, enter="cut", exit="stay")
    gs = L.new_group()
    sun(lay, 430, 8, 72, gs)
    move_at(gs, 288.5, 0, 66, 27)
    gc, gc2 = L.new_group(), L.new_group()
    for i, (rel, y, s) in enumerate(((60, 236, .9), (300, 262, 1.1), (560, 222, .7), (800, 252, 1.0), (980, 214, .8))):
        cloud(lay, rel, y, s, C_FOAMC, gc if i % 2 else gc2, shade=C_CLDS)
    move_at(gc, 288.2, -130, 0, 30, EASE_NONE)
    move_at(gc2, 288.2, -200, 0, 30, EASE_NONE)
    sea_band(lay, 288, 319, y1=66, shine=430)
    far = Layer("islas", 288, 330, mod=.94, enter="cut", exit="stay")
    a, b = far.span()
    for rel, w, h in ((120, 230, 40), (700, 300, 58), (1060, 200, 32), (1340, 240, 48)):
        ridge(spline([(far.bx(rel), 62), (far.bx(rel + w * .22), 66 + h * .5), (far.bx(rel + w * .42), 66 + h), (far.bx(rel + w * .62), 66 + h * .78),
                      (far.bx(rel + w * .84), 66 + h * .3), (far.bx(rel + w), 62)], 4, False), 40, C_COAST, layer=B5, z=-27, **far.plane().kw())
    mid = Layer("veleros", 288, 330, mod=.82, enter="cut", exit="stay")
    for rel, y, s in ((520, 44, .9), (1010, 48, .7), (1400, 40, 1.05), (1900, 46, .8)):
        g = L.new_group()
        boat_far(mid, rel, y, s, C_L4, g)
        scene_loop(lambda q, g=g: bob(g, 4, 1.5, kick_x=q), 288, 318)
    birds = L.new_group()
    for rel, y, s, dl in ((820, 226, .8, 0), (860, 240, .65, .1), (900, 222, .7, .18), (938, 236, .6, .05)):
        gull(lay.bx(rel), y, s, C_L4, _with(lay, birds), 288, 317, dl)
    move_at(birds, 290, -900, 30, 26, EASE_NONE)
    # la salpicada al salir
    sal = Layer("salpicada", 288, 293, enter="cut", exit="cut")
    for i in range(6):
        g = L.new_group()
        for _ in range(6):
            r = rng.uniform(5, 15)
            oval(sal.bx(280 + rng.uniform(-46, 46)), rng.uniform(-10, 40), r, r, C_FOAM, layer=T1, z=9, **sal.plane(g).kw())
        dx, dy = rng.uniform(-190, 190), rng.uniform(110, 230)
        move(g, dx * .5, dy, .42, x=X(288.02), easing=SINE_OUT)
        move(g, dx * .5, -dy - 90, .55, x=X(288.95), easing=EASE_IN)
        alpha(g, 0, .3, x=X(289.7))
    # la ballena que te llevó se despide con un salto
    bal, tail = L.new_group(), L.new_group()
    adios = Layer("ballena que salta", at(298, 404), at(312, 418), enter="cut", exit="cut")
    whale(adios.bx(560), -160, .66, C_TOWN, C_TOP, C_COAST, flip=True, tail=tail, fin=None, detail=False, layer=B5, z=-34, **adios.plane(bal).kw())
    sale = at(303.0, 407.4)                                   # con la segunda canción cae de panza en el golpe de 414
    move_at(bal, sale, -80, 300, 2.1, SINE_OUT)
    move_at(bal, sale + 2.1, -80, -340, 2.1, EASE_IN)
    for i in range(4):
        g = L.new_group()
        for _ in range(5):
            r = rng.uniform(5, 12)
            oval(adios.bx(452 + rng.uniform(-60, 60)), 64 + rng.uniform(-6, 12), r, r, C_FOAM, layer=B5, z=-26, **adios.plane(g).kw())
        alpha(g, 0, 0, x=P0)
        cae = sale + 3.5
        alpha(g, 1, .03, x=X(cae))
        move(g, rng.uniform(-60, 60), rng.uniform(46, 96), .35, x=X(cae), easing=SINE_OUT)
        move(g, 0, -110, .5, x=X(cae + .75), easing=EASE_IN)
        alpha(g, 0, .2, x=X(cae + 1.5))
    # olas al frente
    for j, (dy, ch, z, amp) in enumerate(((7, C_SEAL, 11, 18), (2, C_SEA, 12, -22))):
        g = L.new_group()
        x, xe = X(288), X(318)
        while x < xe:
            ww = rng.uniform(56, 98)
            ell(x, dy - 8, ww * 1.25, 14, ch, layer=B1, z=z, groups=[g])
            x += ww
        scene_loop(lambda q, g=g, amp=amp, j=j: bob(g, 2, 1.2 + .25 * j, dx=amp, kick_x=q), 288, 318)
    ground_detail(288.5, 318, "wave")
    # el título sale del agua
    # con la segunda canción la última letra sale en el último golpe
    title(lay, 146, C_TITLE, C_FOAMC, [at(310.5 + .5 * i, k) for i, k in enumerate((412.9, 413.9, 414.9, 415.7, 416.5, 417.4))])


def coda(c):
    """El juego te deja correr un poco más allá del último objeto: aquí el muelle y las olas siguen.

    Un objeto más lejos alargaría el nivel (y se saldría de la canción), así que este tramo se guarda
    atrás y abajo, y un trigger lo pone en su lugar antes de que se vea."""
    import ab_look as LK
    back, k_on, k_last = 900.0, at(312.0, 422), at(317.9, 429.1)
    s = max((q for q in c.structs if q["role"] == "pier2"), key=lambda q: q["x1"])
    x0, y = s["x1"], s["top"] * 30.0
    g, gw = L.new_group(), L.new_group()
    i0 = len(L.objects)
    end, AK.RK.LEVEL_END = AK.RK.LEVEL_END, 1e9               # se dibuja en su lugar final y luego se guarda atrás
    LK._piers[0] = 0                                         # sin farol ni salvavidas en este tramo
    LK.look_pier({"x0": x0, "x1": x0 + 830}, y, {})
    x = X(318) - 20
    while x < x0 + 800:
        ww = rng.uniform(56, 98)
        ell(x, -1, ww * 1.25, 14, C_SEAL, layer=B1, z=11, groups=[gw])
        ell(x + 30, -6, ww * 1.25, 14, C_SEA, layer=B1, z=12, groups=[gw])
        x += ww
    want = set()
    for i in range(int(830 // 30)):
        put(1, x0 + 15 + 30 * i, y - 15, C_HIDE, layer=B1, z=-9, solid=True)
    for o in L.objects[i0:]:
        if o.get(36) == 1:
            o[2] = min(o[2], X(k_last))
            continue
        o[2], o[3] = round(o[2] - back, 2), round(o[3] - AK.RK.PARK, 2)
        o[57] = list(o.get(57, [])) + [g]
        if o[1] == 1:
            want.add((1, o[2], o[3]))
    AK.RK.LEVEL_END = end
    late = [o for o in L.objects[i0:] if o[2] > end]
    if late:
        raise SystemExit(f"el tramo final alarga el nivel: {len(late)} objetos")
    move_at(g, k_on, back, AK.RK.PARK, 0)
    scene_loop(lambda q: bob(gw, 2, 1.3, dx=16, kick_x=q), 313, 318)
    return want


# ============================== cámara y acentos ==============================
def camera_and_accents():
    for k, z, beats in ((.2, 1.06, 1), (8, 1.0, 4), (28.2, 1.16, 3.4), (32.05, .94, 1.2), (47.6, .95, 1), (63.8, 1.0, 2), (79.6, .97, 1), (95.8, .98, 1),
                        (127.6, 1.08, 2), (143.4, .96, 1), (159.4, 1.0, .5), (175.8, .93, 1.5), (191.6, .84, 4), (208, .9, 4), (218.6, 1.04, 3),
                        (224.02, .95, .6), (239.6, .96, 1), (255.8, .94, 1), (271.6, .88, 1.2), (286.4, 1.0, 1.5), (300, .92, 6), (310, .97, 5)):
        zoom(z, sec(beats), X(k))
    if SONG != "close":
        return accents_orbit()
    # acentos: pocos y donde la canción pega
    for k in range(33, 64):                                  # el agua late suave con el bombo
        if k % 2:
            pulse_hsv(C_TOP, hsv(s=.8, v=1.18), .02, .02, .32, x=X(k))
    for k in range(97, 128):
        if k % 2 == 0:
            pulse_hsv(C_LIFE2, hsv(s=.8, v=1.3), .02, .03, .36, x=X(k))
    for k in range(161, 191):
        pulse_hsv(C_TOP, hsv(s=1, v=1.5), .01, .02, .26 if k < 176 else .2, x=X(k))
    for k in range(225, 288):
        if k % 2 or k >= 264:
            pulse_hsv(C_TOP, hsv(s=.85, v=1.22), .02, .02, .28, x=X(k))
    for k in (32, 64, 80, 128, 144, 240):
        shake(3, .22, X(k))


RIFF = (0, 2.5, 4, 5.5, 7)          # dónde pega el riff de la introducción, cada 8 beats
NOTAS = [3.5 + j for j in range(10)]    # la melodía de B: diez notas a contratiempo por frase de 16 beats


def accents_orbit():
    """El latido del agua en la canción 80273: el riff al principio, el bombo en las partes A y C, la melodía en las B."""
    def late(ch, ks, h, d=.3, fuerte=None):
        for k in ks:
            pulse_hsv(ch, fuerte if fuerte and k in fuerte_en else h, .02, .02, d, x=X(at(0, k)))
    fuerte_en: set = set()
    late(C_TOP, [b + r for b in (-2, 6, 14, 22) for r in RIFF if b + r < 30], hsv(s=.9, v=1.1), .4)
    for p in (30, 46, 62, 78):                               # arrecife
        fuerte_en.update((p + 3.5, p + 7.5, p + 11.5))
    late(C_TOP, [p + n for p in (30, 46, 62, 78) for n in NOTAS], hsv(s=.88, v=1.12), .26, fuerte=hsv(s=.8, v=1.24))
    late(C_WARM, range(96, 160, 2), hsv(s=.85, v=1.22), .34)    # barco: los faroles laten con el bombo
    late(C_LIFE2, [p + n for p in (158, 174, 190, 206) for n in NOTAS], hsv(s=.8, v=1.3), .3)
    late(C_WARM, range(226, 258, 2), hsv(s=.9, v=1.3), .4)      # fosa: la lava
    late(C_TOP, [*range(260, 274, 2), *range(274, 290)], hsv(s=1, v=1.5), .24)
    late(C_TOP, [p + n for p in (286, 302) for n in NOTAS], hsv(s=.9, v=1.16), .4)
    late(C_TOP, [p + n for p in (318, 334) for n in NOTAS], hsv(s=.85, v=1.26), .28)
    late(C_TOP, range(352, 398, 2), hsv(s=.85, v=1.22), .3)
    late(C_TOP, [*range(400, 414, 2), 414, 416.5, 418], hsv(s=.9, v=1.08), .5)
    for k, st in ((33.5, 3), (64, 3), (96, 3), (128, 3), (224, 4), (242, 3), (336, 3), (376, 3), (414, 2)):
        shake(st, .22, X(at(0, k)))


def pulse_hsv(ch, h, a, b, c, x):
    return RK.pulse_hsv(ch, h, a, b, c, x=x)


# canales propios de estos momentos
(C_RISE, C_LURE, C_LURE2, C_LUREG, C_FISH, C_FISHD, C_MOUTH, C_EYE, C_IRIS, C_IRIS2, C_LID, C_L1G, C_FOAMC, C_COAST, C_TOWN, C_TITLE, C_FISHR) = range(70, 87)
C_OCT, C_OCTL, C_OCTD, C_OCTS, C_OCTX, C_CLD, C_CLDS, C_TSH, C_INKC = range(87, 96)


def scene_channels():
    L.set_channel(C_LINEL, WHITE, 1, False, copy=GROUND, hsv=hsv(s=.9, v=1.28))
    L.set_channel(C_RISE, WHITE, .5, False, copy=C_SEA, hsv=hsv(v=.8))
    L.set_channel(C_LURE, (190, 255, 170), .8, True)
    L.set_channel(C_LURE2, (206, 255, 170), 1, False)
    L.set_channel(C_LUREG, (150, 255, 150), .4, True)
    L.set_channel(C_FISH, WHITE, 1, False, copy=C_ROCK, hsv=hsv(v=1.3))
    L.set_channel(C_FISHD, WHITE, 1, False, copy=C_ROCK, hsv=hsv(v=.95))
    L.set_channel(C_MOUTH, WHITE, 1, False, copy=C_LIFE2, hsv=hsv(v=.42))
    L.set_channel(C_EYE, (206, 232, 236), 1, False)
    L.set_channel(C_IRIS, (30, 150, 170), 1, False)
    L.set_channel(C_IRIS2, (70, 214, 206), 1, False)
    L.set_channel(C_LID, WHITE, 1, False, copy=C_MASK)
    L.set_channel(C_L1G, WHITE, 1, False, copy=BG, hsv=hsv(s=.7, v=1.7))
    L.set_channel(C_COAST, WHITE, 1, False, copy=BG, hsv=hsv(s=.95, v=.8))
    L.set_channel(C_TOWN, WHITE, 1, False, copy=BG, hsv=hsv(s=1.05, v=.6))
    L.set_channel(C_TITLE, (112, 52, 84), 1, False)
    L.set_channel(C_FISHR, WHITE, 1, False, copy=C_ROCK, hsv=hsv(v=2.3))
    L.set_channel(C_FOAMC, (255, 243, 224), 1, False)
    # el pulpo: mismo rosa que sus tentáculos del recorrido, apagado para que no se confunda con lo que se juega
    for ch, h_ in ((C_OCT, hsv(h=8, s=1.0, v=.5)), (C_OCTL, hsv(h=4, s=.86, v=.68)), (C_OCTD, hsv(h=10, s=1.1, v=.36)), (C_OCTS, hsv(s=.55, v=.78)),
                   (C_OCTX, hsv(h=14, s=1.15, v=.25))):
        L.set_channel(ch, WHITE, 1, False, copy=C_LIFE2, hsv=h_)
    L.set_channel(C_CLD, WHITE, 1, False, copy=C_TOP, hsv=hsv(s=.62, v=1.0))
    L.set_channel(C_CLDS, WHITE, 1, False, copy=C_TOP, hsv=hsv(s=.86, v=.9))
    L.set_channel(C_TSH, WHITE, 1, False, copy=C_SEA, hsv=hsv(v=.72))
    L.set_channel(C_INKC, (14, 8, 30), .8, False)


def build_all(c):
    CTX["c"] = c
    AK.SEE_THROUGH.update((C_RISE, C_LURE, C_LUREG, C_INKC))  # translúcidos: sus piezas no se parten (se verían rayas)
    scene_channels()
    CURT.update(curtain_setup())
    backdrop()
    for fn in (scene_muelle, scene_arrecife, scene_naufragio, scene_bodega, scene_medusas, scene_pulpo, scene_fosa, scene_cazador, scene_ballenas,
               scene_ojo, scene_cristal, scene_ascenso, scene_amanecer):
        n = len(L.objects)
        fn()
        print(f"  {fn.__name__:18s} {len(L.objects) - n}")
    camera_and_accents()
