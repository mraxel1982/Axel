"""NEON OVERDRIVE V3: mismo gameplay; decoración rehecha con técnicas de niveles profesionales.

Corre:  python3 neon_overdrive_v3.py   -> escribe NEON_OVERDRIVE_V3.gmd (para importar con GDShare)

Qué cambia respecto a la V2
- Sistema de color como en los niveles pro: por sección solo cambian 4 colores base (cielo, neón
  principal, acento y luz cálida). Los demás canales son COPIAS con ajuste HSV, así que todo se
  recolorea solo. Valor por planos: lo lejano es claro y apagado (niebla), lo cercano oscuro, y el
  gameplay es lo más brillante de la pantalla.
- Luz por capas: núcleo blanco + tubo de color + brillo (neón), conos de luz, charcos de luz en el
  piso, destellos, bloom sobre la ciudad, rayos de luz y niebla de profundidad.
- Un escenario por sección: centro, autopista en el cielo, azoteas al atardecer, fábrica, club,
  ciberespacio, alerta roja, espacio, hiperimpulso, clímax, postcombustión y amanecer. Las capas
  del fondo cambian de tema solas mientras avanzas y cada sección tiene su pieza central animada
  (sol synthwave, luna, engranes, bola disco, núcleo, radar, planeta con anillos, túnel, eclipse).
- Arreglos de la V2 vistos en el video del juego:
  * Las piezas estiradas que giran con triggers perdían su ángulo (las rayitas horizontales
    alrededor de los portales). Ahora todo lo que gira usa piezas con escala pareja y el
    generador se detiene si alguna no la tiene.
  * El piso tapa todo lo que está abajo de y=0: ya no se pone deco ahí.
  * En modo cubo la pantalla llega hasta y~229: la deco se acomodó a esa altura.
- Toda la deco sigue siendo atravesable (Passable + No Touch) y nada del gameplay se mueve.
"""
from __future__ import annotations

import bisect
import math
import random
from pathlib import Path

import gameplay as gp
from gameplay import X, BEAT
from gdlevel import (Level, b64_text, B5, B4, B3, B2, B1, T1, T2, BG, GROUND, GROUND2, LINE,
                     T_COLOR, T_MOVE, T_PULSE, T_ALPHA, T_SPAWN, T_ROTATE, T_SHAKE, T_ZOOM,
                     EASE_NONE, EASE_IN_OUT, EASE_IN, EASE_OUT, SINE_IN_OUT, PASSABLE, NO_TOUCH)

OUT = Path(__file__).with_name("NEON_OVERDRIVE_V3.gmd")
rng = random.Random(3303)

L = Level(
    name="NEON OVERDRIVE V3",
    description="Version 3: deco profesional con un escenario por seccion. Cancion: Electroman Adventures.",
    official_song=12,  # Electroman Adventures
)

SPEED = 311.58                 # unidades por segundo a velocidad 1x
LEVEL_END = X(238.7)           # nada se coloca más allá (el nivel termina con la canción)
P0 = 15.0                      # x donde arrancan los triggers que amarran capas al jugador
CAM_LEFT = 280.0               # del borde izquierdo de la pantalla al jugador (zoom 1)
OFF = 700.0                    # las capas amarradas se construyen OFF unidades a la derecha
SKY0 = P0 - CAM_LEFT + OFF     # x (en construcción) del borde izquierdo de la pantalla al arrancar
FAR_MOD, MID_MOD = 0.9, 0.65   # qué tanto siguen al jugador la ciudad lejana y las estructuras medias
PARK = 1400.0                  # lo que no se usa espera esta distancia abajo (fuera de la pantalla)
RISE = 150.0                   # las piezas centrales suben esto al entrar
HIGH_DETAIL = 103              # opción "High Detail": el modo de bajo detalle (LDM) la oculta

BLACK, WHITE = (0, 0, 0), (255, 255, 255)


def mix(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def _num(n):
    return str(int(n)) if float(n).is_integer() else f"{n:.3f}".rstrip("0").rstrip(".")


def hsv(h=0.0, s=1.0, v=1.0):
    """Texto HSV del juego: tono a saturación(x) a valor(x) a 0 a 0."""
    return f"{_num(h)}a{_num(s)}a{_num(v)}a0a0"


# ============================== canales de color ==============================
# Base: los únicos que cambian por sección (con triggers de color)
C_MAIN, C_ACC, C_HOT, C_SKYHI, C_SPIKE, C_TEXT = 1, 2, 3, 4, 5, 6
# Copias del cielo (BG)
(C_MASK, C_FAR, C_FARD, C_MID, C_MIDD, C_NEAR, C_BFILL, C_DEEP, C_FG, C_SMOKE, C_CLOUD,
 C_CLOUDD) = range(10, 22)
# Copias del neón principal
(C_LINE, C_LINE2, C_GLOW, C_GLOW2, C_HAZE, C_CORE, C_BEAM, C_FARLIT, C_MIDLIT, C_EQ, C_DISCO,
 C_PLANET, C_PLANETD) = range(22, 35)
# Copias del acento
C_ACCL, C_ACCG, C_ACCD, C_WIN, C_PART, C_RINGP = range(35, 41)
# Copias del color cálido (soles, lámparas)
C_SUN, C_SUNLO, C_HOTL, C_HOTG, C_HOTG2, C_HOTB, C_MOOND = range(41, 48)
# Copias del horizonte
C_HORIZ, C_HORIZ2 = 48, 49
# Fijos
C_STAR, C_HIDE, C_WHITE, C_RED, C_REDG = 50, 51, 52, 53, 54

# canal -> (canal fuente, HSV, opacidad, blending)
COPIES = {
    # lejos = más claro y menos saturado (niebla); cerca = más oscuro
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
}
# canal -> (color, opacidad, blending)
FIXED = {
    C_SPIKE: (WHITE, 1, False), C_TEXT: (WHITE, 1, False), C_STAR: (WHITE, 0.85, True),
    C_HIDE: (BLACK, 0, False), C_WHITE: (WHITE, 1, True), C_RED: ((255, 40, 60), 1, True),
    C_REDG: ((255, 40, 60), 0.4, True),
}
BASE_STYLE = {BG: (1, False), GROUND: (1, False), GROUND2: (1, False), LINE: (1, True),
              C_MAIN: (1, False), C_ACC: (1, False), C_HOT: (1, False), C_SKYHI: (1, False)}


def palette(bg, main, acc, hot, skyhi):
    return {BG: bg, GROUND: mix(bg, BLACK, 0.55), GROUND2: mix(mix(bg, main, 0.18), BLACK, 0.35),
            LINE: main, C_MAIN: main, C_ACC: acc, C_HOT: hot, C_SKYHI: skyhi}


# beat donde empieza la sección -> paleta (cielo, neón, acento, luz cálida, horizonte)
PALETTES = {
    0: palette((16, 4, 40), (0, 230, 255), (255, 40, 190), (255, 196, 70), (255, 50, 150)),
    32: palette((4, 12, 46), (0, 160, 255), (0, 255, 210), (215, 235, 255), (30, 90, 255)),
    64: palette((40, 8, 26), (255, 140, 20), (255, 50, 120), (255, 160, 50), (255, 70, 40)),
    80: palette((4, 26, 14), (120, 255, 30), (0, 255, 170), (200, 255, 110), (30, 200, 80)),
    96: palette((20, 2, 50), (170, 90, 255), (0, 230, 255), (255, 120, 255), (140, 40, 255)),
    112: palette((2, 10, 40), (0, 180, 255), (255, 230, 0), (120, 220, 255), (0, 90, 210)),
    128: palette((42, 2, 8), (255, 40, 60), (255, 170, 0), (255, 110, 60), (210, 20, 30)),
    144: palette((10, 6, 30), (255, 190, 40), (0, 200, 255), (255, 215, 150), (130, 40, 210)),
    160: palette((8, 6, 26), (225, 225, 255), (255, 0, 140), (255, 255, 255), (120, 60, 255)),
    176: palette((34, 0, 52), (255, 0, 220), (255, 230, 0), (255, 210, 80), (255, 40, 160)),
    208: palette((2, 22, 28), (0, 255, 190), (255, 110, 0), (255, 140, 40), (255, 80, 0)),
    224: palette((58, 20, 70), (255, 150, 220), (255, 225, 150), (255, 215, 110), (255, 130, 90)),
}

THEME = {0: "city", 32: "highway", 64: "sunset", 80: "factory", 96: "club", 112: "cyber",
         128: "alert", 144: "space", 160: "hyper", 176: "climax", 208: "burn", 224: "sunrise"}


def section_of(k):
    k = max(k, 0)
    return max(b for b in PALETTES if b <= k)


def theme_of(k):
    return THEME[section_of(k)]


def mode_of(k):
    for k0, k1, m in gp.SECTIONS:
        if k0 <= k < k1:
            return m
    return "cube"


def sections_with(*themes):
    """Rangos (beat inicial, beat final) de las secciones con esos temas."""
    keys = sorted(THEME)
    out = []
    for i, k in enumerate(keys):
        if THEME[k] in themes:
            out.append((k, keys[i + 1] if i + 1 < len(keys) else 241))
    return out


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
    return put(211, (x0 + x1) / 2, (y0 + y1) / 2, ch, sx=(x1 - x0) / 30, sy=(y1 - y0) / 30, **kw)


def seg(xa, ya, xb, yb, ch, thick=1.0, oid=1202, **kw):
    """Línea recta de (xa,ya) a (xb,yb). 1202 = 3 de grosor, 468 = 1.5, 1753 = 1.
    Ojo: es una pieza estirada; no la metas en un grupo que gire con triggers."""
    length = math.hypot(xb - xa, yb - ya)
    ang = math.degrees(math.atan2(yb - ya, xb - xa))
    return put(oid, (xa + xb) / 2, (ya + yb) / 2, ch, sx=max(length, 0.5) / 30, sy=thick,
               rot=-ang, **kw)


GLOW_SIZE = {1888: 59.0, 1886: 40.0, 1887: 20.0}


def glow(x, y, w, h, ch, oid=1888, **kw):
    """Brillo radial de w x h unidades (si w == h la escala es pareja y se puede girar)."""
    base = GLOW_SIZE[oid]
    return put(oid, x, y, ch, sx=w / base, sy=h / base, **kw)


def dot(x, y, d, ch, oid=1764, **kw):
    return put(oid, x, y, ch, sx=d / 8, sy=d / 8, **kw)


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
    """Círculo relleno con cuartos. parts: 0 arriba-izq, 1 arriba-der, 2 abajo-der, 3 abajo-izq.
    Cada cuarto se encima un poquito con los demás para que no queden rendijas."""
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
    return put(914, x, y, ch, sx=scale, sy=scale, layer=layer, z=z, extra={31: b64_text(s)}, **kw)


class Plane:
    """Objetos que comparten grupos (capas amarradas al jugador, piezas centrales...)."""

    def __init__(self, *groups, fixed=True):
        self.groups = [g for g in groups if g]
        self.fixed = fixed

    def kw(self, *extra):
        return {"groups": self.groups + [g for g in extra if g], "fixed": self.fixed}


def S(rel):
    """x de construcción de algo fijo a la pantalla, a 'rel' unidades del borde izquierdo."""
    return SKY0 + rel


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


def spawn(target, delay=0.0, x=None, group=None):
    props = dict(k51=target)
    if delay:
        props["k63"] = round(delay, 3)
    return trig(T_SPAWN, x, group=group, **props)


def pulse(target, rgb, fin, hold, fout, x=None, group=None, is_group=False):
    props = dict(k51=target, k7=rgb[0], k8=rgb[1], k9=rgb[2], k45=fin, k46=hold, k47=fout)
    if is_group:
        props["k52"] = 1
    return trig(T_PULSE, x, group=group, **props)


def pulse_hsv(target, h, fin, hold, fout, x=None, group=None):
    return trig(T_PULSE, x, group=group, k51=target, k45=fin, k46=hold, k47=fout, k48=1, k49=h)


def color(channel, rgb, dur, x):
    op, blend = BASE_STYLE[channel]
    props = dict(k23=channel, k7=rgb[0], k8=rgb[1], k9=rgb[2], k10=dur, k35=op)
    if blend:
        props["k17"] = 1
    return trig(T_COLOR, x, **props)


def shake(strength, dur, x, interval=0.0):
    props = dict(k75=strength, k10=dur)
    if interval:
        props["k84"] = interval
    return trig(T_SHAKE, x, **props)


def zoom(zv, dur, x, easing=EASE_IN_OUT):
    return trig(T_ZOOM, x, k371=zv, k10=dur, k30=easing, k85=2)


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


def blinkers(n, lo=0.15, periods=(0.9, 1.3, 1.7, 2.3)):
    """n grupos que parpadean (alpha) con periodos distintos."""
    groups = []
    for i in range(n):
        grp = L.new_group()
        p = periods[i % len(periods)]
        pingpong(p,
                 lambda g, grp=grp, p=p: alpha(grp, lo, p * 0.7, group=g),
                 lambda g, grp=grp, p=p: alpha(grp, 1, p * 0.7, group=g),
                 kick_delay=0.17 * i)
        groups.append(grp)
    return groups


def spin_loop(target, center, deg, period):
    """Giro continuo (deg grados cada 'period' segundos)."""
    loop(period, lambda g: rotate(target, center, deg, period, group=g))


def bob(target, dy, period, delay=0.0):
    """Sube y baja suave."""
    pingpong(period,
             lambda g: move(target, 0, dy, period, group=g, easing=SINE_IN_OUT),
             lambda g: move(target, 0, -dy, period, group=g, easing=SINE_IN_OUT),
             kick_delay=delay)


def flow(target, dx, dy, period, delay=0.0):
    """Avanza (dx,dy) y regresa de golpe: para cosas que fluyen sin fin (luces, autos, datos)."""
    ga, gb = L.new_group(), L.new_group()
    move(target, dx, dy, period, group=ga)
    spawn(gb, period, group=ga)
    move(target, -dx, -dy, 0, group=gb)
    spawn(ga, 0.01, group=gb)
    spawn(ga, delay, x=P0)


def rise_fade(target, dy, period, delay=0.0, kick_x=P0):
    """Partículas: suben dy mientras se desvanecen y reaparecen abajo."""
    ga, gb = L.new_group(), L.new_group()
    move(target, 0, dy, period, group=ga)
    alpha(target, 0, period, group=ga)
    spawn(gb, period, group=ga)
    move(target, 0, -dy, 0, group=gb)
    alpha(target, 1, 0, group=gb)
    spawn(ga, 0.03, group=gb)
    spawn(ga, delay, x=kick_x)


def gate(groups, ranges, dist=2 * PARK):
    """Cosas que solo se ven en ciertas secciones: fuera de ellas esperan muy abajo (el cambio
    coincide con el destello de inicio de sección)."""
    for grp in groups:
        parked = True
        if ranges and ranges[0][0] <= 0:
            parked = False
        else:
            move(grp, 0, -dist, 0, x=P0)
        for k0, k1 in ranges:
            if parked:
                move(grp, 0, dist, 0, x=max(P0 + 1, X(k0) - 40))
            parked = False
            if k1 < 241:
                move(grp, 0, -dist, 0, x=X(k1) - 40)
                parked = True


def all_sections():
    keys = sorted(THEME)
    return [(k, keys[i + 1] if i + 1 < len(keys) else 241) for i, k in enumerate(keys)]


def layer_span(k0, k1, mod):
    """Rango de 'rel' (posición de construcción relativa a la pantalla) que se ve en una capa
    con desplazamiento 'mod' mientras dura la sección [k0, k1)."""
    a = (1 - mod) * (max(X(k0) - 40, P0) - P0) - 160
    b = (1 - mod) * (min(X(k1), LEVEL_END) - P0) + 940
    return a, b


# ============================== orden de capas ==============================
# Dentro de una capa el juego dibuja lo que tiene blending DEBAJO de lo normal:
#   B5  brillo del horizonte, estrellas, halos (blending) | piezas centrales y ciudad lejana
#   B4  ventanas lejanas, niebla 1, bloom, rayos de luz    | estructuras medias
#   B3  luces de las estructuras medias, niebla 2          | piezas cercanas
#   B2  luces cercanas, partículas                         | cara trasera 3D de los bloques
#   B1  brillos de bloques y picos                          | bloques y picos
#   T1  tubos de neón (contornos), luz interior, detalles
#   T2  primer plano (cables colgando con focos)


# ============================== cielo fijo a la pantalla ==============================
G = {}


def sky_kw(*extra):
    return {"groups": [G["sky"], *[e for e in extra if e]], "fixed": True}


def sky_base():
    """Brillo del horizonte, estrellas y niebla (todo fijo a la pantalla)."""
    for rel in range(-300, 1250, 150):
        glow(S(rel), 30, 420, 200, C_HORIZ, layer=B5, z=-45, **sky_kw())
    for rel in range(-300, 1250, 105):
        glow(S(rel), 4, 220, 34, C_HORIZ, layer=B5, z=-44, **sky_kw())
    tw = blinkers(3, lo=0.2, periods=(1.1, 1.7, 2.5))
    for i in range(95):
        d = rng.choice((0.25, 0.32, 0.4, 0.55))
        put(1764, S(rng.uniform(-200, 1150)), rng.uniform(105, 440), C_STAR, sx=d, sy=d,
            layer=B5, z=-44, hd=True, **sky_kw(tw[i % 3]))
    # niebla de profundidad: al pie de la ciudad lejana y al pie de las estructuras medias
    for rel in range(-300, 1250, 230):
        put(1011, S(rel), 40, C_HAZE, sx=8.5, sy=3.0, layer=B4, z=-30, **sky_kw())
        put(1011, S(rel), 22, C_HAZE, sx=8.5, sy=1.6, layer=B3, z=-30, **sky_kw())
    for rel in range(-300, 1250, 240):
        glow(S(rel), 14, 300, 60, C_HAZE, layer=B3, z=-29, **sky_kw())


def light_shafts():
    """Rayos de luz diagonales (fijos a la pantalla) que se mecen; solo en secciones de ciudad."""
    sh = L.new_group()
    sway = L.new_group()
    for i, rel in enumerate((60, 210, 380, 560, 760)):
        w = (70, 46, 90, 54, 76)[i]
        glow(S(rel), 175, w, 560, C_BEAM, rot=24, layer=B4, z=-34, hd=True, **sky_kw(sh, sway))
    pingpong(3.4, lambda g: move(sway, 40, 0, 3.4, group=g, easing=SINE_IN_OUT),
             lambda g: move(sway, -40, 0, 3.4, group=g, easing=SINE_IN_OUT))
    gate([sh], sections_with("city", "sunset", "climax", "sunrise"))


def searchlights():
    """Reflectores que barren el cielo (club y clímax). Hechos con brillos redondos: giran bien."""
    grp = L.new_group()
    beams = []
    for rel, ang in ((130, 72), (640, 108)):
        c = L.new_group()
        b = L.new_group()
        put(1764, S(rel), -15, C_HIDE, sx=0.3, sy=0.3, layer=B4, z=-50, **sky_kw(grp, c))
        glow_chain(S(rel), -15, ang, 560, 22, 110, C_BEAM, n=10, layer=B4, z=-33, **sky_kw(grp, b))
        beams.append((b, c))
    (b1, c1), (b2, c2) = beams
    pingpong(2.8,
             lambda g: (rotate(b1, c1, 34, 2.8, group=g, easing=SINE_IN_OUT),
                        rotate(b2, c2, -34, 2.8, group=g, easing=SINE_IN_OUT)),
             lambda g: (rotate(b1, c1, -34, 2.8, group=g, easing=SINE_IN_OUT),
                        rotate(b2, c2, 34, 2.8, group=g, easing=SINE_IN_OUT)))
    gate([grp], sections_with("club", "climax"))


def particles():
    """Polvo que sube, bokeh, chispas (fábrica) y lluvia de datos (ciberespacio)."""
    for i in range(5):
        grp = L.new_group()
        for _ in range(12):
            d = rng.choice((0.35, 0.45, 0.6))
            put(917, S(rng.uniform(-150, 1050)), rng.uniform(-5, 90), C_PART, sx=d, sy=d, rot=45,
                layer=B2, z=-3, hd=True, **sky_kw(grp))
        rise_fade(grp, 270, 4.8, delay=0.95 * i)
    for i in range(3):
        grp = L.new_group()
        for _ in range(4):
            w = rng.choice((16, 22, 30))
            glow(S(rng.uniform(-100, 1000)), rng.uniform(20, 160), w, w, C_GLOW2, oid=1886,
                 layer=B2, z=-4, hd=True, **sky_kw(grp))
        rise_fade(grp, 120, 7.0, delay=2.3 * i)
    sparks = L.new_group()
    for i in range(3):
        grp = L.new_group()
        for _ in range(10):
            dot(S(rng.uniform(-50, 900)), rng.uniform(-10, 40), rng.choice((2.2, 3, 3.6)), C_HOTL,
                layer=B2, z=-2, hd=True, **sky_kw(grp, sparks))
        rise_fade(grp, 190, 1.3, delay=0.43 * i)
    gate([sparks], sections_with("factory", "burn"))
    rain = L.new_group()
    for i in range(3):
        grp = L.new_group()
        for _ in range(14):
            put(917, S(rng.uniform(-50, 950)), rng.uniform(230, 330), C_ACCL, sx=0.35, sy=0.6,
                layer=B2, z=-2, hd=True, **sky_kw(grp, rain))
        rise_fade(grp, -320, 1.8, delay=0.6 * i)
    gate([rain], sections_with("cyber"))


def equalizer():
    """Barras escondidas tras el piso que saltan con el beat (fijas a la pantalla)."""
    G["eq"] = [L.new_group() for _ in range(4)]
    for i, rel in enumerate(range(-150, 1150, 22)):
        q = i % 8
        grp = G["eq"][q if q < 4 else 7 - q]
        put(211, S(rel), -46, C_EQ, sx=0.45, sy=3.0, layer=B3, z=-6, **sky_kw(grp))
        put(211, S(rel), -0.5, C_CORE, sx=0.45, sy=0.08, layer=B3, z=-5, **sky_kw(grp))


EQ_PATTERNS = [(40, 18, 30, 12), (18, 36, 14, 28), (30, 12, 40, 20), (14, 28, 20, 38), (58, 52, 58, 52)]


def eq_banks():
    banks = []
    for amps in EQ_PATTERNS:
        up, down = L.new_group(), L.new_group()
        for grp, a in zip(G["eq"], amps):
            move(grp, 0, a, 0.07, group=up, easing=EASE_OUT)
            move(grp, 0, -a, 0.21, group=down, easing=EASE_IN)
        spawn(down, 0.08, group=up)
        banks.append(up)
    return banks


# ============================== piezas centrales (una por sección) ==============================
FOCALS = []           # (beat inicial, beat final, grupo con alpha, grupo sin alpha)
FOCAL_Y = {"cube": 132, "ball": 168, "ship": 178, "ufo": 178, "wave": 178}


def new_focal(k0, k1):
    """Grupo F (se desvanece) y grupo Fp (sólo se mueve: para partes que parpadean por su cuenta,
    porque un objeto no debe estar en dos grupos que cambian de opacidad)."""
    F, Fp = L.new_group(), L.new_group()
    FOCALS.append((k0, k1, F, Fp))
    return F, Fp


def focal_triggers():
    used = {g for o in L.objects if o.get(36) != 1 for g in o.get(57, [])}
    for k0, k1, F, Fp in FOCALS:
        alpha(F, 0, 0, x=P0)
        xs = max(P0 + 2, X(k0) - 60)
        movers = [g for g in (F, Fp) if g in used]
        for grp in movers:
            move(grp, 0, PARK - RISE, 0, x=xs)
            move(grp, 0, RISE, 1.3, x=xs + 6, easing=EASE_OUT)
        alpha(F, 1, 0.9, x=xs + 6)
        if k1 < 241:
            xe = X(k1) - 60
            alpha(F, 0, 0.5, x=xe)
            for grp in movers:
                move(grp, 0, -RISE, 0.6, x=xe, easing=EASE_IN)
                move(grp, 0, -(PARK - RISE), 0, x=xe + 0.8 * SPEED)


def center_obj(x, y, pl, cgrp):
    put(1764, x, y, C_HIDE, sx=0.3, sy=0.3, layer=B5, z=-60, **pl.kw(cgrp))


def f_sun(pl, cx, cy, R, stripes=True, dots=True):
    """Sol synthwave: disco de dos tonos, franjas del color exacto del cielo (más gruesas hacia
    abajo), halo, bloom que se derrama sobre la ciudad y un anillo de puntos que gira."""
    glow(cx, cy - 0.1 * R, 4.6 * R, 2.7 * R, C_HORIZ2, layer=B5, z=-36, **pl.kw())
    glow(cx, cy, 2.8 * R, 2.8 * R, C_HOTG2, layer=B5, z=-35, **pl.kw())
    glow(cx, cy, 1.7 * R, 1.7 * R, C_HOTG, layer=B5, z=-34, **pl.kw())
    disc(cx, cy, R, C_SUN, parts=(0, 1), layer=B5, z=-31, **pl.kw())
    disc(cx, cy, R, C_SUNLO, parts=(2, 3), layer=B5, z=-31, **pl.kw())
    if stripes:
        y_top, th, gap = cy - 0.08 * R, 0.035 * R, 0.13 * R
        while True:
            y_bot = y_top - th
            if y_bot < cy - 0.96 * R:
                break
            dy = max(abs(y_top - cy), abs(y_bot - cy))
            half = math.sqrt(max(R * R - dy * dy, 0)) - 0.6
            rect(cx - half, y_bot, cx + half, y_top, C_MASK, layer=B5, z=-30, **pl.kw())
            y_top = y_bot - gap
            gap *= 0.82
            th *= 1.35
    glow(cx, cy + 0.3 * R, 1.7 * R, 1.3 * R, C_HOTG2, layer=B4, z=-40, **pl.kw())
    if dots:
        c, ga, gb = L.new_group(), L.new_group(), L.new_group()
        center_obj(cx, cy, pl, c)
        for i in range(40):
            a = 2 * math.pi * i / 40
            dot(cx + 1.22 * R * math.cos(a), cy + 1.22 * R * math.sin(a), 5.5 if i % 4 == 0 else 3,
                C_HOTL, layer=B5, z=-37, **pl.kw(ga))
        ring(cx, cy, 1.38 * R, C_HOTG, parts=(0, 2), layer=B5, z=-37, **pl.kw(gb))
        spin_loop(ga, c, 90, 14)
        spin_loop(gb, c, -90, 9)


def f_moon(pl, ppl, cx, cy, R):
    """Luna creciente: disco iluminado + cuerpo en sombra adentro (nunca se sale del disco),
    cráteres, halo y estrellas que titilan alrededor."""
    glow(cx, cy, 3.4 * R, 3.4 * R, C_HORIZ2, layer=B5, z=-36, **pl.kw())
    glow(cx, cy, 2.0 * R, 2.0 * R, C_HOTG2, layer=B5, z=-35, **pl.kw())
    disc(cx, cy, R, C_SUN, layer=B5, z=-31, **pl.kw())
    disc(cx - 0.15 * R, cy + 0.05 * R, 0.83 * R, C_MOOND, layer=B5, z=-30, **pl.kw())
    for ox, oy, rr in ((-0.35, 0.3, 0.16), (-0.1, -0.35, 0.12), (-0.45, -0.15, 0.09), (0.05, 0.25, 0.08)):
        disc(cx + ox * R, cy + oy * R, rr * R, C_MOOND, oid=1838, layer=B5, z=-29, ohsv=hsv(v=0.72),
             **pl.kw())
    glow(cx + 0.55 * R, cy, 1.1 * R, 2.2 * R, C_HOTG2, layer=B4, z=-40, **pl.kw())
    tw = blinkers(2, lo=0.1, periods=(0.8, 1.4))
    for i in range(10):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(1.5, 2.6) * R
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        glow(x, y, 16, 16, C_WHITE, oid=1887, layer=B5, z=-35, **ppl.kw(tw[i % 2]))
        seg(x - 7, y, x + 7, y, C_WHITE, oid=1753, thick=0.8, layer=B5, z=-34, **ppl.kw(tw[i % 2]))
        seg(x, y - 7, x, y + 7, C_WHITE, oid=1753, thick=0.8, layer=B5, z=-34, **ppl.kw(tw[i % 2]))


def f_sunset(pl, cx, cy, R):
    """Sol enorme y bajo del atardecer, medio escondido tras la ciudad, con nubes delgadas
    cruzándolo (brillos sin blending = manchas suaves oscuras)."""
    glow(cx, cy, 5.0 * R, 2.4 * R, C_HORIZ2, layer=B5, z=-36, **pl.kw())
    glow(cx, cy, 2.5 * R, 2.5 * R, C_HOTG2, layer=B5, z=-35, **pl.kw())
    glow(cx, cy, 1.5 * R, 1.5 * R, C_HOTG, layer=B5, z=-34, **pl.kw())
    disc(cx, cy, R, C_SUN, parts=(0, 1), layer=B5, z=-31, **pl.kw())
    disc(cx, cy, R, C_SUNLO, parts=(2, 3), layer=B5, z=-31, **pl.kw())
    for oy, w, h in ((0.42, 2.3, 0.1), (0.2, 1.9, 0.07), (0.62, 1.4, 0.06), (0.05, 2.6, 0.12)):
        glow(cx + rng.uniform(-0.2, 0.2) * R, cy + oy * R, w * R, h * R, C_CLOUDD, layer=B5, z=-29,
             **pl.kw())
    glow(cx, cy + 0.2 * R, 1.8 * R, 1.0 * R, C_HOTG2, layer=B4, z=-40, **pl.kw())


def f_gears(pl, cx, cy, k=1.0):
    """Engranes gigantes (giran solos) con aro de luz y tornillos que giran. k = tamaño."""
    glow(cx, cy, 330 * k, 330 * k, C_GLOW2, layer=B5, z=-36, **pl.kw())
    put(86, cx, cy, C_FARD, sx=3.3 * k, sy=3.3 * k, layer=B5, z=-31, **pl.kw())
    put(87, cx - 128 * k, cy - 60 * k, C_FARD, sx=2.3 * k, sy=2.3 * k, layer=B5, z=-32, **pl.kw())
    put(87, cx + 120 * k, cy + 70 * k, C_FAR, sx=1.6 * k, sy=1.6 * k, layer=B5, z=-33, **pl.kw())
    disc(cx, cy, 26 * k, C_MIDD, layer=B5, z=-30, **pl.kw())
    glow(cx, cy, 70 * k, 70 * k, C_HOTG, layer=B5, z=-29, **pl.kw())
    c, ga = L.new_group(), L.new_group()
    center_obj(cx, cy, pl, c)
    ring(cx, cy, 118 * k, C_LINE2, parts=(0, 2), layer=B5, z=-34, **pl.kw(ga))
    for i in range(12):
        a = 2 * math.pi * i / 12
        dot(cx + 104 * k * math.cos(a), cy + 104 * k * math.sin(a), 6 * max(k, 0.7), C_HOTL,
            layer=B5, z=-34, **pl.kw(ga))
    spin_loop(ga, c, -90, 10)


def f_disco(pl, ppl, cx, cy, R):
    """Bola disco: facetas con brillo distinto, destellos y rayos de colores que barren el cielo."""
    seg(cx, cy + R, cx, cy + 420, C_LINE2, oid=1753, layer=B5, z=-31, **pl.kw())
    glow(cx, cy, 3.0 * R, 3.0 * R, C_GLOW2, layer=B5, z=-36, **pl.kw())
    disc(cx, cy, R, C_DISCO, layer=B5, z=-31, **pl.kw())
    step = 10.5
    n = int(R // step) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = cx + i * step, cy + j * step
            if math.hypot(i * step, j * step) < R - 5:
                put(917, x, y, C_DISCO, sx=1.05, sy=1.05, layer=B5, z=-30,
                    ohsv=hsv(v=rng.choice((0.7, 0.85, 1.0, 1.15, 1.35))), **pl.kw())
    glow(cx - 0.3 * R, cy + 0.35 * R, R, R, C_WHITE, oid=1886, layer=B4, z=-39, **pl.kw())
    tw = blinkers(3, lo=0.0, periods=(0.5, 0.75, 1.1))
    for i, (ox, oy) in enumerate(((-0.5, 0.4), (0.45, 0.1), (-0.1, -0.55), (0.3, 0.6), (0.6, -0.4))):
        x, y = cx + ox * R, cy + oy * R
        glow(x, y, 22, 22, C_WHITE, oid=1887, layer=B4, z=-38, **ppl.kw(tw[i % 3]))
        seg(x - 12, y, x + 12, y, C_WHITE, oid=1753, layer=B4, z=-37, **ppl.kw(tw[i % 3]))
        seg(x, y - 12, x, y + 12, C_WHITE, oid=1753, layer=B4, z=-37, **ppl.kw(tw[i % 3]))
    c, ra, rb = L.new_group(), L.new_group(), L.new_group()
    center_obj(cx, cy, pl, c)
    for i in range(8):
        ang = 22.5 + 45 * i
        glow_chain(cx, cy, ang, 520, 18, 86, C_GLOW2 if i % 2 else C_ACCG, n=8, layer=B4, z=-35,
                   **pl.kw(ra if i % 2 else rb))
    spin_loop(ra, c, 90, 6)
    spin_loop(rb, c, -90, 8)


def f_core(pl, cx, cy):
    """Núcleo de datos: anillos que giran a distinto ritmo, puntos, hexágono y un ojo que late."""
    glow(cx, cy, 330, 330, C_HORIZ2, layer=B5, z=-36, **pl.kw())
    glow(cx, cy, 150, 150, C_ACCG, layer=B5, z=-35, **pl.kw())
    c = L.new_group()
    center_obj(cx, cy, pl, c)
    gs = [L.new_group() for _ in range(4)]
    ring(cx, cy, 112, C_LINE, parts=(0, 1, 2), layer=B5, z=-32, **pl.kw(gs[0]))
    for i in range(30):
        a = 2 * math.pi * i / 30
        put(917, cx + 92 * math.cos(a), cy + 92 * math.sin(a), C_LINE, sx=0.5, sy=0.5, rot=45,
            layer=B5, z=-32, **pl.kw(gs[1]))
    ring(cx, cy, 66, C_ACCL, oid=1836, parts=(0, 2), layer=B5, z=-32, **pl.kw(gs[2]))
    ring(cx, cy, 44, C_LINE, oid=1836, parts=(1, 3), layer=B5, z=-32, **pl.kw(gs[3]))
    pts = [(cx + 135 * math.cos(math.pi / 3 * i + math.pi / 6), cy + 135 * math.sin(math.pi / 3 * i + math.pi / 6))
           for i in range(7)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        seg(xa, ya, xb, yb, C_LINE2, oid=1753, thick=1.4, layer=B5, z=-33, **pl.kw())
    disc(cx, cy, 20, C_ACCL, oid=1838, layer=B5, z=-31, **pl.kw())
    disc(cx, cy, 9, C_WHITE, oid=1838, layer=B5, z=-30, **pl.kw())
    spin_loop(gs[0], c, 90, 7)
    spin_loop(gs[1], c, -90, 11)
    spin_loop(gs[2], c, 180, 3)
    spin_loop(gs[3], c, -180, 4.5)
    G["core_rings"] = (gs, c)


def f_radar(pl, ppl, cx, cy):
    """Radar de alerta: círculos, mira, un barrido que gira con estela y blips que parpadean."""
    glow(cx, cy, 300, 300, C_HORIZ2, layer=B5, z=-36, **pl.kw())
    disc(cx, cy, 104, C_MIDD, layer=B5, z=-33, **pl.kw())
    for r, ch in ((104, C_LINE), (70, C_LINE2), (36, C_LINE2)):
        thin_ring(cx, cy, r, ch, n=40 if r > 50 else 24, oid=1202, thick=0.7, layer=B5, z=-32,
                  **pl.kw())
    for a in (0, 90):
        ra = math.radians(a)
        seg(cx - 104 * math.cos(ra), cy - 104 * math.sin(ra), cx + 104 * math.cos(ra),
            cy + 104 * math.sin(ra), C_LINE2, oid=1753, layer=B5, z=-32, **pl.kw())
    c, sw = L.new_group(), L.new_group()
    center_obj(cx, cy, pl, c)
    for j, ch in enumerate((C_LINE, C_GLOW, C_GLOW2, C_GLOW2)):
        ang = 90 - 9 * j
        a = math.radians(ang)
        for t in range(1, 8):
            r = 13.5 * t
            dot(cx + r * math.cos(a), cy + r * math.sin(a), 9 - j * 1.5, ch, layer=B5, z=-31,
                **pl.kw(sw))
    spin_loop(sw, c, -90, 0.9)
    tw = blinkers(3, lo=0.0, periods=(0.6, 0.9, 1.2))
    for i in range(7):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(20, 95)
        dot(cx + r * math.cos(a), cy + r * math.sin(a), 5, C_ACCL, layer=B5, z=-30, **ppl.kw(tw[i % 3]))
    glow(cx, cy, 240, 240, C_REDG, layer=B4, z=-40, **ppl.kw(G["alarm"]))


def f_planet(pl, cx, cy, R):
    """Planeta con anillos: nebulosa, borde iluminado, mitad de atrás del anillo detrás del planeta
    y mitad de enfrente delante, y una luna."""
    for ox, oy, w, h, ch in ((-1.6, 0.6, 5.0, 3.0, C_HORIZ2), (1.4, -0.5, 4.0, 2.6, C_ACCG),
                             (0.2, 1.0, 3.4, 2.0, C_HORIZ2)):
        glow(cx + ox * R, cy + oy * R, w * R, h * R, ch, layer=B5, z=-38, **pl.kw())
    glow(cx, cy, 2.4 * R, 2.4 * R, C_HOTG2, layer=B5, z=-36, **pl.kw())
    tilt = -14
    for q in (0, 1):
        ellipse_arc(cx, cy, 2.05 * R, 0.42 * R, q, C_RINGP, tilt=tilt, layer=B5, z=-32, **pl.kw())
    disc(cx, cy, R, C_PLANET, layer=B5, z=-31, **pl.kw())
    disc(cx - 0.17 * R, cy - 0.1 * R, 0.8 * R, C_PLANETD, layer=B5, z=-30, **pl.kw())
    for oy, w in ((0.25, 1.4), (-0.15, 1.6), (-0.45, 1.1)):
        glow(cx - 0.1 * R, cy + oy * R, w * R, 0.12 * R, C_PLANET, layer=B5, z=-29, **pl.kw(),
             ohsv=hsv(v=0.6))
    for q in (2, 3):
        ellipse_arc(cx, cy, 2.05 * R, 0.42 * R, q, C_RINGP, tilt=tilt, layer=B5, z=-28, **pl.kw())
    mx, my, mr = cx - 2.3 * R, cy + 0.9 * R, 0.2 * R
    disc(mx, my, mr, C_SUN, oid=1838, layer=B5, z=-31, **pl.kw())
    disc(mx - 0.25 * mr, my + 0.1 * mr, 0.72 * mr, C_MOOND, oid=1838, layer=B5, z=-30, **pl.kw())
    glow(mx, my, 4 * mr, 4 * mr, C_HOTG2, layer=B5, z=-35, **pl.kw())


def f_warp(pl, cx, cy):
    """Hiperimpulso: punto de fuga brillante, rayas que salen de él y espirales de puntos que
    giran (túnel)."""
    glow(cx, cy, 280, 280, C_HOTG2, layer=B5, z=-36, **pl.kw())
    glow(cx, cy, 150, 150, C_HOTG, layer=B5, z=-35, **pl.kw())
    glow(cx, cy, 60, 60, C_WHITE, oid=1886, layer=B5, z=-30, **pl.kw())
    for i in range(28):
        a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / 28
        r0, r1 = rng.uniform(40, 90), rng.uniform(330, 620)
        put(1754, cx + (r0 + r1) / 2 * math.cos(a), cy + (r0 + r1) / 2 * math.sin(a), C_LINE2,
            sx=(r1 - r0) / 30, sy=rng.choice((1.0, 1.6)), rot=-math.degrees(a) + 180,
            layer=B5, z=-33, **pl.kw())
    c = L.new_group()
    center_obj(cx, cy, pl, c)
    for j, (per, sgn) in enumerate(((2.2, 1), (3.1, -1), (4.4, 1))):
        grp = L.new_group()
        for i in range(26):
            r = 36 + 13 * i
            a = 0.42 * i + j * 2.1
            dot(cx + r * math.cos(a), cy + r * math.sin(a), 2.5 + i * 0.22, (C_HOTL, C_ACCL, C_LINE)[j],
                layer=B5, z=-32, **pl.kw(grp))
        spin_loop(grp, c, 90 * sgn, per)


def f_eclipse(pl, cx, cy, R):
    """Eclipse: disco oscuro, corona de luz, anillo brillante y un destello tipo diamante."""
    glow(cx, cy, 4.2 * R, 4.2 * R, C_HOTG2, layer=B5, z=-37, **pl.kw())
    glow(cx, cy, 2.2 * R, 2.2 * R, C_HOTG, layer=B5, z=-36, **pl.kw())
    ring(cx, cy, R + 2, C_HOTL, layer=B5, z=-32, **pl.kw())
    disc(cx, cy, R, C_FG, layer=B5, z=-31, **pl.kw())
    a = math.radians(38)
    fx_, fy_ = cx + (R + 1) * math.cos(a), cy + (R + 1) * math.sin(a)
    glow(fx_, fy_, 40, 40, C_WHITE, oid=1886, layer=B4, z=-39, **pl.kw())
    glow(fx_, fy_, 280, 9, C_HOTG, layer=B4, z=-38, **pl.kw())
    glow(fx_, fy_, 7, 150, C_HOTG, layer=B4, z=-38, **pl.kw())
    c, ga = L.new_group(), L.new_group()
    center_obj(cx, cy, pl, c)
    for i in range(24):
        an = 2 * math.pi * i / 24
        dot(cx + 1.32 * R * math.cos(an), cy + 1.32 * R * math.sin(an), 4 if i % 3 else 7, C_HOTL,
            layer=B5, z=-34, **pl.kw(ga))
    spin_loop(ga, c, 90, 12)


def shockwaves(cx, cy, R):
    """Anillos que se encienden uno tras otro desde el sol en cada beat del clímax (fuera del
    grupo de la pieza central para no mezclar dos opacidades)."""
    gs = []
    sw = L.new_group()
    for j in range(6):
        g = L.new_group()
        thin_ring(cx, cy, R * (1.28 + 0.27 * j), C_HOTL, n=48, thick=2.2 - 0.25 * j, layer=B5,
                  z=-38, **sky_kw(g, sw))
        alpha(g, 0, 0, x=P0)
        gs.append(g)
    seq = L.new_group()
    for j, g in enumerate(gs):
        on, off = L.new_group(), L.new_group()
        alpha(g, 0.95, 0, group=on)
        spawn(off, 0.06, group=on)
        alpha(g, 0, 0.32, group=off)
        spawn(on, 0.045 * j, group=seq)
    gate([sw], [(176, 208)])
    return seq


def focals():
    """Arma las piezas centrales. Se construyen PARK abajo y suben al empezar su sección."""
    G["alarm"] = L.new_group()
    made = {}
    for k0 in sorted(THEME):
        keys = sorted(THEME)
        k1 = keys[keys.index(k0) + 1] if k0 != keys[-1] else 241
        th = THEME[k0]
        F, Fp = new_focal(k0, k1)
        pl, ppl = Plane(G["sky"], F), Plane(G["sky"], Fp)
        y = {"factory": 236, "burn": 224}.get(th, FOCAL_Y[mode_of(k0)]) - PARK
        x = S(500)
        if th == "city":
            f_sun(pl, x, y - 8, 88)
        elif th == "highway":
            f_moon(pl, ppl, S(545), y + 22, 58)
        elif th == "sunset":
            f_sunset(pl, S(470), y - 82, 130)
        elif th == "factory":
            f_gears(pl, S(520), y, k=0.6)
        elif th == "club":
            f_disco(pl, ppl, S(520), y + 26, 50)
        elif th == "cyber":
            f_core(pl, S(520), y + 6)
        elif th == "alert":
            f_radar(pl, ppl, S(530), y + 8)
        elif th == "space":
            f_planet(pl, S(520), y + 12, 72)
        elif th == "hyper":
            f_warp(pl, S(560), y)
        elif th == "climax":
            f_sun(pl, x, y - 4, 98)
            made["climax"] = (x, y + PARK - 4, 98)
        elif th == "burn":
            f_eclipse(pl, S(520), y, 56)
        elif th == "sunrise":
            f_sun(pl, x, y - 70, 92, dots=False)
    cx, cy, R = made["climax"]
    return shockwaves(cx, cy, R)


# ============================== capas con profundidad ==============================
def rel_center_k(rel, mod):
    """Beat en el que algo de una capa (con desplazamiento 'mod') construido a 'rel' del borde de
    la pantalla pasa por media pantalla."""
    px = P0 + (rel - 400) / (1 - mod)
    return (px - gp.BX0) / BEAT


def rel_center_theme(rel, mod):
    return theme_of(rel_center_k(rel, mod))


# en modo cubo la cámara solo ve hasta y~229: ahí las estructuras van más bajas para dejar ver
# el cielo y la pieza central
HEIGHT_SCALE = {"cube": 0.6, "ball": 0.8}


FAR_STYLE = {"city": "city", "highway": "clouds", "sunset": "industry", "factory": "industry",
             "club": "city", "cyber": "spires", "alert": "industry", "space": "domes",
             "hyper": "spires", "climax": "city", "burn": "industry", "sunrise": "clouds"}


def far_windows(pl, x0, x1, top, lights):
    n = 0
    col = x0 + rng.uniform(5, 9)
    while col < x1 - 4:
        if rng.random() < 0.45:
            y = 12.0
            while y < top - 10:
                if rng.random() < 0.6:
                    put(917, col, y, C_FARLIT, sx=0.42, sy=0.34, layer=B4, z=-28, hd=True,
                        **pl.kw(lights[n % len(lights)]))
                    n += 1
                y += 9
        col += 9
    return n


def red_light(pl, x, y, reds, i, size=4.0, layer=B4):
    dot(x, y, size, C_RED, layer=layer, z=-26, **pl.kw(reds[i % len(reds)]))
    glow(x, y, 7 * size, 7 * size, C_REDG, oid=1887, layer=layer, z=-27, **pl.kw(reds[i % len(reds)]))


def far_piece(pl, x, style, lights, reds, smoke, i):
    """Una pieza de la ciudad lejana; devuelve el ancho que ocupa."""
    if style in ("city", "clouds"):
        w = rng.choice((40, 55, 70, 85, 100))
        h = rng.choice((55, 70, 90, 110, 130, 150)) * (0.75 if style == "clouds" else 1)
        rect(x, -10, x + w, h, C_FAR, layer=B5, z=-20, **pl.kw())
        if rng.random() < 0.5:
            iw = w * rng.choice((0.45, 0.6))
            ih = rng.choice((12, 20, 28))
            rect(x + (w - iw) / 2, h, x + (w + iw) / 2, h + ih, C_FAR, layer=B5, z=-20, **pl.kw())
            h += ih
        if rng.random() < 0.4:
            ax, ah = x + w * rng.uniform(0.3, 0.7), rng.choice((18, 28, 40))
            seg(ax, h, ax, h + ah, C_FAR, oid=1753, thick=1.5, layer=B5, z=-20, **pl.kw())
            red_light(pl, ax, h + ah, reds, i)
        far_windows(pl, x, x + w, h, lights)
        if style == "clouds" and rng.random() < 0.6:
            cy = rng.uniform(20, 70)
            for _ in range(rng.choice((3, 4, 5))):
                ww = rng.uniform(60, 150)
                glow(x + rng.uniform(-30, w + 30), cy + rng.uniform(-14, 14), ww, ww * rng.uniform(0.28, 0.45),
                     C_CLOUD, layer=B5, z=-16, **pl.kw())
        return w
    if style == "industry":
        r = rng.random()
        if r < 0.35:   # chimenea con humo
            w, h = rng.choice((12, 16, 20)), rng.choice((110, 135, 160))
            rect(x, -10, x + w, h, C_FAR, layer=B5, z=-20, **pl.kw())
            rect(x - 2, h - 6, x + w + 2, h, C_FARD, layer=B5, z=-19, **pl.kw())
            for t in (0.35, 0.6):
                rect(x - 1, h * t - 2, x + w + 1, h * t + 2, C_FARD, layer=B5, z=-19, **pl.kw())
            red_light(pl, x + w / 2, h + 3, reds, i, size=3.5)
            for j in range(3):
                ww = 26 + 10 * j
                glow(x + w / 2 + 6 * j, h + 14 + 16 * j, ww, ww * 0.7, C_SMOKE, layer=B5, z=-18,
                     **pl.kw(smoke[(i + j) % len(smoke)]))
            return w
        if r < 0.55:   # tanque
            w = rng.choice((40, 50, 60))
            h = rng.choice((35, 45))
            rect(x, -10, x + w, h, C_FAR, layer=B5, z=-20, **pl.kw())
            disc(x + w / 2, h, w / 2, C_FAR, parts=(0, 1), layer=B5, z=-20, **pl.kw())
            return w
        w = rng.choice((60, 80, 110))   # nave industrial con techo de dientes
        h = rng.choice((40, 55, 70))
        rect(x, -10, x + w, h, C_FAR, layer=B5, z=-20, **pl.kw())
        t = 0.0
        while t + 20 <= w:
            put(693, x + t + 10, h + 10, C_FAR, sx=0.67, sy=0.67, layer=B5, z=-20, **pl.kw())
            t += 20
        far_windows(pl, x, x + w, h, lights)
        return w
    if style == "spires":
        w = rng.choice((8, 10, 14, 18, 30))
        h = rng.choice((90, 120, 150, 180)) if w < 25 else rng.choice((50, 70))
        rect(x, -10, x + w, h, C_FAR, layer=B5, z=-20, **pl.kw())
        if w < 25:
            put(693, x + w / 2 - w / 4, h + w / 2, C_FAR, sx=w / 60, sy=w / 30, layer=B5, z=-20, **pl.kw())
            put(693, x + w / 2 + w / 4, h + w / 2, C_FAR, sx=w / 60, sy=w / 30, fx=True, layer=B5, z=-20,
                **pl.kw())
            dot(x + w / 2, h + w + 3, 3.5, C_FARLIT, layer=B4, z=-27, **pl.kw(lights[i % len(lights)]))
        return w
    # domos (espacio)
    r = rng.choice((22, 30, 40))
    w = 2 * r
    rect(x, -10, x + w, 14, C_FAR, layer=B5, z=-20, **pl.kw())
    disc(x + r, 14, r, C_FAR, parts=(0, 1), layer=B5, z=-20, **pl.kw())
    if rng.random() < 0.6:
        ax = x + r
        seg(ax, 14 + r, ax, 14 + r + 26, C_FAR, oid=1753, thick=1.5, layer=B5, z=-20, **pl.kw())
        dot(ax, 14 + r + 26, 4, C_FARLIT, layer=B4, z=-27, **pl.kw(lights[i % len(lights)]))
    for t in range(3):
        put(917, x + r - 8 + 8 * t, 14 + r * 0.45, C_FARLIT, sx=0.4, sy=0.4, layer=B4, z=-28, hd=True,
            **pl.kw(lights[(i + t) % len(lights)]))
    return w


def far_layer():
    """Ciudad lejana: cada sección tiene la suya (aparece de golpe con el destello del cambio)."""
    gf = G["far"] = L.new_group()
    lights = blinkers(4, lo=0.25)
    reds = blinkers(2, lo=0.0, periods=(1.2, 1.9))
    smoke = [L.new_group() for _ in range(3)]
    for j, s in enumerate(smoke):
        rise_fade(s, 36, 2.6, delay=0.85 * j)
    n = 0
    for k0, k1 in all_sections():
        gs = L.new_group()
        pl = Plane(gf, gs)
        style = FAR_STYLE[THEME[k0]]
        x, end = layer_span(k0, k1, FAR_MOD)
        x += rng.uniform(0, 25)
        while x < end:
            w = far_piece(pl, S(x), style, lights, reds, smoke, n)
            x += w + rng.choice((0, 0, 6, 12, 20))
            n += 1
        gate([gs], [(k0, k1)])
    return n


# ---------------- estructuras medias ----------------
MID_STYLE = {"city": "towers", "highway": "highway", "sunset": "cranes", "factory": "factory",
             "club": "speakers", "cyber": "data", "alert": "bunkers", "space": "islands",
             "hyper": "pylons", "climax": "towers", "burn": "factory", "sunrise": "towers"}
WORDS = ["NEON", "24H", "DRIVE", "TURBO", "BASS", "HYPER", "NIGHT", "MAX", "GO", "BEAT", "FLOW",
         "ZONE"]


def mid_windows(pl, x0, x1, y0, y1, lights, density):
    cw, rh = 11.0, 13.0
    cols, rows = int((x1 - x0) // cw), int((y1 - y0) // rh)
    if cols < 1 or rows < 1:
        return
    ox = x0 + ((x1 - x0) - cols * cw) / 2 + cw / 2
    for r in range(rows):
        if rng.random() > density * 2.2:
            continue
        c0 = rng.randrange(cols)
        c1 = min(cols, c0 + rng.choice((2, 3, 4, cols)))
        for c in range(c0, c1):
            if rng.random() < 0.75:
                put(917, ox + c * cw, y0 + rh / 2 + r * rh, C_WIN, sx=0.6, sy=0.45, layer=B3, z=-12,
                    hd=True, **pl.kw(lights[(r + c) % len(lights)]))


def billboard(pl, cx, cy, w):
    h = 30.0
    for px in (cx - w * 0.3, cx + w * 0.3):
        rect(px - 1.5, cy - h / 2 - 14, px + 1.5, cy - h / 2, C_MID, layer=B4, z=-9, **pl.kw())
    rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, C_MIDD, layer=B4, z=-9, **pl.kw())
    put(1011, cx, cy, C_ACCG, sx=(w - 6) / 30, sy=(h - 6) / 29.5, layer=B3, z=-11, **pl.kw())
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    for a, b, c, d in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)):
        seg(a, b, c, d, C_ACCD, oid=468, layer=B3, z=-10, **pl.kw())
    if rng.random() < 0.5:
        text(cx, cy, rng.choice(WORDS), C_ACCL, 0.42, layer=B3, z=-9, **pl.kw())
    glow(cx, cy, w * 1.5, h * 2.6, C_GLOW2, layer=B3, z=-14, **pl.kw())


def water_tank(pl, cx, yb):
    r = rng.choice((13, 17))
    hb = r * 1.5
    for px in (cx - r * 0.7, cx, cx + r * 0.7):
        rect(px - 1, yb, px + 1, yb + 14, C_MID, layer=B4, z=-9, **pl.kw())
    rect(cx - r, yb + 14, cx + r, yb + 14 + hb, C_MID, layer=B4, z=-9, **pl.kw())
    disc(cx, yb + 14 + hb, r, C_MID, parts=(0, 1), layer=B4, z=-9, **pl.kw())
    for t in (0.33, 0.66):
        seg(cx - r, yb + 14 + hb * t, cx + r, yb + 14 + hb * t, C_MIDLIT, oid=1753, layer=B3, z=-10,
            **pl.kw())


def antenna(pl, x, yb, h, reds, i):
    seg(x, yb, x, yb + h, C_MID, oid=1202, thick=0.7, layer=B4, z=-9, **pl.kw())
    for t in (0.4, 0.7):
        seg(x - 7 * (1 - t), yb + h * t, x + 7 * (1 - t), yb + h * t, C_MID, oid=1753, thick=1.4,
            layer=B4, z=-9, **pl.kw())
    red_light(pl, x, yb + h + 2, reds, i, layer=B3)


def mid_tower(pl, x, lights, reds, i, hs=1.0):
    w = rng.choice((70, 85, 100, 115, 130))
    h = rng.choice((110, 130, 150, 175, 200)) * hs
    rect(x, -10, x + w, h, C_MID, layer=B4, z=-10, **pl.kw())
    seg(x + w - 0.6, -10, x + w - 0.6, h, C_MIDLIT, oid=1753, thick=1.2, layer=B3, z=-10, **pl.kw())
    seg(x, h, x + w, h, C_MIDLIT, oid=1202, layer=B3, z=-10, **pl.kw())
    yy = 38 + rng.choice((0, 15, 30))
    while yy < h - 25:
        rect(x + 3, yy - 2, x + w - 3, yy + 2, C_MIDD, layer=B4, z=-9, **pl.kw())
        yy += rng.choice((45, 60, 75))
    mid_windows(pl, x + 6, x + w - 6, 12, h - 12, lights, rng.choice((0.15, 0.25, 0.35)))
    top = rng.random()
    if top < 0.3 and w >= 85 and h + 46 < 190:
        billboard(pl, x + w / 2, h + 30, w * 0.8)
    elif top < 0.55:
        water_tank(pl, x + w * rng.uniform(0.3, 0.7), h)
    elif top < 0.8:
        antenna(pl, x + w * rng.uniform(0.3, 0.7), h, rng.choice((35, 50, 70)) * (0.6 + 0.4 * hs),
                reds, i)
    glow(x + w, h * 0.6, 40, h * 1.2, C_GLOW2, layer=B3, z=-15, **pl.kw())
    return w, rng.choice((20, 35, 50, 70))


HW_DECK = 96.0


def mid_highway(pl, x, lanes):
    ln = 240.0
    rect(x, HW_DECK - 9, x + ln, HW_DECK + 3, C_MID, layer=B4, z=-10, **pl.kw())
    seg(x, HW_DECK + 3, x + ln, HW_DECK + 3, C_MIDLIT, oid=1202, layer=B3, z=-10, **pl.kw())
    seg(x, HW_DECK - 9, x + ln, HW_DECK - 9, C_MIDLIT, oid=1753, layer=B3, z=-10, **pl.kw())
    px = x + ln / 2
    rect(px - 10, -10, px + 10, HW_DECK - 9, C_MID, layer=B4, z=-10, **pl.kw())
    rect(px - 17, HW_DECK - 16, px + 17, HW_DECK - 9, C_MIDD, layer=B4, z=-9, **pl.kw())
    seg(px + 10, -10, px + 10, HW_DECK - 16, C_MIDLIT, oid=1753, layer=B3, z=-10, **pl.kw())
    for lx in (x + 50, x + 190):
        dot(lx, HW_DECK - 12, 3, C_HOTL, layer=B3, z=-9, **pl.kw())
        glow(lx, HW_DECK - 40, 34, 60, C_HOTG2, layer=B3, z=-12, **pl.kw())
    for t in range(0, int(ln), 24):
        seg(x + t, HW_DECK + 3, x + t, HW_DECK + 10, C_MIDD, oid=1753, layer=B4, z=-9, **pl.kw())
    seg(x, HW_DECK + 10, x + ln, HW_DECK + 10, C_MIDD, oid=1753, thick=1.3, layer=B4, z=-9, **pl.kw())
    for t in range(0, int(ln), 60):
        dot(x + t + 12, HW_DECK + 6.5, 3.2, C_HOTL, layer=B3, z=-8, hd=True, **pl.kw(lanes[0]))
        glow(x + t + 12, HW_DECK + 6.5, 26, 10, C_HOTG, oid=1887, layer=B3, z=-9, hd=True,
             **pl.kw(lanes[0]))
        dot(x + t + 42, HW_DECK + 6.5, 3.2, C_RED, layer=B3, z=-8, hd=True, **pl.kw(lanes[1]))
        glow(x + t + 42, HW_DECK + 6.5, 22, 9, C_REDG, oid=1887, layer=B3, z=-9, hd=True,
             **pl.kw(lanes[1]))
    return ln, 0.0


def mid_crane(pl, x, reds, i, hs=1.0):
    h = rng.choice((165, 185, 205)) * (0.5 + 0.5 * hs)
    w = 12.0
    rect(x, -10, x + 2.5, h, C_MID, layer=B4, z=-10, **pl.kw())
    rect(x + w - 2.5, -10, x + w, h, C_MID, layer=B4, z=-10, **pl.kw())
    yy, upw = 0.0, True
    while yy + w <= h:
        seg(x, yy if upw else yy + w, x + w, yy + w if upw else yy, C_MID, oid=1753, thick=1.5,
            layer=B4, z=-10, **pl.kw())
        yy += w
        upw = not upw
    jl, cl = rng.choice((110, 140)), 40.0
    rect(x - cl, h, x + w + jl, h + 6, C_MID, layer=B4, z=-10, **pl.kw())
    rect(x + w / 2 - 2, h, x + w / 2 + 2, h + 24, C_MID, layer=B4, z=-10, **pl.kw())
    seg(x + w / 2, h + 24, x + w + jl, h + 6, C_MID, oid=1753, thick=1.2, layer=B4, z=-10, **pl.kw())
    seg(x + w / 2, h + 24, x - cl, h + 6, C_MID, oid=1753, thick=1.2, layer=B4, z=-10, **pl.kw())
    rect(x - cl, h - 12, x - cl + 18, h, C_MIDD, layer=B4, z=-9, **pl.kw())
    hx, hy = x + w + jl * rng.uniform(0.5, 0.85), h - rng.choice((40, 60, 80))
    seg(hx, h, hx, hy, C_MIDD, oid=1753, layer=B4, z=-9, **pl.kw())
    rect(hx - 5, hy - 7, hx + 5, hy, C_MIDD, layer=B4, z=-9, **pl.kw())
    seg(x + w, h + 6, x + w + jl, h + 6, C_MIDLIT, oid=1753, layer=B3, z=-10, **pl.kw())
    red_light(pl, x + w + jl, h + 9, reds, i, layer=B3)
    red_light(pl, x + w / 2, h + 26, reds, i + 1, layer=B3)
    return w + jl, rng.choice((30, 60, 90))


def mid_tank(pl, x):
    w = rng.choice((50, 64))
    h = rng.choice((40, 55))
    rect(x, -10, x + w, h, C_MID, layer=B4, z=-10, **pl.kw())
    disc(x + w / 2, h, w / 2, C_MID, parts=(0, 1), layer=B4, z=-10, **pl.kw())
    for t in (0.3, 0.65):
        seg(x, h * t, x + w, h * t, C_MIDLIT, oid=1753, layer=B3, z=-10, **pl.kw())
    seg(x + w * 0.8, 0, x + w * 0.8, h + w * 0.3, C_MIDD, oid=1753, thick=1.5, layer=B4, z=-9, **pl.kw())
    return w, rng.choice((15, 30))


def mid_factory(pl, x, steam, i):
    w = rng.choice((150, 190, 230))
    for sx_ in (x + 10, x + w - 10):
        rect(sx_ - 3, -10, sx_ + 3, 94, C_MIDD, layer=B4, z=-11, **pl.kw())
    oid, s = rng.choice((86, 87)), rng.choice((1.5, 1.9, 2.3))
    gx, gy = x + w * rng.uniform(0.55, 0.85), rng.choice((110, 125, 140))
    put(oid, gx, gy, C_MIDD, sx=s, sy=s, layer=B4, z=-12, **pl.kw())
    glow(gx, gy, 90 * s, 90 * s, C_GLOW2, layer=B3, z=-16, **pl.kw())
    for py, pr in ((34, 7), (58, 9), (84, 6)):
        rect(x, py - pr, x + w, py + pr, C_MID, layer=B4, z=-10, **pl.kw())
        seg(x, py + pr - 0.5, x + w, py + pr - 0.5, C_MIDLIT, oid=1753, layer=B3, z=-10, **pl.kw())
        t = x + 20
        while t < x + w - 10:
            rect(t - 4, py - pr - 3, t + 4, py + pr + 3, C_MIDD, layer=B4, z=-9, **pl.kw())
            t += 50
    vx = x + w * rng.uniform(0.2, 0.45)
    rect(vx - 8, 84, vx + 8, 150, C_MID, layer=B4, z=-10, **pl.kw())
    seg(vx + 7.5, 84, vx + 7.5, 150, C_MIDLIT, oid=1753, layer=B3, z=-10, **pl.kw())
    rect(vx - 11, 150, vx + 11, 156, C_MIDD, layer=B4, z=-9, **pl.kw())
    for j in range(3):
        ww = 24 + 12 * j
        glow(vx + 5 * j, 168 + 16 * j, ww, ww * 0.75, C_SMOKE, layer=B4, z=-8, **pl.kw(steam[(i + j) % 3]))
    dot(x + w * 0.5, 72, 5, C_ACCL, layer=B3, z=-9, **pl.kw())
    glow(x + w * 0.5, 72, 30, 30, C_ACCG, oid=1887, layer=B3, z=-11, **pl.kw())
    return w, rng.choice((70, 110, 160))


def mid_speaker(pl, x, woof, hs=1.0):
    w = rng.choice((64, 76)) * (0.7 + 0.3 * hs)
    h1, h2 = w * 1.05, w * 0.85
    for y0, hh in ((-10.0, h1 + 10), (h1, h2)):
        rect(x, y0, x + w, y0 + hh, C_MID, layer=B4, z=-10, **pl.kw())
        for a, b, c, d in ((x, y0 + hh, x + w, y0 + hh), (x + w, y0, x + w, y0 + hh)):
            seg(a, b, c, d, C_MIDLIT, oid=1753, layer=B3, z=-10, **pl.kw())
        cx, cy = x + w / 2, y0 + hh / 2 + (5 if y0 < 0 else 0)
        r = w * 0.32
        disc(cx, cy, r, C_MIDD, layer=B4, z=-9, **pl.kw())
        ring(cx, cy, r, C_ACCD, layer=B3, z=-9, **pl.kw(woof))
        dot(cx, cy, r * 0.55, C_ACCD, layer=B3, z=-8, **pl.kw(woof))
    top = h1 + h2
    rect(x - 12, top + 30, x + w + 12, top + 34, C_MIDD, layer=B4, z=-9, **pl.kw())
    for lx, tilt in ((x + 6, -22), (x + w - 6, 22)):
        rect(lx - 4, top + 22, lx + 4, top + 30, C_MIDD, layer=B4, z=-9, **pl.kw())
        cone(lx, top + 22, 190, 34, C_BEAM, tilt=tilt, layer=B3, z=-13, hd=True, **pl.kw())
        dot(lx, top + 22, 4, C_HOTL, layer=B3, z=-8, **pl.kw())
    return w, rng.choice((60, 100, 140))


def mid_datatower(pl, x, data, lights, i):
    w = rng.choice((26, 34, 42))
    h = rng.choice((150, 180, 210, 240))
    rect(x, -10, x + w, h, C_MID, layer=B4, z=-10, **pl.kw())
    for lx in (x + 4, x + w - 4):
        seg(lx, -10, lx, h, C_MIDLIT, oid=1753, layer=B3, z=-10, **pl.kw())
    yy = 8.0
    while yy < h - 10:
        dot(x + w / 2, yy, 3, C_ACCL, layer=B3, z=-9, hd=True, **pl.kw(data))
        yy += 30
    put(211, x + w / 2, h + 16, C_MIDD, sx=0.5, sy=0.5, rot=45, layer=B4, z=-9, **pl.kw())
    dot(x + w / 2, h + 16, 5, C_ACCL, layer=B3, z=-8, **pl.kw(lights[i % len(lights)]))
    glow(x + w / 2, h + 16, 40, 40, C_ACCG, oid=1886, layer=B3, z=-11, **pl.kw(lights[i % len(lights)]))
    return w, rng.choice((25, 40, 60, 80))


def beacon(pl, x, y, i, size=1.0, layer=B3):
    """Luz giratoria: un haz hecho de brillos redondos que gira sobre el foco (seguro al girar)."""
    c, b = L.new_group(), L.new_group()
    put(1764, x, y, C_HIDE, sx=0.3, sy=0.3, layer=layer, z=-30, **pl.kw(c))
    dot(x, y, 5 * size, C_RED, layer=layer, z=-8, **pl.kw())
    glow(x, y, 30 * size, 30 * size, C_REDG, oid=1886, layer=layer, z=-12, **pl.kw())
    for ang in (0, 180):
        glow_chain(x, y, ang, 150 * size, 10 * size, 44 * size, C_REDG, n=6, layer=layer, z=-13, **pl.kw(b))
    loop(1.1, lambda g: rotate(b, c, 180, 1.1, group=g), kick_delay=0.13 * (i % 5))


def mid_bunker(pl, x, i):
    w = rng.choice((120, 150, 180))
    h = rng.choice((55, 70, 85))
    rect(x, -10, x + w, h, C_MID, layer=B4, z=-10, **pl.kw())
    t, j = 0.0, 0
    while t + 10 <= w:
        rect(x + t, h - 11, x + t + 10, h - 4, C_ACCD if j % 2 == 0 else C_MIDD,
             layer=B3 if j % 2 == 0 else B4, z=-9, **pl.kw())
        t += 10
        j += 1
    seg(x, h, x + w, h, C_MIDLIT, oid=1202, layer=B3, z=-10, **pl.kw())
    rect(x + w * 0.5 - 6, h, x + w * 0.5 + 6, h + 8, C_MIDD, layer=B4, z=-9, **pl.kw())
    beacon(pl, x + w * 0.5, h + 12, i)
    return w, rng.choice((40, 70, 100))


def mid_island(pl, x, bobs, i):
    w = rng.choice((70, 90, 110))
    y = rng.choice((70, 95, 125))
    d = w * rng.uniform(0.55, 0.8)
    bg = bobs[i % len(bobs)]
    rect(x, y - 6, x + w, y + 8, C_MID, layer=B4, z=-10, **pl.kw(bg))
    put(693, x + w / 4, y - 6 - d / 2, C_MID, sx=w / 60, sy=d / 30, fy=True, layer=B4, z=-10,
        **pl.kw(bg))
    put(693, x + 3 * w / 4, y - 6 - d / 2, C_MID, sx=w / 60, sy=d / 30, fx=True, fy=True, layer=B4,
        z=-10, **pl.kw(bg))
    seg(x, y + 8, x + w, y + 8, C_MIDLIT, oid=1202, layer=B3, z=-10, **pl.kw(bg))
    glow(x + w / 2, y - 6 - d, 60, 60, C_ACCG, layer=B3, z=-12, **pl.kw(bg))
    for cxp in (x + w * 0.3, x + w * 0.62):
        s = rng.choice((0.45, 0.6))
        put(211, cxp, y + 8 + 15 * s, C_ACCD, sx=s, sy=s, rot=45, layer=B3, z=-9, **pl.kw(bg))
        glow(cxp, y + 8 + 15 * s, 44 * s * 2, 44 * s * 2, C_ACCG, oid=1886, layer=B3, z=-11, **pl.kw(bg))
    return w, rng.choice((50, 80, 120))


def mid_pylon(pl, x, lights, i):
    h = rng.choice((160, 200, 240))
    rect(x - 2.5, -10, x + 2.5, h, C_MID, layer=B4, z=-10, **pl.kw())
    for yy in (h * 0.62, h * 0.86):
        rect(x - 15, yy - 1.5, x + 15, yy + 1.5, C_MID, layer=B4, z=-10, **pl.kw())
        for ex in (x - 15, x + 15):
            dot(ex, yy - 4, 3, C_ACCL, layer=B3, z=-9, **pl.kw(lights[(i + int(ex)) % len(lights)]))
    dot(x, h + 3, 4.5, C_HOTL, layer=B3, z=-8, **pl.kw(lights[i % len(lights)]))
    glow(x, h + 3, 40, 40, C_HOTG, oid=1886, layer=B3, z=-11, **pl.kw(lights[i % len(lights)]))
    return 5, rng.choice((60, 90, 130))


def mid_layer():
    gm = G["mid"] = L.new_group()
    lights = blinkers(3, lo=0.15, periods=(0.7, 1.1, 1.6))
    reds = blinkers(2, lo=0.0, periods=(1.0, 1.6))
    lanes = [L.new_group(), L.new_group()]
    flow(lanes[0], 60, 0, 0.8)
    flow(lanes[1], -60, 0, 0.55)
    steam = [L.new_group() for _ in range(3)]
    for j, s in enumerate(steam):
        rise_fade(s, 40, 2.2, delay=0.7 * j)
    woof = L.new_group()
    G["woof"] = woof
    data = L.new_group()
    flow(data, 0, 30, 0.6)
    bobs = [L.new_group() for _ in range(3)]
    for j, b in enumerate(bobs):
        bob(b, 9, 2.2 + 0.5 * j, delay=0.4 * j)
    n = 0
    for k0, k1 in all_sections():
        gs = L.new_group()
        pl = Plane(gm, gs)
        style = MID_STYLE[THEME[k0]]
        hs = HEIGHT_SCALE.get(mode_of(k0), 1.0)
        x, end = layer_span(k0, k1, MID_MOD)
        x += rng.uniform(0, 40)
        while x < end:
            w, gap = mid_piece(pl, x, style, hs, lights, reds, lanes, steam, woof, data, bobs, n)
            x += w + gap
            n += 1
        gate([gs], [(k0, k1)])
    return n


def mid_piece(pl, x, style, hs, lights, reds, lanes, steam, woof, data, bobs, n):
    """Una estructura media del tema 'style'; devuelve (ancho, espacio hasta la siguiente)."""
    x = S(x)
    if style == "towers":
        return mid_tower(pl, x, lights, reds, n, hs)
    if style == "highway":
        return mid_highway(pl, x, lanes)
    if style == "cranes":
        r = rng.random()
        if r < 0.45:
            return mid_crane(pl, x, reds, n, hs)
        if r < 0.75:
            return mid_tank(pl, x)
        return mid_tower(pl, x, lights, reds, n, hs)
    if style == "factory":
        return mid_factory(pl, x, steam, n)
    if style == "speakers":
        if rng.random() < 0.62:
            return mid_tower(pl, x, lights, reds, n, hs)
        return mid_speaker(pl, x, woof, hs)
    if style == "data":
        return mid_datatower(pl, x, data, lights, n)
    if style == "bunkers":
        return mid_bunker(pl, x, n)
    if style == "islands":
        return mid_island(pl, x, bobs, n)
    return mid_pylon(pl, x, lights, n)


def layers_motion():
    for grp, mod in ((G["sky"], 1.0), (G["far"], FAR_MOD), (G["mid"], MID_MOD)):
        move(grp, -OFF, 0, 0, x=P0)
        if mod == 1.0:
            move(grp, 0, 0, 100, x=P0, lock_x=True)
        else:
            move(grp, 0, 0, 100, x=P0, lock_x=True, mod_x=mod)


# ============================== gameplay con estilo ==============================
def place_gameplay(g):
    for it in g.items:
        if it["kind"] == "block":
            put(1, it["x"], it["y"], C_BFILL, layer=B1, z=0, solid=True)
        elif it["kind"] == "spike":
            put(8, it["x"], it["y"], C_SPIKE, layer=B1, z=2, fy=bool(it.get("flip")), solid=True)
        else:
            L.add_obj({1: it["id"], 2: it["x"], 3: it["y"]})


def _key(x, y):
    return (round(x, 1), int(round(y)))


def clusters(g):
    cells = {}
    for it in g.items:
        if it["kind"] == "block":
            cells[_key(it["x"], it["y"])] = (it["x"], it["y"])
    parent = {c: c for c in cells}

    def find(c):
        while parent[c] != c:
            parent[c] = parent[parent[c]]
            c = parent[c]
        return c

    def nb(c, dx, dy):
        x, y = cells[c]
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


def runs_of(cl, cells):
    """Filas de celdas contiguas de un grupo de bloques -> (x_inicio, x_fin, y)."""
    rows = {}
    for c in cl:
        x, y = cells[c]
        rows.setdefault(int(round(y)), []).append(x)
    out = []
    for y, xs in rows.items():
        xs.sort()
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and abs(x - prev - 30) < 0.6:
                prev = x
                continue
            out.append((start, prev, y))
            if x is not None:
                start = prev = x
    return out


def edge_runs(cl, cells, nb, dx, dy):
    """Tramos continuos de bordes expuestos hacia (dx,dy). Horizontales: (x0, x1, y_borde);
    verticales: (y0, y1, x_borde)."""
    exposed = [cells[c] for c in cl if not nb(c, dx, dy)]
    out = []
    if dy:
        rows = {}
        for x, y in exposed:
            rows.setdefault(int(round(y)), []).append(x)
        for y, xs in rows.items():
            xs.sort()
            s = p = xs[0]
            for x in xs[1:] + [None]:
                if x is not None and abs(x - p - 30) < 0.6:
                    p = x
                    continue
                out.append((s - 15, p + 15, y + 15 * dy))
                if x is not None:
                    s = p = x
    else:
        cols = {}
        for x, y in exposed:
            cols.setdefault(round(x, 1), []).append(y)
        for x, ys in cols.items():
            ys.sort()
            s = p = ys[0]
            for y in ys[1:] + [None]:
                if y is not None and abs(y - p - 30) < 0.6:
                    p = y
                    continue
                out.append((s - 15, p + 15, x + 15 * dx))
                if y is not None:
                    s = p = y
    return out


DX3, DY3 = 7.0, 7.0   # profundidad del efecto 3D (arriba-derecha)
MOTIF = {"city": 0, "highway": 1, "sunset": 2, "factory": 3, "club": 1, "cyber": 0, "alert": 3,
         "space": 2, "hyper": 1, "climax": 0, "burn": 3, "sunrise": 2}


def style_blocks(g, occ):
    """Bloques como 'tubos de neón': relleno oscuro, cara trasera 3D, contorno de color con núcleo
    blanco, luz interior que baja desde el borde, brillo hacia afuera, esquinas remachadas, motivo
    por dentro, indicadores que parpadean y focos colgando debajo de las estructuras flotantes."""
    cells, nb, cls = clusters(g)
    ind = blinkers(3, lo=0.1, periods=(0.6, 1.0, 1.5))
    n = 0
    inset = 6.0
    for cl in cls:
        xs = [cells[c][0] for c in cl]
        k0 = (min(xs) - gp.BX0) / BEAT
        th, md = theme_of(k0), mode_of(k0)
        motif = MOTIF[th]
        for xa, xb, y in runs_of(cl, cells):
            rect(xa - 15 + DX3, y - 15 + DY3, xb + 15 + DX3, y + 15 + DY3, C_DEEP, layer=B2, z=-6)
            n += 1
        for x0, x1, ye in edge_runs(cl, cells, nb, 0, 1):          # bordes de arriba
            w = x1 - x0
            glow((x0 + x1) / 2, ye + 3, w + 46, 50, C_GLOW, layer=B1, z=-2)
            put(1011, (x0 + x1) / 2, ye - 12, C_GLOW2, sx=w / 30, sy=24 / 29.5, fy=True, layer=T1, z=1)
            n += 2
        for x0, x1, ye in edge_runs(cl, cells, nb, 0, -1):         # bordes de abajo
            w = x1 - x0
            glow((x0 + x1) / 2, ye - 3, w + 40, 40, C_GLOW, layer=B1, z=-2)
            put(1011, (x0 + x1) / 2, ye + 10, C_GLOW2, sx=w / 30, sy=20 / 29.5, layer=T1, z=1)
            n += 2
            if md in ("cube", "ball") and ye > 50:                 # focos colgando
                t = x0 + 22
                while t < x1 - 10:
                    if occ.clear_below(t, ye, 45):
                        seg(t, ye, t, ye - 9, C_LINE2, oid=1753, layer=T1, z=2)
                        dot(t, ye - 11, 3.4, C_ACCL, layer=T1, z=3)
                        glow(t, ye - 12, 22, 22, C_ACCG, oid=1887, layer=T1, z=0)
                        n += 3
                    t += 60
        for side in (-1, 1):                                       # bordes de los lados
            for y0, y1, xe in edge_runs(cl, cells, nb, side, 0):
                glow(xe + 3 * side, (y0 + y1) / 2, 34, y1 - y0 + 30, C_GLOW, layer=B1, z=-2)
                n += 1
        for c in cl:
            x, y = cells[c]
            up, dn = nb(c, 0, 30), nb(c, 0, -30)
            lf, rt = nb(c, -30, 0), nb(c, 30, 0)
            # aristas de la cara trasera
            if not up:
                seg(x - 15 + DX3, y + 15 + DY3, x + 15 + DX3, y + 15 + DY3, C_LINE2, oid=468, layer=B1, z=-4)
            if not rt:
                seg(x + 15 + DX3, y - 15 + DY3, x + 15 + DX3, y + 15 + DY3, C_LINE2, oid=468, layer=B1, z=-4)
            if not up and not lf:
                seg(x - 15, y + 15, x - 15 + DX3, y + 15 + DY3, C_LINE2, oid=468, layer=B1, z=-4)
            if not up and not rt:
                seg(x + 15, y + 15, x + 15 + DX3, y + 15 + DY3, C_LINE2, oid=468, layer=B1, z=-4)
            if not dn and not rt:
                seg(x + 15, y - 15, x + 15 + DX3, y - 15 + DY3, C_LINE2, oid=468, layer=B1, z=-4)
            # tubo de neón: color + núcleo blanco
            for exposed, (ax, ay, bx, by) in ((not up, (x - 15, y + 15, x + 15, y + 15)),
                                              (not dn, (x - 15, y - 15, x + 15, y - 15)),
                                              (not lf, (x - 15, y - 15, x - 15, y + 15)),
                                              (not rt, (x + 15, y - 15, x + 15, y + 15))):
                if exposed:
                    seg(ax, ay, bx, by, C_LINE, layer=T1, z=5)
                    seg(ax, ay, bx, by, C_CORE, oid=1753, thick=1.1, layer=T1, z=6)
                    n += 2
            # contorno interior
            a = x - 15 + (inset if not lf else 0)
            b = x + 15 - (inset if not rt else 0)
            if not up:
                seg(a, y + 15 - inset, b, y + 15 - inset, C_LINE2, oid=468, layer=T1, z=4)
            if not dn:
                seg(a, y - 15 + inset, b, y - 15 + inset, C_LINE2, oid=468, layer=T1, z=4)
            a = y - 15 + (inset if not dn else 0)
            b = y + 15 - (inset if not up else 0)
            if not lf:
                seg(x - 15 + inset, a, x - 15 + inset, b, C_LINE2, oid=468, layer=T1, z=4)
            if not rt:
                seg(x + 15 - inset, a, x + 15 - inset, b, C_LINE2, oid=468, layer=T1, z=4)
            # esquinas: remache brillante
            for cxo, cyo, e1, e2 in ((-15, 15, up, lf), (15, 15, up, rt), (-15, -15, dn, lf), (15, -15, dn, rt)):
                if not e1 and not e2:
                    put(917, x + cxo, y + cyo, C_CORE, sx=0.6, sy=0.6, layer=T1, z=7)
                    n += 1
            n += 8
            # motivo por dentro + indicadores
            if up and dn and lf and rt:
                if motif == 0:
                    dot(x, y, 4, C_ACCD, layer=T1, z=3)
                elif motif == 1:
                    put(467, x, y, C_ACCD, sx=0.4, sy=0.4, rot=45, layer=T1, z=3)
                elif motif == 2:
                    put(917, x, y, C_ACCD, sx=0.55, sy=0.55, layer=T1, z=3)
                else:
                    seg(x - 7, y - 7, x + 7, y + 7, C_ACCD, oid=468, layer=T1, z=3)
                n += 1
            elif (up or dn) and lf and rt and len(cl) >= 4 and rng.random() < 0.35:
                put(917, x, y, C_ACCL, sx=0.4, sy=0.4, layer=T1, z=3, groups=[ind[n % 3]])
                n += 1
    return n


def style_spikes(g):
    for it in g.items:
        if it["kind"] != "spike":
            continue
        dy = -4 if it.get("flip") else 4
        glow(it["x"], it["y"] + dy, 34, 34, C_ACCG, oid=1886, layer=B1, z=-1)


def style_orbs(g):
    for it in g.items:
        if it["kind"] == "orb":
            glow(it["x"], it["y"], 78, 78, C_ACCG, layer=B1, z=-3)
            ring(it["x"], it["y"], 27, C_ACCL, oid=1836, layer=B1, z=-2)
        elif it["kind"] == "pad":
            glow(it["x"], it["y"] + 6, 64, 28, C_ACCG, layer=B1, z=-3)


def portal_gates(g):
    """Aro alrededor de cada portal de modo: una línea fina fija y dos anillos de puntos y
    rombos que giran en sentidos contrarios. Lo que gira son piezas de escala pareja (en la V2
    usaban segmentos estirados y el juego les quitaba el ángulo: salían como rayitas)."""
    stacks = {}
    for it in g.items:
        if it["kind"] == "portal" and it["id"] in gp.PORTAL_MODE:
            stacks.setdefault(round(it["x"], 1), []).append(it["y"])
    n = 0
    for x, ys in sorted(stacks.items()):
        cy = (min(ys) + max(ys)) / 2
        r = (max(ys) - min(ys)) / 2 + 52
        c = L.new_group()
        g1, g2 = L.new_group(), L.new_group()
        put(1764, x, cy, C_HIDE, sx=0.3, sy=0.3, layer=B2, z=-9, groups=[c])
        glow(x, cy, 1.9 * r, 1.9 * r, C_GLOW2, layer=B2, z=-8)
        thin_ring(x, cy, r, C_LINE2, n=40, thick=1.3, layer=B2, z=-7)
        for i in range(28):
            a = 2 * math.pi * i / 28
            dot(x + (r + 9) * math.cos(a), cy + (r + 9) * math.sin(a), 6 if i % 7 == 0 else 3.2,
                C_ACCL, layer=B2, z=-6, groups=[g1])
        for i in range(18):
            if i % 3 == 2:
                continue
            a = 2 * math.pi * i / 18
            put(917, x + (r - 9) * math.cos(a), cy + (r - 9) * math.sin(a), C_LINE, sx=0.45,
                sy=0.45, rot=45, layer=B2, z=-6, groups=[g2])
        kx = max(P0, x - 1000)
        loop(4.0, lambda gg, g1=g1, g2=g2, c=c: (rotate(g1, c, 90, 4.0, group=gg),
                                                 rotate(g2, c, -90, 4.0, group=gg)), kick_x=kx)
        n += 84
    return n


# ============================== piezas cercanas (fijas al mundo) ==============================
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


def street_lamp(x, h, flick=None):
    """Poste con lámpara: cono de luz, charco de luz en el piso y destello horizontal."""
    rect(x - 2, 0, x + 2, h, C_NEAR, layer=B3, z=-5)
    rect(x - 2, h - 2, x + 26, h + 2, C_NEAR, layer=B3, z=-5)
    rect(x + 14, h - 7, x + 32, h + 1, C_NEAR, layer=B3, z=-4)
    seg(x + 2, 0, x + 2, h, C_LINE2, oid=1753, layer=B2, z=-12)
    bx, by = x + 23, h - 9
    grp = [flick] if flick else None
    dot(bx, by, 5, C_HOTL, layer=B2, z=-9, groups=grp)
    glow(bx, by, 30, 30, C_HOTG, oid=1886, layer=B2, z=-10, groups=grp)
    cone(bx, by - 2, by - 4, 0.42 * by, C_HOTB, layer=B2, z=-14, groups=grp)
    glow(bx, 4, 130, 16, C_HOTG, layer=B2, z=-13, groups=grp)
    glow(bx, by, 170, 6, C_HOTG2, layer=B2, z=-11, groups=grp)
    return 11


def neon_sign(x, y, word, flicker):
    """Letrero de neón: tubo doble (color + núcleo), texto, brillo y postes."""
    w = max(70.0, 21.0 * len(word) + 26)
    h = 46.0
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    for px in (x0 + 12, x1 - 12):
        rect(px - 2, 0, px + 2, y0, C_NEAR, layer=B3, z=-5)
    rect(x0, y0, x1, y1, C_NEAR, layer=B3, z=-3)
    for a, b, c, d in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)):
        seg(a, b, c, d, C_ACCL, layer=B2, z=-10, groups=[flicker])
        seg(a, b, c, d, C_CORE, oid=1753, layer=B2, z=-9, groups=[flicker])
    for a, b, c, d in ((x0 + 5, y0 + 5, x1 - 5, y0 + 5), (x0 + 5, y1 - 5, x1 - 5, y1 - 5),
                       (x0 + 5, y0 + 5, x0 + 5, y1 - 5), (x1 - 5, y0 + 5, x1 - 5, y1 - 5)):
        seg(a, b, c, d, C_ACCD, oid=468, layer=B2, z=-10)
    text(x, y, word, C_ACCL, 0.75, layer=B2, z=-8, groups=[flicker])
    glow(x, y, w * 1.7, h * 2.6, C_ACCG, layer=B3, z=-14, groups=[flicker])
    glow(x, 4, w * 1.4, 14, C_ACCG, layer=B2, z=-13, groups=[flicker])
    return 18


def pillar(x, w, h, lights):
    rect(x - w / 2, 0, x + w / 2, h, C_NEAR, layer=B3, z=-4)
    seg(x - w / 2, 0, x - w / 2, h, C_LINE2, oid=468, layer=B2, z=-12)
    seg(x + w / 2, 0, x + w / 2, h, C_LINE2, oid=468, layer=B2, z=-12)
    seg(x - w / 2 - 6, h, x + w / 2 + 6, h, C_LINE, layer=B2, z=-12)
    seg(x - w / 2 - 6, h, x + w / 2 + 6, h, C_CORE, oid=1753, layer=B2, z=-11)
    put(1011, x, h - 14, C_GLOW2, sx=w / 30, sy=1.0, fy=True, layer=B2, z=-13)
    glow(x, h, w * 2.6, 56, C_GLOW, layer=B2, z=-14)
    yy, i = 25.0, 0
    while yy < h - 15:
        dot(x, yy, 4, C_ACCL, layer=B2, z=-10, groups=[lights[i % len(lights)]])
        yy += 25
        i += 1
    return 8 + i


def arch(x, r):
    ring(x, 0, r, C_LINE2, parts=(0, 1), layer=B2, z=-12)
    ring(x, 0, r - 11, C_ACCD, parts=(0, 1), layer=B2, z=-12)
    glow(x, r - 6, 2.0 * r, 60, C_GLOW2, layer=B2, z=-13)
    return 5


def tech_squares(x, y, spin):
    put(467, x, y, C_LINE2, sx=1.3, sy=1.3, rot=45, layer=B2, z=-12, groups=[spin[0]])
    put(467, x, y, C_ACCD, sx=0.8, sy=0.8, layer=B2, z=-12, groups=[spin[1]])
    dot(x, y, 5, C_ACCL, layer=B2, z=-11)
    glow(x, y, 70, 70, C_GLOW2, layer=B2, z=-13)
    return 4


def chevron_runners():
    """3 grupos que se encienden uno tras otro en cada beat (flechas que 'corren')."""
    gs = [L.new_group() for _ in range(3)]
    period = BEAT / SPEED

    def build(g):
        for i, grp in enumerate(gs):
            sub = L.new_group()
            alpha(grp, 1, 0.05, group=sub)
            alpha(grp, 0.15, period * 2, group=sub)
            spawn(sub, period * i, group=g)
    loop(period * 3, build)
    return gs


def chevrons(x, y, runners, scale=0.6):
    for i in range(3):
        put(460, x + i * 19, y, C_ACCL, sx=scale, sy=scale, layer=B2, z=-10, groups=[runners[i]])
    return 3


def spinners():
    """Dos grupos que giran sobre sí mismos (sin centro: cada pieza en su lugar)."""
    a, b = L.new_group(), L.new_group()
    loop(6.0, lambda g: (rotate(a, None, 90, 6.0, group=g), rotate(b, None, -90, 6.0, group=g)))
    return a, b


def crate_stack(x):
    n = 0
    for (ox, oy, s) in ((0, 0, 36), (36, 0, 36), (18, 36, 30)):
        x0, y0 = x + ox, oy
        rect(x0, y0, x0 + s, y0 + s, C_NEAR, layer=B3, z=-4)
        for a, b, c, d in ((x0, y0, x0 + s, y0 + s), (x0, y0 + s, x0 + s, y0),
                           (x0, y0 + s, x0 + s, y0 + s), (x0 + s, y0, x0 + s, y0 + s)):
            seg(a, b, c, d, C_LINE2, oid=1753, layer=B2, z=-12)
        n += 5
    glow(x + 36, 70, 120, 40, C_GLOW2, layer=B2, z=-13)
    return n + 1


def crystal(x, y, bobg):
    put(211, x, y, C_MIDD, sx=0.62, sy=0.62, rot=45, layer=B3, z=-4, groups=[bobg])
    put(467, x, y, C_ACCL, sx=0.7, sy=0.7, rot=45, layer=B2, z=-9, groups=[bobg])
    put(211, x, y, C_ACCD, sx=0.28, sy=0.28, rot=45, layer=B2, z=-8, groups=[bobg])
    glow(x, y, 66, 66, C_ACCG, layer=B2, z=-12, groups=[bobg])
    return 4


def data_pillar(x, h, datag):
    rect(x - 4, 0, x + 4, h, C_NEAR, layer=B3, z=-4)
    seg(x - 4, 0, x - 4, h, C_LINE2, oid=1753, layer=B2, z=-12)
    seg(x + 4, 0, x + 4, h, C_LINE2, oid=1753, layer=B2, z=-12)
    yy = 10.0
    while yy < h - 6:
        dot(x, yy, 3, C_ACCL, layer=B2, z=-10, groups=[datag])
        yy += 30
    glow(x, h, 46, 46, C_ACCG, oid=1886, layer=B2, z=-12)
    return 6


def near_speaker(x, woof):
    w, h = 40.0, 56.0
    rect(x - w / 2, 0, x + w / 2, h, C_NEAR, layer=B3, z=-4)
    seg(x - w / 2, h, x + w / 2, h, C_LINE2, oid=468, layer=B2, z=-12)
    for cy, r in ((h * 0.35, 12.0), (h * 0.78, 6.0)):
        disc(x, cy, r, C_BFILL, oid=1838, layer=B3, z=-3)
        ring(x, cy, r, C_ACCD, oid=1836, layer=B2, z=-10, groups=[woof])
    glow(x, h * 0.35, 70, 70, C_ACCG, layer=B2, z=-13, groups=[woof])
    return 9


def near_layer(g, occ):
    """Decoración cercana (detrás del gameplay), distinta según la sección."""
    lights = blinkers(3, lo=0.2, periods=(0.6, 0.95, 1.4))
    flick = blinkers(2, lo=0.55, periods=(0.13, 0.21))
    lampflick = blinkers(1, lo=0.35, periods=(0.09,))
    runners = chevron_runners()
    spin = spinners()
    bobs = [L.new_group() for _ in range(2)]
    for j, b in enumerate(bobs):
        bob(b, 10, 1.8 + 0.6 * j, delay=0.5 * j)
    datag = L.new_group()
    flow(datag, 0, 30, 0.5)
    n = 0
    x = 760.0
    words = list(WORDS)
    while x < LEVEL_END - 260:
        k = (x - gp.BX0) / BEAT
        th, md = theme_of(k), mode_of(k)
        r = rng.random()
        if md in ("ship", "ufo", "wave"):
            ys = [60, 105, 150, 195, 240]
            rng.shuffle(ys)
            spot = next((y for y in ys if occ.free_at(x, y, 45, 40)), None)
            if th == "cyber":
                h = rng.choice((90, 130))
                if occ.free_at(x, h / 2, 25, h / 2 + 10):
                    n += data_pillar(x, h, datag)
                    spot = None
            if spot is not None:
                if th == "space":
                    n += crystal(x, spot, bobs[n % 2])
                elif th == "alert":
                    beacon(Plane(fixed=False), x, spot, n, size=0.7, layer=B2)
                    n += 12
                elif r < 0.55:
                    n += tech_squares(x, spot, spin)
                elif occ.free_at(x + 19, spot, 60, 30):
                    n += chevrons(x, spot, runners)
            x += rng.uniform(120, 200)
            continue
        if md == "ball":
            x += 200
            continue
        low = occ.max_y(x - 40, x + 40) <= 15
        if th in ("city", "climax", "sunrise", "sunset", "club"):
            if r < 0.3 and occ.free(x, 30) and low:
                n += street_lamp(x, rng.choice((110, 125, 140)), lampflick[0] if rng.random() < 0.15 else None)
                x += rng.uniform(170, 240)
            elif r < 0.48 and th != "sunset" and occ.max_y(x - 90, x + 90) <= 15:
                word = words.pop(0)
                words.append(word)
                n += neon_sign(x, rng.choice((150, 165, 180)), word, flick[n % 2])
                x += rng.uniform(260, 340)
            elif r < 0.6 and th == "sunset" and occ.free(x, 60) and low:
                n += crate_stack(x - 33)
                x += rng.uniform(190, 260)
            elif r < 0.68 and th == "club" and occ.free(x, 30) and low:
                n += near_speaker(x, G["woof"])
                x += rng.uniform(150, 220)
            elif r < 0.78 and occ.free(x, 40) and low:
                n += pillar(x, rng.choice((24, 30, 36)), rng.choice((90, 120, 150)), lights)
                x += rng.uniform(160, 230)
            elif r < 0.86 and occ.free(x, 80) and low:
                n += arch(x, rng.choice((60, 75, 90)))
                x += rng.uniform(190, 260)
            else:
                x += 90
            continue
        x += 150
    return n


def pipes():
    """Secciones de bola: tubos encima del techo con luces que corren por dentro."""
    n = 0
    for k0, k1, ceil_cell in ((208, 224, 4),):
        top = 15 + 30 * ceil_cell + 15
        x0, x1 = X(k0) + 45, X(k1) - 75
        for j, y in enumerate((top + 28,)):
            rect(x0, y - 7, x1, y + 7, C_NEAR, layer=B3, z=-5)
            seg(x0, y + 7, x1, y + 7, C_LINE2, oid=468, layer=B2, z=-12)
            seg(x0, y + 6, x1, y + 6, C_CORE, oid=1753, thick=0.6, layer=B2, z=-11)
            seg(x0, y - 7, x1, y - 7, C_LINE2, oid=468, layer=B2, z=-12)
            n += 4
            jx = x0 + 60
            while jx < x1 - 20:
                rect(jx - 8, y - 11, jx + 8, y + 11, C_NEAR, layer=B3, z=-4)
                for a, b, c, d in ((jx - 8, y - 11, jx - 8, y + 11), (jx + 8, y - 11, jx + 8, y + 11)):
                    seg(a, b, c, d, C_LINE2, oid=468, layer=B2, z=-11)
                jx += 150
                n += 3
            fl = L.new_group()
            fx_ = x0 + 20
            while fx_ < x1 - 20:
                dot(fx_, y, 5, C_ACCL, layer=B2, z=-10, groups=[fl])
                glow(fx_, y, 26, 14, C_ACCG, oid=1886, layer=B2, z=-12, groups=[fl])
                fx_ += 60
                n += 2
            dur = 0.45 if j == 0 else 0.6
            sign = 1 if j == 0 else -1
            ga, gb = L.new_group(), L.new_group()
            move(fl, 60 * sign, 0, dur, group=ga)
            spawn(gb, dur, group=ga)
            move(fl, -60 * sign, 0, 0, group=gb)
            spawn(ga, 0.01, group=gb)
            spawn(ga, 0, x=X(k0) - 300)
    return n


def wires(occ):
    """Primer plano: cables colgando arriba con focos (solo en cubo, donde el gameplay va bajo)."""
    bulbs = blinkers(2, lo=0.45, periods=(0.7, 1.15))
    n = 0
    for k0, k1, m in gp.SECTIONS:
        if m != "cube":
            continue
        x = X(k0) + (520 if k0 == 0 else 160)
        while x < X(k1) - 260 and x < LEVEL_END - 400:
            span = rng.choice((260, 320, 380))
            if occ.max_y(x - 30, x + span + 30) <= 45:
                ytop, sag = rng.choice((214, 220)), rng.choice((16, 22, 28))
                pts = [(x + span * t / 12, ytop - sag * 4 * (t / 12) * (1 - t / 12)) for t in range(13)]
                for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                    seg(xa, ya, xb, yb, C_FG, oid=1753, thick=1.6, layer=T2, z=1)
                for t in range(2, 12, 2):
                    bx, by = pts[t]
                    seg(bx, by, bx, by - 6, C_FG, oid=1753, layer=T2, z=1)
                    dot(bx, by - 8, 4, C_HOTL, layer=T2, z=2, groups=[bulbs[t % 2]])
                    glow(bx, by - 8, 26, 26, C_HOTG, oid=1887, layer=T2, z=0, groups=[bulbs[t % 2]])
                    n += 4
                n += 12
            x += span + rng.choice((200, 300, 420))
    return n


# ============================== textos ==============================
def texts():
    G["title"] = L.new_group()
    glow(300, 160, 380, 130, C_ACCG, layer=B2, z=-5, groups=[G["title"]])
    text(300, 195, "NEON", C_TEXT, 1.9, layer=B1, groups=[G["title"]])
    text(300, 142, "OVERDRIVE", C_ACCL, 1.15, layer=B1, groups=[G["title"]])
    text(300, 107, "V3", C_LINE, 0.9, layer=B1, groups=[G["title"]])
    for y in (88, 228):
        seg(150, y, 450, y, C_LINE, layer=B1, z=-1, groups=[G["title"]])
        seg(150, y, 450, y, C_CORE, oid=1753, layer=B1, z=0, groups=[G["title"]])
    pingpong(1.4,
             lambda g: move(G["title"], 0, 8, 1.4, group=g, easing=SINE_IN_OUT),
             lambda g: move(G["title"], 0, -8, 1.4, group=g, easing=SINE_IN_OUT))
    glow(X(236), 160, 260, 140, C_ACCG, layer=B2, z=-5)
    text(X(236), 155, "GG", C_TEXT, 2.4, layer=B1)


# ============================== color, ritmo y cámara ==============================
def setup_channels():
    first = PALETTES[0]
    for ch, (op, blend) in BASE_STYLE.items():
        L.set_channel(ch, first[ch], op, blend)
    for ch, (rgb, op, blend) in FIXED.items():
        L.set_channel(ch, rgb, op, blend)
    for ch, (src, h, op, blend) in COPIES.items():
        L.set_channel(ch, WHITE, op, blend, copy=src, hsv=h)


def section_colors():
    current = dict(PALETTES[0])
    for k, pal in sorted(PALETTES.items()):
        if k == 0:
            continue
        x = X(k) - 20
        for ch, rgb in pal.items():
            if current.get(ch) != rgb:
                color(ch, rgb, 0.5, x)
                current[ch] = rgb


def beat_effects(eq_up, shock):
    climax = range(176, 208)
    for k in range(0, 238):
        x = X(k)
        spawn(eq_up[4] if (k % 8 == 0 or (k in climax and k % 2 == 0)) else eq_up[k % 4], x=x)
        pulse(C_LINE, WHITE, 0, 0.04, 0.28, x=x)
        pulse(G["woof"], WHITE, 0, 0.03, 0.22, x=x, is_group=True)
        if k % 2 == 0:
            pulse_hsv(C_GLOW, hsv(v=1.6), 0, 0.05, 0.35, x=x)
            pulse_hsv(C_ACCG, hsv(v=1.6), 0, 0.05, 0.35, x=x)
        if k % 4 == 0:
            pulse_hsv(C_HORIZ, hsv(v=1.7), 0, 0.06, 0.6, x=x)
            pulse_hsv(C_HOTG, hsv(v=1.5), 0, 0.06, 0.6, x=x)
        if k in climax:
            spawn(shock, x=x)
            pulse_hsv(BG, hsv(v=1.6), 0, 0.03, 0.25, x=x)
            if k % 2 == 0:
                shake(1.4, 0.12, x=x)
        elif k % 8 == 0 and k > 0:
            pulse_hsv(BG, hsv(v=1.8), 0, 0.03, 0.45, x=x)
        if 128 <= k < 144 and k % 2 == 0:
            alpha(G["alarm"], 1, 0.05, x=x)
            alpha(G["alarm"], 0.15, 0.4, x=x + 10)


def finale():
    """Fuegos artificiales al final, con el ritmo."""
    bursts = []
    spots = [(X(229.5), 200), (X(231), 165), (X(232.5), 215), (X(234), 180), (X(235.5), 205),
             (X(237), 175)]
    for i, (bx, by) in enumerate(spots):
        grp = L.new_group()
        ch = C_ACCL if i % 2 == 0 else C_LINE
        glow(bx, by, 130, 130, C_ACCG if i % 2 == 0 else C_GLOW, layer=B2, z=-6, groups=[grp])
        for j in range(14):
            a = 2 * math.pi * j / 14
            r0, r1 = 14, 46 if j % 2 else 60
            seg(bx + r0 * math.cos(a), by + r0 * math.sin(a), bx + r1 * math.cos(a),
                by + r1 * math.sin(a), ch, oid=468, layer=B2, z=-5, groups=[grp])
        for j in range(10):
            a = 2 * math.pi * (j + 0.5) / 10
            dot(bx + 70 * math.cos(a), by + 70 * math.sin(a), 4, C_WHITE, layer=B2, z=-5, groups=[grp])
        alpha(grp, 0, 0, x=P0)
        bursts.append(grp)
    for i, k in enumerate(range(226, 238)):
        grp = bursts[i % len(bursts)]
        alpha(grp, 1, 0.04, x=X(k))
        alpha(grp, 0, 0.9, x=X(k) + 15)


def camera_and_flashes():
    zooms = {32: 0.9, 64: 1.0, 80: 0.95, 96: 1.0, 112: 0.9, 128: 0.9, 144: 0.9, 160: 0.88,
             208: 0.95, 224: 1.0}
    for k, zv in zooms.items():
        zoom(zv, 0.8, X(k) - 30)
    zoom(1.1, 4 * BEAT / SPEED, X(172), easing=EASE_IN)
    zoom(1.0, 0.35, X(176), easing=EASE_OUT)
    for k0, k1, mode in gp.SECTIONS[1:]:
        pulse(BG, mix(PALETTES[section_of(k0)][LINE], WHITE, 0.5), 0, 0.04, 0.35, x=X(k0) - 10)
        shake(2.0, 0.25, x=X(k0) - 10)
    shake(3.5, 0.45, x=X(176))


# ============================== armado y revisiones ==============================
def build():
    setup_channels()
    g = gp.build()
    occ = Occupancy(g)
    place_gameplay(g)
    stats = {}
    G["sky"] = L.new_group()
    sky_base()
    light_shafts()
    searchlights()
    shock = focals()
    stats["lejana"] = far_layer()
    stats["media"] = mid_layer()
    layers_motion()
    focal_triggers()
    equalizer()
    eq_up = eq_banks()
    particles()
    stats["bloques"] = style_blocks(g, occ)
    style_spikes(g)
    style_orbs(g)
    stats["portales"] = portal_gates(g)
    stats["cercana"] = near_layer(g, occ)
    stats["tubos"] = pipes()
    stats["cables"] = wires(occ)
    texts()
    section_colors()
    finale()
    beat_effects(eq_up, shock)
    camera_and_flashes()
    stats["triggers_sin_uso"] = prune_dead_triggers()
    return g, stats


def prune_dead_triggers():
    """Quita triggers que mueven, giran o desvanecen grupos que al final no tienen objetos
    (por ejemplo, un parpadeo que ninguna pieza usó)."""
    deco_groups = {gr for o in L.objects if o.get(36) != 1 for gr in o.get(57, [])}
    keep = []
    for o in L.objects:
        if o.get(36) == 1 and o[51 if 51 in o else 1] not in deco_groups and (
                o[1] in (T_MOVE, T_ALPHA, T_ROTATE) or (o[1] == T_PULSE and o.get(52) == 1)):
            continue
        keep.append(o)
    dropped = len(L.objects) - len(keep)
    L.objects[:] = keep
    return dropped


def check_collisions(g):
    """Lo único sin Passable debe ser el gameplay (bloques, picos, aros, portales)."""
    want = {(1 if it["kind"] == "block" else 8 if it["kind"] == "spike" else it["id"],
             round(it["x"], 2), round(it["y"], 2)) for it in g.items}
    got = [(o[1], o[2], o[3]) for o in L.objects if o.get(36) != 1 and not o.get(PASSABLE)]
    extra = [t for t in got if t not in want]
    if extra or len(got) != len(want):
        raise SystemExit(f"deco que choca con el jugador: {len(extra)} objetos, p. ej. {extra[:5]}")


def check_rotation_safety():
    """En el juego, una pieza estirada (escala X distinta de Y) o volteada que gira con un trigger
    pierde su ángulo. Todo lo que esté en un grupo que gira debe tener escala pareja y sin volteo."""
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
    bad = [(o[1], o[2], o[3]) for o in L.objects
           if o.get(36) != 1 and len(faded.intersection(o.get(57, []))) > 1]
    if bad:
        raise SystemExit(f"objetos en dos grupos con alpha: {len(bad)}, p. ej. {bad[:5]}")


def main():
    g, stats = build()
    check_collisions(g)
    check_rotation_safety()
    check_alpha_groups()
    OUT.write_text(L.to_gmd(), encoding="utf-8")
    ntrig = sum(1 for o in L.objects if o.get(36) == 1)
    print(f"objetos: {len(L.objects)}  (triggers: {ntrig}, gameplay: {len(g.items)}, "
          f"grupos: {L.next_group - 1})  {stats}")
    print(f"escrito: {OUT}  ({OUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
