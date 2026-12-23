"""Calle, autopista o tunel que avanza de verdad: cada modulo (farola, torre, rayas, senal) es un grupo que nace en el punto de fuga y crece alrededor
de el siguiendo la perspectiva exacta (tamano = 1/distancia). Cada modulo se usa una vez: nada se repite igual y nadie pasa por delante de quien no debe."""
from vec import *
def fit(a, b):
    """de la distancia a a la b a velocidad constante: factor de escala y exponente del 'Ease In' que mejor imita 1/z."""
    F = a / b; best = (9, 2)
    for i in range(0, 260):
        r = 1 + i * .01; e = 0
        for u in (.2, .4, .6, .8): z = a - (a - b) * u; e += (((a / z) / (1 + (F - 1) * u ** r)) - 1) ** 2
        if e < best[0]: best = (e, r)
    return F, round(best[1], 2)
class Via:
    def __init__(s, sh, t0, t1, per, vp=(0, 0), f=300, h=1.05, D=24, S=8, near=.2, cuts=(4, 2, 1, .5), k=1.0):
        """per: segundos por modulo. vp: punto de fuga. h: altura de la camara (m). D: metros entre modulos. S: a cuantos modulos nace."""
        L = sh.L; s.sh, s.L, s.T, s.t0, s.t1, s.per, s.vp, s.f, s.h, s.D, s.S, s.near, s.cuts = sh, L, sh.T, t0, t1, per, vp, f, h, D, S, near, cuts; s.la, s.g = sh.layer(t0, t1, k); s.cen = L.group(); o = s.la.put(GLOWS, vp[0], vp[1], .05, .05, (0, 0, 0), gr=s.cen); o['135'] = '1'; s.mods = {}; s.fin = {}; s.B = (t1 - t0) / per; s.ntr = 0
    def P(s, x, y, z=1.0): z *= s.D; return (s.vp[0] + s.f * x / z, s.vp[1] + s.f * (y - s.h) / z)
    def n(s, w, z=1.0): return s.f * w / (z * s.D)
    def fog(s, z): return 1 / (1 + (z / 5.0) ** 1.5)
    def span(s, zmin=None): return range(1, int(s.B + s.S) + 1)
    def group(s, n):
        """grupo del modulo n (esta a distancia n al empezar). Sus dibujos se hacen a distancia 1."""
        if n in s.mods: return s.mods[n]
        g = s.mods[n] = s.L.group(); T, c = s.T, s.cen; z = min(n, s.S); b = max(0, n - s.S); tb = s.t0 + b * s.per; pre = max(.06, (s.t0 - .10 if b == 0 else tb - .30) - (n % 7) * .01)
        if z != 1: T.scale(pre, g, c, z, z, 0, div=True)
        if b > 0: T.toggle(max(.05, s.t0 - .15), g, False); T.toggle(tb, g, True)
        t = tb; s.ntr += 1 + (2 if b > 0 else 0)
        for q in [q for q in s.cuts if q < z - 1e-6] + [s.near]:
            if t >= s.t1 - .02: break
            F, r = fit(z, q); d = (z - q) * s.per; T.scale(t, g, c, F, F, round(d, 4), 2, r); t += d; z = q; s.ntr += 1
        if t < s.t1 - .05: T.toggle(t, g, False); s.ntr += 1
        s.fin[n] = z; return g
    def otra(s, c, d, desde=0):
        """la misma calle otra vez entre c y d: cada modulo vuelve al fondo y se acerca de nuevo (solo triggers)."""
        T = s.T; s.sh.otra(s.g, c, d); M = sorted(s.mods)[desde:]
        for i in range(1, min(len(M), int((d - c) / s.per + s.S)) + 1):
            g = s.mods[M[i - 1]]; z1 = s.fin[M[i - 1]]; z = min(i, s.S); b = max(0, i - s.S); tb = c + b * s.per; pre = (c - .30 if b == 0 else tb - .20) - (i % 7) * .01; F = z / z1
            T.toggle(pre - .06, g, False) if b else None; T.scale(pre, g, s.cen, F, F, 0, div=True) if F >= 1 else T.scale(pre, g, s.cen, 1 / F, 1 / F, 0); T.toggle(tb if b else c - .03, g, True); t = tb
            for q in [q for q in s.cuts if q < z - 1e-6] + [s.near]:
                if t >= d - .02: break
                F, r = fit(z, q); e = (z - q) * s.per; T.scale(t, g, s.cen, F, F, round(e, 4), 2, r); t += e; z = q
            if t < d - .05: T.toggle(t, g, False)
class ViaR(Via):
    """lo mismo pero mirando hacia atras (la camara va delante de los coches): los modulos nacen en el borde de la pantalla y se alejan hasta el punto de fuga."""
    def __init__(s, sh, t0, t1, per, off=0.0, **k): super().__init__(sh, t0, t1, per, **k); s.off = off
    def span(s): return range(-int(s.S), int(s.B + s.off) + 1)
    def group(s, j):
        """modulo j: cruza el plano cercano en t0 + (j - off) * per. Sus dibujos se hacen a distancia 1."""
        if j in s.mods: return s.mods[j]
        g = s.mods[j] = s.L.group(); T, c = s.T, s.cen; tb = s.t0 + (j - s.off) * s.per; z = s.near + max(0, s.t0 - tb) / s.per; b = tb > s.t0 + .01; t = max(tb, s.t0); pre = max(.06, (s.t0 - .10 if not b else tb - .30) - (j % 7) * .01)
        if z < 1: T.scale(pre, g, c, 1 / z, 1 / z, 0)
        elif z > 1: T.scale(pre, g, c, z, z, 0, div=True)
        if b: T.toggle(max(.05, s.t0 - .15), g, False); T.toggle(tb, g, True); s.ntr += 2
        for q in [q for q in sorted(s.cuts) if q > z + 1e-6] + [s.S]:
            if t >= s.t1 - .02 or q <= z: break
            F, r = fit(q, z); d = (q - z) * s.per; T.scale(t, g, c, F, F, round(d, 4), 3, r, div=True); t += d; z = q; s.ntr += 1
        if t < s.t1 - .05: T.toggle(t, g, False); s.ntr += 1
        return g
