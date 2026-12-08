"""Simulador de física para comprobar que el nivel se puede pasar.

Sigue el código de OpenGD (PlayerObject.cpp / PlayLayer.cpp), que reproduce la física de GD 2.1:
4 subpasos por cuadro a 60 FPS, gravedad 0.958199, salto 11.180032, velocidad 1x = 5.77*0.9.
Coordenadas de GD: el piso está en y=0 y la posición del jugador es el centro de su caja de 30x30.

Uso:  python3 sim.py            -> corre todo el nivel y reporta márgenes de cada clic
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, replace

import gameplay as gp

G = 0.958199
JUMP = 11.180032
STEP = 0.25            # subpaso (en cuadros)
DTS = STEP * 0.9       # dtSlow
VX_SUB = STEP * 5.77 * 0.9
FPS = 60

# hitboxes (ancho, alto) centradas en el objeto
HITBOX = {
    1: (30, 30), 8: (6, 12),
    35: (25, 4), 67: (25, 6), 140: (25, 5), 1332: (29, 7),
    36: (36, 36), 84: (36, 36), 141: (36, 36), 1022: (36, 36), 1333: (36, 36),
    12: (34, 86), 13: (34, 86), 47: (34, 86), 111: (34, 86), 660: (34, 86),
    10: (25, 75), 11: (25, 75),
}


@dataclass(frozen=True)
class P:
    x: float
    y: float = 15.0
    vy: float = 0.0
    mode: str = "cube"
    grav: int = 1
    on_ground: bool = True
    rising: bool = False
    btn: bool = False       # el dedo del jugador (físico)
    holding: bool = False   # lo que el juego cree (la bola lo apaga al usarlo)
    just_held: bool = False
    queued: bool = False
    dead: bool = False
    floor: float = 0.0
    ceil: float = 99999.0
    used: frozenset = frozenset()
    why: str = ""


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


def falling(p: P, vy):
    return vy > G if p.grav < 0 else vy < G


def press(p: P) -> P:
    return replace(p, btn=True, holding=True, just_held=True, queued=True)


def release(p: P) -> P:
    return replace(p, btn=False, holding=False, just_held=False, queued=False)


def update_jump(p: P) -> P:
    vy = p.vy
    grav = p.grav
    rising, on_ground, holding, just_held, queued = p.rising, p.on_ground, p.holding, p.just_held, p.queued
    flip = None
    if p.mode in ("ship", "ufo"):
        if p.mode == "ship":
            acc = 0.8
            if holding:
                acc = -1.0
            if not holding and not falling(p, vy):
                acc = 1.2
            boost = 0.5 if (holding and falling(p, vy)) else 0.4
            vy -= G * DTS * grav * acc * boost
        else:
            if holding and just_held:
                just_held = False
                vy = grav * 7.0
            mult = 0.8 if falling(p, vy) else 1.2
            vy -= G * DTS * grav * mult * 0.5
        lo, hi = (-6.4, 8.0) if grav > 0 else (-8.0, 6.4)
        vy = max(lo, min(hi, vy))
    elif p.mode == "wave":
        vy = (VX_SUB / DTS) * (1 if holding else -1) * grav
    else:
        gm = 0.6 if p.mode == "ball" else 1.0
        if holding and on_ground:
            rising = True
            on_ground = False
            vy = grav * JUMP
            if p.mode == "ball":
                flip = -grav
                holding = False
            else:
                queued = False  # (no hay orbe tocado al saltar del piso)
        else:
            if rising:
                vy -= G * DTS * grav * gm
                if falling(replace(p, vy=vy), vy):
                    rising = False
                    on_ground = False
            else:
                if grav > 0 and vy < -G * 2:
                    on_ground = False
                if grav < 0 and vy > G * 2:
                    on_ground = False
                vy -= G * DTS * grav * gm
                vy = min(vy, 15.0) if grav < 0 else max(vy, -15.0)
    p = replace(p, vy=vy, rising=rising, on_ground=on_ground, holding=holding, just_held=just_held,
                queued=queued)
    if flip is not None:
        p = flip_gravity(p, flip)
        p = replace(p, vy=p.vy * 0.6)
    return p


def flip_gravity(p: P, grav: int) -> P:
    if p.grav != grav:
        return replace(p, grav=grav, vy=p.vy / 2)
    return p


def hit_ground(p: P) -> P:
    return replace(p, vy=0.0, on_ground=True, queued=False)


def set_mode(p: P, mode: str, portal_y: float) -> P:
    if p.mode == mode:
        return p
    vy = p.vy / 2 if mode == "ship" else p.vy
    floor, ceil = 0.0, 99999.0
    if mode in ("ship", "ufo", "wave"):
        assert portal_y < 180, f"portal de {mode} demasiado alto: {portal_y}"
        floor, ceil = 0.0, 300.0
    elif mode == "ball":
        assert portal_y < 150, f"portal de bola demasiado alto: {portal_y}"
        floor, ceil = 0.0, 240.0
    return replace(p, mode=mode, vy=vy, on_ground=False, floor=floor, ceil=ceil)


def substep(p: P, world: World) -> P:
    p = update_jump(p)
    p = replace(p, x=p.x + VX_SUB, y=p.y + DTS * p.vy)
    # límites del piso / zona
    if p.mode == "cube":
        if p.y < 15:
            if p.grav < 0:
                return replace(p, dead=True, why="cubo invertido tocó el piso")
            p = hit_ground(replace(p, y=15.0))
        elif p.y > 1200:
            return replace(p, dead=True, why="se fue al cielo")
    else:
        if p.y < p.floor + 15:
            p = replace(p, y=p.floor + 15)
            p = hit_ground(p) if p.grav > 0 else replace(p, vy=0.0)
        if p.y > p.ceil - 15:
            p = replace(p, y=p.ceil - 15)
            p = hit_ground(p) if p.grav < 0 else replace(p, vy=0.0)
    outer = (p.x - 15, p.y - 15, p.x + 15, p.y + 15)
    hazards = []
    for idx, it, rect in world.near(p.x):
        if not overlap(outer, rect):
            continue
        kind = it["kind"]
        if kind == "spike":
            hazards.append((it, rect))
            continue
        if kind == "block":
            p = collide_block(p, rect)
            if p.dead:
                return p
            outer = (p.x - 15, p.y - 15, p.x + 15, p.y + 15)
            continue
        if idx in p.used:
            continue
        oid = it["id"]
        if kind == "portal":
            p = replace(p, used=p.used | {idx})
            if oid in gp.PORTAL_MODE:
                p = set_mode(p, gp.PORTAL_MODE[oid], it["y"])
            elif oid == gp.P_GRAV_NORMAL:
                p = flip_gravity(p, 1)
            elif oid == gp.P_GRAV_FLIP:
                p = flip_gravity(p, -1)
        elif kind == "pad":
            force = {35: 1.0, 140: 0.65, 1332: 1.25, 67: 0.8}[oid]
            vy = p.grav * 16 * force
            if p.mode == "ball":
                vy *= 0.6
            p = replace(p, vy=vy, rising=True, on_ground=False, used=p.used | {idx})
            if oid == 67:
                p = flip_gravity(p, -p.grav)
        elif kind == "orb":
            if p.queued and p.holding:
                v = JUMP
                if oid == 141:
                    v *= 0.77 if p.mode == "ball" else 0.72
                elif oid == 84:
                    v *= 0.8
                p = replace(p, vy=v * p.grav, rising=True, on_ground=False, queued=False,
                            used=p.used | {idx})
                if p.mode == "ball":
                    p = replace(p, holding=False, vy=p.vy * 0.7)
                if oid == 84:
                    p = flip_gravity(p, -p.grav)
    for it, rect in hazards:
        if overlap(outer, rect):
            return replace(p, dead=True, why=f"pico en x={it['x']} y={it['y']}")
    return p


def collide_block(p: P, rect) -> P:
    minx, miny, maxx, maxy = rect
    inner = (p.x - 3.75, p.y - 3.75, p.x + 3.75, p.y + 3.75)
    flyer = p.mode in ("ship", "ufo")
    if p.mode == "wave":
        return replace(p, dead=True, why=f"ola tocó bloque en ({(minx+maxx)/2:.0f},{(miny+maxy)/2:.0f})")
    # caer sobre la cara de arriba (gravedad normal, o nave/ovni)
    if (p.grav > 0 or flyer) and p.vy <= 0 and p.y - 3.75 >= maxy:
        p = replace(p, y=maxy + 15)
        return hit_ground(p) if p.grav > 0 else replace(p, vy=0.0)
    # chocar con la cara de abajo (gravedad invertida, o nave/ovni)
    if (p.grav < 0 or flyer) and p.vy >= 0 and p.y + 3.75 <= miny:
        p = replace(p, y=miny - 15)
        return hit_ground(p) if p.grav < 0 else replace(p, vy=0.0)
    if overlap(inner, rect):
        return replace(p, dead=True, why=f"chocó bloque en ({(minx+maxx)/2:.0f},{(miny+maxy)/2:.0f})")
    return p


def frame(p: P, hold: bool, world: World) -> P:
    if hold and not p.btn:
        p = press(p)
    elif not hold and p.btn:
        p = release(p)
    for _ in range(4):
        p = substep(p, world)
        if p.dead:
            return p
    return p


VX_FRAME = 4 * VX_SUB
START_X = 0.0


def frame_of_x(x: float) -> int:
    """Cuadro en el que el jugador llega a x (empieza en START_X)."""
    return int(math.ceil((x - START_X) / VX_FRAME))


def run(world, p, holds, f0, f1):
    """Corre de f0 a f1 con la lista de botones holds[f]. Regresa (estado, cuadro de muerte o None)."""
    for f in range(f0, f1):
        p = frame(p, holds[f], world)
        if p.dead:
            return p, f
    return p, None


# --- búsqueda para modos voladores -------------------------------------------------------
def guide_fn(points):
    pts = sorted(points)

    def fn(x):
        if x <= pts[0][0]:
            return pts[0][1]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            if xa <= x <= xb:
                return ya + (yb - ya) * (x - xa) / (xb - xa)
        return pts[-1][1]
    return fn


def beam_search(world, p0, f0, f1, guide, width=250):
    """Busca botones cuadro por cuadro que sobrevivan de f0 a f1 siguiendo una guía."""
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
    # reconstruir el mejor camino
    holds = []
    idx = 0
    entry = layer[idx]
    for f in range(f1 - 1, f0 - 1, -1):
        p, parent, hold = entry
        holds.append(hold)
        if f > f0:
            entry = history[f - f0][parent]
    holds.reverse()
    return holds, None


# --- recorrido completo ------------------------------------------------------------------
def plan_level(g, world, inflate_world=None, verbose=True):
    """Arma la lista de botones para TODO el nivel: clics en los beats para cubo/bola y búsqueda
    para nave/ovni/ola. Regresa (holds, estados por cuadro)."""
    total_frames = frame_of_x(gp.END_X) + 5
    holds = [False] * total_frames
    for k, what in g.clicks:
        f = frame_of_x(gp.X(k))
        for i in range(3):
            holds[f + i] = True
    p = P(x=START_X)
    f = 0
    guides = {k0: guide for k0, k1, guide in g.guides}
    for k0, k1, mode in gp.SECTIONS:
        fa, fb = f, min(frame_of_x(gp.X(k1)), total_frames)
        if mode in ("ship", "ufo", "wave"):
            pts = [(gp.X(k0), 90.0)] + guides[k0] + [(gp.X(k1) - 60, 90.0), (gp.X(k1) + 60, 90.0)]
            path, fail = beam_search(inflate_world or world, p, fa, fb, guide_fn(pts))
            if path is None:
                if verbose:
                    print(f"  [{mode} {k0}-{k1}] SIN CAMINO (falla en x={START_X + fail * VX_FRAME:.0f}, beat {(START_X + fail*VX_FRAME - gp.BX0)/gp.BEAT:.2f})")
                return None
            holds[fa:fb] = path
        p, dead = run(world, p, holds, fa, fb)
        if dead is not None:
            if verbose:
                x = START_X + dead * VX_FRAME
                print(f"  [{mode} {k0}-{k1}] MUERE en x={x:.0f} (beat {(x - gp.BX0) / gp.BEAT:.2f}): {p.why}")
            return None
        f = fb
    return holds


def click_windows(g, world, holds):
    """Para cada clic de cubo/bola: cuántos cuadros antes/después se puede hacer y aun pasar."""
    total = len(holds)
    # estados de referencia en cada cuadro
    states = [P(x=START_X)]
    p = states[0]
    for f in range(total):
        p = frame(p, holds[f], world)
        states.append(p)
    results = []
    for k, what in g.clicks:
        f = frame_of_x(gp.X(k))
        # sección que contiene el clic
        k_end = next(k1 for k0, k1, m in gp.SECTIONS if k0 <= k < k1)
        f_end = min(frame_of_x(gp.X(min(k + 4, k_end))), total)
        ok = []
        for d in range(-14, 15):
            h = list(holds)
            for i in range(3):
                h[f + i] = False
            for i in range(3):
                if 0 <= f + d + i < total:
                    h[f + d + i] = True
            start = max(0, min(f, f + d) - 2)
            q, dead = run(world, states[start], h, start, f_end)
            same = dead is None and abs(q.y - states[f_end].y) < 0.5 and q.grav == states[f_end].grav
            ok.append((d, same))
        good = [d for d, s in ok if s]
        # ventana contigua que contiene el 0
        lo = hi = None
        if 0 in good:
            lo = hi = 0
            while lo - 1 in good:
                lo -= 1
            while hi + 1 in good:
                hi += 1
        results.append((k, what, lo, hi))
    return results


def main():
    g = gp.build()
    world = World(g.items)
    print(f"objetos de gameplay: {len(g.items)}")
    print("== recorrido con margen de 4 unidades en voladores ==")
    holds = plan_level(g, world, inflate_world=World(g.items, inflate=4))
    if holds is None:
        print("== reintento sin margen ==")
        holds = plan_level(g, world)
        if holds is None:
            print("NIVEL IMPOSIBLE (según el simulador)")
            return 1
    print("nivel completo OK")
    bad = 0
    for k, what, lo, hi in click_windows(g, world, holds):
        width = None if lo is None else hi - lo + 1
        flag = ""
        if width is None or width < 4:
            flag = "  <-- REVISAR"
            bad += 1
        print(f"  beat {k:>6} {what:5}: ventana {lo} .. {hi} cuadros ({width}){flag}")
    print("clics a revisar:", bad)
    return 0


if __name__ == "__main__":
    sys.exit(main())
