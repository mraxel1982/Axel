"""Busca atajos: ¿con cuántos toques MENOS de los pensados se puede pasar cada tramo?

Prueba muchísimas maneras de jugar a la vez y se queda con la que menos toca. Si un tramo se pasa casi sin
tocar (por ejemplo, corriendo por el piso debajo de los muelles), ahí hay un atajo.

  ABISMO_SONG=orbit python3 ab_shortcut.py [beat inicial] [beat final]
"""
from __future__ import annotations

import multiprocessing as mp
import sys

import ab_physics as ph
from ab_level import build
from ab_song import K, T, X

C = build()
STEP, CAP, WIN, PASO = 3, 500, 12, 6     # cada cuántos cuadros se decide, jugadas vivas, tramo y avance (beats)


TIERRA = ("cube", "robot", "ball", "spider", "ufo")
LARGO = {"robot": 18}                    # aquí mantener apretado brinca solo: se cuenta cada salto como un toque


def key(p, c):
    return (c // 3, p.mode, p.g, p.speed, p.mini, p.hold, p.ground, round(p.x / 24), round(p.y / 7), round(p.vy / 2.5), p.dash is not None)


def tramo(k0):
    f0, f1 = ph.frame_at(T(k0)), min(C.f, ph.frame_at(T(k0 + WIN)))
    p = ph.P(x=0.0)
    for f in range(f0):
        p = ph.frame(p, bool(C.holds.get(f)), C.world)
    live = {key(p, 0): (0, p, (), 0)}
    for f in range(f0, f1):
        new = {}
        for n, q, hist, c in live.values():
            opts = [q.hold] if (f - f0) % STEP else [q.hold, not q.hold]
            if q.hold and q.mode in TIERRA and c >= LARGO.get(q.mode, 9):
                opts = [False]
            for h in opts:
                r = ph.frame(q, h, C.world)
                if r.dead or abs(K(r.x) - K(C.trace[f + 1][0])) > 3:
                    continue
                m = n + (h and not q.hold)
                cc = min(c + 1, 18) if h else 0
                kk = key(r, cc)
                if kk not in new or new[kk][0] > m:
                    new[kk] = (m, r, hist + ((round(K(q.x), 1), round(q.y)),) if h and not q.hold else hist, cc)
        live = dict(sorted(new.items(), key=lambda t: t[1][0])[:CAP])
        if not live:
            return k0, None, 0, ()
    n, q, hist, _ = min(live.values(), key=lambda t: t[0])
    plan = sum(1 for k, *_ in C.clicks if k0 <= k < k0 + WIN)
    return k0, n, plan, hist


def main():
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0
    b = float(sys.argv[2]) if len(sys.argv) > 2 else K(C.trace[-1][0]) - 4
    ks = [a + PASO * i for i in range(int((b - a) / PASO) + 1)]
    with mp.Pool(4) as pool:
        for k0, n, plan, hist in pool.imap(tramo, ks):
            flag = " <-- ATAJO" if n is not None and n <= plan * .5 else ""
            print(f"{k0:6.1f}-{k0 + WIN:<6.1f} {C.mode_at(X(k0)) or '':6s} pensados {plan:2d}  mínimo {n}{flag}  {hist if flag else ''}", flush=True)


if __name__ == "__main__":
    main()
