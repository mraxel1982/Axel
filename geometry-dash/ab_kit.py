"""Herramientas de decoración de ABISMO.

IMPORTANTE (se aprendió con capturas del juego real): Geometry Dash guarda los objetos en columnas de
100 unidades según su CENTRO y solo dibuja las columnas cercanas a la pantalla. Una tabla de 800 de
largo no aparece hasta que su centro se acerca. Por eso rect(), seg() y tri3() parten solas las piezas
largas, y finish_deco() revisa que no quede ninguna.

Reutiliza las piezas y triggers de remaster_kit, pero con el mapa de este nivel (que cambia de
velocidad) y con su propio sistema de color: siluetas planas y degradados suaves en vez de neón.
Lo nuevo es poly(): dibuja cualquier silueta (una ballena, un casco de barco) con triángulos.
"""
from __future__ import annotations

import math

import ab_song
import close_to_me

# remaster_kit toma el mapa de la canción de close_to_me: aquí se le da el de este nivel
close_to_me.X, close_to_me.K = ab_song.X, ab_song.K
import remaster_kit as RK  # noqa: E402
from ab_song import END_K, K, LAST_K, M, SCENE_SPB, SONG, SPB, T, X, at, sec, speed_at  # noqa: E402,F401
RK.LEVEL_END = X(END_K)             # nada se coloca más allá: el nivel termina con la canción
from gdlevel import (B1, B2, B3, B4, B5, BG, EASE_IN, EASE_IN_OUT, EASE_NONE, EASE_OUT, GROUND, GROUND2,  # noqa: E402,F401
                     LINE, SINE_IN_OUT, SINE_OUT, T1, T2, T3, BACK_OUT, BOUNCE_OUT, EXPO_OUT, ELASTIC_OUT)
from remaster_kit import (BLACK, L, P0, WHITE, _num, alpha, arc, blinkers, bob, cone, disc, dot, ellipse_arc,  # noqa: E402,F401
                          flow, glow, hsv, loop, mix, move, pingpong, prune_dead_triggers, pulse, put,
                          ring, rise_fade, rng, rotate, scale, scale_flow, shake, spawn, spin_loop,
                          stop, toggle, trig, tri, zoom)

L.name = "ABISMO" if SONG == "close" else "ABISMO ORBIT V2"
L.description = ("Un viaje al fondo del mar y de regreso. " + (
    "Sincronizado con Close to Me (my!lane): la cancion va en el ID 80273." if SONG == "close" else
    "Sincronizado con la cancion 80273 tal como viene en el juego.") + " 3 monedas, 3 caminos.")
L.custom_song = 80273

# ============================== canales de color ==============================
C_TOP, C_ROCK, C_LIFE, C_LIFE2, C_WARM, C_HAZ, C_SEA = range(1, 8)      # base: cambian por escena
(C_MASK, C_L1, C_L2, C_L3, C_L4, C_FRONT, C_TOPG, C_TOPS, C_RAY, C_BUB) = range(10, 20)
(C_ROCKL, C_ROCKM, C_ROCKD, C_ROCKB) = range(20, 24)
(C_LIFEL, C_LIFED, C_LIFEG, C_LIFEB, C_LIFE2L, C_LIFE2D, C_LIFE2G) = range(24, 31)
C_LIFE2B = 40
(C_WARML, C_WARMD, C_WARMG, C_WARMB, C_HAZL, C_HAZD) = range(31, 37)
(C_SEAL, C_SEAD, C_SEAB) = range(37, 40)
(C_WHITE, C_INK, C_HIDE, C_CURTAIN, C_FLASH, C_PEARL, C_FOAM) = range(50, 57)
C_PY, C_PP, C_PR = 60, 61, 62               # medusas según el rebote: amarilla, rosa, roja
C_PYG, C_PPG, C_PRG = 63, 64, 65

COPIES = {
    C_MASK: (BG, hsv(), 1, False),
    # siluetas: de la más lejana (casi del color del agua) a la más cercana (oscura)
    C_L1: (BG, hsv(s=0.86, v=1.22), 1, False), C_L2: (BG, hsv(s=0.95, v=1.0), 1, False),
    C_L3: (BG, hsv(v=0.74), 1, False), C_L4: (BG, hsv(v=0.5), 1, False),
    C_FRONT: (BG, hsv(v=0.22), 1, False),
    C_TOPG: (C_TOP, hsv(), 0.95, False), C_TOPS: (C_TOP, hsv(), 0.45, False),
    C_RAY: (C_TOP, hsv(s=0.6), 0.1, True), C_BUB: (C_TOP, hsv(s=0.35), 0.55, True),
    C_ROCKL: (C_ROCK, hsv(s=0.85, v=1.45), 1, False), C_ROCKM: (C_ROCK, hsv(), 1, False),
    C_ROCKD: (C_ROCK, hsv(v=0.68), 1, False), C_ROCKB: (C_ROCK, hsv(v=0.42), 1, False),
    42: (C_ROCK, hsv(s=0.92, v=1.18), 1, False),
    43: (C_ROCK, hsv(s=0.98, v=.84), 1, False),
    C_LIFEL: (C_LIFE, hsv(s=0.65, v=1.25), 1, False), C_LIFED: (C_LIFE, hsv(v=0.62), 1, False),
    C_LIFEG: (C_LIFE, hsv(), 0.42, True), C_LIFEB: (C_LIFE, hsv(v=0.36), 1, False),
    C_LIFE2L: (C_LIFE2, hsv(s=0.65, v=1.25), 1, False), C_LIFE2D: (C_LIFE2, hsv(v=0.62), 1, False),
    C_LIFE2G: (C_LIFE2, hsv(), 0.42, True), C_LIFE2B: (C_LIFE2, hsv(v=0.42), 1, False),
    C_WARML: (C_WARM, hsv(s=0.5, v=1.2), 1, False), C_WARMD: (C_WARM, hsv(v=0.6), 1, False),
    C_WARMG: (C_WARM, hsv(), 0.45, True), C_WARMB: (C_WARM, hsv(s=0.8), 0.16, True),
    C_HAZL: (C_HAZ, hsv(s=0.6, v=1.25), 1, False), C_HAZD: (C_HAZ, hsv(v=0.62), 1, False),
    C_SEAL: (C_SEA, hsv(s=0.75, v=1.25), 1, False), C_SEAD: (C_SEA, hsv(v=0.7), 1, False),
    C_SEAB: (C_SEA, hsv(v=0.45), 1, False),
    C_PYG: (C_PY, hsv(), 0.42, True), C_PPG: (C_PP, hsv(), 0.42, True), C_PRG: (C_PR, hsv(), 0.42, True),
}
FIXED = {C_WHITE: (WHITE, 1, False), C_INK: ((12, 14, 26), 1, False), C_HIDE: (BLACK, 0, False),
         C_CURTAIN: ((2, 3, 10), 1, False), C_FLASH: (WHITE, 1, True), C_PEARL: ((235, 240, 255), 1, False),
         C_FOAM: ((240, 250, 255), 0.85, False),
         C_PY: ((255, 214, 90), 1, False), C_PP: ((255, 128, 205), 1, False), C_PR: ((255, 92, 92), 1, False)}
BASE = (BG, GROUND, GROUND2, LINE, C_TOP, C_ROCK, C_LIFE, C_LIFE2, C_WARM, C_HAZ, C_SEA)
for _c in BASE:
    RK.BASE_STYLE[_c] = (1, _c == LINE)
color = RK.color


def pal(bg, top, rock, life, life2, warm, haz, sea=None, ground=None):
    g = ground or mix(rock, BLACK, 0.45)
    return {BG: bg, GROUND: g, GROUND2: mix(g, BLACK, 0.3), LINE: mix(rock, WHITE, 0.25), C_TOP: top,
            C_ROCK: rock, C_LIFE: life, C_LIFE2: life2, C_WARM: warm, C_HAZ: haz, C_SEA: sea or bg}


# paleta por momento: (beat en que llega, beats que tarda en cambiar, colores)
PALETTES = [
    (0, 0, pal((214, 96, 88), (255, 190, 120), (96, 58, 66), (255, 236, 200), (92, 60, 92), (255, 224, 140),
               (74, 34, 58), sea=(110, 62, 104), ground=(92, 52, 92))),
    (28, 3, pal((120, 58, 104), (232, 120, 112), (70, 42, 62), (255, 214, 190), (70, 46, 86), (255, 205, 120),
                (52, 26, 54), sea=(70, 44, 98), ground=(60, 38, 84))),
    (32, 0, pal((14, 118, 146), (112, 236, 220), (188, 96, 104), (255, 176, 72), (232, 92, 140), (255, 240, 170),
                (92, 28, 74), ground=(20, 92, 112))),
    (64, 3, pal((18, 78, 84), (104, 190, 160), (112, 78, 56), (122, 196, 120), (196, 134, 78), (255, 196, 96),
                (40, 24, 34) if ab_song.SONG == "close" else (222, 206, 172), ground=(34, 62, 58))),     # en la V2 los picos van claros: se ven sobre la madera
    (80, 3, pal((22, 58, 78), (98, 160, 160), (118, 74, 52), (120, 190, 150), (206, 120, 78), (255, 186, 84),
                (232, 226, 206), ground=(38, 50, 58))),
    (96, 3, pal((44, 28, 92), (150, 98, 214), (84, 60, 140), (120, 226, 240), (238, 120, 214), (255, 214, 130),
                (244, 120, 170), ground=(38, 26, 78))),
    (128, 3, pal((8, 20, 42), (30, 74, 110), (52, 60, 84), (84, 214, 196), (120, 110, 190), (255, 122, 48),
                 (255, 150, 84), ground=(22, 26, 40))),
    (144, 2, pal((10, 16, 36), (40, 60, 104), (62, 58, 78), (90, 220, 200), (140, 100, 190), (255, 104, 44),
                 (255, 150, 84), ground=(26, 24, 38))),
    (160, 2, pal((10, 8, 20), (70, 20, 40), (66, 34, 52), (190, 230, 120), (150, 40, 70), (180, 255, 170),
                 (238, 226, 196), ground=(26, 14, 26))),
    (192, 4, pal((12, 38, 88), (74, 140, 210), (64, 92, 150), (150, 220, 255), (255, 170, 150), (255, 232, 170),
                 (255, 150, 140), ground=(16, 36, 76))),
    (219, 2, pal((4, 10, 26), (6, 14, 34), (28, 40, 72), (90, 150, 190), (120, 90, 110), (255, 232, 170),
                 (120, 80, 90), ground=(8, 14, 30))),
    (224, 0, pal((34, 16, 74), (120, 70, 210), (92, 74, 190), (110, 240, 255), (255, 110, 210), (255, 220, 250),
                 (255, 120, 190), ground=(40, 24, 90))),
    (240, 3, pal((16, 38, 92), (70, 190, 226), (70, 110, 206), (150, 255, 236), (226, 130, 255), (255, 230, 250),
                 (255, 140, 210), ground=(24, 40, 96))),
    (256, 2, pal((12, 104, 150), (130, 240, 232), (226, 112, 112), (255, 196, 92), (240, 110, 160), (255, 244, 180),
                 (110, 30, 84), ground=(20, 90, 124))),
    (272, 2, pal((24, 146, 178), (206, 255, 226), (236, 138, 110), (255, 210, 110), (244, 124, 160), (255, 250, 200),
                 (120, 40, 84), ground=(26, 116, 140))),
    (288, 0, pal((250, 178, 140), (255, 226, 170), (128, 84, 88), (255, 250, 230), (190, 120, 130), (255, 246, 190),
                 (120, 60, 80), sea=(96, 150, 176), ground=(84, 134, 160))),
    (308, 9, pal((255, 204, 150), (255, 240, 196), (124, 78, 84), (255, 250, 230), (190, 116, 130), (255, 248, 206),
                 (120, 60, 80), sea=(92, 164, 184), ground=(80, 144, 166))),
]


def setup_colors():
    first = PALETTES[0][2]
    for ch, rgb in first.items():
        L.set_channel(ch, rgb, 1, blending=(ch == LINE))
    L.set_channel(1004, WHITE, 1)
    for ch, (src, h, op, bl) in COPIES.items():
        rgb = first.get(src, FIXED.get(src, (WHITE,))[0])
        L.set_channel(ch, rgb, op, bl, copy=src, hsv=h)
    for ch, (rgb, op, bl) in FIXED.items():
        L.set_channel(ch, rgb, op, bl)
    prev = first
    for k, beats, pl in PALETTES[1:]:
        for ch, rgb in pl.items():
            if rgb != prev[ch]:
                # el ojo se abre en un golpe de la segunda canción: ahí tiene que estar oscuro antes
                d = 1.2 if k == 219 and SONG != "close" else beats
                color(ch, rgb, d * SCENE_SPB, X(M(k)))
        prev = pl


# ============================== piezas que siempre se ven ==============================
MAX_W, MAX_H = 150.0, 190.0         # lo más grande que puede ser una pieza sin arriesgar que no se dibuje
ITEM: dict[int, int] = {}           # id(objeto) -> figura a la que pertenece (ver whole)


def see_through(ch):
    """Los colores translúcidos no se parten: el empalme se notaría como una raya."""
    if ch in COPIES:
        return COPIES[ch][2] < 1 or COPIES[ch][3]
    if ch in FIXED:
        return FIXED[ch][1] < 1 or FIXED[ch][2]
    return ch in SEE_THROUGH


SEE_THROUGH: set[int] = set()


def rect(x0, y0, x1, y1, ch, split=None, **kw):
    """Rectángulo; si es más largo que lo que el juego dibuja bien, se parte en tramos."""
    w, h = x1 - x0, y1 - y0
    if split is False or (split is None and see_through(ch)) or (w <= MAX_W and h <= MAX_H):
        return RK.rect(x0, y0, x1, y1, ch, **kw)
    nx, ny = max(1, math.ceil(w / MAX_W)), max(1, math.ceil(h / MAX_H))
    for i in range(nx):
        for j in range(ny):
            RK.rect(x0 + w * i / nx - (.5 if i else 0), y0 + h * j / ny - (.5 if j else 0), x0 + w * (i + 1) / nx, y0 + h * (j + 1) / ny, ch, **kw)


def seg(xa, ya, xb, yb, ch, thick=1.0, oid=1202, **kw):
    n = max(1, math.ceil(abs(xb - xa) / MAX_W), math.ceil(abs(yb - ya) / MAX_H))
    if n == 1 or see_through(ch):
        return RK.seg(xa, ya, xb, yb, ch, thick=thick, oid=oid, **kw)
    for i in range(n):
        a, b = i / n, (i + 1) / n
        RK.seg(xa + (xb - xa) * a, ya + (yb - ya) * a, xa + (xb - xa) * b, ya + (yb - ya) * b, ch, thick=thick, oid=oid, **kw)


FROM_TOP: set[int] = set()          # figuras que cuelgan del techo
GROUND_ITEMS: set[int] = set()            # siluetas largas (cerros, techo de cueva): entran de una pieza, no en franjas


class whole:
    """with whole(): lo que se dibuje adentro es UNA figura (en la entrada de su capa se mueve junta)."""
    _n = 0

    def __init__(self, top=False, ground=False):
        self.top, self.ground = top, ground

    def __enter__(self):
        self.i = len(L.objects)

    def __exit__(self, *a):
        whole._n += 1
        if self.top:
            FROM_TOP.add(whole._n)
        if self.ground:
            GROUND_ITEMS.add(whole._n)
        for o in L.objects[self.i:]:
            if o.get(36) != 1:
                ITEM[id(o)] = whole._n


def finish_deco():
    """Opciones que necesita TODA la decoración en el juego: sin brillo automático (96) y sin el
    desvanecido ni el efecto de entrada de la orilla (64, 67), porque aquí cada pieza trae el suyo."""
    for o in L.objects:
        if o.get(36) != 1:
            o[64] = o[67] = 1
            if o.get(134) == 1:
                o[96] = 1


# ============================== siluetas libres ==============================
def tri3(a, b, c, ch, grow=1.1, **kw):
    """Triángulo cualquiera con dos triángulos rectángulos (693). Los muy grandes se parten a la mitad."""
    pts = [a, b, c]
    if (max(q[0] for q in pts) - min(q[0] for q in pts) > MAX_W * 1.25 or max(q[1] for q in pts) - min(q[1] for q in pts) > MAX_H) \
            and not see_through(ch):
        i = max(range(3), key=lambda j: math.dist(pts[j], pts[(j + 1) % 3]))
        p, q, r = pts[i], pts[(i + 1) % 3], pts[(i + 2) % 3]
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        tri3(p, m, r, ch, grow=grow, **kw)
        tri3(m, q, r, ch, grow=grow, **kw)
        return
    # base = lado más largo; la altura cae dentro de él
    best = max(range(3), key=lambda i: math.dist(pts[i], pts[(i + 1) % 3]))
    p, q, r = pts[best], pts[(best + 1) % 3], pts[(best + 2) % 3]
    base = math.dist(p, q)
    if base < 0.5:
        return
    ux, uy = (q[0] - p[0]) / base, (q[1] - p[1]) / base
    t = (r[0] - p[0]) * ux + (r[1] - p[1]) * uy
    foot = (p[0] + ux * t, p[1] + uy * t)
    h = math.dist(foot, r)
    if h < 0.35:
        return
    for end in (p, q):
        w = math.dist(foot, end)
        if w >= 0.4:
            _right(foot, end, r, w, h, ch, grow, kw)


def _right(R, P, Q, a, b, ch, grow, kw):
    cr = (P[0] - R[0]) * (Q[1] - R[1]) - (P[1] - R[1]) * (Q[0] - R[0])
    ang = math.degrees(math.atan2(P[1] - R[1], P[0] - R[0]))
    fx = cr > 0
    phi = ang if fx else ang - 180
    put(693, (P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2, ch, sx=(a + grow) / 30, sy=(b + grow) / 30, rot=-phi, fx=fx, **kw)


def _area(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2


def _inside(p, a, b, c):
    def s(u, v, w):
        return (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return s(a, b, p) >= -1e-9 and s(b, c, p) >= -1e-9 and s(c, a, p) >= -1e-9


def poly(pts, ch, **kw):
    """Silueta rellena (puntos en orden, sin cruces)."""
    p = [tuple(q) for q in pts]
    if _area(p) < 0:
        p.reverse()
    guard = 0
    while len(p) > 3 and guard < 4000:
        guard += 1
        best, bi = None, None
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
            cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cr <= 1e-6:
                if abs(cr) <= 1e-6:
                    best, bi = 1e9, i
                    break
                continue
            if any(_inside(q, a, b, c) for q in p if q not in (a, b, c)):
                continue
            # prefiere triángulos "gordos": menos astillas
            sc = cr / (math.dist(a, b) ** 2 + math.dist(b, c) ** 2 + math.dist(c, a) ** 2)
            if best is None or sc > best:
                best, bi = sc, i
        if bi is None:
            break
        if best < 1e8:
            tri3(p[bi - 1], p[bi], p[(bi + 1) % len(p)], ch, **kw)
        p.pop(bi)
    if len(p) == 3:
        tri3(*p, ch, **kw)


def spline(pts, n=4, closed=True):
    """Suaviza una lista de puntos (Catmull-Rom)."""
    out = []
    m = len(pts)
    rng_ = range(m) if closed else range(m - 1)
    for i in rng_:
        p0, p1, p2, p3 = (pts[(i - 1) % m], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]) if closed else \
            (pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, m - 1)])
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[d] + (p2[d] - p0[d]) * t + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t * t
                                    + (3 * p1[d] - p0[d] - 3 * p2[d] + p3[d]) * t ** 3) for d in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def shape(pts, x, y, s=1.0, flip=False, rot=0.0):
    """Coloca una silueta dibujada en coordenadas propias."""
    a = math.radians(rot)
    out = []
    for px, py in pts:
        px, py = px * s * (-1 if flip else 1), py * s
        out.append((x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)))
    return out


def oval(x, y, w, h, ch, rot=0.0, **kw):
    """Elipse llena de una sola pieza (para cosas chicas)."""
    return put(1764, x, y, ch, sx=w / 8, sy=h / 8, rot=rot, **kw)


def dome(x, y, w, h, ch, **kw):
    """Media elipse (tapa) con la base en y."""
    for q in (0, 1):
        ov = .3 + w / 400                                    # encima lo justo para que no se vea la unión
        ellipse_arc(x + (ov if q == 0 else -ov), y, w / 2, h, q, ch, oid=1837, **kw)


def ell(x, y, w, h, ch, **kw):
    for q in (0, 1, 2, 3):
        ov, ow = .3 + w / 400, .3 + h / 400
        ellipse_arc(x + (ov if q in (0, 3) else -ov), y + (-ow if q in (0, 1) else ow), w / 2, h / 2, q, ch,
                    oid=1837, **kw)


def line(pts, ch, w=3.0, **kw):
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        seg(xa, ya, xb, yb, ch, thick=w / 3.0, **kw)


# ============================== capas que siguen al jugador ==============================
class Layer(RK.Layer):
    """Igual que en el remaster, pero contando el tiempo por beats (el nivel cambia de velocidad).
    enter="wave" o "rain": la capa entra por partes, en el orden que diga 'order'."""

    def __init__(self, *a, order="left", ease=EXPO_OUT, **kw):
        super().__init__(*a, **kw)
        self.order, self.ease = order, ease

    def span(self, margin=120.0):
        """Rango (desde el borde izquierdo) que llega a verse mientras la capa está activa."""
        extra = 300.0 if self.exit in ("sink", "lift") else 0.0
        return -margin, RK.SCREEN_W + margin + (1 - self.mod) * (self.x_off - self.x_on + extra)

    def bins(self, x_ref, n=9):
        """Reparte lo que se ve de la capa cuando el jugador va en x_ref en n franjas (cada figura completa
        va en una sola). Regresa {franja: [objetos]} y lo que queda fuera de la vista en None."""
        left = x_ref - RK.CAM_LEFT if self.mod >= .999 else (x_ref - self.x_on) * (1 - self.mod) + self.left
        objs = [o for o in L.objects if o.get(36) != 1 and self.g in o.get(57, ())]
        xs = {}
        for o in objs:
            xs.setdefault(ITEM.get(id(o), id(o)), []).append(o[2])
        out = {}
        for o in objs:
            v = xs[ITEM.get(id(o), id(o))]
            r = (sum(v) / len(v) - left) / 760
            b = "suelo" if ITEM.get(id(o)) in GROUND_ITEMS else min(n - 1, max(0, int(r * n))) if -.15 < r < 1.15 else None
            out.setdefault((b, ITEM.get(id(o)) in FROM_TOP), []).append(o)
        return out

    def wave(self, objs_by_bin, d, k, beats, easing, order):
        """Cada franja se mueve d por su cuenta, una tras otra."""
        n = 9
        rank = {"left": lambda i: i, "right": lambda i: n - 1 - i, "center": lambda i: abs(i - 4) * 1.6, "out": lambda i: (4 - abs(i - 4)) * 1.6,
                "mix": lambda i: (i * 5) % n}[order]
        for (i, top), objs in objs_by_bin.items():
            g = L.new_group()
            for o in objs:
                o[57] = list(o.get(57, [])) + [g]
                if top:                                      # estas figuras cuelgan: llegan desde arriba
                    o[3] = round(o[3] + 2 * d, 2)
            if i == "suelo":                                 # el terreno abre camino y las figuras brotan después
                move(g, 0, -d if top else d, sec(beats * .7), x=X(k) + 1, easing=EXPO_OUT)
                continue
            r = 0 if i is None else rank(i)
            step = beats * .55 / (n - 1)
            move(g, 0, -d if top else d, 0 if i is None else sec(beats * .5), x=X(k + (0 if i is None else step * r)) + 1, easing=easing)

    def triggers(self):
        k0, k1 = K(self.x_on), K(self.x_off)
        eb = self.exit_beats if self.exit in ("sink", "lift") else 0.0
        dur = sec(END_K + 11.4 - k0) if self.exit == "stay" else sec(k1 + eb - k0) + 0.05
        move(self.g, 0, 0, dur, x=self.x_on, lock_x=True, mod_x=None if self.mod >= 0.999 else self.mod)
        if self.enter == "cut":
            move(self.g, 0, self.drop, 0, x=self.x_on)
        elif self.enter in ("rise", "drop"):
            d = 420 if self.enter == "rise" else -420
            move(self.g, 0, self.drop - d, 0, x=self.x_on)
            move(self.g, 0, d, sec(self.enter_beats), x=self.x_on + 1, easing=SINE_OUT)
        elif self.enter in ("wave", "rain"):                 # sube (o baja) por partes, como una ola
            d = 420 if self.enter == "wave" else -420
            move(self.g, 0, self.drop - d, 0, x=self.x_on)
            self.wave(self.bins(self.x_on), d, k0, self.enter_beats, self.ease, self.order)
        if self.exit in ("sink", "lift"):
            d = -420 if self.exit == "sink" else 600         # al subir tiene que librar toda la pantalla
            hung = [o for o in L.objects if ITEM.get(id(o)) in FROM_TOP and o.get(36) != 1 and self.g in o.get(57, ())]
            if hung and d < 0:                               # lo que cuelga se va por arriba, no cruzando la pantalla
                gt = L.new_group()
                for o in hung:
                    o[57] = list(o[57]) + [gt]
                move(gt, 0, -2 * d, sec(eb), x=self.x_off, easing=EASE_IN)
            move(self.g, 0, d, sec(eb), x=self.x_off, easing=EASE_IN)
            move(self.g, 0, -self.drop - d, 0, x=X(k1 + eb) + 6)
        elif self.exit == "cut":
            move(self.g, 0, -(self.drop or RK.PARK), 0, x=self.x_off)


def fx(k0, k1):
    """Reloj de bucles de una escena: x donde arrancan y x donde se detienen."""
    return X(k0), X(k1)


def scene_loop(maker, k0, k1):
    """Arranca un bucle al entrar a la escena y lo detiene al salir (menos triggers vivos a la vez)."""
    g = maker(X(k0))
    for gg in (g if isinstance(g, (tuple, list)) else (g,)):
        stop(gg, x=X(k1))
    return g
