"""Simulador de física de Geometry Dash 2.2 para comprobar que un nivel se puede pasar.

Sirve para el remaster (8 modos): cubo, nave, bola, ovni, ola, robot, araña y swing.

Fuentes de las constantes (ver README):
- OpenGD (PlayerObject.cpp): cubo, nave, bola, ovni, ola, orbes y pads.
- GD-Remake (gd/player.py, gd/constants.py), que reconstruye PlayerObject::updateJump de la 2.2:
  robot (salto a media fuerza y "boost" sin gravedad mientras se mantiene, hasta 67 pasos),
  swing (gravedad x0.4, cada clic voltea la gravedad y conserva el 80% de la velocidad, límites
  +-8), araña (gravedad x0.6, el clic la teletransporta al techo/piso más cercano).
El juego avanza 240 pasos por segundo (4 por cuadro a 60 FPS); en cada paso la velocidad cambia
con dt = 0.25 * 0.9 y la posición avanza velocidad * dt. A 1x el jugador avanza 1.29825 por paso.
Coordenadas de GD: el piso está en y=0 y la posición del jugador es el centro de su caja.

Lo que NO es exacto (y por eso los diseños dejan márgenes amplios):
- La teletransportación de la araña es una estimación (sube/baja derecho hasta el primer bloque).
- Los límites de la zona de la araña (240 o 270) no están confirmados: el diseño pone su propio
  techo de bloques más abajo.
"""
from __future__ import annotations

import bisect
import math

G = 0.958199
JUMP = 11.180032
STEP = 0.25
DTS = STEP * 0.9            # dt de la velocidad y la posición en cada paso
VX_SUB = 1.2982504          # avance por paso a 1x (311.58 unidades/s / 240)
VX_FRAME = 4 * VX_SUB
ROBOT_JUMP = 0.5            # el robot salta con la mitad de la fuerza del cubo
ROBOT_BOOST_MAX = 1.5       # ... y no le afecta la gravedad mientras se mantiene (carga += dt*0.1)
ROBOT_GRAV = 0.9
BALL_GRAV = 0.6             # bola y araña
SWING_GRAV = 0.4
SWING_KEEP = 0.8
FLY_UP, FLY_DOWN = 8.0, 6.4
TERMINAL = 15.0

FLYERS = ("ship", "ufo", "wave", "swing")
WALKERS = ("cube", "ball", "robot", "spider")

# ids de objetos de gameplay
BLOCK, SPIKE = 1, 8
YELLOW_PAD, BLUE_PAD, PINK_PAD, RED_PAD = 35, 67, 140, 1332
YELLOW_ORB, BLUE_ORB, PINK_ORB, RED_ORB, GREEN_ORB = 36, 84, 141, 1333, 1022
P_CUBE, P_SHIP, P_BALL, P_UFO, P_WAVE, P_ROBOT, P_SPIDER, P_SWING = 12, 13, 47, 111, 660, 745, 1331, 1933
P_GRAV_NORMAL, P_GRAV_FLIP = 10, 11
PORTAL_MODE = {P_CUBE: "cube", P_SHIP: "ship", P_BALL: "ball", P_UFO: "ufo", P_WAVE: "wave",
               P_ROBOT: "robot", P_SPIDER: "spider", P_SWING: "swing"}

# hitboxes (ancho, alto) centradas en el objeto
HITBOX = {
    BLOCK: (30, 30), SPIKE: (6, 12),
    YELLOW_PAD: (25, 4), BLUE_PAD: (25, 6), PINK_PAD: (25, 5), RED_PAD: (29, 7),
    YELLOW_ORB: (36, 36), BLUE_ORB: (36, 36), PINK_ORB: (36, 36), RED_ORB: (36, 36), GREEN_ORB: (36, 36),
    P_GRAV_NORMAL: (25, 75), P_GRAV_FLIP: (25, 75),
}
for _pid in PORTAL_MODE:
    HITBOX[_pid] = (34, 86)

PAD_FORCE = {YELLOW_PAD: 1.0, PINK_PAD: 0.65, RED_PAD: 1.25, BLUE_PAD: 0.8}
SIZE = {"wave": 10.0, "spider": 27.0}
INNER = 0.3                 # la caja interior (30% del tamaño) decide si un bloque te mata
SNAP = {"walk": 10.0, "fly": 6.0}


class P:
    """Estado del jugador (mutable; copy() para ramificar)."""
    __slots__ = ("x", "y", "vy", "mode", "grav", "on_ground", "rising", "btn", "holding",
                 "unused", "queued", "charge", "boost_off", "dead", "why", "floor", "ceil", "used")

    def __init__(self, x=0.0, y=15.0):
        self.x, self.y, self.vy = x, y, 0.0
        self.mode, self.grav = "cube", 1
        self.on_ground, self.rising = True, False
        self.btn = self.holding = self.unused = self.queued = False
        self.charge, self.boost_off = 0.0, False
        self.dead, self.why = False, ""
        self.floor, self.ceil = 0.0, None
        self.used = frozenset()

    def half(self):
        return SIZE.get(self.mode, 30.0) / 2

    def clone(self):
        q = P.__new__(P)
        q.x, q.y, q.vy, q.mode, q.grav = self.x, self.y, self.vy, self.mode, self.grav
        q.on_ground, q.rising, q.btn, q.holding = self.on_ground, self.rising, self.btn, self.holding
        q.unused, q.queued, q.charge, q.boost_off = self.unused, self.queued, self.charge, self.boost_off
        q.dead, q.why, q.floor, q.ceil, q.used = self.dead, self.why, self.floor, self.ceil, self.used
        return q


class World:
    def __init__(self, items, inflate=0.0):
        self.items = items
        self.cols: dict[int, list] = {}
        for idx, it in enumerate(items):
            w, h = HITBOX[it["id"]]
            if it["kind"] in ("block", "spike"):
                w += 2 * inflate
                h += 2 * inflate
            rect = (it["x"] - w / 2, it["y"] - h / 2, it["x"] + w / 2, it["y"] + h / 2)
            entry = (idx, it, rect)
            for c in range(int(math.floor(rect[0] / 60)), int(math.floor(rect[2] / 60)) + 1):
                self.cols.setdefault(c, []).append(entry)

    def near(self, x):
        c = int(math.floor(x / 60))
        seen = set()
        for cc in (c - 1, c, c + 1):
            for e in self.cols.get(cc, ()):
                if e[0] not in seen:
                    seen.add(e[0])
                    yield e


def overlap(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def falling(p: P):
    return p.vy > G if p.grav < 0 else p.vy < G


def flip_gravity(p: P, grav: int):
    if p.grav != grav:
        p.grav = grav
        p.vy /= 2


# ------------------------------------------------------------------ botón
def press(p: P):
    p.btn = p.holding = True
    p.unused = True
    p.queued = True


def release(p: P):
    p.btn = p.holding = False
    p.unused = False
    p.queued = False
    if p.mode == "robot":
        p.boost_off = True


# ------------------------------------------------------------------ velocidad
def update_jump(p: P, world: World):
    grav = p.grav
    mode = p.mode
    if mode in FLYERS:
        if mode == "ship":
            acc = 0.8
            if p.holding:
                acc = -1.0
            if not p.holding and not falling(p):
                acc = 1.2
            boost = 0.5 if (p.holding and falling(p)) else 0.4
            p.vy -= G * DTS * grav * acc * boost
        elif mode == "ufo":
            if p.holding and p.unused:
                p.unused = False
                v = grav * 7.0
                if (grav > 0 and v > p.vy) or (grav < 0 and v < p.vy):
                    p.vy = v
            mult = 0.8 if falling(p) else 1.2
            p.vy -= G * DTS * grav * mult * 0.5
        elif mode == "wave":
            p.vy = (VX_SUB / DTS) * (1 if p.holding else -1) * grav
        else:  # swing
            if p.holding and p.unused:
                p.unused = False
                before = p.vy
                p.grav = -p.grav
                grav = p.grav
                p.vy = before * SWING_KEEP
            p.vy -= SWING_GRAV * G * DTS * grav
        if mode != "wave":
            if mode == "swing":
                lo, hi = -FLY_UP, FLY_UP
            else:
                lo, hi = (-FLY_DOWN, FLY_UP) if grav > 0 else (-FLY_UP, FLY_DOWN)
            p.vy = max(lo, min(hi, p.vy))
        return
    gm = {"ball": BALL_GRAV, "spider": BALL_GRAV, "robot": ROBOT_GRAV}.get(mode, 1.0)
    wants = p.holding
    if mode in ("robot", "spider") and not p.unused:
        wants = False           # robot y araña: un salto por cada clic
    if wants and p.on_ground:
        if mode == "spider":
            p.unused = False
            spider_teleport(p, world)
            return
        p.rising = True
        p.on_ground = False
        p.boost_off = False
        p.charge = 0.0
        if mode == "robot":
            p.unused = False
            p.vy = grav * JUMP * ROBOT_JUMP
        else:
            p.vy = grav * JUMP
        if mode == "ball":
            flip_gravity(p, -grav)
            p.vy *= 0.6
            p.holding = False
        else:
            p.queued = False    # el salto desde el piso gasta el clic (no activa orbes)
        return
    if p.rising:
        if mode == "robot" and p.holding and not p.boost_off and p.charge < ROBOT_BOOST_MAX:
            p.charge += DTS * 0.1
            p.vy += G * DTS * grav * gm
        p.vy -= G * DTS * grav * gm
        if falling(p):
            p.rising = False
            p.on_ground = False
    else:
        if grav > 0 and p.vy < -G * 2:
            p.on_ground = False
        if grav < 0 and p.vy > G * 2:
            p.on_ground = False
        p.vy -= G * DTS * grav * gm
        p.vy = min(p.vy, TERMINAL) if grav < 0 else max(p.vy, -TERMINAL)


def spider_teleport(p: P, world: World):
    """Estimación: sube (o baja) derecho hasta el primer bloque o el límite de la zona; si en el
    camino hay un pico, muere. Voltea la gravedad y queda quieta sobre la superficie."""
    d = 1 if p.grav > 0 else -1            # hacia dónde va (contrario a la gravedad actual)
    hw = p.half()
    edge = p.y + d * hw
    best, best_it = None, None
    for idx, it, rect in world.near(p.x):
        if not (rect[0] < p.x + hw - 1 and rect[2] > p.x - hw + 1):
            continue
        if it["kind"] not in ("block", "spike"):
            continue
        face = rect[1] if d > 0 else rect[3]
        dist = (face - edge) * d
        if dist >= -1e-3 and (best is None or dist < best):
            best, best_it = dist, it
    bound = p.ceil if d > 0 else p.floor
    bdist = None if bound is None else (bound - edge) * d
    p.grav = -p.grav
    p.rising = False
    if best is not None and (bdist is None or best <= bdist):
        p.y = edge + d * best - d * hw
        if best_it["kind"] == "spike":
            p.dead, p.why = True, f"araña se teletransportó a un pico en x={best_it['x']}"
            return
    elif bdist is not None:
        p.y = bound - d * hw
    else:
        p.dead, p.why = True, "araña se fue al cielo"
        return
    p.vy = 0.0
    p.on_ground = True


def set_mode(p: P, mode: str, portal_y: float):
    if p.mode == mode:
        return
    if mode in ("ship", "ufo", "wave", "swing"):
        p.vy /= 2
        assert portal_y < 180, f"portal de {mode} demasiado alto: {portal_y}"
        p.floor, p.ceil = 0.0, 300.0
    elif mode in ("ball", "spider"):
        assert portal_y < 150, f"portal de {mode} demasiado alto: {portal_y}"
        p.floor, p.ceil = 0.0, 240.0
    else:
        p.floor, p.ceil = 0.0, None
    p.mode = mode
    p.on_ground = False
    p.unused = False


def hit_ground(p: P):
    p.vy = 0.0
    p.on_ground = True
    p.rising = False
    p.queued = False


# ------------------------------------------------------------------ un paso (1/240 s)
def substep(p: P, world: World):
    update_jump(p, world)
    if p.dead:
        return
    p.x += VX_SUB
    p.y += DTS * p.vy
    hw = p.half()
    # límites de la zona
    if p.mode in ("cube", "robot"):
        if p.y < 15:
            if p.grav < 0:
                p.dead, p.why = True, f"{p.mode} invertido tocó el piso"
                return
            p.y = 15.0
            hit_ground(p)
        elif p.y > 1400:
            p.dead, p.why = True, "se fue al cielo"
            return
    else:
        if p.y < p.floor + hw:
            p.y = p.floor + hw
            if p.grav > 0:
                hit_ground(p)
            else:
                p.vy = 0.0
        if p.ceil is not None and p.y > p.ceil - hw:
            p.y = p.ceil - hw
            if p.grav < 0:
                hit_ground(p)
            else:
                p.vy = 0.0
    outer = (p.x - hw, p.y - hw, p.x + hw, p.y + hw)
    hazards = []
    for idx, it, rect in world.near(p.x):
        if not overlap(outer, rect):
            continue
        kind = it["kind"]
        if kind == "spike":
            hazards.append((it, rect))
            continue
        if kind == "block":
            collide_block(p, rect)
            if p.dead:
                return
            outer = (p.x - hw, p.y - hw, p.x + hw, p.y + hw)
            continue
        if idx in p.used:
            continue
        oid = it["id"]
        if kind == "portal":
            p.used = p.used | {idx}
            if oid in PORTAL_MODE:
                set_mode(p, PORTAL_MODE[oid], it["y"])
            elif oid == P_GRAV_NORMAL:
                flip_gravity(p, 1)
            elif oid == P_GRAV_FLIP:
                flip_gravity(p, -1)
        elif kind == "pad":
            vy = p.grav * 16 * PAD_FORCE[oid]
            if p.mode in ("ball", "spider", "swing"):
                vy *= 0.6
            p.vy = vy
            p.rising, p.on_ground = True, False
            p.boost_off = True
            p.used = p.used | {idx}
            if oid == BLUE_PAD:
                flip_gravity(p, -p.grav)
        elif kind == "orb":
            if p.queued and p.holding:
                v = JUMP
                if oid == PINK_ORB:
                    v *= {"ship": 0.37, "ufo": 0.42, "ball": 0.77}.get(p.mode, 0.72)
                elif oid == RED_ORB:
                    v *= {"ufo": 1.02, "ball": 1.34, "spider": 1.34, "robot": 1.28, "ship": 1.0}.get(p.mode, 1.38)
                elif oid == BLUE_ORB:
                    v *= 0.8
                elif oid == YELLOW_ORB and p.mode == "robot":
                    v *= 0.9
                p.vy = v * p.grav
                p.rising, p.on_ground, p.queued, p.unused = True, False, False, False
                p.boost_off = True
                p.used = p.used | {idx}
                if p.mode in ("ball", "spider"):
                    p.holding = False
                    p.vy *= 0.7
                elif p.mode == "swing":
                    p.vy *= 0.6
                if oid in (BLUE_ORB, GREEN_ORB):
                    flip_gravity(p, -p.grav)
    for it, rect in hazards:
        if overlap(outer, rect):
            p.dead, p.why = True, f"pico en x={it['x']} y={it['y']}"
            return


def collide_block(p: P, rect):
    minx, miny, maxx, maxy = rect
    hw = p.half()
    if p.mode == "wave":
        p.dead, p.why = True, f"ola tocó bloque en ({(minx + maxx) / 2:.0f},{(miny + maxy) / 2:.0f})"
        return
    flyer = p.mode in FLYERS
    snap = SNAP["fly"] if flyer else SNAP["walk"]
    # caer sobre la cara de arriba (gravedad normal, o voladores)
    if (p.grav > 0 or flyer) and p.vy <= 0 and p.y - hw >= maxy - snap:
        p.y = maxy + hw
        hit_ground(p) if p.grav > 0 else setattr(p, "vy", 0.0)
        return
    # tocar la cara de abajo (gravedad invertida, o voladores)
    if (p.grav < 0 or flyer) and p.vy >= 0 and p.y + hw <= miny + snap:
        p.y = miny - hw
        hit_ground(p) if p.grav < 0 else setattr(p, "vy", 0.0)
        return
    r = INNER * 30 / 2
    inner = (p.x - r, p.y - r, p.x + r, p.y + r)
    if overlap(inner, rect):
        p.dead, p.why = True, f"chocó bloque en ({(minx + maxx) / 2:.0f},{(miny + maxy) / 2:.0f})"


def frame(p: P, hold: bool, world: World) -> P:
    q = p.clone()
    if hold and not q.btn:
        press(q)
    elif not hold and q.btn:
        release(q)
    for _ in range(4):
        substep(q, world)
        if q.dead:
            return q
    return q


def frame_of_x(x: float, start_x: float = 0.0) -> int:
    return int(math.ceil((x - start_x) / VX_FRAME))


def run(world, p, holds, f0, f1):
    for f in range(f0, f1):
        p = frame(p, holds[f], world)
        if p.dead:
            return p, f
    return p, None


# ------------------------------------------------------------------ búsqueda para voladores
def guide_fn(points):
    pts = sorted(points)
    xs = [x for x, _ in pts]

    def fn(x):
        if x <= xs[0]:
            return pts[0][1]
        if x >= xs[-1]:
            return pts[-1][1]
        i = bisect.bisect_right(xs, x)
        (xa, ya), (xb, yb) = pts[i - 1], pts[i]
        return ya if xb == xa else ya + (yb - ya) * (x - xa) / (xb - xa)
    return fn


def beam_search(world, p0, f0, f1, guide, width=220):
    """Botones cuadro por cuadro que sobreviven de f0 a f1 siguiendo una guía de altura."""
    layer = [(p0, -1, False)]
    history = []
    for f in range(f0, f1):
        cand = {}
        for pi, (p, _, _) in enumerate(layer):
            for hold in (False, True):
                q = frame(p, hold, world)
                if q.dead:
                    continue
                key = (round(q.y / 1.5), round(q.vy / 0.4), q.btn, q.mode, q.grav)
                score = abs(q.y - guide(q.x)) + (0.5 if hold != p.btn else 0)
                old = cand.get(key)
                if old is None or score < old[0]:
                    cand[key] = (score, q, pi, hold)
        if not cand:
            return None, f
        best = sorted(cand.values(), key=lambda t: t[0])[:width]
        history.append(layer)
        layer = [(q, pi, hold) for _, q, pi, hold in best]
    holds = []
    entry = layer[0]
    for f in range(f1 - 1, f0 - 1, -1):
        p, parent, hold = entry
        holds.append(hold)
        if f > f0:
            entry = history[f - f0][parent]
    holds.reverse()
    return holds, None
