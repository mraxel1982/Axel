"""NEON OVERDRIVE V2: mismo gameplay que la versión 1, decoración rehecha desde cero.

Corre:  python3 neon_overdrive_v2.py   -> escribe NEON_OVERDRIVE_V2.gmd (para importar con GDShare)

Lo que cambia respecto a la versión 1:
- Arreglo del error visual: la v1 ponía la llave 155 ("color_1_index") en todos los objetos y
  guardaba los canales con un formato distinto al del juego. Por eso la deco grande salía de un
  solo color plano y sin transparencia, tapando media pantalla. Aquí se escribe igual que los
  niveles reales (ver gdlevel.py) y además no hay figuras gigantes de color plano.
- Decoración al estilo de niveles modernos (vocabulario sacado de The Eschaton y Ultra Violence):
  bloques oscuros con contorno neón, contorno interior, brillos y detalles; picos con brillo;
  fondo en 3 capas con profundidad (cielo fijo, ciudad lejana y estructuras medias que se
  desplazan a distinta velocidad); piezas propias de cada sección; anillos que giran,
  ecualizador, partículas, luces que parpadean y pulsos al ritmo de la música.

Principio de seguridad: el gameplay nunca se mueve con triggers. Si algún trigger de decoración
no hiciera lo esperado, el nivel sigue siendo jugable igual.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import gameplay as gp
from gameplay import X, BEAT
from gdlevel import (Level, b64_text, B5, B4, B3, B2, B1, T1, BG, GROUND, GROUND2, LINE, OBJ,
                     T_COLOR, T_MOVE, T_PULSE, T_ALPHA, T_SPAWN, T_ROTATE, T_SHAKE, T_ZOOM,
                     EASE_NONE, EASE_IN_OUT, EASE_IN, EASE_OUT, SINE_IN_OUT,
                     COLLIDING_IDS, PASSABLE, NO_TOUCH)

OUT = Path(__file__).with_name("NEON_OVERDRIVE_V2.gmd")
rng = random.Random(2202)

L = Level(
    name="NEON OVERDRIVE V2",
    description="Version 2 con deco avanzada. Cancion: Electroman Adventures.",
    official_song=12,  # Electroman Adventures
)

SPEED = 311.58                 # unidades por segundo a velocidad 1x
LEVEL_END = X(238.7)           # nada se coloca más allá (el nivel termina con la canción)
P0 = 15.0                      # x donde arrancan los triggers que amarran capas al jugador
CAM_LEFT = 280.0               # distancia del borde izquierdo de la pantalla al jugador (zoom 1)
OFF = 700.0                    # las capas amarradas se construyen OFF unidades a la derecha (así
                               # ningún objeto queda con x negativa) y un move las regresa al inicio

# ============================== canales de color ==============================
C_BFILL, C_BLINE, C_BIN, C_BGLOW, C_SPIKE, C_SGLOW, C_DET = 1, 2, 3, 4, 5, 6, 7
C_FAR, C_FARLIT, C_MID, C_MIDLINE, C_MIDGLOW, C_HORIZ = 10, 11, 12, 13, 14, 15
C_RING, C_RING2, C_PART, C_STAR, C_BEAM, C_ACC1, C_ACC2 = 16, 17, 18, 19, 20, 21, 22
C_TEXT, C_HIDE, C_NEAR, C_NEARLINE, C_EQ, C_FARGLOW, C_ORBGLOW = 23, 24, 25, 26, 27, 28, 29
C_DEEP, C_FLOOR, C_STREAK, C_SIGN, C_LAMP, C_MIDDARK = 30, 31, 32, 33, 34, 35

# canal -> (opacidad, blending). Solo el color cambia por sección.
STYLE = {
    BG: (1, False), GROUND: (1, False), GROUND2: (1, False), LINE: (1, True), OBJ: (1, False),
    C_BFILL: (1, False), C_BLINE: (1, True), C_BIN: (0.45, True), C_BGLOW: (0.45, True),
    C_SPIKE: (1, False), C_SGLOW: (0.55, True), C_DET: (0.55, True),
    C_FAR: (1, False), C_FARLIT: (0.7, True), C_MID: (1, False), C_MIDLINE: (0.3, True),
    C_MIDGLOW: (0.3, True), C_HORIZ: (0.4, True), C_RING: (0.85, True), C_RING2: (0.55, True),
    C_PART: (0.8, True), C_STAR: (0.9, True), C_BEAM: (0.18, True), C_ACC1: (1, True),
    C_ACC2: (1, True), C_TEXT: (1, True), C_HIDE: (0, False), C_NEAR: (1, False),
    C_NEARLINE: (0.7, True), C_EQ: (0.55, True), C_FARGLOW: (0.25, True), C_ORBGLOW: (0.5, True),
    C_DEEP: (1, False), C_FLOOR: (0.45, True), C_STREAK: (0.75, True), C_SIGN: (1, True),
    C_LAMP: (0.6, True), C_MIDDARK: (1, False),
}

BLACK, WHITE = (0, 0, 0), (255, 255, 255)


def mix(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def palette(bg, main, acc, spike=WHITE):
    """Todos los canales de una sección salen de 3 colores: fondo, neón principal y acento."""
    return {
        BG: bg, GROUND: mix(bg, BLACK, 0.45), GROUND2: mix(bg, main, 0.22), LINE: main, OBJ: WHITE,
        C_BFILL: mix(bg, BLACK, 0.6), C_BLINE: main, C_BIN: main, C_BGLOW: main,
        C_SPIKE: spike, C_SGLOW: acc, C_DET: acc,
        C_FAR: mix(bg, main, 0.09), C_FARLIT: acc, C_FARGLOW: main,
        C_MID: mix(bg, BLACK, 0.3), C_MIDLINE: main, C_MIDGLOW: main,
        C_HORIZ: acc, C_RING: main, C_RING2: acc, C_PART: mix(acc, WHITE, 0.4), C_STAR: WHITE,
        C_BEAM: main, C_ACC1: main, C_ACC2: acc, C_TEXT: WHITE, C_HIDE: BLACK,
        C_NEAR: mix(bg, BLACK, 0.5), C_NEARLINE: acc, C_EQ: main, C_ORBGLOW: acc,
        C_DEEP: mix(mix(bg, main, 0.24), BLACK, 0.35), C_FLOOR: main,
        C_STREAK: mix(main, WHITE, 0.35), C_SIGN: acc, C_LAMP: mix(acc, WHITE, 0.25),
        C_MIDDARK: mix(bg, BLACK, 0.55),
    }


# beat donde empieza la sección -> paleta
PALETTES = {
    0: palette((14, 0, 36), (0, 225, 255), (255, 40, 200)),
    32: palette((0, 10, 44), (0, 150, 255), (0, 255, 220)),
    64: palette((34, 6, 18), (255, 140, 0), (255, 50, 130)),
    80: palette((2, 24, 12), (120, 255, 0), (0, 255, 170)),
    96: palette((16, 0, 46), (165, 90, 255), (0, 225, 255)),
    112: palette((0, 10, 44), (0, 170, 255), (255, 225, 0)),
    128: palette((38, 0, 10), (255, 40, 70), (255, 170, 0)),
    144: palette((32, 16, 0), (255, 185, 0), (0, 200, 255)),
    160: palette((10, 6, 24), (225, 225, 255), (255, 0, 120)),
    176: palette((36, 0, 54), (255, 0, 220), (255, 230, 0)),
    208: palette((0, 26, 32), (0, 255, 185), (255, 100, 0)),
    224: palette((54, 18, 64), (255, 140, 220), (255, 225, 150)),
}


def section_of(k):
    return max(b for b in PALETTES if b <= k)


# ============================== ayudantes de objetos ==============================
def put(oid, x, y, ch=None, ch2=None, sx=1.0, sy=1.0, rot=0.0, layer=None, z=None, groups=None,
        fx=False, fy=False, fixed=False, extra=None, solid=False):
    o = {1: oid, 2: round(x, 2), 3: round(y, 2)}
    if oid in COLLIDING_IDS and not solid:   # deco: que el jugador la atraviese
        o[PASSABLE] = 1
        if oid == 8:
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
    rot = round(rot, 2)
    if rot:
        o[6] = rot
    if fx:
        o[4] = 1
    if fy:
        o[5] = 1
    if groups:
        o[57] = list(groups)
    if fixed:          # deco que se mueve con el jugador: sin efectos de entrada ni desvanecido
        o[64] = 1
        o[67] = 1
    if extra:
        o.update(extra)
    if o[2] > LEVEL_END:
        raise ValueError(f"objeto fuera del nivel en x={o[2]}")
    return L.add_obj(o)


def rect(x0, y0, x1, y1, ch, **kw):
    return put(211, (x0 + x1) / 2, (y0 + y1) / 2, ch, sx=(x1 - x0) / 30, sy=(y1 - y0) / 30, **kw)


def seg(xa, ya, xb, yb, ch, thick=1.0, oid=1202, **kw):
    """Línea recta de (xa,ya) a (xb,yb). 1202 = línea de 3 de grosor, 468 = de 1.5."""
    length = math.hypot(xb - xa, yb - ya)
    ang = math.degrees(math.atan2(yb - ya, xb - xa))
    return put(oid, (xa + xb) / 2, (ya + yb) / 2, ch, sx=length / 30, sy=thick, rot=-ang, **kw)


GLOW_SIZE = {1888: 59.0, 1886: 40.0, 1887: 20.0}


def glow(x, y, w, h, ch, oid=1888, **kw):
    """Brillo radial de w x h unidades."""
    base = GLOW_SIZE[oid]
    return put(oid, x, y, ch, sx=w / base, sy=h / base, **kw)


def dot(x, y, d, ch, oid=1764, **kw):
    return put(oid, x, y, ch, sx=d / 8, sy=d / 8, **kw)


ARC_HALF = {1835: 15.0, 1836: 7.5}   # arcos de cuarto de anillo: centro del anillo en (+h, -h)


def arc(cx, cy, r, ang, ch, oid=1835, **kw):
    """Un cuarto de anillo de radio r con centro (cx,cy), girado ang grados (horario)."""
    h = ARC_HALF[oid]
    s = r / (2 * h)
    a = math.radians(ang)
    ox, oy = h * s, -h * s
    rx = ox * math.cos(a) + oy * math.sin(a)
    ry = -ox * math.sin(a) + oy * math.cos(a)
    return put(oid, cx - rx, cy - ry, ch, sx=s, sy=s, rot=ang, **kw)


def ring(cx, cy, r, ch, oid=1835, parts=(0, 1, 2, 3), rot0=0.0, **kw):
    """Anillo (o pedazos) hecho con cuartos de anillo."""
    return [arc(cx, cy, r, rot0 + 90 * i, ch, oid=oid, **kw) for i in parts]


def thin_ring(cx, cy, r, ch, n=24, gap_every=0, oid=1202, **kw):
    """Anillo delgado hecho con n segmentos de línea (gap_every: deja huecos cada tantos)."""
    out = []
    for i in range(n):
        if gap_every and i % gap_every == gap_every - 1:
            continue
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        out.append(seg(cx + r * math.cos(a0), cy + r * math.sin(a0), cx + r * math.cos(a1),
                       cy + r * math.sin(a1), ch, oid=oid, **kw))
    return out


# ============================== triggers ==============================
_bank = [0]


def _bank_pos():
    """Los triggers activados por spawn se guardan fuera de la vista (arriba, al inicio)."""
    i = _bank[0]
    _bank[0] += 1
    return 45 + 30 * (i % 40), 1515 + 30 * (i // 40)


_trig_y = {}


def _pos_y(x):
    """Triggers por posición: se apilan en y para que no se encimen en el editor."""
    key = round(x / 30)
    n = _trig_y.get(key, 0)
    _trig_y[key] = n + 1
    return 375 + 30 * n


def trig(oid, x=None, *, group=None, **props):
    if group is not None:
        tx, ty = _bank_pos()
        obj = {1: oid, 2: tx, 3: ty, 36: 1, 57: [group], 62: 1, 87: 1}
    else:
        x = round(min(x, LEVEL_END), 2)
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
    props = dict(k51=target, k71=center, k68=round(degrees, 2), k69=0, k70=0, k10=round(dur, 3),
                 k30=easing)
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


def pulse_hsv(target, hsv, fin, hold, fout, x=None, group=None):
    return trig(T_PULSE, x, group=group, k51=target, k45=fin, k46=hold, k47=fout, k48=1, k49=hsv)


def color(channel, rgb, dur, x):
    op, blend = STYLE[channel]
    props = dict(k23=channel, k7=rgb[0], k8=rgb[1], k9=rgb[2], k10=dur, k35=op)
    if blend:
        props["k17"] = 1
    return trig(T_COLOR, x, **props)


def shake(strength, dur, x, interval=0.0):
    props = dict(k75=strength, k10=dur)
    if interval:
        props["k84"] = interval
    return trig(T_SHAKE, x, **props)


def zoom(z, dur, x, easing=EASE_IN_OUT):
    return trig(T_ZOOM, x, k371=z, k10=dur, k30=easing, k85=2)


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


def text(x, y, s, ch, scale, layer=B1, z=0, groups=None, fixed=False):
    return put(914, x, y, ch, sx=scale, sy=scale, layer=layer, z=z, groups=groups, fixed=fixed,
               extra={31: b64_text(s)})


# ============================== orden de capas ==============================
# Dentro de una misma capa el juego dibuja lo que tiene blending DEBAJO de lo normal. Por eso
# las luces de cada plano van una capa más arriba que sus rellenos:
#   B5  cielo (brillos, estrellas, núcleo)          + rellenos de la ciudad lejana
#   B4  luces de la ciudad lejana                   + rellenos de las estructuras medias
#   B3  luces de las estructuras medias             + rellenos de las piezas cercanas
#   B2  luces de las piezas cercanas, partículas    + cara trasera 3D de los bloques
#   B1  brillos de bloques/picos, aristas 3D        + bloques y picos
#   T1  contornos neón de los bloques, detalles y cuadrícula del piso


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


DX3, DY3 = 7.0, 7.0   # profundidad del efecto 3D (arriba-derecha)


def style_blocks(g):
    """Bloques: relleno oscuro, cara trasera 3D, contorno neón grueso, contorno interior fino,
    brillo que sale de los bordes y un motivo por dentro que cambia por sección."""
    cells, nb, cls = clusters(g)
    n = 0
    inset = 5.0
    for cl in cls:
        k0 = (min(cells[c][0] for c in cl) - gp.BX0) / BEAT
        motif = (section_of(k0) // 16) % 4
        for xa, xb, y in runs_of(cl, cells):
            rect(xa - 15 + DX3, y - 15 + DY3, xb + 15 + DX3, y + 15 + DY3, C_DEEP, layer=B2, z=-6)
            n += 1
            # tira de luz a lo largo de filas largas de 1 de alto
            first = cells[_key(xa, y)]
            if xb - xa >= 60 and not nb(_key(*first), 0, 30) and not nb(_key(*first), 0, -30):
                seg(xa - 5, y, xb + 5, y, C_DET, oid=468, layer=T1, z=3)
                n += 1
        # tira de luz vertical en columnas altas
        cols = {}
        for c in cl:
            x, y = cells[c]
            cols.setdefault(round(x, 1), []).append(y)
        for cx, ys in cols.items():
            ys.sort()
            if len(ys) >= 3 and ys[-1] - ys[0] == 30 * (len(ys) - 1):
                seg(cx, ys[0] - 5, cx, ys[-1] + 5, C_DET, oid=468, layer=T1, z=3)
                n += 1
        for c in cl:
            x, y = cells[c]
            up, dn = nb(c, 0, 30), nb(c, 0, -30)
            lf, rt = nb(c, -30, 0), nb(c, 30, 0)
            # aristas de la cara trasera
            if not up:
                seg(x - 15 + DX3, y + 15 + DY3, x + 15 + DX3, y + 15 + DY3, C_BIN, oid=468, layer=B1, z=-4)
            if not rt:
                seg(x + 15 + DX3, y - 15 + DY3, x + 15 + DX3, y + 15 + DY3, C_BIN, oid=468, layer=B1, z=-4)
            if not up and not lf:
                seg(x - 15, y + 15, x - 15 + DX3, y + 15 + DY3, C_BIN, oid=468, layer=B1, z=-4)
            if not up and not rt:
                seg(x + 15, y + 15, x + 15 + DX3, y + 15 + DY3, C_BIN, oid=468, layer=B1, z=-4)
            if not dn and not rt:
                seg(x + 15, y - 15, x + 15 + DX3, y - 15 + DY3, C_BIN, oid=468, layer=B1, z=-4)
            # contorno exterior (encima de los bloques)
            if not up:
                seg(x - 15, y + 15, x + 15, y + 15, C_BLINE, layer=T1, z=5)
            if not dn:
                seg(x - 15, y - 15, x + 15, y - 15, C_BLINE, layer=T1, z=5)
            if not lf:
                seg(x - 15, y - 15, x - 15, y + 15, C_BLINE, layer=T1, z=5)
            if not rt:
                seg(x + 15, y - 15, x + 15, y + 15, C_BLINE, layer=T1, z=5)
            # contorno interior
            a = x - 15 + (inset if not lf else 0)
            b = x + 15 - (inset if not rt else 0)
            if not up:
                seg(a, y + 15 - inset, b, y + 15 - inset, C_BIN, oid=468, layer=T1, z=4)
            if not dn:
                seg(a, y - 15 + inset, b, y - 15 + inset, C_BIN, oid=468, layer=T1, z=4)
            a = y - 15 + (inset if not dn else 0)
            b = y + 15 - (inset if not up else 0)
            if not lf:
                seg(x - 15 + inset, a, x - 15 + inset, b, C_BIN, oid=468, layer=T1, z=4)
            if not rt:
                seg(x + 15 - inset, a, x + 15 - inset, b, C_BIN, oid=468, layer=T1, z=4)
            # brillo que sale del borde (debajo de los bloques)
            if not up:
                glow(x, y + 15, 58, 30, C_BGLOW, layer=B1, z=-2)
            if not dn:
                glow(x, y - 15, 58, 30, C_BGLOW, layer=B1, z=-2)
            if not lf and up and dn:
                glow(x - 15, y, 26, 40, C_BGLOW, layer=B1, z=-2)
            if not rt and up and dn:
                glow(x + 15, y, 26, 40, C_BGLOW, layer=B1, z=-2)
            n += 12
            # remaches en celdas interiores
            if up and dn and lf and rt:
                for ox, oy in ((-9, -9), (9, -9), (-9, 9), (9, 9)):
                    dot(x + ox, y + oy, 2.5, C_DET, layer=T1, z=3)
                n += 4
            # motivo por dentro
            if (up and dn and lf and rt) or (len(cl) >= 4 and (up or dn) and lf and rt):
                if motif == 0:
                    dot(x, y, 4, C_DET, layer=T1, z=3)
                elif motif == 1:
                    put(467, x, y, C_DET, sx=0.42, sy=0.42, rot=45, layer=T1, z=3)
                elif motif == 2:
                    put(917, x, y, C_DET, sx=0.6, sy=0.6, layer=T1, z=3)
                else:
                    seg(x - 7, y - 7, x + 7, y + 7, C_DET, oid=468, layer=T1, z=3)
                n += 1
    return n


def style_spikes(g):
    for it in g.items:
        if it["kind"] != "spike":
            continue
        dy = -4 if it.get("flip") else 4
        glow(it["x"], it["y"] + dy, 36, 36, C_SGLOW, oid=1886, layer=B1, z=-1)


def style_orbs(g):
    for it in g.items:
        if it["kind"] == "orb":
            glow(it["x"], it["y"], 74, 74, C_ORBGLOW, layer=B1, z=-3)
            ring(it["x"], it["y"], 27, C_ACC2, oid=1836, layer=B1, z=-2)
        elif it["kind"] == "pad":
            glow(it["x"], it["y"] + 6, 64, 28, C_ORBGLOW, layer=B1, z=-3)


def portal_gates(g):
    """Anillos que giran alrededor de cada portal de cambio de modo (la 'puerta' de la sección)."""
    stacks = {}
    for it in g.items:
        if it["kind"] == "portal" and it["id"] in gp.PORTAL_MODE:
            stacks.setdefault(round(it["x"], 1), []).append(it["y"])
    n = 0
    for x, ys in sorted(stacks.items()):
        cy = (min(ys) + max(ys)) / 2
        r = (max(ys) - min(ys)) / 2 + 55
        c = L.new_group()
        g1, g2 = L.new_group(), L.new_group()
        put(1764, x, cy, C_HIDE, sx=0.3, sy=0.3, layer=B2, z=-9, groups=[c])
        glow(x, cy, 1.8 * r, 1.8 * r, C_FARGLOW, layer=B2, z=-8)
        thin_ring(x, cy, r, C_ACC1, 28, gap_every=7, layer=B2, z=-7, groups=[g1])
        thin_ring(x, cy, r + 12, C_ACC2, 32, gap_every=4, layer=B2, z=-7, groups=[g2])
        for i in range(12):
            a = 2 * math.pi * i / 12
            dot(x + (r - 12) * math.cos(a), cy + (r - 12) * math.sin(a), 4, C_ACC2, layer=B2, z=-7,
                groups=[g2])
        kx = max(P0, x - 900)
        loop(4.0, lambda gg, g1=g1, g2=g2, c=c: (rotate(g1, c, 90, 4.0, group=gg),
                                                 rotate(g2, c, -90, 4.0, group=gg)), kick_x=kx)
        n += 20
    return n


# ============================== capas de fondo ==============================
G = {}


def sky_layer():
    """Capa fija a la pantalla (se amarra al jugador): brillo del horizonte, estrellas, el
    núcleo de anillos que gira, reflectores, brillo del piso y la cuadrícula del piso."""
    gs = G["sky"] = L.new_group()
    base = P0 - CAM_LEFT + OFF  # x del borde izquierdo de la pantalla al arrancar (+OFF)

    def sx(rel):
        return base + rel

    for rel in range(-200, 1150, 190):
        glow(sx(rel), 10, 420, 230, C_HORIZ, layer=B5, z=-30, groups=[gs], fixed=True)
    for rel in range(-200, 1150, 120):
        glow(sx(rel), 0, 200, 60, C_FARGLOW, layer=B5, z=-29, groups=[gs], fixed=True)
    tw = blinkers(3, lo=0.2, periods=(1.1, 1.7, 2.5))
    for i in range(70):
        rel = rng.uniform(-150, 1100)
        y = rng.uniform(150, 420)
        d = rng.choice((2.5, 3, 4, 5))
        put(1764, sx(rel), y, C_STAR, sx=d / 8, sy=d / 8, layer=B5, z=-28,
            groups=[gs, tw[i % 3]], fixed=True)
    # núcleo: anillos concéntricos que giran
    cx, cy = sx(560), 205
    G["core_c"] = L.new_group()
    put(1764, cx, cy, C_HIDE, sx=0.3, sy=0.3, layer=B5, z=-40, groups=[gs, G["core_c"]], fixed=True)
    G["core"] = [L.new_group() for _ in range(4)]
    glow(cx, cy, 300, 300, C_HORIZ, layer=B5, z=-27, groups=[gs], fixed=True)
    glow(cx, cy, 130, 130, C_RING2, layer=B5, z=-26, groups=[gs], fixed=True)
    ring(cx, cy, 125, C_RING, layer=B5, z=-24, groups=[gs, G["core"][0]], fixed=True)
    for i in range(36):
        a = 2 * math.pi * i / 36
        dot(cx + 92 * math.cos(a), cy + 92 * math.sin(a), 3.5 if i % 3 else 6, C_RING,
            layer=B5, z=-23, groups=[gs, G["core"][1]], fixed=True)
    ring(cx, cy, 70, C_RING2, oid=1836, parts=(0, 2), layer=B5, z=-23, groups=[gs, G["core"][2]],
         fixed=True)
    for i in range(16):
        a = 2 * math.pi * i / 16
        r0, r1 = 140, (150 if i % 2 else 160)
        seg(cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a),
            C_RING, oid=468, layer=B5, z=-23, groups=[gs, G["core"][3]], fixed=True)
    ring(cx, cy, 36, C_RING, oid=1836, rot0=45, layer=B5, z=-22, groups=[gs, G["core"][0]],
         fixed=True)
    glow(cx, cy, 46, 46, C_ACC1, oid=1886, layer=B5, z=-21, groups=[gs], fixed=True)
    # reflectores
    G["beam"] = [L.new_group(), L.new_group()]
    G["beam_c"] = [L.new_group(), L.new_group()]
    for side, (brel, tilt) in enumerate(((60, -18), (820, 18))):
        bx, by = sx(brel), -10
        length = 460
        mx = bx + (length / 2) * math.sin(math.radians(tilt))
        my = by + (length / 2) * math.cos(math.radians(tilt))
        put(1011, mx, my, C_BEAM, sx=1.6, sy=length / 30, rot=tilt + 180, layer=B5, z=-25,
            groups=[gs, G["beam"][side]], fixed=True)
        put(1764, bx, by, C_HIDE, sx=0.3, sy=0.3, layer=B5, z=-40, groups=[gs, G["beam_c"][side]],
            fixed=True)
    # brillo del piso
    for rel in range(-100, 1100, 150):
        glow(sx(rel), 0, 260, 50, C_BGLOW, layer=B2, z=-20, groups=[gs], fixed=True)
    # cuadrícula del piso: líneas horizontales fijas (las verticales van en el mundo)
    for y in (-5, -12, -22, -36, -56):
        seg(sx(-150), y, sx(1150), y, C_FLOOR, oid=468, thick=1.0, layer=T1, z=-10, groups=[gs],
            fixed=True)


def floor_grid():
    """Líneas verticales de la cuadrícula del piso, fijas al mundo (se ven pasar)."""
    x = 0.0
    n = 0
    while x < LEVEL_END:
        seg(x, -70, x, -1, C_FLOOR, oid=468, layer=T1, z=-10)
        x += 60
        n += 1
    return n


def sky_motion():
    gs = G["sky"]
    move(gs, -OFF, 0, 0, x=P0)
    move(gs, 0, 0, 100, x=P0, lock_x=True)
    c = G["core_c"]
    loop(8.0, lambda g: (rotate(G["core"][0], c, 90, 8.0, group=g),
                         rotate(G["core"][1], c, -60, 8.0, group=g),
                         rotate(G["core"][2], c, 180, 8.0, group=g),
                         rotate(G["core"][3], c, -30, 8.0, group=g)))
    pingpong(2.6,
             lambda g: (rotate(G["beam"][0], G["beam_c"][0], 36, 2.6, group=g, easing=SINE_IN_OUT),
                        rotate(G["beam"][1], G["beam_c"][1], -36, 2.6, group=g, easing=SINE_IN_OUT)),
             lambda g: (rotate(G["beam"][0], G["beam_c"][0], -36, 2.6, group=g, easing=SINE_IN_OUT),
                        rotate(G["beam"][1], G["beam_c"][1], 36, 2.6, group=g, easing=SINE_IN_OUT)))
    # en el clímax el núcleo da un "golpe" de giro en cada beat
    for k in range(176, 208):
        rotate(G["core"][0], c, 22.5, 0.25, x=X(k), easing=EASE_OUT)
        rotate(G["core"][2], c, -45, 0.25, x=X(k), easing=EASE_OUT)


def light_streaks():
    """Rayos de luz horizontales que pasan rápido (solo en secciones de nave)."""
    gs = G["sky"]
    base = P0 - CAM_LEFT + OFF
    G["streak"] = L.new_group()
    lanes = [L.new_group() for _ in range(3)]
    for i in range(18):
        lane = lanes[i % 3]
        rel = rng.uniform(0, 1400)
        y = rng.choice((40, 70, 100, 130, 160, 190, 220, 250))
        length = rng.choice((90, 140, 200))
        put(1754, base + rel, y, C_STREAK, sx=length / 30, sy=1.4, layer=B3, z=-2,
            groups=[gs, G["streak"], lane], fixed=True)
    alpha(G["streak"], 0, 0, x=P0)
    for i, lane in enumerate(lanes):
        dur = (0.55, 0.75, 0.95)[i]
        ga, gb = L.new_group(), L.new_group()
        move(lane, -1400, 0, dur, group=ga)
        spawn(gb, dur, group=ga)
        move(lane, 1400, 0, 0, group=gb)
        spawn(ga, 0.02, group=gb)
        spawn(ga, 0.1 * i, x=P0)
    for k0, k1, m in gp.SECTIONS:
        if m == "ship":
            alpha(G["streak"], 1, 0.4, x=X(k0) - 30)
            alpha(G["streak"], 0, 0.4, x=X(k1) - 30)


def far_layer():
    """Ciudad lejana: siluetas con ventanitas. Se mueve al 90% del jugador (se ve lejos)."""
    gf = G["far"] = L.new_group()
    mod = 0.9
    span = (LEVEL_END - P0) * (1 - mod) + 1500
    lights = blinkers(4, lo=0.25)
    x = P0 - CAM_LEFT - 150 + OFF
    end = x + span
    n = 0
    while x < end:
        w = rng.choice((45, 60, 75, 90, 105, 120))
        h = rng.choice((60, 75, 90, 110, 130, 150, 175))
        rect(x, -20, x + w, h, C_FAR, layer=B5, z=-12, groups=[gf], fixed=True)
        n += 1
        if rng.random() < 0.5:
            iw = w * rng.choice((0.4, 0.5, 0.6))
            ih = rng.choice((12, 18, 24))
            rect(x + (w - iw) / 2, h, x + (w + iw) / 2, h + ih, C_FAR, layer=B5, z=-12, groups=[gf],
                 fixed=True)
            h += ih
            n += 1
        if rng.random() < 0.45:
            ax = x + w * rng.uniform(0.3, 0.7)
            ah = rng.choice((20, 30, 40))
            seg(ax, h, ax, h + ah, C_FAR, oid=468, layer=B5, z=-12, groups=[gf], fixed=True)
            dot(ax, h + ah, 5, C_FARLIT, layer=B4, z=-14, groups=[gf, lights[n % 4]], fixed=True)
            n += 2
        cols = max(1, int((w - 14) // 13))
        rows = max(1, int((h - 40) // 16))
        for r in range(rows):
            if rng.random() < 0.45:
                continue
            for cidx in range(cols):
                if rng.random() < 0.55:
                    put(917, x + 10 + cidx * 13, 14 + r * 16, C_FARLIT, sx=0.55, sy=0.4, layer=B4,
                        z=-14, groups=[gf, lights[(r + cidx) % 4]], fixed=True)
                    n += 1
        x += w + rng.choice((0, 0, 8, 15, 25))
    return n


def mid_layer():
    """Estructuras a media distancia (se mueven al 65%): torres con contorno, luces, engranes."""
    gm = G["mid"] = L.new_group()
    mod = 0.65
    span = (LEVEL_END - P0) * (1 - mod) + 1500
    lights = blinkers(3, lo=0.1, periods=(0.7, 1.1, 1.6))
    x = P0 - CAM_LEFT + OFF
    end = x + span
    n = 0
    while x < end:
        kind = rng.random()
        w = rng.choice((60, 75, 90, 120))
        h = rng.choice((100, 130, 160, 190, 220))
        if kind < 0.75:
            rect(x, -20, x + w, h, C_MID, layer=B4, z=-8, groups=[gm], fixed=True)
            seg(x, -20, x, h, C_MIDLINE, oid=468, layer=B3, z=-12, groups=[gm], fixed=True)
            seg(x + w, -20, x + w, h, C_MIDLINE, oid=468, layer=B3, z=-12, groups=[gm], fixed=True)
            seg(x, h, x + w, h, C_MIDLINE, layer=B3, z=-12, groups=[gm], fixed=True)
            glow(x + w / 2, h, w * 1.6, 60, C_MIDGLOW, layer=B3, z=-13, groups=[gm], fixed=True)
            n += 5
            yy = 30
            while yy < h - 20:
                seg(x + 6, yy, x + w - 6, yy, C_MIDLINE, oid=468, layer=B3, z=-12, groups=[gm],
                    fixed=True)
                yy += rng.choice((50, 70, 90))
                n += 1
            if rng.random() < 0.3:
                for yy in range(20, int(h) - 10, 22):
                    dot(x + w / 2, yy, 4, C_ACC2, layer=B3, z=-11, groups=[gm, lights[(yy // 22) % 3]],
                        fixed=True)
                    n += 1
            if rng.random() < 0.5:
                seg(x + w / 2, h, x + w / 2, h + 40, C_MIDLINE, oid=468, layer=B3, z=-12, groups=[gm],
                    fixed=True)
                glow(x + w / 2, h + 40, 30, 30, C_ACC2, oid=1886, layer=B3, z=-11,
                     groups=[gm, lights[n % 3]], fixed=True)
                n += 2
        else:
            # engrane oscuro medio hundido (gira solo)
            s = rng.choice((1.8, 2.2, 2.6))
            put(rng.choice((86, 87)), x + w / 2, rng.choice((10, 25, 40)), C_MIDDARK, sx=s, sy=s,
                layer=B4, z=-9, groups=[gm], fixed=True)
            n += 1
        x += w + rng.choice((20, 40, 60, 90))
    return n


def layers_motion():
    for grp, mod in ((G["far"], 0.9), (G["mid"], 0.65)):
        move(grp, -OFF, 0, 0, x=P0)
        move(grp, 0, 0, 100, x=P0, lock_x=True, mod_x=mod)


# ============================== ecualizador y partículas ==============================
def equalizer():
    """Barras escondidas tras el piso que saltan con el beat (fijas a la pantalla)."""
    gs = G["sky"]
    G["eq"] = [L.new_group() for _ in range(4)]
    base = P0 - CAM_LEFT + OFF
    for i, rel in enumerate(range(-120, 1100, 24)):
        q = i % 8
        grp = G["eq"][q if q < 4 else 7 - q]
        put(211, base + rel, -46, C_EQ, sx=0.5, sy=3.0, layer=B3, z=-6, groups=[gs, grp], fixed=True)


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


def particles():
    gs = G["sky"]
    base = P0 - CAM_LEFT + OFF
    for i in range(4):
        grp = L.new_group()
        for _ in range(10):
            rel = rng.uniform(-100, 1050)
            y = rng.uniform(-10, 60)
            d = rng.choice((3, 4, 5))
            put(917, base + rel, y, C_PART, sx=d / 7.5, sy=d / 7.5, rot=45, layer=B2, z=-3,
                groups=[gs, grp], fixed=True)
        rise = 3.4
        ga, gb = L.new_group(), L.new_group()
        move(grp, 0, 300, rise, group=ga)
        alpha(grp, 0, rise, group=ga)
        spawn(gb, rise, group=ga)
        move(grp, 0, -300, 0, group=gb)
        alpha(grp, 1, 0, group=gb)
        spawn(ga, 0.05, group=gb)
        spawn(ga, 0.85 * i, x=P0)


# ============================== piezas cercanas por sección ==============================
def flying(k):
    return any(k0 <= k < k1 for k0, k1, m in gp.SECTIONS if m in ("ship", "ufo", "wave"))


def section_mode(k):
    for k0, k1, m in gp.SECTIONS:
        if k0 <= k < k1:
            return m
    return "cube"


def pillar(x, w, h, lights, y0=0.0):
    """Pilar cercano (detrás del gameplay): relleno, contorno, remate y luces."""
    rect(x - w / 2, y0, x + w / 2, y0 + h, C_NEAR, layer=B3, z=-4)
    seg(x - w / 2, y0, x - w / 2, y0 + h, C_NEARLINE, oid=468, layer=B2, z=-12)
    seg(x + w / 2, y0, x + w / 2, y0 + h, C_NEARLINE, oid=468, layer=B2, z=-12)
    seg(x - w / 2 - 6, y0 + h, x + w / 2 + 6, y0 + h, C_NEARLINE, layer=B2, z=-12)
    glow(x, y0 + h, w * 2.4, 54, C_LAMP, layer=B2, z=-13)
    yy, i = y0 + 25, 0
    while yy < y0 + h - 15:
        dot(x, yy, 4, C_ACC2, layer=B2, z=-11, groups=[lights[i % len(lights)]])
        yy += 25
        i += 1
    return 6 + i


def arch(x, r):
    """Arco de medio anillo sobre el piso, con brillo."""
    ring(x, 0, r, C_NEARLINE, parts=(0, 3), layer=B2, z=-12)
    ring(x, 0, r - 10, C_NEARLINE, oid=1836, parts=(0, 3), layer=B2, z=-12)
    glow(x, r - 5, 2.0 * r, 60, C_LAMP, layer=B2, z=-13)
    return 5


def neon_sign(x, y, word, flicker):
    """Letrero de neón: marco doble, texto, brillo y postes hasta el piso."""
    w = max(70.0, 21.0 * len(word) + 26)
    h = 46.0
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    rect(x0, y0, x1, y1, C_NEAR, layer=B3, z=-3)
    for a, b, c, d in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)):
        seg(a, b, c, d, C_SIGN, layer=B2, z=-10, groups=[flicker])
    for a, b, c, d in ((x0 + 5, y0 + 5, x1 - 5, y0 + 5), (x0 + 5, y1 - 5, x1 - 5, y1 - 5),
                       (x0 + 5, y0 + 5, x0 + 5, y1 - 5), (x1 - 5, y0 + 5, x1 - 5, y1 - 5)):
        seg(a, b, c, d, C_SIGN, oid=468, layer=B2, z=-10)
    text(x, y, word, C_SIGN, 0.75, layer=B2, z=-9, groups=[flicker])
    glow(x, y, w * 1.7, h * 2.6, C_LAMP, layer=B3, z=-14, groups=[flicker])
    for px in (x0 + 12, x1 - 12):
        seg(px, 0, px, y0, C_NEARLINE, oid=468, layer=B2, z=-12)
    return 14


def tech_squares(x, y, spin):
    put(467, x, y, C_NEARLINE, sx=1.3, sy=1.3, rot=45, layer=B2, z=-12, groups=[spin[0]])
    put(467, x, y, C_NEARLINE, sx=0.8, sy=0.8, layer=B2, z=-12, groups=[spin[1]])
    dot(x, y, 5, C_ACC2, layer=B2, z=-11)
    glow(x, y, 70, 70, C_LAMP, layer=B2, z=-13)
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
        put(460, x + i * 19, y, C_ACC1, sx=scale, sy=scale, layer=B2, z=-10, groups=[runners[i]])
    return 3


def spinners():
    """Dos grupos que giran sobre sí mismos (sin centro) en sentidos opuestos."""
    a, b = L.new_group(), L.new_group()
    loop(6.0, lambda g: (trig(T_ROTATE, group=g, k51=a, k68=90, k69=0, k10=6.0, k30=0),
                         trig(T_ROTATE, group=g, k51=b, k68=-90, k69=0, k10=6.0, k30=0)))
    return a, b


def truss(x0, x1, yb, lights, h=22.0):
    """Armadura de metal arriba de la pantalla: dos largueros, zigzag y lámparas colgando."""
    rect(x0, yb, x1, yb + h, C_NEAR, layer=B3, z=-6)
    seg(x0, yb, x1, yb, C_NEARLINE, layer=B2, z=-12)
    seg(x0, yb + h, x1, yb + h, C_NEARLINE, layer=B2, z=-12)
    n = 3
    x, upw = x0, True
    while x + h <= x1 + 0.1:
        seg(x, yb if upw else yb + h, x + h, yb + h if upw else yb, C_NEARLINE, oid=468, layer=B2, z=-12)
        x += h
        upw = not upw
        n += 1
    lx = x0 + 40
    i = 0
    while lx < x1 - 30:
        drop = (18, 30, 24)[i % 3]
        seg(lx, yb, lx, yb - drop, C_NEARLINE, oid=468, layer=B2, z=-12)
        put(211, lx, yb - drop - 3, C_NEAR, sx=0.35, sy=0.2, layer=B3, z=-5)
        glow(lx, yb - drop - 8, 60, 46, C_LAMP, layer=B2, z=-13, groups=[lights[i % len(lights)]])
        dot(lx, yb - drop - 6, 4, C_LAMP, layer=B2, z=-11)
        lx += rng.choice((90, 120, 150))
        i += 1
        n += 4
    return n


def trusses(g):
    lights = blinkers(2, lo=0.45, periods=(1.9, 2.7))
    n = 0
    for k0, k1, m in gp.SECTIONS:
        if m != "cube":
            continue
        x = X(k0) + (420 if k0 == 0 else 120)
        while x < X(k1) - 200 and x < LEVEL_END - 300:
            length = rng.choice((330, 420, 510))
            x1 = min(x + length, X(k1) - 60, LEVEL_END - 60)
            if x1 - x > 150:
                n += truss(x, x1, 238, lights)
            x = x1 + rng.choice((120, 180, 240))
    return n


def floor_lights():
    """Luces sobre el piso que se encienden en cadena con cada beat."""
    period = BEAT / SPEED
    gs = [L.new_group() for _ in range(4)]

    def build(g):
        for i, grp in enumerate(gs):
            sub = L.new_group()
            alpha(grp, 1, 0.03, group=sub)
            alpha(grp, 0.2, period * 2.5, group=sub)
            spawn(sub, period * i, group=g)
    loop(period * 4, build)
    x, i, n = 15.0, 0, 0
    while x < LEVEL_END - 20:
        dot(x, -7, 5, C_LAMP, layer=T1, z=-8, groups=[gs[i % 4]])
        glow(x, -6, 40, 14, C_FLOOR, oid=1886, layer=T1, z=-9, groups=[gs[i % 4]])
        x += 30
        i += 1
        n += 2
    return n


def lightning():
    """Relámpagos en el cielo durante la sección de ola: destellan con el beat."""
    gs = G["sky"]
    base = P0 - CAM_LEFT + OFF
    bolts = []
    for rel0, y0 in ((180, 300), (430, 320), (640, 290)):
        grp = L.new_group()
        x, y = base + rel0, y0
        pts = [(x, y)]
        while y > 120:
            x += rng.choice((-22, -14, 14, 22))
            y -= rng.choice((24, 30, 36))
            pts.append((x, y))
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            seg(xa, ya, xb, yb, C_ACC2, layer=B5, z=-20, groups=[gs, grp], fixed=True)
            seg(xa, ya, xb, yb, C_STREAK, oid=468, layer=B5, z=-19, groups=[gs, grp], fixed=True)
        mx = sum(p[0] for p in pts) / len(pts)
        glow(mx, 210, 160, 260, C_ACC2, layer=B5, z=-21, groups=[gs, grp], fixed=True)
        alpha(grp, 0, 0, x=P0)
        bolts.append(grp)
    for i, k in enumerate(range(113, 128, 2)):
        grp = bolts[i % 3]
        alpha(grp, 1, 0.02, x=X(k))
        alpha(grp, 0, 0.35, x=X(k) + 12)
    return len(bolts)


def pipes():
    """Secciones de bola: tubos encima del techo con luces que corren por dentro."""
    n = 0
    for k0, k1, ceil_cell in ((80, 96, 5), (208, 224, 4)):
        top = 15 + 30 * ceil_cell + 15
        x0, x1 = X(k0) + 45, X(k1) - 75
        for j, y in enumerate((top + 26, top + 62)):
            rect(x0, y - 7, x1, y + 7, C_NEAR, layer=B3, z=-5)
            seg(x0, y + 7, x1, y + 7, C_NEARLINE, oid=468, layer=B2, z=-12)
            seg(x0, y - 7, x1, y - 7, C_NEARLINE, oid=468, layer=B2, z=-12)
            n += 3
            jx = x0 + 60
            while jx < x1 - 20:
                rect(jx - 8, y - 11, jx + 8, y + 11, C_NEAR, layer=B3, z=-4)
                for a, b, c, d in ((jx - 8, y - 11, jx - 8, y + 11), (jx + 8, y - 11, jx + 8, y + 11)):
                    seg(a, b, c, d, C_NEARLINE, oid=468, layer=B2, z=-11)
                jx += 150
                n += 3
            flow = L.new_group()
            fx = x0 + 20
            while fx < x1 - 20:
                dot(fx, y, 5, C_ACC2, layer=B2, z=-10, groups=[flow])
                glow(fx, y, 26, 14, C_LAMP, oid=1886, layer=B2, z=-12, groups=[flow])
                fx += 60
                n += 2
            dur = 0.45 if j == 0 else 0.6
            sign = 1 if j == 0 else -1
            ga, gb = L.new_group(), L.new_group()
            move(flow, 60 * sign, 0, dur, group=ga)
            spawn(gb, dur, group=ga)
            move(flow, -60 * sign, 0, 0, group=gb)
            spawn(ga, 0.01, group=gb)
            spawn(ga, 0, x=X(k0) - 300)
    return n


WORDS = ["NEON", "DRIVE", "TURBO", "BASS", "HYPER", "NIGHT", "MAX", "GO", "BEAT", "FLOW"]


def near_set_pieces(g):
    """Decoración cercana a lo largo del nivel (detrás del gameplay), distinta según la sección."""
    import bisect
    lights = blinkers(3, lo=0.2, periods=(0.6, 0.95, 1.4))
    flick = blinkers(2, lo=0.55, periods=(0.13, 0.21))
    runners = chevron_runners()
    spin = spinners()
    occupied = sorted(it["x"] for it in g.items
                      if it["kind"] in ("block", "spike", "orb", "pad", "portal"))

    def free(x, margin):
        i = bisect.bisect_left(occupied, x - margin)
        return i >= len(occupied) or occupied[i] > x + margin

    n = 0
    x = 760.0
    words = list(WORDS)
    while x < LEVEL_END - 250:
        k = (x - gp.BX0) / BEAT
        if flying(k):
            if free(x, 35):
                n += tech_squares(x, rng.choice((70, 130, 190, 240)), spin)
            x += rng.uniform(130, 210)
            continue
        r = rng.random()
        if r < 0.32 and free(x, 45):
            n += pillar(x, rng.choice((24, 30, 36)), rng.choice((90, 120, 150, 180)), lights)
            x += rng.uniform(150, 230)
        elif r < 0.5 and free(x, 80):
            n += arch(x, rng.choice((60, 75, 90)))
            x += rng.uniform(190, 260)
        elif r < 0.68 and section_mode(k) == "cube":
            word = words.pop(0)
            words.append(word)
            n += neon_sign(x, rng.choice((175, 190, 205)), word, flick[n % 2])
            x += rng.uniform(260, 360)
        elif r < 0.85:
            n += chevrons(x, rng.choice((180, 230)), runners)
            x += rng.uniform(170, 260)
        else:
            n += tech_squares(x, rng.choice((180, 220)), spin)
            x += rng.uniform(150, 230)
    return n


# ============================== textos ==============================
def texts():
    G["title"] = L.new_group()
    glow(300, 175, 360, 120, C_LAMP, layer=B2, z=-5, groups=[G["title"]])
    text(300, 210, "NEON", C_TEXT, 1.9, layer=B1, groups=[G["title"]])
    text(300, 155, "OVERDRIVE", C_ACC1, 1.15, layer=B1, groups=[G["title"]])
    text(300, 118, "V2", C_ACC2, 0.9, layer=B1, groups=[G["title"]])
    for y in (95, 245):
        seg(150, y, 450, y, C_ACC1, layer=B1, z=-1, groups=[G["title"]])
    pingpong(1.4,
             lambda g: move(G["title"], 0, 8, 1.4, group=g, easing=SINE_IN_OUT),
             lambda g: move(G["title"], 0, -8, 1.4, group=g, easing=SINE_IN_OUT))
    glow(X(236), 170, 240, 130, C_LAMP, layer=B2, z=-5)
    text(X(236), 165, "GG", C_TEXT, 2.4, layer=B1)


# ============================== color por sección y ritmo ==============================
def setup_channels():
    first = PALETTES[0]
    for ch, (op, blend) in STYLE.items():
        L.set_channel(ch, first.get(ch, WHITE), op, blend)


def section_colors():
    current = dict(PALETTES[0])
    for k, pal in sorted(PALETTES.items()):
        if k == 0:
            continue
        x = X(k) - 20
        for ch, rgb in pal.items():
            if current.get(ch) != rgb:
                color(ch, rgb, 0.45, x)
                current[ch] = rgb


def beat_effects(eq_up):
    climax = range(176, 208)
    for k in range(0, 238):
        x = X(k)
        spawn(eq_up[4] if (k % 8 == 0 or (k in climax and k % 2 == 0)) else eq_up[k % 4], x=x)
        pulse(C_BLINE, WHITE, 0, 0.04, 0.28, x=x)
        pulse(C_RING, WHITE, 0, 0.04, 0.3, x=x)
        if k % 2 == 0:
            pulse_hsv(C_BGLOW, "0a1a1.6a0a0", 0, 0.05, 0.35, x=x)
            pulse_hsv(C_SGLOW, "0a1a1.6a0a0", 0, 0.05, 0.35, x=x)
            pulse_hsv(C_FLOOR, "0a1a1.8a0a0", 0, 0.05, 0.35, x=x)
        if k % 4 == 0:
            pulse_hsv(C_HORIZ, "0a1a1.8a0a0", 0, 0.06, 0.6, x=x)
            pulse_hsv(C_MIDGLOW, "0a1a1.8a0a0", 0, 0.06, 0.6, x=x)
            pulse_hsv(C_LAMP, "0a1a1.6a0a0", 0, 0.06, 0.6, x=x)
        if k in climax:
            pulse_hsv(BG, "0a1a1.6a0a0", 0, 0.03, 0.25, x=x)
            if k % 2 == 0:
                shake(1.4, 0.12, x=x)
        elif k % 8 == 0 and k > 0:
            pulse_hsv(BG, "0a1a1.8a0a0", 0, 0.03, 0.45, x=x)


def climax_and_finale():
    """Clímax: reflectores más intensos. Final: estallidos de luz con el ritmo."""
    trig(T_COLOR, X(176) - 20, k23=C_BEAM, k7=255, k8=255, k9=255, k10=0.5, k35=0.38, k17=1)
    pal = PALETTES[208]
    trig(T_COLOR, X(208) - 20, k23=C_BEAM, k7=pal[C_BEAM][0], k8=pal[C_BEAM][1], k9=pal[C_BEAM][2],
         k10=0.5, k35=STYLE[C_BEAM][0], k17=1)
    bursts = []
    spots = [(X(231.5), 230), (X(233), 190), (X(234.5), 245), (X(235.5), 205), (X(237), 235)]
    for i, (bx, by) in enumerate(spots):
        grp = L.new_group()
        ch = C_ACC1 if i % 2 == 0 else C_ACC2
        glow(bx, by, 120, 120, ch, layer=B2, z=-6, groups=[grp])
        for j in range(12):
            a = 2 * math.pi * j / 12
            r0, r1 = 14, 44 if j % 2 else 58
            seg(bx + r0 * math.cos(a), by + r0 * math.sin(a), bx + r1 * math.cos(a),
                by + r1 * math.sin(a), ch, oid=468, layer=B2, z=-5, groups=[grp])
        for j in range(8):
            a = 2 * math.pi * (j + 0.5) / 8
            dot(bx + 66 * math.cos(a), by + 66 * math.sin(a), 4, C_TEXT, layer=B2, z=-5, groups=[grp])
        alpha(grp, 0, 0, x=P0)
        bursts.append(grp)
    for i, k in enumerate(range(228, 238)):
        grp = bursts[i % len(bursts)]
        alpha(grp, 1, 0.04, x=X(k))
        alpha(grp, 0, 0.9, x=X(k) + 15)


def camera_and_flashes():
    zooms = {32: 0.9, 64: 1.0, 80: 0.95, 96: 1.0, 112: 0.9, 128: 0.9, 144: 0.9, 160: 0.88,
             208: 0.95, 224: 1.0}
    for k, z in zooms.items():
        zoom(z, 0.8, X(k) - 30)
    zoom(1.1, 4 * BEAT / SPEED, X(172), easing=EASE_IN)
    zoom(1.0, 0.35, X(176), easing=EASE_OUT)
    for k0, k1, mode in gp.SECTIONS[1:]:
        pulse(BG, mix(PALETTES[section_of(k0)][LINE], WHITE, 0.5), 0, 0.04, 0.35, x=X(k0) - 10)
        shake(2.0, 0.25, x=X(k0) - 10)
    shake(3.5, 0.45, x=X(176))


def build():
    setup_channels()
    g = gp.build()
    place_gameplay(g)
    stats = {}
    stats["bloques"] = style_blocks(g)
    style_spikes(g)
    style_orbs(g)
    stats["puertas"] = portal_gates(g)
    sky_layer()
    sky_motion()
    light_streaks()
    stats["piso"] = floor_grid()
    stats["ciudad_lejana"] = far_layer()
    stats["estructuras_medias"] = mid_layer()
    layers_motion()
    equalizer()
    eq_up = eq_banks()
    particles()
    stats["piezas_cercanas"] = near_set_pieces(g)
    stats["armaduras"] = trusses(g)
    stats["luces_piso"] = floor_lights()
    stats["tubos"] = pipes()
    lightning()
    texts()
    section_colors()
    climax_and_finale()
    beat_effects(eq_up)
    camera_and_flashes()
    return g, stats


def check_collisions(g):
    """Lo único que puede chocar con el jugador debe ser el gameplay (bloques y picos).

    Las líneas 467/468/1202 y el cuadro 1 son sólidos en el juego: si se usan como
    deco sin la opción Passable, el cubo se estrella contra ellas."""
    want = {(1 if it["kind"] == "block" else 8, round(it["x"], 2), round(it["y"], 2))
            for it in g.items if it["kind"] in ("block", "spike")}
    got = [(o[1], o[2], o[3]) for o in L.objects
           if o.get(1) in COLLIDING_IDS and not o.get(PASSABLE)]
    extra = [t for t in got if t not in want]
    if extra or len(got) != len(want):
        raise SystemExit(f"deco que choca con el jugador: {len(extra)} objetos, p. ej. {extra[:5]}")


def main():
    g, stats = build()
    check_collisions(g)
    OUT.write_text(L.to_gmd(), encoding="utf-8")
    ntrig = sum(1 for o in L.objects if o.get(36) == 1)
    print(f"objetos: {len(L.objects)}  (triggers: {ntrig}, gameplay: {len(g.items)}, "
          f"grupos: {L.next_group - 1})  {stats}")
    print(f"escrito: {OUT}  ({OUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
