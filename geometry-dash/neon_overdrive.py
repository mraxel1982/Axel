"""NEON OVERDRIVE: nivel de Geometry Dash generado por código.

Corre:  python3 neon_overdrive.py      -> escribe NEON_OVERDRIVE.gmd (para importar con GDShare)

Qué tiene:
- Gameplay (gameplay.py) sincronizado a Electroman Adventures (canción oficial, no se descarga).
- Un "escenario" que viaja con el jugador: sol synthwave, anillos que giran, reflectores que se
  mueven, estrellas que parpadean, partículas que suben y un ecualizador que rebota en cada beat.
- Ciudad neón con ventanas que parpadean a lo largo de todo el nivel.
- Brillos neón detrás de bloques y picos, engranes y cuadros que giran solos.
- Paleta de colores distinta en cada sección, pulsos de color con el ritmo, zoom, temblor y
  giro de cámara en el clímax.

Principio de seguridad: el gameplay nunca se mueve con triggers. Si algún trigger de decoración
no hiciera lo esperado, el nivel sigue siendo jugable igual.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import gameplay as gp
from gameplay import X, BEAT
from gdlevel import (Level, b64_text, B4, B3, B2, B1, T1, BG, GROUND, GROUND2, LINE, OBJ,
                     O_SQUARE, O_TEXT, T_COLOR, T_MOVE, T_PULSE, T_ALPHA, T_SPAWN, T_ROTATE,
                     T_SHAKE, T_ZOOM, T_CAM_ROTATE, EASE_NONE, EASE_IN_OUT, EASE_IN, EASE_OUT,
                     SINE_IN_OUT, BOUNCE_OUT)

OUT = Path(__file__).with_name("NEON_OVERDRIVE.gmd")
rng = random.Random(2026)

L = Level(
    name="NEON OVERDRIVE",
    description="Nivel neon synthwave hecho desde cero. Cancion: Electroman Adventures.",
    official_song=12,  # Electroman Adventures
)

# ============================== canales de color ==============================
CH_BLOCK, CH_SPIKE, CH_GLOW, CH_SPIKEGLOW = 10, 11, 12, 13
CH_TFILL, CH_TEDGE = 14, 15
CH_W = (16, 17, 18)
CH_SUN = (19, 20, 21, 22)
CH_SUNGLOW, CH_HORIZON = 23, 24
CH_EQ, CH_RING, CH_STAR, CH_BEAM, CH_PART = 25, 26, 27, 28, 29
CH_TITLE, CH_GEAR, CH_HIDDEN, CH_TEXT = 30, 31, 32, 33

# canal -> (opacidad, blending). La opacidad y el blending no cambian; el color sí por sección.
STYLE = {
    BG: (1, False), GROUND: (1, False), GROUND2: (1, False), LINE: (1, True), OBJ: (1, False),
    CH_BLOCK: (1, False), CH_SPIKE: (1, False), CH_GLOW: (0.33, True), CH_SPIKEGLOW: (0.42, True),
    CH_TFILL: (1, False), CH_TEDGE: (0.3, True),
    CH_W[0]: (0.75, True), CH_W[1]: (0.75, True), CH_W[2]: (0.75, True),
    CH_SUN[0]: (1, False), CH_SUN[1]: (1, False), CH_SUN[2]: (1, False), CH_SUN[3]: (1, False),
    CH_SUNGLOW: (0.13, True), CH_HORIZON: (0.09, True),
    CH_EQ: (0.6, True), CH_RING: (0.85, True), CH_STAR: (0.9, True), CH_BEAM: (0.17, True),
    CH_PART: (0.85, True), CH_TITLE: (1, False), CH_GEAR: (0.45, True), CH_HIDDEN: (0, False),
    CH_TEXT: (0.95, True),
}

INTRO = {
    BG: (10, 0, 30), GROUND: (22, 0, 52), GROUND2: (45, 0, 95), LINE: (0, 255, 255), OBJ: (255, 255, 255),
    CH_BLOCK: (0, 230, 255), CH_SPIKE: (255, 40, 200), CH_GLOW: (0, 200, 255), CH_SPIKEGLOW: (255, 40, 200),
    CH_TEDGE: (140, 40, 255), CH_W[0]: (255, 200, 60), CH_W[1]: (0, 255, 255), CH_W[2]: (255, 60, 200),
    CH_SUN[0]: (255, 236, 90), CH_SUN[1]: (255, 160, 60), CH_SUN[2]: (255, 80, 110), CH_SUN[3]: (225, 30, 170),
    CH_SUNGLOW: (255, 80, 180), CH_HORIZON: (255, 40, 160), CH_EQ: (0, 255, 210), CH_RING: (255, 60, 220),
    CH_STAR: (255, 255, 255), CH_BEAM: (80, 200, 255), CH_PART: (255, 120, 255), CH_TITLE: (255, 255, 255),
    CH_GEAR: (140, 60, 255), CH_HIDDEN: (0, 0, 0), CH_TEXT: (255, 255, 255),
}


def pal(bg, ground, ground2, line, block, spike, glow, tedge, eq, ring, beam, part, gear, horizon, sun=None):
    d = {BG: bg, GROUND: ground, GROUND2: ground2, LINE: line, CH_BLOCK: block, CH_SPIKE: spike,
         CH_GLOW: glow, CH_SPIKEGLOW: spike, CH_TEDGE: tedge, CH_EQ: eq, CH_RING: ring, CH_BEAM: beam,
         CH_PART: part, CH_GEAR: gear, CH_HORIZON: horizon}
    if sun:
        for ch, rgb in zip(CH_SUN, sun):
            d[ch] = rgb
    return d


# Paletas por sección (beat donde empieza -> colores que cambian)
PALETTES = {
    32: pal((28, 0, 34), (50, 0, 60), (90, 0, 110), (255, 40, 220), (255, 40, 220), (0, 255, 255),
            (255, 0, 200), (255, 0, 160), (255, 40, 200), (0, 255, 255), (255, 80, 220), (0, 255, 255),
            (255, 0, 180), (255, 0, 120)),
    64: pal((30, 8, 20), (60, 15, 30), (110, 30, 40), (255, 160, 0), (255, 170, 30), (0, 255, 190),
            (255, 120, 0), (255, 120, 40), (255, 190, 0), (0, 255, 190), (255, 170, 60), (255, 220, 120),
            (255, 120, 0), (255, 90, 0)),
    80: pal((4, 22, 10), (8, 44, 18), (20, 80, 30), (160, 255, 0), (160, 255, 0), (255, 0, 140),
            (120, 255, 0), (100, 255, 60), (160, 255, 0), (255, 0, 140), (150, 255, 80), (200, 255, 120),
            (100, 255, 0), (60, 255, 0)),
    96: pal((14, 0, 44), (30, 0, 80), (60, 0, 140), (150, 100, 255), (160, 110, 255), (0, 255, 255),
            (130, 80, 255), (150, 80, 255), (0, 240, 255), (180, 120, 255), (120, 140, 255), (180, 140, 255),
            (160, 80, 255), (140, 0, 255)),
    112: pal((0, 8, 40), (0, 16, 80), (0, 40, 140), (0, 170, 255), (0, 190, 255), (255, 240, 0),
             (0, 140, 255), (0, 150, 255), (0, 170, 255), (255, 240, 0), (0, 200, 255), (120, 220, 255),
             (0, 120, 255), (0, 120, 255)),
    128: pal((36, 0, 8), (70, 0, 14), (130, 0, 24), (255, 40, 70), (255, 50, 70), (255, 255, 255),
             (255, 0, 40), (255, 30, 60), (255, 40, 70), (255, 200, 0), (255, 60, 60), (255, 180, 120),
             (255, 0, 50), (255, 0, 40)),
    144: pal((30, 16, 0), (60, 32, 0), (110, 60, 0), (255, 205, 0), (255, 210, 0), (0, 200, 255),
             (255, 160, 0), (255, 180, 0), (255, 210, 0), (0, 200, 255), (255, 220, 80), (255, 240, 160),
             (255, 170, 0), (255, 140, 0)),
    160: pal((6, 0, 14), (14, 0, 30), (30, 0, 60), (255, 255, 255), (220, 220, 255), (255, 0, 110),
             (160, 160, 255), (200, 200, 255), (255, 255, 255), (255, 0, 110), (220, 220, 255),
             (255, 255, 255), (180, 180, 255), (120, 120, 255)),
    176: pal((40, 0, 58), (70, 0, 100), (140, 0, 180), (255, 225, 0), (255, 230, 0), (255, 255, 255),
             (255, 0, 220), (255, 0, 220), (255, 0, 220), (255, 230, 0), (255, 0, 220), (255, 230, 0),
             (255, 0, 220), (255, 0, 200),
             sun=((255, 250, 140), (255, 190, 70), (255, 100, 120), (255, 40, 190))),
    208: pal((0, 26, 34), (0, 50, 64), (0, 90, 110), (0, 255, 180), (0, 255, 180), (255, 90, 0),
             (0, 255, 160), (0, 255, 190), (0, 255, 180), (255, 90, 0), (0, 255, 200), (160, 255, 230),
             (0, 255, 170), (0, 255, 160)),
    224: pal((64, 20, 76), (96, 30, 100), (150, 60, 150), (255, 190, 230), (255, 190, 230), (255, 255, 255),
             (255, 140, 210), (255, 170, 220), (255, 160, 210), (255, 230, 160), (255, 200, 230),
             (255, 240, 200), (255, 150, 210), (255, 180, 120),
             sun=((255, 250, 210), (255, 220, 150), (255, 170, 140), (255, 120, 170))),
}


def tower_fill(bg):
    return tuple(int(c * 0.5) for c in bg)


def setup_channels():
    for ch, (op, blend) in STYLE.items():
        rgb = INTRO.get(ch, (255, 255, 255))
        if ch == CH_TFILL:
            rgb = tower_fill(INTRO[BG])
        start_op = 0 if ch == CH_TITLE else op   # el título aparece con un fade al inicio
        L.set_channel(ch, rgb, start_op, blend)


# ============================== ayudantes de objetos ==============================
def deco(x, y, ch, sx=1.0, sy=1.0, rot=0.0, layer=B2, z=0, groups=None, oid=O_SQUARE, ch2=None):
    props = {21: ch, 22: ch if ch2 is None else ch2, 24: layer, 25: z}
    if abs(sx - 1) > 1e-6 or abs(sy - 1) > 1e-6:
        props[128] = round(sx, 3)
        props[129] = round(sy, 3)
    if rot:
        props[6] = round(rot, 2)
    if groups:
        props[57] = list(groups)
    obj = {1: oid, 2: round(x, 2), 3: round(y, 2)}
    obj.update(props)
    return L.add_obj(obj)


def rect(x0, y0, x1, y1, ch, layer=B2, z=0, groups=None):
    """Rectángulo sólido de decoración (cuadro 211 escalado). x0,y0 = esquina inferior izquierda."""
    w, h = x1 - x0, y1 - y0
    return deco((x0 + x1) / 2, (y0 + y1) / 2, ch, w / 30, h / 30, layer=layer, z=z, groups=groups)


def text(x, y, msg, ch, scale=1.0, layer=T1, z=5, groups=None):
    obj = {1: O_TEXT, 2: round(x, 2), 3: round(y, 2), 31: b64_text(msg), 21: ch, 22: ch,
           24: layer, 25: z, 128: scale, 129: scale}
    if groups:
        obj[57] = list(groups)
    return L.add_obj(obj)


# ============================== ayudantes de triggers ==============================
_stack: dict[float, int] = {}


def _pos_y(x):
    n = _stack.get(x, 0)
    _stack[x] = n + 1
    return 345 + 30 * n


_bank_n = [0]


def _bank_pos():
    i = _bank_n[0]
    _bank_n[0] += 1
    return 45 + 30 * (i % 20), 1515 + 30 * (i // 20)


def trig(oid, x=None, *, group=None, **props):
    """Trigger por posición (x) o, si se da group, trigger del banco activado por spawn."""
    if group is not None:
        tx, ty = _bank_pos()
        obj = {1: oid, 2: tx, 3: ty, 36: 1, 57: [group], 62: 1, 87: 1}
    else:
        x = round(x, 2)
        obj = {1: oid, 2: x, 3: _pos_y(x), 36: 1}
    for k, v in props.items():
        obj[int(k[1:])] = v
    return L.add_obj(obj)


def move(target, dx, dy, dur, x=None, group=None, easing=EASE_NONE, lock_x=False):
    props = dict(k51=target, k28=round(dx, 2), k29=round(dy, 2), k10=round(dur, 3), k30=easing)
    if easing:
        props["k85"] = 2
    if lock_x:
        props["k58"] = 1
    return trig(T_MOVE, x, group=group, **props)


def rotate(target, center, degrees, dur, x=None, group=None, easing=EASE_NONE):
    props = dict(k51=target, k71=center, k68=degrees, k69=0, k70=0, k10=round(dur, 3), k30=easing)
    if easing:
        props["k85"] = 2
    return trig(T_ROTATE, x, group=group, **props)


def alpha(target, opacity, dur, x=None, group=None):
    return trig(T_ALPHA, x, group=group, k51=target, k35=opacity, k10=round(dur, 3))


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


def cam_rotate(deg, dur, x, easing=EASE_IN_OUT):
    return trig(T_CAM_ROTATE, x, k68=deg, k10=dur, k30=easing, k85=2)


def loop(period, build, kick_x=15, kick_delay=0.0):
    """Crea un ciclo infinito: build(grupo) agrega los triggers del ciclo; un spawn al final
    vuelve a lanzar el mismo grupo cada `period` segundos."""
    g = L.new_group()
    build(g)
    spawn(g, period, group=g)
    spawn(g, kick_delay, x=kick_x)
    return g


def pingpong(period, build_a, build_b, kick_x=15, kick_delay=0.0):
    """Dos fases que se alternan: A dura period, luego B dura period, y se repite."""
    ga, gb = L.new_group(), L.new_group()
    build_a(ga)
    spawn(gb, period, group=ga)
    build_b(gb)
    spawn(ga, period, group=gb)
    spawn(ga, kick_delay, x=kick_x)
    return ga, gb


# ============================== gameplay ==============================
def place_gameplay(g):
    for it in g.items:
        if it["kind"] == "block":
            L.add_obj({1: 1, 2: it["x"], 3: it["y"], 21: CH_BLOCK, 22: CH_BLOCK})
        elif it["kind"] == "spike":
            obj = {1: 8, 2: it["x"], 3: it["y"], 21: CH_SPIKE, 22: CH_SPIKE}
            if it.get("flip"):
                obj[5] = 1
            L.add_obj(obj)
        else:
            L.add_obj({1: it["id"], 2: it["x"], 3: it["y"]})


def gameplay_glow(g):
    """Brillo neón detrás de los bloques (rectángulos fusionados) y de cada pico."""
    cells = {(round(it["x"], 1), round(it["y"])) for it in g.items if it["kind"] == "block"}
    # columnas: segmentos verticales contiguos
    by_x: dict[float, list[int]] = {}
    for x, y in cells:
        by_x.setdefault(x, []).append(y)
    segs = []
    for x, ys in by_x.items():
        ys.sort()
        start = prev = ys[0]
        for y in ys[1:] + [None]:
            if y is not None and y - prev <= 30.5:
                prev = y
                continue
            segs.append((x, start, prev))
            if y is not None:
                start = prev = y
    # fusionar columnas vecinas con el mismo rango vertical
    segs.sort(key=lambda s: (s[1], s[2], s[0]))
    rects = []
    for x, y0, y1 in segs:
        if rects and rects[-1][1] == y0 and rects[-1][2] == y1 and x - rects[-1][4] <= 30.5:
            rects[-1][4] = x
        else:
            rects.append([x, y0, y1, x, x])
    pad = 5
    for _, y0, y1, xa, xb in rects:
        rect(xa - 15 - pad, y0 - 15 - pad, xb + 15 + pad, y1 + 15 + pad, CH_GLOW, layer=B2, z=-4)
    for it in g.items:
        if it["kind"] == "spike":
            dy = -3 if it.get("flip") else 3
            deco(it["x"], it["y"] + dy, CH_SPIKEGLOW, 0.75, 0.75, rot=45, layer=B2, z=-3)
    return len(rects)


# ============================== escenario que sigue al jugador ==============================
SCENE_OFF = 330          # el escenario se coloca a la derecha y se recorre al inicio
SUN_REL, SUN_Y, SUN_R = 250, 70, 130
G = {}


def build_scene():
    gs = G["scene"] = L.new_group()
    G["sun"] = L.new_group()
    G["sunc"] = L.new_group()
    G["ring1"], G["ring2"] = L.new_group(), L.new_group()
    G["eq"] = [L.new_group() for _ in range(4)]
    G["part"] = [L.new_group() for _ in range(4)]
    G["star"] = [L.new_group() for _ in range(3)]
    G["beam"] = [L.new_group(), L.new_group()]
    G["beamc"] = [L.new_group(), L.new_group()]
    base = 15 + SCENE_OFF

    def sx(rel):
        return base + rel

    # brillo del horizonte: tiras encimadas con blending -> degradado
    for h in (30, 60, 90, 120, 150, 180):
        rect(sx(-330), -10, sx(570), h, CH_HORIZON, layer=B4, z=-20, groups=[gs])
    # halo del sol
    for r in (0, 45):
        deco(sx(SUN_REL), SUN_Y, CH_SUNGLOW, 11, 11, rot=r, layer=B4, z=-12, groups=[gs, G["sun"]])
        deco(sx(SUN_REL), SUN_Y, CH_SUNGLOW, 7.5, 7.5, rot=r + 22.5, layer=B4, z=-11, groups=[gs, G["sun"]])
    # sol de franjas
    strip = 10
    ytop = SUN_Y + SUN_R
    n = 0
    while True:
        yc = ytop - strip * (n + 0.5)
        if yc < -25:
            break
        dy = yc - SUN_Y
        w = 2 * math.sqrt(max(SUN_R ** 2 - dy ** 2, 0))
        h = strip
        if yc < SUN_Y + 10:   # franjas con huecos en la mitad de abajo (estilo retro)
            gap = 2 + (SUN_Y + 10 - yc) / 14
            h = max(strip - gap, 2.5)
        frac = (ytop - yc) / (2 * SUN_R)
        ch = CH_SUN[min(3, int(frac * 4))]
        if w > 4:
            deco(sx(SUN_REL), yc, ch, w / 30, h / 30, layer=B4, z=0, groups=[gs, G["sun"]])
        n += 1
    # centro invisible del sol (para girar los anillos)
    deco(sx(SUN_REL), SUN_Y, CH_HIDDEN, 0.2, 0.2, layer=B4, z=-30, groups=[gs, G["sunc"]])
    # anillos de puntos
    for grp, radius, count, size in ((G["ring1"], 165, 28, 0.22), (G["ring2"], 198, 40, 0.15)):
        for i in range(count):
            a = 2 * math.pi * i / count
            deco(sx(SUN_REL) + radius * math.cos(a), SUN_Y + radius * math.sin(a), CH_RING,
                 size, size, rot=45, layer=B4, z=2, groups=[gs, grp])
    # reflectores (giran alrededor de su base)
    for side, (brel, tilt) in enumerate(((40, -20), (460, 20))):
        bx, by = sx(brel), -20
        length = 400
        cx = bx + (length / 2) * math.sin(math.radians(tilt))
        cy = by + (length / 2) * math.cos(math.radians(tilt))
        deco(cx, cy, CH_BEAM, 0.55, length / 30, rot=tilt, layer=B4, z=-8, groups=[gs, G["beam"][side]])
        deco(bx, by, CH_HIDDEN, 0.2, 0.2, layer=B4, z=-30, groups=[gs, G["beamc"][side]])
    # estrellas
    for i in range(34):
        x = sx(rng.uniform(-300, 540))
        y = rng.uniform(165, 330)
        s = rng.choice((0.1, 0.13, 0.17))
        deco(x, y, CH_STAR, s, s, rot=45, layer=B4, z=-15, groups=[gs, G["star"][i % 3]])
    # ecualizador (barras escondidas bajo el piso que saltan con el beat)
    for i, rel in enumerate(range(-300, 541, 30)):
        deco(sx(rel), -49, CH_EQ, 0.7, 3.0, layer=B3, z=-6, groups=[gs, G["eq"][i % 4 if i % 8 < 4 else 3 - i % 4]])
    # partículas que suben
    for i in range(28):
        x = sx(rng.uniform(-280, 520))
        y = rng.uniform(-5, 70)
        s = rng.choice((0.12, 0.16, 0.2))
        deco(x, y, CH_PART, s, s, rot=45, layer=B2, z=-2, groups=[gs, G["part"][i % 4]])


def scene_motion():
    gs = G["scene"]
    # 1) recorrer el escenario a su lugar y 2) amarrarlo al jugador en X todo el nivel
    move(gs, -SCENE_OFF, 0, 0, x=15)
    move(gs, 0, 0, 95, x=15, lock_x=True)
    # anillos girando (sentidos opuestos)
    loop(4.0, lambda g: (rotate(G["ring1"], G["sunc"], 90, 4.0, group=g),
                         rotate(G["ring2"], G["sunc"], -60, 4.0, group=g)))
    # reflectores de lado a lado
    pingpong(2.2,
             lambda g: (rotate(G["beam"][0], G["beamc"][0], 40, 2.2, group=g, easing=SINE_IN_OUT),
                        rotate(G["beam"][1], G["beamc"][1], -40, 2.2, group=g, easing=SINE_IN_OUT)),
             lambda g: (rotate(G["beam"][0], G["beamc"][0], -40, 2.2, group=g, easing=SINE_IN_OUT),
                        rotate(G["beam"][1], G["beamc"][1], 40, 2.2, group=g, easing=SINE_IN_OUT)))
    # estrellas que parpadean
    for i, period in enumerate((1.3, 1.9, 2.6)):
        grp = G["star"][i]
        pingpong(period,
                 lambda g, grp=grp, p=period: alpha(grp, 0.15, p, group=g),
                 lambda g, grp=grp, p=period: alpha(grp, 1, p, group=g),
                 kick_delay=0.3 * i)
    # partículas: suben y se desvanecen, luego regresan invisibles
    for i in range(4):
        grp = G["part"][i]
        rise = 3.2
        ga, gb = L.new_group(), L.new_group()
        move(grp, 0, 260, rise, group=ga)
        alpha(grp, 0, rise, group=ga)
        spawn(gb, rise, group=ga)
        move(grp, 0, -260, 0, group=gb)
        alpha(grp, 1, 0, group=gb)
        spawn(ga, 0.05, group=gb)
        spawn(ga, 0.8 * i, x=15)


# ============================== ecualizador con el beat ==============================
EQ_PATTERNS = [
    (40, 18, 30, 12),
    (18, 36, 14, 28),
    (30, 12, 40, 20),
    (14, 28, 20, 38),
    (58, 52, 58, 52),   # golpe fuerte
]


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


# ============================== ciudad de fondo ==============================
def skyline():
    win_groups = [L.new_group() for _ in range(3)]
    x = -40.0
    count = 0
    while x < LEVEL_END - 160:
        w = rng.choice((60, 75, 90, 105, 120))
        h = rng.choice((60, 75, 90, 105, 120, 135, 150, 165, 180))
        x0 = max(x, 0)
        rect(x0, -10, x0 + w, h, CH_TFILL, layer=B3, z=-12)
        rect(x0, h - 1.5, x0 + w, h + 1.5, CH_TEDGE, layer=B3, z=-10)   # solo un filo arriba
        if rng.random() < 0.35:  # antena
            rect(x0 + w / 2 - 1, h, x0 + w / 2 + 1, h + 24, CH_TEDGE, layer=B3, z=-10)
            k = rng.randrange(3)
            deco(x0 + w / 2, h + 26, CH_W[k], 0.15, 0.15, rot=45, layer=B3, z=-9, groups=[win_groups[k]])
        # ventanas
        slots = [(cx, cy) for cx in range(int(x0) + 12, int(x0 + w) - 8, 18)
                 for cy in range(20, int(h) - 14, 22)]
        rng.shuffle(slots)
        for cx, cy in slots[:rng.randint(2, 5)]:
            k = rng.randrange(3)
            deco(cx, cy, CH_W[k], 0.2, 0.24, layer=B3, z=-9, groups=[win_groups[k]])
        x = x0 + w + rng.choice((45, 60, 90, 120, 150))
        count += 1
    for i, (grp, period) in enumerate(zip(win_groups, (1.1, 1.7, 2.3))):
        pingpong(period,
                 lambda g, grp=grp, p=period: alpha(grp, 0.25, p * 0.6, group=g),
                 lambda g, grp=grp, p=period: alpha(grp, 1, p * 0.6, group=g),
                 kick_delay=0.2 * i)
    return count


# ============================== adornos flotantes ==============================
def floating_deco():
    n = 0
    flying = [(k0, k1) for k0, k1, m in gp.SECTIONS if m in ("ship", "ufo", "wave")]

    def in_flying(x):
        return any(X(k0) - 60 <= x <= X(k1) + 60 for k0, k1 in flying)

    # engranes grandes medio enterrados en el piso
    x = 500.0
    while x < LEVEL_END - 300:
        oid = rng.choice((85, 86, 87))
        s = rng.choice((1.6, 2.0, 2.4))
        deco(x, rng.choice((-10, 0, 10)), CH_GEAR, s, s, layer=B3, z=-11, oid=oid)
        n += 1
        x += rng.uniform(650, 1000)
    # cuadros giratorios en el cielo (solo donde no estorban: arriba de todo)
    x = 300.0
    while x < LEVEL_END - 300:
        oid = rng.choice((1525, 1526, 1527, 1528))
        y = rng.uniform(320, 370) if in_flying(x) else rng.uniform(200, 330)
        s = rng.choice((0.8, 1.0, 1.3))
        deco(x, y, CH_GEAR, s, s, layer=B2, z=-6, oid=oid)
        n += 1
        x += rng.uniform(260, 520)
    return n


# ============================== textos ==============================
def texts():
    G["title"] = L.new_group()
    text(300, 205, "NEON", CH_TITLE, 1.9, layer=B1, groups=[G["title"]])
    text(300, 150, "OVERDRIVE", CH_TITLE, 1.15, layer=B1, groups=[G["title"]])
    color(CH_TITLE, INTRO[CH_TITLE], 1.4, x=15)  # aparece con fade
    pingpong(1.4,
             lambda g: move(G["title"], 0, 8, 1.4, group=g, easing=SINE_IN_OUT),
             lambda g: move(G["title"], 0, -8, 1.4, group=g, easing=SINE_IN_OUT))
    text(X(32) + 120, 330, "FLY", CH_TEXT, 1.0, layer=B1)
    text(X(177) + 60, 215, "OVERDRIVE", CH_TEXT, 1.4, layer=B3, z=-8)
    text(X(236), 165, "GG", CH_TEXT, 2.4, layer=B1)


# ============================== cambios por sección y ritmo ==============================
def section_colors():
    current = dict(INTRO)
    for k, changes in sorted(PALETTES.items()):
        x = X(k) - 20
        for ch, rgb in changes.items():
            if current.get(ch) != rgb:
                color(ch, rgb, 0.45, x)
                current[ch] = rgb
        if BG in changes:
            color(CH_TFILL, tower_fill(changes[BG]), 0.45, x)


def beat_effects(eq_up):
    climax = range(176, 208)
    for k in range(0, 239):
        x = X(k)
        strong = (k % 4 == 0)
        spawn(eq_up[4] if (k % 8 == 0 or k in climax and k % 2 == 0) else eq_up[k % 4], x=x)
        pulse(LINE, (255, 255, 255), 0, 0.04, 0.25, x=x)
        pulse(CH_RING, (255, 255, 255), 0, 0.04, 0.25, x=x)
        if k % 2 == 0:
            pulse(CH_BLOCK, (255, 255, 255), 0, 0.03, 0.3, x=x)
            pulse(CH_SPIKEGLOW, (255, 255, 255), 0, 0.03, 0.3, x=x)
        if strong:
            pulse(CH_SUNGLOW, (255, 255, 255), 0, 0.05, 0.5, x=x)
            pulse(CH_HORIZON, (255, 255, 255), 0, 0.05, 0.45, x=x)
        if k in climax:
            pulse(BG, (90, 0, 120) if k % 2 else (60, 0, 90), 0, 0.03, 0.25, x=x)
            if k % 2 == 0:
                shake(1.6, 0.12, x=x)
        elif k % 8 == 0 and k > 0:
            # BG más brillante un instante (pulso en modo HSV sobre su propio color)
            trig(T_PULSE, x, k51=BG, k45=0, k46=0.03, k47=0.45, k48=1, k49="0a1a1.8a0a0")


def camera_and_flashes():
    # zoom por sección
    zooms = {32: 0.88, 64: 1.0, 80: 0.95, 96: 1.0, 112: 0.9, 128: 0.88, 144: 0.9, 160: 0.86,
             208: 0.95, 224: 1.0}
    for k, z in zooms.items():
        zoom(z, 0.8, X(k) - 30)
    # build-up antes del clímax: acercar poco a poco, luego "golpe"
    zoom(1.12, 4 * BEAT / 311.58, X(172), easing=EASE_IN)
    zoom(1.0, 0.35, X(176), easing=EASE_OUT)
    # destello y temblor en cada cambio de modo
    for k0, k1, mode in gp.SECTIONS[1:]:
        pulse(BG, (255, 255, 255), 0, 0.05, 0.5, x=X(k0) - 10)
        shake(2.2, 0.25, x=X(k0) - 10)
    shake(4, 0.5, x=X(176))
    # vaivén de cámara en el clímax
    for i, k in enumerate(range(176, 208, 4)):
        cam_rotate(3 if i % 2 == 0 else -3, 0.6, X(k))
    cam_rotate(0, 0.6, X(208))
    cam_rotate(0, 0.1, X(230))  # por si acaso


LEVEL_END = X(238.7)   # mismo largo que el nivel oficial de la canción (~83.5 s)


def build():
    setup_channels()
    g = gp.build()
    place_gameplay(g)
    nglow = gameplay_glow(g)
    build_scene()
    scene_motion()
    eq_up = eq_banks()
    ntowers = skyline()
    nfloat = floating_deco()
    texts()
    section_colors()
    beat_effects(eq_up)
    camera_and_flashes()
    return g, dict(glow=nglow, towers=ntowers, floating=nfloat)


def main():
    g, stats = build()
    OUT.write_text(L.to_gmd(), encoding="utf-8")
    nglow, ntowers, nfloat = stats["glow"], stats["towers"], stats["floating"]
    ntrig = sum(1 for o in L.objects if o.get(36) == 1)
    print(f"objetos: {len(L.objects)}  (triggers: {ntrig}, gameplay: {len(g.items)}, "
          f"brillos: {nglow}, edificios: {ntowers}, adornos: {nfloat}, grupos: {L.next_group - 1})")
    print(f"escrito: {OUT}  ({OUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
