"""Herramientas de decoración del remaster.

Casi todo viene de la V3 (que ya se probó en el juego): piezas básicas, sistema de color con
canales copia, triggers y bucles. Lo nuevo:
- Capas por escena (Layer): cada escenario construye su cielo, ciudad lejana y estructuras medias
  cerca de donde se ve, esperando muy abajo; al empezar su escena sube y sigue al jugador (con
  parallax) solo mientras dura. Así solo se mueven los objetos de la escena que está en pantalla.
- Caras 3D: triángulos, paralelogramos y trapecios para cubos, cajas y túneles en perspectiva.
- Trigger de escala (2.2) y de desplazamiento de cámara (2.2).
- Marcas para el modo de bajo detalle (opción "High Detail" del juego).
- Una tabla de sincronización que se llena mientras se arma el nivel.
"""
from __future__ import annotations

import math
import random

from close_to_me import X, BEAT, SPEED, K
from gdlevel import (Level, b64_text, B5, B4, B3, B2, B1, T1, T2, BG, GROUND, GROUND2, LINE,
                     T_COLOR, T_MOVE, T_PULSE, T_ALPHA, T_TOGGLE, T_SPAWN, T_ROTATE, T_SHAKE, T_ZOOM, T_STOP,
                     EASE_NONE, EASE_IN_OUT, EASE_IN, EASE_OUT, SINE_IN_OUT, PASSABLE, NO_TOUCH)

L = Level(
    name="NEON OVERDRIVE V3 UR",      # el juego admite 20 letras (UR = Ultimate Remaster)
    description=("Remaster sincronizado con Close to Me (my!lane). Viene con la cancion 80273: "
                 "cambia la musica con Jukebox desde el segundo 0."),
    official_song=0,
    custom_song=80273,  # Animation Warrior Theme (el usuario reemplaza ese archivo por Close to Me)
)
rng = random.Random(20261221)

LEVEL_END = X(318.6)           # nada se coloca más allá (el nivel termina con la canción)
P0 = 15.0                      # x donde arrancan los triggers globales
CAM_LEFT = 280.0               # del borde izquierdo de la pantalla al jugador (zoom 1)
SCREEN_W = 760.0               # ancho visible en un celular 20:9 con zoom 1 (con un poco de sobra)
PARK = 1400.0                  # lo que espera fuera de escena está esta distancia abajo
HIGH_DETAIL = 103              # opción "High Detail": el modo de bajo detalle (LDM) la oculta
T_SCALE, T_CAM_OFFSET = 2067, 1916

BLACK, WHITE = (0, 0, 0), (255, 255, 255)


def sec(beats: float) -> float:
    """segundos que duran 'beats' beats."""
    return beats * 60.0 / 126.0


def mix(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def _num(n):
    return str(int(n)) if float(n).is_integer() else f"{n:.3f}".rstrip("0").rstrip(".")


def hsv(h=0.0, s=1.0, v=1.0):
    """Texto HSV del juego: tono a saturación(x) a valor(x) a 0 a 0."""
    return f"{_num(h)}a{_num(s)}a{_num(v)}a0a0"


# ============================== canales de color ==============================
# Base: los únicos que cambian por escena (con triggers de color)
C_MAIN, C_ACC, C_HOT, C_SKYHI, C_SPIKE, C_TEXT = 1, 2, 3, 4, 5, 6
# Copias del cielo (BG): lejos = más claro y menos saturado (niebla); cerca = más oscuro
(C_MASK, C_FAR, C_FARD, C_MID, C_MIDD, C_NEAR, C_BFILL, C_DEEP, C_FG, C_SMOKE, C_CLOUD,
 C_CLOUDD) = range(10, 22)
# Copias del neón principal
(C_LINE, C_LINE2, C_GLOW, C_GLOW2, C_HAZE, C_CORE, C_BEAM, C_FARLIT, C_MIDLIT, C_EQ, C_DISCO,
 C_PLANET, C_PLANETD) = range(22, 35)
# Copias del acento
C_ACCL, C_ACCG, C_ACCD, C_WIN, C_PART, C_RINGP = range(35, 41)
# Copias del color cálido (soles, lámparas, núcleo)
C_SUN, C_SUNLO, C_HOTL, C_HOTG, C_HOTG2, C_HOTB, C_MOOND = range(41, 48)
# Copias del horizonte
C_HORIZ, C_HORIZ2 = 48, 49
# Fijos
C_STAR, C_HIDE, C_WHITE, C_RED, C_REDG, C_BLACKOUT, C_FLASH = 50, 51, 52, 53, 54, 55, 56
# Caras 3D (copias del neón principal y del cielo, para que se recoloreen solas)
C_FACE_TOP, C_FACE_SIDE, C_FACE_FRONT, C_EDGE3D = 57, 58, 59, 60
C_ACC_TOP, C_ACC_SIDE = 61, 62
# Reactor del Industrial Core y NEON CORE: canal propio para sus estados (apagado, encendido,
# sobrecarga) sin tocar el resto de la escena
C_REACT, C_REACTL, C_REACTG, C_REACTG2 = 63, 64, 65, 66

# canal -> (canal fuente, HSV, opacidad, blending)
COPIES = {
    C_MASK: (BG, hsv(), 1, False),
    C_FAR: (BG, hsv(s=0.7, v=1.75), 1, False),
    C_FARD: (BG, hsv(s=0.75, v=1.35), 1, False),
    C_MID: (BG, hsv(s=0.9, v=0.9), 1, False),
    C_MIDD: (BG, hsv(v=0.62), 1, False),
    C_NEAR: (BG, hsv(v=0.5), 1, False),
    C_BFILL: (BG, hsv(v=0.32), 1, False),
    C_DEEP: (BG, hsv(v=0.75), 1, False),
    C_FG: (BG, hsv(v=0.2), 1, False),
    C_SMOKE: (BG, hsv(s=0.4, v=2.2), 0.4, False),
    C_CLOUD: (C_SKYHI, hsv(s=0.45, v=0.5), 0.45, False),
    C_CLOUDD: (BG, hsv(s=0.8, v=0.7), 0.8, False),
    C_LINE: (C_MAIN, hsv(), 1, True),
    C_LINE2: (C_MAIN, hsv(), 0.42, True),
    C_GLOW: (C_MAIN, hsv(), 0.5, True),
    C_GLOW2: (C_MAIN, hsv(), 0.2, True),
    C_HAZE: (C_MAIN, hsv(s=0.8), 0.13, True),
    C_CORE: (C_MAIN, hsv(s=0.22), 1, True),
    C_BEAM: (C_MAIN, hsv(s=0.5), 0.12, True),
    C_FARLIT: (C_MAIN, hsv(s=0.6), 0.55, True),
    C_MIDLIT: (C_MAIN, hsv(), 0.38, True),
    C_EQ: (C_MAIN, hsv(), 0.5, True),
    C_DISCO: (C_MAIN, hsv(s=0.18, v=0.62), 1, False),
    C_PLANET: (C_MAIN, hsv(s=0.65, v=0.72), 1, False),
    C_PLANETD: (C_MAIN, hsv(s=0.8, v=0.3), 1, False),
    C_ACCL: (C_ACC, hsv(), 1, True),
    C_ACCG: (C_ACC, hsv(), 0.45, True),
    C_ACCD: (C_ACC, hsv(), 0.6, True),
    C_WIN: (C_ACC, hsv(s=0.5), 0.75, True),
    C_PART: (C_ACC, hsv(s=0.45), 0.8, True),
    C_RINGP: (C_ACC, hsv(s=0.55, v=0.8), 0.85, False),
    C_SUN: (C_HOT, hsv(), 1, False),
    C_SUNLO: (C_HOT, hsv(h=-45, s=1.15), 1, False),
    C_HOTL: (C_HOT, hsv(s=0.6), 1, True),
    C_HOTG: (C_HOT, hsv(), 0.5, True),
    C_HOTG2: (C_HOT, hsv(), 0.2, True),
    C_HOTB: (C_HOT, hsv(s=0.6), 0.12, True),
    C_MOOND: (C_HOT, hsv(s=0.55, v=0.3), 1, False),
    C_HORIZ: (C_SKYHI, hsv(), 0.42, True),
    C_HORIZ2: (C_SKYHI, hsv(), 0.2, True),
    # caras de los cubos 3D: arriba clara, lado media, frente oscura (y el borde de neón)
    C_FACE_TOP: (C_MAIN, hsv(s=0.75, v=0.55), 1, False),
    C_FACE_SIDE: (C_MAIN, hsv(s=0.9, v=0.32), 1, False),
    C_FACE_FRONT: (BG, hsv(v=0.55), 1, False),
    C_EDGE3D: (C_MAIN, hsv(s=0.5), 0.85, True),
    C_ACC_TOP: (C_ACC, hsv(s=0.75, v=0.55), 1, False),
    C_ACC_SIDE: (C_ACC, hsv(s=0.9, v=0.3), 1, False),
    C_REACTL: (C_REACT, hsv(s=0.5), 1, True),
    C_REACTG: (C_REACT, hsv(), 0.5, True),
    C_REACTG2: (C_REACT, hsv(), 0.2, True),
}
# canal -> (color, opacidad, blending)
FIXED = {
    C_SPIKE: (WHITE, 1, False), C_TEXT: (WHITE, 1, False), C_STAR: (WHITE, 0.85, True),
    C_HIDE: (BLACK, 0, False), C_WHITE: (WHITE, 1, True), C_RED: ((255, 40, 60), 1, True),
    C_REDG: ((255, 40, 60), 0.4, True),
    # cortinas para apagones y destellos: empiezan invisibles (opacidad 0) y se usan con alpha
    C_BLACKOUT: (BLACK, 1, False), C_FLASH: (WHITE, 1, True),
}
BASE_STYLE = {BG: (1, False), GROUND: (1, False), GROUND2: (1, False), LINE: (1, True),
              C_MAIN: (1, False), C_ACC: (1, False), C_HOT: (1, False), C_SKYHI: (1, False),
              C_REACT: (1, False)}


def palette(bg, main, acc, hot, skyhi):
    return {BG: bg, GROUND: mix(bg, BLACK, 0.55), GROUND2: mix(mix(bg, main, 0.18), BLACK, 0.35),
            LINE: main, C_MAIN: main, C_ACC: acc, C_HOT: hot, C_SKYHI: skyhi}


# ============================== ayudantes de objetos ==============================
def put(oid, x, y, ch=None, ch2=None, sx=1.0, sy=1.0, rot=0.0, layer=None, z=None, groups=None,
        fx=False, fy=False, fixed=False, extra=None, solid=False, hd=False, ohsv=None):
    o = {1: oid, 2: round(x, 2), 3: round(y, 2)}
    if not solid:   # TODA la deco: que el jugador la atraviese
        o[PASSABLE] = 1
        o[NO_TOUCH] = 1
    if ch is not None:
        o[21] = ch
        o[22] = ch if ch2 is None else ch2
    if layer is not None:
        o[24] = layer
    if z is not None:
        o[25] = int(z)
    if abs(sx - 1) > 1e-6 or abs(sy - 1) > 1e-6:
        o[128] = round(sx, 3)
        o[129] = round(sy, 3)
    rot = round(rot, 2) % 360
    if rot:
        o[6] = rot
    if fx:
        o[4] = 1
    if fy:
        o[5] = 1
    if groups:
        o[57] = list(dict.fromkeys(groups))
    if fixed:          # deco que se mueve con el jugador: sin efectos de entrada ni desvanecido
        o[64] = 1
        o[67] = 1
    if hd:
        o[HIGH_DETAIL] = 1
    if ohsv:           # ajuste HSV propio de este objeto (sobre el color de su canal)
        o[41] = 1
        o[43] = ohsv
        o[42] = 1
        o[44] = ohsv
    if extra:
        o.update(extra)
    if o[2] > LEVEL_END:
        raise ValueError(f"objeto fuera del nivel en x={o[2]}")
    return L.add_obj(o)


def rect(x0, y0, x1, y1, ch, **kw):
    if x1 - x0 < 0.05 or y1 - y0 < 0.05:
        return None
    return put(211, (x0 + x1) / 2, (y0 + y1) / 2, ch, sx=(x1 - x0) / 30, sy=(y1 - y0) / 30, **kw)


def seg(xa, ya, xb, yb, ch, thick=1.0, oid=1202, **kw):
    """Línea recta de (xa,ya) a (xb,yb). 1202 = 3 de grosor, 468 = 1.5, 1753 = 1, 1754 = 0.5.
    Ojo: es una pieza estirada; no la metas en un grupo que gire con triggers."""
    length = math.hypot(xb - xa, yb - ya)
    ang = math.degrees(math.atan2(yb - ya, xb - xa))
    return put(oid, (xa + xb) / 2, (ya + yb) / 2, ch, sx=max(length, 0.5) / 30, sy=thick,
               rot=-ang, **kw)


def polyline(pts, ch, closed=False, **kw):
    out = []
    pp = list(pts) + ([pts[0]] if closed else [])
    for (xa, ya), (xb, yb) in zip(pp, pp[1:]):
        out.append(seg(xa, ya, xb, yb, ch, **kw))
    return out


GLOW_SIZE = {1888: 59.0, 1886: 40.0, 1887: 20.0}


def glow(x, y, w, h, ch, oid=1888, **kw):
    """Brillo radial de w x h unidades (si w == h la escala es pareja y se puede girar)."""
    base = GLOW_SIZE[oid]
    return put(oid, x, y, ch, sx=w / base, sy=h / base, **kw)


def dot(x, y, d, ch, oid=1764, **kw):
    return put(oid, x, y, ch, sx=d / 8, sy=d / 8, **kw)


def diamond(x, y, s, ch, **kw):
    """Rombo lleno de s unidades de lado (cuadro girado 45: escala pareja, se puede girar)."""
    return put(211, x, y, ch, sx=s / 30, sy=s / 30, rot=45, **kw)


# cuartos de anillo (1835/1836) y de círculo relleno (1837/1838): centro del círculo en (+h, -h)
ARC_HALF = {1835: 15.0, 1836: 7.5, 1837: 15.0, 1838: 7.5}


def arc(cx, cy, r, ang, ch, oid=1835, **kw):
    """Un cuarto (de anillo o de círculo) de radio r con centro (cx,cy), girado ang grados."""
    h = ARC_HALF[oid]
    s = r / (2 * h)
    a = math.radians(ang)
    ox, oy = h * s, -h * s
    rx = ox * math.cos(a) + oy * math.sin(a)
    ry = -ox * math.sin(a) + oy * math.cos(a)
    return put(oid, cx - rx, cy - ry, ch, sx=s, sy=s, rot=ang, **kw)


def ring(cx, cy, r, ch, oid=1835, parts=(0, 1, 2, 3), rot0=0.0, **kw):
    """Anillo con cuartos de escala pareja (se puede girar con triggers)."""
    return [arc(cx, cy, r, rot0 + 90 * i, ch, oid=oid, **kw) for i in parts]


def disc(cx, cy, r, ch, parts=(0, 1, 2, 3), overlap=0.4, oid=1837, **kw):
    """Círculo relleno con cuartos. parts: 0 arriba-izq, 1 arriba-der, 2 abajo-der, 3 abajo-izq."""
    out = []
    for i in parts:
        dx = overlap if i in (0, 3) else -overlap
        dy = -overlap if i in (0, 1) else overlap
        out.append(arc(cx + dx, cy + dy, r, 90 * i, ch, oid=oid, **kw))
    return out


def ellipse_arc(cx, cy, rx, ry, quad, ch, oid=1835, tilt=0.0, **kw):
    """Cuarto de elipse (0 arriba-izq, 1 arriba-der, 2 abajo-der, 3 abajo-izq). Usa volteo y
    escala desigual: es solo para piezas que NO giran con triggers."""
    h = ARC_HALF[oid]
    sx, sy = rx / (2 * h), ry / (2 * h)
    flx, fly = quad in (1, 2), quad in (2, 3)
    ox = h * sx * (1 if flx else -1)
    oy = h * sy * (-1 if fly else 1)
    a = math.radians(tilt)
    px = ox * math.cos(a) + oy * math.sin(a)
    py = -ox * math.sin(a) + oy * math.cos(a)
    return put(oid, cx + px, cy + py, ch, sx=sx, sy=sy, rot=tilt, fx=flx, fy=fly, **kw)


def thin_ring(cx, cy, r, ch, n=36, thick=1.0, oid=1753, gap_every=0, **kw):
    """Anillo delgado con segmentos (piezas estiradas: NO girarlo con triggers)."""
    out = []
    for i in range(n):
        if gap_every and i % gap_every == gap_every - 1:
            continue
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        out.append(seg(cx + r * math.cos(a0), cy + r * math.sin(a0), cx + r * math.cos(a1),
                       cy + r * math.sin(a1), ch, thick=thick, oid=oid, **kw))
    return out


def dot_ring(cx, cy, r, n, d, ch, big_every=0, big=1.8, **kw):
    """Anillo de puntos (escala pareja: se puede girar)."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        dd = d * big if big_every and i % big_every == 0 else d
        out.append(dot(cx + r * math.cos(a), cy + r * math.sin(a), dd, ch, **kw))
    return out


def glow_chain(x0, y0, ang, length, w0, w1, ch, n=7, **kw):
    """Haz de luz suave hecho con brillos redondos (escala pareja: se puede girar)."""
    a = math.radians(ang)
    out = []
    for i in range(n):
        t = (i + 0.5) / n
        w = w0 + (w1 - w0) * t
        out.append(glow(x0 + length * t * math.cos(a), y0 + length * t * math.sin(a), w, w, ch, **kw))
    return out


def cone(ax, ay, H, W, ch, tilt=0.0, **kw):
    """Cono de luz con punta en (ax,ay) que baja H y se abre W hacia cada lado (dos triángulos
    694). tilt lo inclina (grados, horario). Pieza estática."""
    sx, sy = H / 60, W / 30
    out = []
    for side in (1, -1):
        ox, oy = side * W / 2, -H / 2
        a = math.radians(tilt)
        px = ox * math.cos(a) + oy * math.sin(a)
        py = -ox * math.sin(a) + oy * math.cos(a)
        out.append(put(694, ax + px, ay + py, ch, sx=sx, sy=sy, rot=90 + tilt, fy=(side < 0), **kw))
    return out


def text(x, y, s, ch, scale, layer=B1, z=0, **kw):
    """Texto con la letra del juego (Pusab)."""
    return put(914, x, y, ch, sx=scale, sy=scale, layer=layer, z=z, extra={31: b64_text(s)}, **kw)


# ---------------- caras 3D (todo estático: llevan volteos y escalas desiguales) ----------------
# 693 es un triángulo rectángulo de 30x30 con el ángulo recto abajo a la derecha (◢).
_TRI_FLIP = {"br": (False, False), "bl": (True, False), "tr": (False, True), "tl": (True, True)}


def tri(x0, y0, x1, y1, corner, ch, **kw):
    """Triángulo rectángulo que llena la mitad de la caja (x0,y0)-(x1,y1) con el ángulo recto en
    'corner' (br, bl, tr, tl)."""
    if x1 - x0 < 0.05 or y1 - y0 < 0.05:
        return None
    fx_, fy_ = _TRI_FLIP[corner]
    return put(693, (x0 + x1) / 2, (y0 + y1) / 2, ch, sx=(x1 - x0) / 30, sy=(y1 - y0) / 30,
               fx=fx_, fy=fy_, **kw)


def para_v(x0, y0, y1, dx, dy, ch, **kw):
    """Cara lateral de una caja (paralelogramo con lados verticales): el lado izquierdo va de
    (x0,y0) a (x0,y1) y el derecho está corrido (dx,dy) con dx, dy > 0."""
    tri(x0, y0, x0 + dx, y0 + dy, "tl", ch, **kw)
    rect(x0, y0 + dy, x0 + dx, y1, ch, **kw)
    tri(x0, y1, x0 + dx, y1 + dy, "br", ch, **kw)


def para_h(x0, x1, y0, dx, dy, ch, **kw):
    """Cara de arriba de una caja (paralelogramo con lados horizontales): el borde de abajo va de
    (x0,y0) a (x1,y0) y el de arriba está corrido (dx,dy) con dx, dy > 0."""
    tri(x0, y0, x0 + dx, y0 + dy, "br", ch, **kw)
    rect(x0 + dx, y0, x1, y0 + dy, ch, **kw)
    tri(x1, y0, x1 + dx, y0 + dy, "tl", ch, **kw)


def trap_h(xa0, xa1, ya, xb0, xb1, yb, ch, **kw):
    """Trapecio con lados paralelos horizontales: abajo de xa0 a xa1 en ya, arriba de xb0 a xb1 en
    yb (ya < yb). Sirve para pisos y techos en perspectiva."""
    lo, hi = max(xa0, xb0), min(xa1, xb1)
    rect(lo, ya, hi, yb, ch, **kw)
    if xa0 < xb0:
        tri(xa0, ya, xb0, yb, "br", ch, **kw)
    elif xb0 < xa0:
        tri(xb0, ya, xa0, yb, "tr", ch, **kw)
    if xa1 > xb1:
        tri(xb1, ya, xa1, yb, "bl", ch, **kw)
    elif xb1 > xa1:
        tri(xa1, ya, xb1, yb, "tl", ch, **kw)


def trap_v(ya0, ya1, xa, yb0, yb1, xb, ch, **kw):
    """Trapecio con lados paralelos verticales: a la izquierda de ya0 a ya1 en xa, a la derecha de
    yb0 a yb1 en xb (xa < xb). Sirve para paredes en perspectiva."""
    lo, hi = max(ya0, yb0), min(ya1, yb1)
    rect(xa, lo, xb, hi, ch, **kw)
    if ya0 < yb0:
        tri(xa, ya0, xb, yb0, "tl", ch, **kw)
    elif yb0 < ya0:
        tri(xa, yb0, xb, ya0, "tr", ch, **kw)
    if ya1 > yb1:
        tri(xa, yb1, xb, ya1, "bl", ch, **kw)
    elif yb1 > ya1:
        tri(xa, ya1, xb, yb1, "br", ch, **kw)


class Plane:
    """Objetos que comparten grupos (capas de escena, piezas centrales...)."""

    def __init__(self, *groups, fixed=True):
        self.groups = [g for g in groups if g]
        self.fixed = fixed

    def kw(self, *extra):
        return {"groups": self.groups + [g for g in extra if g], "fixed": self.fixed}


# ============================== triggers ==============================
_bank = [0]


def _bank_pos():
    """Los triggers activados por spawn se guardan fuera de la vista (arriba, al inicio)."""
    i = _bank[0]
    _bank[0] += 1
    return 45 + 30 * (i % 40), 1515 + 30 * (i // 40)


_trig_y = {}


def _pos_y(x):
    key = round(x / 30)
    n = _trig_y.get(key, 0)
    _trig_y[key] = n + 1
    return 375 + 30 * n


def trig(oid, x=None, *, group=None, **props):
    if group is not None:
        tx, ty = _bank_pos()
        obj = {1: oid, 2: tx, 3: ty, 36: 1, 57: [group], 62: 1, 87: 1}
    else:
        x = round(min(max(x, P0), LEVEL_END), 2)
        obj = {1: oid, 2: x, 3: _pos_y(x), 36: 1}
    for k, v in props.items():
        obj[int(k[1:])] = v
    return L.add_obj(obj)


def move(target, dx, dy, dur, x=None, group=None, easing=EASE_NONE, lock_x=False, mod_x=None):
    props = dict(k51=target, k28=round(dx, 2), k29=round(dy, 2), k10=round(dur, 3), k30=easing)
    if easing:
        props["k85"] = 2
    if lock_x:
        props["k58"] = 1
        if mod_x is not None:
            props["k143"] = round(mod_x, 3)
    return trig(T_MOVE, x, group=group, **props)


def rotate(target, center, degrees, dur, x=None, group=None, easing=EASE_NONE):
    props = dict(k51=target, k68=round(degrees, 2), k69=0, k70=0, k10=round(dur, 3), k30=easing)
    if center:
        props["k71"] = center
    if easing:
        props["k85"] = 2
    return trig(T_ROTATE, x, group=group, **props)


def alpha(target, opacity, dur, x=None, group=None):
    return trig(T_ALPHA, x, group=group, k51=target, k35=round(opacity, 3), k10=round(dur, 3))


def toggle(target, on, x=None, group=None):
    """Muestra (on) u oculta un grupo de golpe. No choca con alpha: un objeto puede estar en un grupo
    con alpha y además en uno que se prende/apaga."""
    props = dict(k51=target)
    if on:
        props["k56"] = 1
    return trig(T_TOGGLE, x, group=group, **props)


def reveal(start, x_on):
    """Oculta desde el inicio del nivel los objetos puestos desde L.objects[start:] y los muestra de
    golpe en x_on (la deco cercana de una escena no debe asomarse, apagada, en la escena anterior)."""
    grp = L.new_group()
    n = 0
    for o in L.objects[start:]:
        if o.get(36) == 1:
            continue
        o[57] = list(o.get(57, [])) + [grp]
        n += 1
    if n:
        toggle(grp, False, x=P0)
        toggle(grp, True, x=x_on)
    return grp


def spawn(target, delay=0.0, x=None, group=None):
    props = dict(k51=target)
    if delay:
        props["k63"] = round(delay, 3)
    return trig(T_SPAWN, x, group=group, **props)


def stop(target, x=None, group=None):
    """Detiene los triggers (bucles, movimientos) que lanzó el grupo 'target'."""
    return trig(T_STOP, x, group=group, k51=target)


def pulse(target, rgb, fin, hold, fout, x=None, group=None, is_group=False):
    props = dict(k51=target, k7=rgb[0], k8=rgb[1], k9=rgb[2], k45=fin, k46=hold, k47=fout)
    if is_group:
        props["k52"] = 1
    return trig(T_PULSE, x, group=group, **props)


def pulse_hsv(target, h, fin, hold, fout, x=None, group=None):
    return trig(T_PULSE, x, group=group, k51=target, k45=fin, k46=hold, k47=fout, k48=1, k49=h)


def color(channel, rgb, dur, x):
    op, blend = BASE_STYLE[channel]
    props = dict(k23=channel, k7=rgb[0], k8=rgb[1], k9=rgb[2], k10=round(dur, 3), k35=op)
    if blend:
        props["k17"] = 1
    return trig(T_COLOR, x, **props)


def shake(strength, dur, x, interval=0.0):
    props = dict(k75=strength, k10=dur)
    if interval:
        props["k84"] = interval
    return trig(T_SHAKE, x, **props)


def zoom(zv, dur, x, easing=EASE_IN_OUT):
    return trig(T_ZOOM, x, k371=zv, k10=round(dur, 3), k30=easing, k85=2)


def scale(target, center, s, dur, x=None, group=None, easing=EASE_NONE):
    """Trigger de escala (2.2): multiplica el tamaño del grupo por s alrededor del objeto 'center'
    (sin centro, cada pieza crece en su lugar)."""
    props = dict(k51=target, k150=round(s, 4), k151=round(s, 4), k10=round(dur, 3), k30=easing,
                 k85=2)
    if center:
        props["k71"] = center
    return trig(T_SCALE, x, group=group, **props)


def cam_offset(dx, dy, dur, x, easing=EASE_IN_OUT):
    """Desplazamiento de cámara (2.2). Solo se usa donde no hay obstáculos."""
    return trig(T_CAM_OFFSET, x, k28=round(dx, 2), k29=round(dy, 2), k10=round(dur, 3),
                k30=easing, k85=2)


def loop(period, build, kick_x=P0, kick_delay=0.0):
    """Ciclo infinito: build(grupo) agrega los triggers del ciclo; un spawn al final relanza."""
    g = L.new_group()
    build(g)
    spawn(g, period, group=g)
    spawn(g, kick_delay, x=kick_x)
    return g


def pingpong(period, build_a, build_b, kick_x=P0, kick_delay=0.0):
    ga, gb = L.new_group(), L.new_group()
    build_a(ga)
    spawn(gb, period, group=ga)
    build_b(gb)
    spawn(ga, period, group=gb)
    spawn(ga, kick_delay, x=kick_x)
    return ga, gb


def blinkers(n, lo=0.15, periods=(0.9, 1.3, 1.7, 2.3), kick_x=P0):
    """n grupos que parpadean (alpha) con periodos distintos."""
    groups = []
    for i in range(n):
        grp = L.new_group()
        p = periods[i % len(periods)]
        pingpong(p,
                 lambda g, grp=grp, p=p: alpha(grp, lo, p * 0.7, group=g),
                 lambda g, grp=grp, p=p: alpha(grp, 1, p * 0.7, group=g),
                 kick_x=kick_x, kick_delay=0.17 * i)
        groups.append(grp)
    return groups


def spin_loop(target, center, deg, period, kick_x=P0, kick_delay=0.0):
    """Giro continuo (deg grados cada 'period' segundos). Regresa el grupo del bucle."""
    return loop(period, lambda g: rotate(target, center, deg, period, group=g), kick_x=kick_x,
                kick_delay=kick_delay)


def bob(target, dy, period, delay=0.0, kick_x=P0, dx=0.0):
    """Sube y baja suave."""
    return pingpong(period,
                    lambda g: move(target, dx, dy, period, group=g, easing=SINE_IN_OUT),
                    lambda g: move(target, -dx, -dy, period, group=g, easing=SINE_IN_OUT),
                    kick_x=kick_x, kick_delay=delay)


def flow(target, dx, dy, period, delay=0.0, kick_x=P0):
    """Avanza (dx,dy) y regresa de golpe: para cosas que fluyen sin fin (luces, autos, datos)."""
    ga, gb = L.new_group(), L.new_group()
    move(target, dx, dy, period, group=ga)
    spawn(gb, period, group=ga)
    move(target, -dx, -dy, 0, group=gb)
    spawn(ga, 0.01, group=gb)
    spawn(ga, delay, x=kick_x)
    return ga


def rise_fade(target, dy, period, delay=0.0, kick_x=P0, dx=0.0):
    """Partículas: suben dy mientras se desvanecen y reaparecen abajo."""
    ga, gb = L.new_group(), L.new_group()
    move(target, dx, dy, period, group=ga)
    alpha(target, 0, period, group=ga)
    spawn(gb, period, group=ga)
    move(target, -dx, -dy, 0, group=gb)
    alpha(target, 1, 0, group=gb)
    spawn(ga, 0.03, group=gb)
    spawn(ga, delay, x=kick_x)
    return ga


def scale_flow(target, center, s, period, delay=0.0, kick_x=P0):
    """Crece s veces alrededor de 'center' y regresa de golpe (túneles que avanzan)."""
    ga, gb = L.new_group(), L.new_group()
    scale(target, center, s, period, group=ga, easing=EASE_IN)
    spawn(gb, period, group=ga)
    scale(target, center, 1.0 / s, 0, group=gb)
    spawn(ga, 0.01, group=gb)
    spawn(ga, delay, x=kick_x)
    return ga


def runners(n, period, lo=0.1, kick_x=P0, fade=None):
    """n grupos que se encienden uno tras otro (luces que corren). Regresa los grupos."""
    gs = [L.new_group() for _ in range(n)]
    step = period / n
    fade = fade if fade is not None else period * 0.8

    def build(g):
        for i, grp in enumerate(gs):
            sub = L.new_group()
            alpha(grp, 1, 0.04, group=sub)
            alpha(grp, lo, fade, group=sub)
            spawn(sub, step * i, group=g)
    for grp in gs:
        alpha(grp, lo, 0, x=P0)
    loop(period, build, kick_x=kick_x)
    return gs


# ============================== capas por escena ==============================
class Layer:
    """Una capa de una escena. Se construye cerca de su escena y espera PARK abajo; al llegar
    x_on sube y sigue al jugador con desplazamiento 'mod' (1 = fija a la pantalla, 0.9 = lejana...)
    hasta x_off, donde se hunde o se queda atrás.

    bx(rel): x de construcción para algo que debe verse a 'rel' unidades del borde izquierdo de la
    pantalla en el momento x_on. Las y se escriben tal como se verán: al final, layer_triggers()
    baja todos los objetos de la capa a su lugar de espera."""

    def __init__(self, name, k_on, k_off, mod=1.0, enter="cut", exit="sink", lead=0.0,
                 enter_beats=2.0, exit_beats=1.0, drop=PARK):
        self.name = name
        self.k_on, self.k_off = k_on, k_off
        self.x_on = max(P0 + 1, X(k_on) - lead)
        self.x_off = min(X(k_off), LEVEL_END - 5)
        self.mod = mod
        self.enter, self.exit = enter, exit
        self.enter_beats, self.exit_beats = enter_beats, exit_beats
        self.drop = drop
        self.g = L.new_group()          # grupo de toda la capa (se mueve)
        self.left = self.x_on - CAM_LEFT
        LAYERS.append(self)

    def bx(self, rel):
        return self.left + rel

    def by(self, y):
        return y

    def plane(self, *extra):
        return Plane(self.g, *extra)

    def span(self, margin=160.0):
        """Rango de 'rel' que llega a verse mientras la capa está activa (con zoom hasta 0.8)."""
        drift = (1 - self.mod) * (self.x_off - self.x_on + SPEED * 2)
        return -margin, SCREEN_W / 0.8 + margin + drift

    def triggers(self):
        dur = (self.x_off - self.x_on) / SPEED + 4.0
        # seguir al jugador (con parallax) desde x_on
        if self.mod >= 0.999:
            move(self.g, 0, 0, dur, x=self.x_on, lock_x=True)
        else:
            move(self.g, 0, 0, dur, x=self.x_on, lock_x=True, mod_x=self.mod)
        # entrada ("none": ya está en su lugar desde el inicio, con drop=0)
        if self.enter == "none":
            pass
        elif self.enter == "cut":
            move(self.g, 0, self.drop, 0, x=self.x_on)
        elif self.enter == "rise":       # sube desde abajo de la pantalla
            move(self.g, 0, self.drop - 420, 0, x=self.x_on)
            move(self.g, 0, 420, sec(self.enter_beats), x=self.x_on + 1, easing=EASE_OUT)
        elif self.enter == "drop":       # baja desde arriba
            move(self.g, 0, self.drop + 420, 0, x=self.x_on)
            move(self.g, 0, -420, sec(self.enter_beats), x=self.x_on + 1, easing=EASE_OUT)
        # salida
        if self.exit == "sink":
            move(self.g, 0, -420, sec(self.exit_beats), x=self.x_off, easing=EASE_IN)
            move(self.g, 0, -(self.drop - 420), 0, x=self.x_off + SPEED * sec(self.exit_beats) + 2)
        elif self.exit == "lift":
            move(self.g, 0, 420, sec(self.exit_beats), x=self.x_off, easing=EASE_IN)
            move(self.g, 0, -(self.drop + 420), 0, x=self.x_off + SPEED * sec(self.exit_beats) + 2)
        elif self.exit == "cut":
            move(self.g, 0, -self.drop, 0, x=self.x_off)
        # "stay": se queda (por ejemplo el final)


LAYERS: list[Layer] = []


def layer_triggers():
    """Baja cada capa a su lugar de espera y agrega sus triggers (una sola vez, al final).
    Las capas que empiezan con el nivel tendrían piezas en x negativa (a la izquierda de la
    pantalla): se guardan corridas a la derecha y un move instantáneo al inicio las regresa."""
    by_group = {lay.g: lay for lay in LAYERS}
    min_x = {}
    for o in L.objects:
        if o.get(36) == 1:
            continue
        for gr in o.get(57, ()):
            lay = by_group.get(gr)
            if lay is not None:
                o[3] = round(o[3] - lay.drop, 2)
                min_x[gr] = min(min_x.get(gr, 1e9), o[2])
                break
    for lay in LAYERS:
        shift = 0.0
        if min_x.get(lay.g, 1e9) < 5:
            shift = math.ceil(5 - min_x[lay.g])
            for o in L.objects:
                if o.get(36) != 1 and lay.g in o.get(57, ()):
                    o[2] = round(o[2] + shift, 2)
            move(lay.g, -shift, 0, 0, x=P0)
        lay.triggers()


# ============================== tabla de sincronización ==============================
SYNC: list[tuple] = []


def note(k, section, music, animation, effect="", camera="", trigger=""):
    """Anota un momento para la tabla de sincronización (docs)."""
    SYNC.append((float(k), section, music, animation, effect, camera, trigger))


# ============================== revisiones ==============================
def prune_dead_triggers():
    """Quita triggers que mueven, giran, escalan o desvanecen grupos sin objetos, y luego (en
    vueltas) los spawn que se quedan sin nada que lanzar."""
    deco_groups = {gr for o in L.objects if o.get(36) != 1 for gr in o.get(57, [])}
    keep = []
    for o in L.objects:
        if o.get(36) == 1 and o.get(51) is not None and o[51] not in deco_groups and (
                o[1] in (T_MOVE, T_ALPHA, T_ROTATE, T_SCALE, T_TOGGLE) or (o[1] == T_PULSE and o.get(52) == 1)):
            continue
        keep.append(o)
    while True:
        any_groups = {gr for o in keep for gr in o.get(57, [])}
        nxt = [o for o in keep if not (o.get(36) == 1 and o[1] == T_SPAWN and o.get(51) not in any_groups)]
        if len(nxt) == len(keep):
            break
        keep = nxt
    dropped = len(L.objects) - len(keep)
    L.objects[:] = keep
    return dropped


def check_collisions(items):
    """Lo único sin Passable debe ser el gameplay (bloques, picos, aros, portales)."""
    want = {(1 if it["kind"] == "block" else 8 if it["kind"] == "spike" else it["id"],
             round(it["x"], 2), round(it["y"], 2)) for it in items}
    got = [(o[1], o[2], o[3]) for o in L.objects if o.get(36) != 1 and not o.get(PASSABLE)]
    extra = [t for t in got if t not in want]
    if extra or len(got) != len(want):
        raise SystemExit(f"deco que choca con el jugador: {len(extra)} objetos, p. ej. {extra[:5]}")


def check_rotation_safety():
    """Una pieza estirada o volteada que gira con un trigger pierde su ángulo en el juego."""
    rotated = {o[51] for o in L.objects if o.get(1) == T_ROTATE}
    bad = []
    for o in L.objects:
        if o.get(36) == 1 or not rotated.intersection(o.get(57, [])):
            continue
        if o.get(128, 1) != o.get(129, 1) or o.get(4) or o.get(5):
            bad.append((o[1], o[2], o[3]))
    if bad:
        raise SystemExit(f"piezas estiradas o volteadas en grupos que giran: {len(bad)}, p. ej. {bad[:5]}")


def check_alpha_groups():
    """Un objeto no debe estar en dos grupos que cambian de opacidad (el resultado es incierto)."""
    faded = {o[51] for o in L.objects if o.get(1) == T_ALPHA}
    bad = [(o[1], o[2], o[3], [g for g in o.get(57, []) if g in faded]) for o in L.objects
           if o.get(36) != 1 and len(faded.intersection(o.get(57, []))) > 1]
    if bad:
        raise SystemExit(f"objetos en dos grupos con alpha: {len(bad)}, p. ej. {bad[:5]}")
