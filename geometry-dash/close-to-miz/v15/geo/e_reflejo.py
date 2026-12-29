"""reflejo de los coches en el piso mojado, dibujo por dibujo: el mismo coche 3D visto desde una camara puesta debajo del suelo y volteado (reflexion plana exacta).
uso: python3 e_reflejo.py (lo llama mallas14.sh)"""
import os, sys, math, json, time
AQUI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(AQUI, '../../v11/geo'); os.chdir(G); sys.path.insert(0, G); sys.path.insert(0, AQUI)
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from lp import *
import e_arranque as A
import e_carrera as E
def uno(a):
    nom, yaw, x, z, h, f, pint, steer, spin, cab, osc, mp, vent = a; T, m, g, s = coche_lp(0, spin=spin, steer=steer, radios=5)
    if cab: T = A.cabeceo(T, s, m, *cab)
    cam = ml.Cam((0, -h, 0), yaw=0, f=f, cx=0, cy=0); T, m, g, s = A.parte_cerca(giro_y(T, yaw, (x, 0, z)), m, g, s, cam, near=.35); P = A.NEGRO if pint == 'n' else A.ROJO
    t, c, m = pinta_lp(T, m, g, s, cam, **{**P, 'min_px': mp, 'k': 3.0, 'giro': -24 if abs(yaw) > 1 else 0, 'pilotos': .9, 'faros': 1.0, 'near': .34, 'ventana': (-440, -10, 440, 260)}); t = t.copy(); t[..., 1] *= -1
    t, c, m = E.recorta(t, c, m, B=(-400, -160, 400, 30)); ar = np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])) / 2 if len(t) else np.zeros(0); q = ar > vent; t, c, m = t[q], c[q], m[q]
    luz = np.isin(m, (6, 7, 12))[:, None]; c = np.where(luz, c * .86, c * osc * 1.35 + np.array((.021, .0175, .0255))); l = A.clase(m)
    lu = np.maximum(c.max(1, keepdims=True), 1e-6) if len(t) else 1; c = np.where(luz, c, c * np.where(lu > .18, (.18 + (lu - .18) * .34) / lu, 1))      # el asfalto mojado no devuelve blancos: solo las luces se reflejan fuertes
    if nom[0] == 'A' and len(t):                                                # de frente: lo que esta mas alto en el coche cae mas lejos en el espejo y el asfalto rugoso lo deshace
        alto = -t[..., 1].mean(1) * z / f - h; w = np.clip(1.12 - alto / .62, .10, 1)[:, None]; pi = np.array((.0125, .0100, .0140)); c = pi + (c - pi) * np.where(luz, .35 + .65 * w, w)
    if not len(t): return nom, t, c, l
    return (nom, *pocas(t, c, l, TOPE[nom[0]], 9 if nom[0] == 'C' else 2.5))
TOPE = dict(C=130, A=54, B=28, D=32)
def trozos(P):
    """triangulos de un poligono con pocos lados."""
    X = np.array(P.exterior.coords)[:-1]; D = Delaunay(X + np.random.default_rng(1).normal(0, 1e-4, X.shape)).simplices; c = X[D].mean(1); k = shapely.contains_xy(P, c[:, 0], c[:, 1]); return X[D[k]]
def pocas(t, c, l, n, cierre=2.5):
    """la silueta entera de un solo color y encima solo las caras que mas se notan: un reflejo borroso no necesita mas."""
    from shapely.ops import unary_union
    ar = np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])) / 2; U = unary_union([Polygon(q).buffer(.6, join_style=2) for q, a in zip(t, ar) if a > .3]); U = max(getattr(U, 'geoms', [U]), key=lambda p: p.area); U = U.buffer(cierre, join_style=2).buffer(-cierre, join_style=2); U = max(getattr(U, 'geoms', [U]), key=lambda p: p.area); U = Polygon(U.exterior).simplify(max(1.8, .016 * math.hypot(U.bounds[2] - U.bounds[0], U.bounds[3] - U.bounds[1])))
    lum = c.max(1); osc = lum < np.quantile(np.repeat(lum, np.maximum(1, ar.astype(int))), .55); base = (c[osc] * ar[osc][:, None]).sum(0) / max(1e-6, ar[osc].sum()); B = trozos(U); peso = np.abs(c - base).sum(1) * ar * np.where(l == 0, 1, 2.2); K = np.sort(np.argsort(-peso)[:n]); K = K[ar[K] > 5]
    return np.concatenate([B, t[K]]), np.concatenate([np.tile(base, (len(B), 1)), c[K]]), np.concatenate([np.zeros(len(B), np.int8), l[K]])
def main():
    t0 = time.time(); W = []
    for q in 'nr':
        for i, t in enumerate(A.corta(q, A.TA)):
            z = A.za(q, t)
            if z < 1.15: break
            W.append((f'A{q}{i:02d}', math.pi + math.radians(1.6 * math.sin(t * 21) * max(0, 1 - t / .45)), A.xa(q, t), z, A.HA, A.F, q, 5 * math.sin(t * 26) * max(0, 1 - t / .5) * (1 if q == 'n' else -1), 2.6 * i + .3, (A.pitch(t), .035 * min(1, t / .1), .9 * math.sin(t * 30) * max(0, 1 - t / .5) * (1 if q == 'n' else -1)), .44, 14, 9))
        for i in range(11): t = A.TB * (i / 11) ** 1.12; W.append((f'B{q}{i:02d}', math.radians(A.yb(q, t)), A.xb(q, t), A.zb(q, t), A.HB, A.F, q, -A.yb(q, t) * 1.4, 2.6 * i, (1.7 * math.exp(-t / .9), .03, 0.), .36, 12, 7))
    for i in range(int(round(E.TD * E.FPS))):
        t = E.TA + i / E.FPS; x, z, a = E.pista_(t); fr = E.suave(min(1, max(0, (t - E.TA) / .25))); W.append((f'D{i:02d}', a, x, z, E.CAMD['pos'][1], E.CAMD['f'], 'n', -26 * fr, .9 * i, None, .46, 13 if z > 6 else 18, 8 if z > 6 else 14))
    for q, x, z, y in (('n', -1.75, 6.2, .035), ('r', 1.70, 7.0, -.035)): W.append(('C' + q, y, x, z, 1.35, 330, q, 0, .3, None, .52, 7, 3))
    D = {}
    with ProcessPoolExecutor(4) as ex:
        for nom, t, c, l in ex.map(uno, W, chunksize=4): D[nom] = (t, c, l)
    np.savez_compressed(os.path.join(AQUI, '../malla/reflejo.npz'), **{f'{n}_{e}': w.astype(np.float32 if e != 'l' else np.int8) for n, (a, b, c) in D.items() for e, w in (('t', a), ('c', b), ('l', c))}); print('reflejos', len(D), 'triangulos', sum(len(v[0]) for v in D.values()), {k: len(v[0]) for k, v in D.items()}, '%.1f s' % (time.time() - t0))
    N = [n for n in D if n[-1] in '048']; V = [muestra(D[n][0], D[n][1], 560, 300, 1, cy=-60) if len(D[n][0]) else np.zeros((300, 560, 3), np.uint8) for n in N]; V += [V[0] * 0] * (-len(V) % 4); from geo import guarda; guarda(os.path.join(AQUI, '../sal/reflejo.jpg'), np.vstack([np.hstack(V[i:i + 4]) for i in range(0, len(V), 4)]))
if __name__ == '__main__': main()
