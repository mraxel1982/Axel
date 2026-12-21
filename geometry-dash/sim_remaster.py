"""Prueba con física que el recorrido del remaster se puede pasar y mide el margen de cada clic.

Uso:
    python3 sim_remaster.py           recorrido completo + ventanas de cada clic
    python3 sim_remaster.py --fast    solo el recorrido (sin ventanas)

Cubo, bola, robot y araña usan los clics "ideales" de gameplay_r.py (en los golpes de la canción).
Nave, ovni, ola y swing se resuelven con una búsqueda cuadro por cuadro que sigue una guía y deja
un margen extra alrededor de bloques y picos (primero 6 unidades, luego 4, 2 y 0).
"""
from __future__ import annotations

import sys

import physics as ph
import gameplay_r as gp
from close_to_me import X, K

START_X = 0.0
MARGINS = (6, 4, 2, 0)


def fx(x: float) -> int:
    return ph.frame_of_x(x, START_X)


def xf(f: int) -> float:
    return START_X + f * ph.VX_FRAME


def base_holds(g, total):
    holds = [False] * total
    for k, what, hold in g.clicks:
        f = fx(X(k))
        for i in range(hold):
            holds[f + i] = True
    return holds


def plan_level(g, world, verbose=True, width=160):
    total = fx(gp.END_X) + 20
    holds = base_holds(g, total)
    p = ph.P(x=START_X)
    f = 0
    margins = []
    for k0, k1, mode in gp.SECTIONS:
        fa, fb = f, min(fx(X(k1)), total)
        if mode in ph.FLYERS:
            fe = fx(X(k1) - 50)          # se deja de dirigir antes del portal siguiente
            pts = [(X(k0), 90.0)] + g.guides.get(k0, []) + [(X(k1) - 100, 90.0), (X(k1) + 60, 90.0)]
            guide = ph.guide_fn(pts)
            path = None
            for m in MARGINS:
                w = ph.World(g.items, inflate=m) if m else world
                path, fail = ph.beam_search(w, p, fa, fe, guide, width=width)
                if path is not None:
                    margins.append((k0, k1, mode, m))
                    break
            if path is None:
                if verbose:
                    print(f"  [{mode} {k0}-{k1}] SIN CAMINO: se atora en x={xf(fail):.0f} (beat {K(xf(fail)):.2f})")
                return None, margins
            holds[fa:fe] = path
            for i in range(fe, fb):
                holds[i] = False
        p, dead = ph.run(world, p, holds, fa, fb)
        if dead is not None:
            if verbose:
                print(f"  [{mode} {k0}-{k1}] MUERE en x={xf(dead):.0f} (beat {K(xf(dead)):.2f}): {p.why}")
            return None, margins
        if verbose:
            print(f"  [{mode:6} {k0:3}-{k1:3}] ok  (sale como {p.mode}, y={p.y:.0f})")
        f = fb
    p, dead = ph.run(world, p, holds, f, total)
    if dead is not None:
        if verbose:
            print(f"  [final] MUERE en x={xf(dead):.0f} (beat {K(xf(dead)):.2f}): {p.why}")
        return None, margins
    return holds, margins


def states_of(world, holds):
    p = ph.P(x=START_X)
    out = [p]
    for h in holds:
        p = ph.frame(p, h, world)
        out.append(p)
    return out


def click_windows(g, world, holds, states=None, span=14):
    """Para cada clic de cubo/bola/robot/araña: cuántos cuadros antes y después se puede hacer y
    terminar igual (misma altura, gravedad y modo 4 beats después)."""
    total = len(holds)
    states = states or states_of(world, holds)
    out = []
    for k, what, hold in g.clicks:
        f = fx(X(k))
        k_end = next(k1 for k0, k1, m in gp.SECTIONS if k0 <= k < k1)
        crosses = k + 4 > k_end
        f_end = min(fx(X(min(k + 4, k_end + 1))), total)
        good = set()
        for d in range(-span, span + 1):
            h = list(holds)
            for i in range(hold):
                h[f + i] = False
            for i in range(hold):
                if 0 <= f + d + i < total:
                    h[f + d + i] = True
            start = max(0, min(f, f + d) - 2)
            q, dead = ph.run(world, states[start], h, start, f_end)
            ref = states[f_end]
            if dead is None and q.mode == ref.mode and (crosses or (abs(q.y - ref.y) < 0.5 and q.grav == ref.grav)):
                good.add(d)
        lo = hi = None
        if 0 in good:
            lo = hi = 0
            while lo - 1 in good:
                lo -= 1
            while hi + 1 in good:
                hi += 1
        out.append((k, what, lo, hi))
    return out


def main(argv):
    g = gp.build()
    world = ph.World(g.items)
    counts = {}
    for it in g.items:
        counts[it["kind"]] = counts.get(it["kind"], 0) + 1
    print("objetos de gameplay:", len(g.items), counts)
    holds, margins = plan_level(g, world)
    if holds is None:
        print("NIVEL IMPOSIBLE (según el simulador)")
        return 1
    print("recorrido completo OK")
    for k0, k1, mode, m in margins:
        print(f"  {mode:6} {k0:3}-{k1:3}: pasa con margen de {m} unidades")
    if "--fast" in argv:
        return 0
    bad = 0
    rows = click_windows(g, world, holds)
    for k, what, lo, hi in rows:
        width = None if lo is None else hi - lo + 1
        flag = ""
        if width is None or width < 5:
            flag = "  <-- REVISAR"
            bad += 1
        print(f"  beat {k:>7} {what:5}: ventana {lo} .. {hi} cuadros ({width}){flag}")
    widths = [hi - lo + 1 for _, _, lo, hi in rows if lo is not None]
    print(f"clics: {len(rows)}  a revisar: {bad}  ventana mínima: {min(widths) if widths else None}")
    return 0 if bad == 0 else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
