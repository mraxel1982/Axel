"""Física de Geometry Dash 2.2 para ABISMO (240 pasos por segundo).

Amplía physics.py con lo que usa este nivel: velocidades 0.5x-3x, modo mini, orbe negro, orbe de
impulso (dash), monedas, orbe que activa cosas, y bloques/picos que se mueven con triggers (los
obstáculos llevan una animación y aquí se evalúa dónde están en cada paso).
Constantes: reconstrucción de la 2.2081 (updateTimeMod, updateJump, ringJump, propellPlayer).
"""
from __future__ import annotations

import bisect
import math

DT = 0.25
DTS = DT * 0.9
SUB = 4                     # pasos por cuadro de 60 FPS
G_FLY = 0.958199
# velocidad: (fuerza de salto, gravedad cubo/robot, unidades por paso)
SPEED = {0.5: (10.620032, 0.940199, 251.16 / 240), 1: (11.180032, 0.958199, 311.58 / 240),
         2: (11.420032, 0.957199, 387.42 / 240), 3: (11.230032, 0.961199, 468.0 / 240),
         4: (11.230032, 0.961199, 576.0 / 240)}
FLYERS = ("ship", "ufo", "wave", "swing")

BLOCK, SPIKE, SMALL = 1, 8, 39
PORTALS = {12: "cube", 13: "ship", 47: "ball", 111: "ufo", 660: "wave", 745: "robot", 1331: "spider",
           1933: "swing"}
MODE_ID = {v: k for k, v in PORTALS.items()}
SPEED_IDS = {200: 0.5, 201: 1, 202: 2, 203: 3, 1334: 4}
SPEED_ID = {v: k for k, v in SPEED_IDS.items()}
GRAV_DOWN, GRAV_UP, NORMAL_SIZE, MINI_SIZE = 10, 11, 99, 101
ORBS = {36: "yellow", 141: "pink", 1333: "red", 84: "blue", 1022: "green", 1330: "black", 1704: "dash",
        1594: "toggle"}
ORB_ID = {v: k for k, v in ORBS.items()}
PADS = {35: "yellow", 140: "pink", 1332: "red", 67: "blue"}
PAD_ID = {v: k for k, v in PADS.items()}
COIN = 1329

BOX = {1: (30, 30), 8: (6, 12), 39: (6, 5.6), 35: (25, 4), 140: (25, 5), 1332: (29, 7), 67: (25, 6),
       10: (25, 75), 11: (25, 75), 99: (31, 90), 101: (31, 90), 200: (35, 44), 201: (33, 56),
       202: (51, 56), 203: (65, 56), 1334: (69, 56), COIN: (40, 40)}
BOX.update({i: (34, 86) for i in PORTALS})
BOX.update({i: (36, 36) for i in ORBS})
BASE = {"wave": 10.0, "spider": 27.0}
ZONE = {"ship": 300.0, "ufo": 300.0, "wave": 300.0, "swing": 300.0, "ball": 240.0, "spider": 270.0}


def ease(name, t):
    if t <= 0:
        return 0.0
    if t >= 1:
        return 1.0
    if name == "in":
        return t * t
    if name == "out":
        return math.sin(math.pi / 2 * t)      # "Sine Out" del juego (el "Ease Out" arranca de golpe)
    if name == "io":
        return 2 * t * t if t < 0.5 else 1 - 2 * (1 - t) ** 2
    if name == "sine":
        return 0.5 - 0.5 * math.cos(math.pi * t)
    return t


class P:
    __slots__ = ("x", "y", "vy", "mode", "g", "ground", "rising", "hold", "unused", "queued", "charge",
                 "noboost", "dead", "why", "floor", "ceil", "used", "speed", "mini", "dash", "events",
                 "n", "coins", "log")

    def __init__(self, x=0.0, y=15.0):
        self.x, self.y, self.vy, self.mode, self.g = x, y, 0.0, "cube", 1
        self.ground, self.rising, self.hold, self.unused, self.queued = True, False, False, False, False
        self.charge, self.noboost, self.dead, self.why = 0.0, False, False, ""
        self.floor, self.ceil, self.used, self.speed = 0.0, None, frozenset(), 1
        self.mini, self.dash, self.events, self.n, self.coins = False, None, (), 0, frozenset()
        self.log = ()

    def clone(self):
        q = P.__new__(P)
        for s in P.__slots__:
            setattr(q, s, getattr(self, s))
        return q

    @property
    def half(self):
        return BASE.get(self.mode, 30.0) * (0.6 if self.mini else 1.0) / 2

    @property
    def t(self):
        return self.n / 240.0


def offset(it, t, events):
    """Desplazamiento (dx, dy) de un objeto con animación en el segundo t."""
    dx = dy = 0.0
    for t0, dur, mx, my, how, ev in it["anim"]:
        if ev is not None:
            hit = next((te for g, te in events if g == ev), None)
            if hit is None:
                continue
            t0 = hit + t0
        if t < t0:
            continue
        f = 1.0 if dur <= 0 else ease(how, (t - t0) / dur)
        dx += mx * f
        dy += my * f
    return dx, dy


class World:
    def __init__(self, items=(), inflate=0.0):
        self.cols, self.items, self.inflate = {}, [], inflate
        for it in items:
            self.add(it)

    def add(self, it):
        w, h = (v * it.get("s", 1) for v in BOX[it["id"]])
        if it["id"] in (BLOCK, SPIKE, SMALL):
            w += 2 * self.inflate
            h += 2 * self.inflate
        r = (it["x"] - w / 2, it["y"] - h / 2, it["x"] + w / 2, it["y"] + h / 2)
        e = (len(self.items), it, r)
        self.items.append(it)
        reach = max((abs(a[2]) for a in it["anim"]), default=0) if it.get("anim") else 0
        for c in range(int((r[0] - reach) // 60), int((r[2] + reach) // 60) + 1):
            self.cols.setdefault(c, []).append(e)
        return it

    def near(self, x):
        c = int(x // 60)
        seen = set()
        for cc in (c - 1, c, c + 1):
            for e in self.cols.get(cc, ()):
                if e[0] not in seen:
                    seen.add(e[0])
                    yield e


def overlap(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def grav(p):
    return SPEED[p.speed][1] if p.mode in ("cube", "robot") else G_FLY


def falling(p):
    return p.vy > G_FLY if p.g < 0 else p.vy < G_FLY


def flip(p, g):
    if p.g != g:
        p.g = g
        p.vy *= 0.5


def press(p):
    p.hold = p.unused = p.queued = True


def release(p):
    p.hold = p.unused = p.queued = False
    p.dash = None
    if p.mode == "robot":
        p.noboost = True


def _jump(p, world):
    m, g = p.mode, p.g
    gr = grav(p)
    ys = SPEED[p.speed][0]
    if m in FLYERS:
        s = 0.85 if p.mini else 1.0
        if m == "ship":
            acc = -1.0 if p.hold else (0.8 if falling(p) else 1.2)
            p.vy -= gr * DTS * g * acc * (0.5 if p.hold and falling(p) else 0.4) / s
        elif m == "ufo":
            if p.hold and p.unused:
                p.unused = False
                v = g * (6.8 if p.mini else 7.0)
                if (g > 0 and v > p.vy) or (g < 0 and v < p.vy):
                    p.vy = v
            p.vy -= gr * DTS * g * (0.8 if falling(p) else 1.2) * 0.5 / s
        elif m == "wave":
            p.vy = SPEED[p.speed][2] / DTS * (1 if p.hold else -1) * g * (2 if p.mini else 1)
            return
        else:
            if p.hold and p.unused:
                p.unused = False
                p.g = g = -g
                p.vy *= 0.8
            p.vy -= (0.6 if p.mini else 0.4) * gr * DTS * g
        up, dn = 8.0 / s, (8.0 if m == "swing" else 6.4) / s
        lo, hi = (-dn, up) if g > 0 else (-up, dn)
        p.vy = max(lo, min(hi, p.vy))
        return
    gm = {"ball": 0.6, "spider": 0.6, "robot": 0.9}.get(m, 1.0)
    sm = 0.8 if p.mini else 1.0
    wants = p.hold and (m == "cube" or p.unused)
    if wants and p.ground:
        if m == "spider":
            p.unused = p.queued = False
            _teleport(p, world)
            return
        p.rising, p.ground, p.noboost, p.charge = True, False, False, 0.0
        p.vy = g * ys * sm * (0.5 if m == "robot" else 1.0)
        p.unused = False
        if m == "ball":
            flip(p, -g)
            p.vy *= 0.6
        p.queued = False
        return
    if p.rising:
        if m == "robot" and p.hold and not p.noboost and p.charge < 1.5:
            p.charge += DTS * 0.1
        else:
            p.vy -= gr * DTS * g * gm
        if falling(p):
            p.rising = p.ground = False
    else:
        if p.vy * g < -gr * 2:
            p.ground = False
        p.vy -= gr * DTS * g * gm
        if p.vy * g < -15:
            p.vy = -15.0 * g


def _teleport(p, world):
    d, hw = p.g, p.half
    edge = p.y + d * hw
    best = None
    for idx, it, r in world.near(p.x):
        if it["id"] not in (BLOCK, SPIKE, SMALL):
            continue
        if it.get("anim"):
            dx, dy = offset(it, p.t, p.events)
            r = (r[0] + dx, r[1] + dy, r[2] + dx, r[3] + dy)
        if r[0] < p.x + hw - 1 and r[2] > p.x - hw + 1:
            dist = ((r[1] if d > 0 else r[3]) - edge) * d
            if dist >= -1e-3 and (best is None or dist < best[0]):
                best = (dist, it)
    bound = p.ceil if d > 0 else p.floor
    bd = None if bound is None else (bound - edge) * d
    if best is None and bd is None:
        p.dead, p.why = True, "araña al vacío"
        return
    p.g = -p.g
    p.rising, p.vy, p.ground = False, 0.0, True
    if best is not None and (bd is None or best[0] <= bd):
        p.y = edge + d * best[0] - d * hw
        if best[1]["id"] != BLOCK:
            p.dead, p.why = True, f"araña a un pico x={best[1]['x']}"
    else:
        p.y = bound - d * hw


HALVE = ("ship", "ufo", "wave", "swing")


def set_mode(p, mode, y):
    if p.mode == mode:
        return
    for m in (p.mode, mode):
        if m in HALVE:
            p.vy *= 0.5
    p.mode, p.ground, p.unused, p.dash = mode, False, False, None
    p.charge, p.noboost = 1.5, True
    z = ZONE.get(mode)
    if z is None:
        p.floor, p.ceil = 0.0, None
    else:
        p.floor = max(0.0, math.floor((y - z / 2) / 30) * 30)
        p.ceil = p.floor + z


def _land(p):
    p.vy, p.ground, p.rising, p.queued = 0.0, True, False, False


def _solid(p, r):
    hw = p.half
    if p.mode == "wave":
        p.dead, p.why = True, f"ola tocó bloque ({(r[0] + r[2]) / 2:.0f},{(r[1] + r[3]) / 2:.0f})"
        return
    fly = p.mode in FLYERS
    snap = 6.0 if fly else 10.0
    if (p.g > 0 or fly) and p.vy <= 0 and p.y - hw >= r[3] - snap:
        p.y = r[3] + hw
        _land(p) if p.g > 0 else setattr(p, "vy", 0.0)
        return
    if (p.g < 0 or fly) and p.vy >= 0 and p.y + hw <= r[1] + snap:
        p.y = r[1] - hw
        _land(p) if p.g < 0 else setattr(p, "vy", 0.0)
        return
    i = 0.3 * hw
    if overlap((p.x - i, p.y - i, p.x + i, p.y + i), r):
        p.dead, p.why = True, f"chocó bloque ({(r[0] + r[2]) / 2:.0f},{(r[1] + r[3]) / 2:.0f})"


ORB_PINK = {"ship": 0.37, "ufo": 0.42, "ball": 0.77}
ORB_RED = {"ship": 1.0, "ufo": 1.02, "ball": 1.34, "robot": 1.28, "spider": 1.34}
PAD = {"yellow": {}, "pink": {"ship": 0.35, "ufo": 0.4, "ball": 0.7}, "red": {"ship": 0.63, "ufo": 0.6}}
PAD_D = {"yellow": 1.0, "pink": 0.65, "red": 1.25, "blue": 0.8}


def _orb(p, kind, it):
    ys, sm = SPEED[p.speed][0], 0.8 if p.mini else 1.0
    p.queued = p.unused = False
    if kind == "toggle":
        p.events = p.events + ((it["event"], p.t),)
        return
    if kind == "dash":
        p.dash = math.tan(math.radians(it.get("angle", 0)))
        p.vy = 0.0
        return
    if kind == "black":
        p.vy = -p.g * (14.0 * (0.8 if p.mode == "ufo" else 1) if p.mode in FLYERS else 15.0)
        return
    p.rising, p.ground, p.noboost = True, False, True
    v = ys * sm
    if kind == "blue":
        v *= 0.8
    elif kind == "green":
        v *= 0.7 if p.mode == "ship" else 1.0
        flip(p, -p.g)
    elif kind == "pink":
        v *= ORB_PINK.get(p.mode, 0.72)
    elif kind == "red":
        v *= ORB_RED.get(p.mode, 1.38)
    elif p.mode == "robot":
        v *= 0.9
    p.vy = p.g * v
    if p.mode in ("ball", "spider"):
        p.vy *= 0.7
    elif p.mode == "swing":
        p.vy *= 0.6
    if kind == "blue":
        flip(p, -p.g)


def substep(p, world):
    p.n += 1
    _jump(p, world)
    if p.dead:
        return
    vx = SPEED[p.speed][2]
    p.x += vx
    if p.dash is not None:
        p.vy = 0.0
        p.y += vx * p.dash
    else:
        p.y += DTS * p.vy
    hw = p.half
    if p.ceil is None:
        if p.y < hw:
            if p.g < 0:
                p.dead, p.why = True, "invertido tocó el piso"
                return
            p.y = hw
            _land(p)
        elif p.y > 900:
            p.dead, p.why = True, "se fue al cielo"
            return
    else:
        if p.y < p.floor + hw:
            p.y = p.floor + hw
            _land(p) if p.g > 0 else setattr(p, "vy", 0.0)
        elif p.y > p.ceil - hw:
            p.y = p.ceil - hw
            _land(p) if p.g < 0 else setattr(p, "vy", 0.0)
    me = (p.x - hw, p.y - hw, p.x + hw, p.y + hw)
    haz = []
    for idx, it, r in world.near(p.x):
        if it.get("anim"):
            dx, dy = offset(it, p.t, p.events)
            r = (r[0] + dx, r[1] + dy, r[2] + dx, r[3] + dy)
        oid = it["id"]
        if oid == BLOCK and p.ground and it.get("anim"):    # piso que sube o baja: el jugador va pegado
            pass
        if not overlap(me, r):
            continue
        if oid in (SPIKE, SMALL):
            haz.append((it, r))
            continue
        if oid == BLOCK:
            _solid(p, r)
            if p.dead:
                return
            me = (p.x - hw, p.y - hw, p.x + hw, p.y + hw)
            continue
        if idx in p.used:
            continue
        if oid in ORBS:
            if p.queued and p.hold:
                p.used = p.used | {idx}
                p.log = p.log + ((p.x, ORBS[oid]),)
                _orb(p, ORBS[oid], it)
            continue
        if oid == 67 and (it.get("flip", False) != (p.g < 0)):
            continue
        p.used = p.used | {idx}
        if oid in PORTALS:
            set_mode(p, PORTALS[oid], it["y"])
        elif oid in SPEED_IDS:
            p.speed = SPEED_IDS[oid]
        elif oid == GRAV_DOWN:
            flip(p, 1)
        elif oid == GRAV_UP:
            flip(p, -1)
        elif oid in (NORMAL_SIZE, MINI_SIZE):
            p.mini = oid == MINI_SIZE
        elif oid == COIN:
            p.coins = p.coins | {it["coin"]}
        elif oid in PADS:
            kind = PADS[oid]
            v = p.g * 16 * PAD.get(kind, {}).get(p.mode, PAD_D[kind]) * (0.8 if p.mini else 1)
            if p.mode in ("ball", "spider", "swing"):
                v *= 0.6
            p.vy, p.rising, p.ground, p.noboost = v, True, False, True
            if kind == "blue":
                flip(p, -p.g)
        hw = p.half
    for it, r in haz:
        if overlap(me, r):
            p.dead, p.why = True, f"pico ({it['x']:.0f},{it['y']:.0f})"
            return


def frame(p, hold, world):
    q = p.clone()
    if hold and not q.hold:
        press(q)
    elif not hold and q.hold:
        release(q)
    for _ in range(SUB):
        substep(q, world)
        if q.dead:
            break
    return q


def frame_at(t):
    """Primer cuadro en el que ya pasó el segundo t."""
    return int(math.ceil(t * 60 - 1e-6))


def curve(points):
    pts = sorted(points)
    xs = [a for a, _ in pts]

    def fn(x):
        if x <= xs[0]:
            return pts[0][1]
        if x >= xs[-1]:
            return pts[-1][1]
        i = bisect.bisect_right(xs, x)
        (xa, ya), (xb, yb) = pts[i - 1], pts[i]
        return ya + (yb - ya) * ease("sine", (x - xa) / (xb - xa))
    return fn


def beam(world, p0, frames, guide, width=70):
    """Busca qué botones apretar, cuadro por cuadro, para seguir la guía sin morir."""
    layer = [(p0, -1, p0.hold)]
    hist = []
    for f in range(frames):
        cand = {}
        for pi, (p, _, _) in enumerate(layer):
            for h in (False, True):
                q = frame(p, h, world)
                if q.dead:
                    continue
                key = (round(q.y / 2), round(q.vy / 0.5), q.hold, q.g)
                sc = abs(q.y - guide(q.x)) + (2.0 if h != p.hold else 0)
                if key not in cand or sc < cand[key][0]:
                    cand[key] = (sc, q, pi, h)
        if not cand:
            return None, layer[0][0]
        hist.append(layer)
        layer = [(q, pi, h) for _, q, pi, h in sorted(cand.values(), key=lambda c: c[0])[:width]]
    out, e = [], layer[0]
    last = e[0]
    for f in range(frames - 1, -1, -1):
        out.append(e[2])
        e = hist[f][e[1]]
    return out[::-1], last
