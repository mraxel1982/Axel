"""Vuelve a jugar ABISMO con TODO ya puesto: camino principal, caminos alternos, márgenes de cada clic."""
from __future__ import annotations

import multiprocessing as mp
import sys

import ab_physics as ph
from ab_gameplay import build
from ab_song import K, T, X

C = build()
END = C.f


def play(holds, p=None, f=0, end=END, world=None, keep=None):
    p = p or ph.P(x=0.0)
    w = world or C.world
    while f < end:
        p = ph.frame(p, f in holds, w)
        f += 1
        if keep is not None:
            keep[f] = p
        if p.dead:
            return False, p, f
    return True, p, f


def presses(holds):
    """[(cuadro en que aprieta, cuadro en que suelta)]"""
    out, on = [], None
    for f in range(END + 2):
        if f in holds and on is None:
            on = f
        elif f not in holds and on is not None:
            out.append((on, f))
            on = None
    return out


def window(args):
    """Cuántos cuadros antes / después se puede apretar sin morir en los siguientes 1.6 beats."""
    holds, i, p0, f0, mode, dash = args
    pr = presses(holds)
    a, b = pr[i]
    lim = pr[i + 1][0] if i + 1 < len(pr) else END
    fly = mode in ("ship",)
    if fly:
        return None
    res = [0, 0]
    for side, sg in ((0, -1), (1, 1)):
        for d in range(1, 13):
            h = {f for f in holds if not a <= f < b} | set(range(a + sg * d, b + sg * d))
            if i and a - d <= pr[i - 1][1]:
                break
            if a + d >= lim - 1 and sg > 0:
                break
            end = min(END, max(lim + 2, b + 16))
            ok, q, _ = play(h, p0, f0, end=min(end, lim + 1 if lim > b + 4 else end))
            if not ok:
                break
            # y que después todavía se pueda seguir con el siguiente clic
            ok2, q2, _ = play(h, p0, f0, end=min(END, lim + 26))
            if not ok2:
                break
            res[side] = d
    return K(p0.x + (a - f0) * ph.SPEED[p0.speed][2] * 4), mode, res


def skip(args):
    """¿Qué pasa si NO aprietas ese clic? Si no pasa nada, el clic sobra."""
    holds, i, p0, f0, mode, _ = args
    a, b = presses(holds)[i]
    ok, q, _ = play({f for f in holds if not a <= f < b}, p0, f0, end=min(END, b + 140))
    return K(p0.x + (a - f0) * ph.SPEED[p0.speed][2] * 4), mode, ok


def main():
    holds = {f for f, h in C.holds.items() if h}
    keep = {0: ph.P(x=0.0)}
    ok, p, f = play(holds, keep=keep)
    print("camino principal:", "PASA" if ok else f"MUERE beat {K(p.x):.2f} {p.why}", "beat final", round(K(p.x), 1),
          "monedas", sorted(p.coins))
    if not ok:
        return
    bad = C.missed()
    print("portales sin tocar:", bad)
    for m in (3, 5, 7):
        w = ph.World(C.world.items, inflate=m)
        ok, q, _ = play(holds, world=w)
        print(f"con bloques y picos {m} u más grandes:", "pasa" if ok else f"muere beat {K(q.x):.2f}: {q.why}")
    jobs = []
    for r in C.routes:
        h = {x for x in holds if not r["f0"] <= x < r["f1"]} | r["holds"]
        k2 = {0: ph.P(x=0.0)}
        ok, q, _ = play(h, keep=k2)
        print("camino", r["name"], "PASA" if ok else f"MUERE beat {K(q.x):.2f} {q.why}", "monedas", sorted(q.coins))
        r["all"] = h
        if not ok:
            continue
        for i, (a, b) in enumerate(presses(h)):
            if r["f0"] <= a < r["f1"]:
                jobs.append((h, i, k2[max(0, a - 16)], max(0, a - 16), k2[a].mode, False))
    for i, (a, b) in enumerate(presses(holds)):
        jobs.append((holds, i, keep[max(0, a - 16)], max(0, a - 16), keep[a].mode, False))
    with mp.Pool() as pool:
        res = [r for r in pool.map(window, jobs, chunksize=4) if r]
        sk = pool.map(skip, jobs, chunksize=4)
    res.sort()
    print("clics que se pueden ignorar sin morir:", [(round(k, 1), m) for k, m, ok in sorted(sk) if ok and m not in ("ship", "wave")])
    tot = [a + b + 1 for _, _, (a, b) in res]
    print("clics medidos:", len(res), "margen mínimo:", min(tot), "cuadros; promedio", round(sum(tot) / len(tot), 1))
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    for k, m, (a, b) in res:
        if a + b + 1 < lim or a < 3 or b < 3:
            print(f"   beat {k:7.2f} {m:7s} antes {a} / después {b}")


if __name__ == "__main__":
    main()
