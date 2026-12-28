"""dibujos del arranque, sacados del coche 3D de pocas caras.
A: camara baja delante de los coches, entre los dos carriles: se agachan, patinan y se nos vienen encima.
B: camara detras: salen coleando hacia el arco.   Deja las mallas junto a las demas, en v11/malla."""
import os, sys, math, json, time
AQUI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(AQUI, '../../v11/geo'); os.chdir(G); sys.path.insert(0, G)
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from lp import *
from e_carrera import NEGRO, ROJO, clase, recorta
SAL = os.path.join(AQUI, '../../v11/malla/')
RUEDA = (4,)
def cabeceo(T, s, m, ang, baja=0.0, lado=0.0):
    """el coche se clava de atras y levanta el morro: gira la carroceria (no las ruedas) alrededor del eje trasero; lado: balanceo."""
    q = ~np.isin(s, RUEDA); a = math.radians(ang); T = T.copy(); y, z = T[q, :, 1] - WR, T[q, :, 2] - RW; T[q, :, 1] = WR + y * math.cos(a) + z * math.sin(a) - baja; T[q, :, 2] = RW - y * math.sin(a) + z * math.cos(a)
    if lado: b = math.radians(lado); x, y = T[q, :, 0].copy(), T[q, :, 1] - .3; T[q, :, 0] = x * math.cos(b) - y * math.sin(b); T[q, :, 1] = .3 + x * math.sin(b) + y * math.cos(b)
    return T
def parte_cerca(T, m, g, s, cam, near=.20):
    """corta los triangulos que cruzan el plano justo delante de la camara: asi el costado del coche sigue entero mientras pasa a nuestro lado."""
    z = (T - cam.p) @ cam.d - near; n = (z > 0).sum(1); q = n == 3; TT, I = [T[q]], [np.where(q)[0]]
    for i in np.where((n > 0) & (n < 3))[0]:
        P = [];
        for j in range(3):
            a, b, u, v = T[i, j], T[i, (j + 1) % 3], z[i, j], z[i, (j + 1) % 3]
            if u > 0: P.append(a)
            if (u > 0) != (v > 0): P.append(a + (b - a) * (u / (u - v)))
        for j in range(1, len(P) - 1): TT.append(np.array([[P[0], P[j], P[j + 1]]])); I.append(np.array([i]))
    T, I = np.concatenate(TT), np.concatenate(I); return T, m[I], g[I], s[I]
def dibuja(a):
    nom, d, yaw, x, z, h, f, pint, steer, spin, ang, baja, lado, mp, giro, faros, pil, cl_, osc = a; T, m, g, s = coche_lp(d, spin=spin, steer=steer, radios=10); T = cabeceo(T, s, m, ang, baja, lado); cam = ml.Cam((0, h, 0), yaw=0, f=f, cx=0, cy=0)
    T, m, g, s = parte_cerca(giro_y(T, yaw, (x, 0, z)), m, g, s, cam); t, c, m = pinta_lp(T, m, g, s, cam, **{**(NEGRO if pint == 'n' else ROJO), 'min_px': mp, 'giro': giro, 'faros': faros, 'pilotos': pil, 'near': .19, 'ventana': (-440, -260, 440, 260)}); t, c, m = recorta(t, c, m, B=(-400, -235, 400, 235))
    if nom[0] == 'A' and z < 3.6: ar = np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])) / 2; q = ar > 9; t, c, m = t[q], c[q], m[q]      # pasa volando a un palmo: las motas ni se ven
    return nom, t, c * osc if osc != 1 else c, clase(m)
HA, HB, F = .46, 1.30, 330
ACE = dict(n=(.21, 17.0), r=(.16, 21.5))                                       # (cuando agarran las llantas, aceleracion)
Z0 = dict(n=6.0, r=5.45); X0 = dict(n=2.14, r=-1.30)
def za(q, t):
    """distancia del centro del coche a la camara en la toma A."""
    a, g = ACE[q]; u = max(0, t - a); return Z0[q] - .5 * g * u * u - .28 * min(1, t / a) ** 2
def xa(q, t): a, g = ACE[q]; return X0[q] + (.05 if q == 'r' else -.05) * math.sin(9 * t) * max(0, 1 - t / .7)
def pitch(t): return 2.5 * (1 - math.exp(-t / .055)) * (1 if t < .5 else max(.55, 1 - (t - .5) * .9)) + .35 * math.sin(t * 34) * math.exp(-t / .22)
def corta(q, T_):
    """momentos de cada dibujo: a paso corto mientras patina y luego uno nuevo cada pocos grados de cambio de vista."""
    ts, t, ult = [0.0], 0.0, None; ang = lambda t: math.degrees(math.atan2(X0[q], za(q, t)))
    while t < T_:
        t += .005
        if t >= T_: break
        d = t - ts[-1]; a = ACE[q][0]
        if (t < a + .06 and d >= .034) or (t >= a + .06 and (abs(ang(t) - ang(ts[-1])) >= 3.4 or d >= .060) and d >= .025): ts.append(round(t, 3))
    return ts
TA, TB = .952, .952
ACB = dict(n=(3.7, 6.6, 9.5), r=(4.9, 7.8, 11.5)); XB = dict(n=-1.75, r=1.72)
def zb(q, t): z, v, a = ACB[q]; return z + v * t + .5 * a * t * t
def yb(q, t): s = 1 if q == 'n' else -1; return s * 6.5 * math.sin(11.5 * t + (.4 if q == 'n' else 1.1)) * math.exp(-t / .55)
def xb(q, t): s = 1 if q == 'n' else -1; return XB[q] + s * .16 * math.sin(11.5 * t - .6) * math.exp(-t / .6)
def main():
    t0 = time.time(); J = {'A': {}, 'B': {}, 'TA': TA, 'TB': TB, 'HA': HA, 'HB': HB, 'f': F}; W = []
    for q in 'nr':
        ts = corta(q, TA); J['A'][q] = []
        for i, t in enumerate(ts):
            tm = t; z = za(q, tm)                                              # se dibuja como esta al empezar su turno; hasta el siguiente crece con un trigger
            if z + 2.3 < .45: break                                            # ya paso entero
            x = xa(q, tm); J['A'][q].append((t, x, z)); st = 5 * math.sin(tm * 26) * max(0, 1 - tm / .5) * (1 if q == 'n' else -1); W.append((f'A{q}{i:02d}', 1, math.pi + math.radians(1.6 * math.sin(tm * 21) * max(0, 1 - tm / .45)), x, z, HA, F, q, st, 2.6 * i + .3, pitch(tm), .035 * min(1, tm / .1), .9 * math.sin(tm * 30) * max(0, 1 - tm / .5) * (1 if q == 'n' else -1), 6 if z > 4.5 else 10 if z > 2.8 else 16, -24, 1.0, 1.0, None, 1))
    for q in 'nr':
        n = 11; ts = [TB * (i / n) ** 1.12 for i in range(n)]; J['B'][q] = []
        for i, t in enumerate(ts):
            tm = t; z = zb(q, tm); x = xb(q, tm); J['B'][q].append((round(t, 3), x, z)); W.append((f'B{q}{i:02d}', 1 if z < 13 else 0, math.radians(yb(q, tm)), x, z, HB, F, q, -yb(q, tm) * 1.4, 2.6 * i, 1.7 * math.exp(-tm / .9), .03, 0.0, 6 if z < 9 else 4, 0, 1.0, .72, None, 1))
    D = {}
    with ProcessPoolExecutor(4) as ex:
        for nom, t, c, l in ex.map(dibuja, W): D[nom] = (t, c, l)
    np.savez_compressed(SAL + 'arranque.npz', **{f'{n}_{e}': w.astype(np.float32 if e != 'l' else np.int8) for n, (a, b, c) in D.items() for e, w in (('t', a), ('c', b), ('l', c))}); json.dump(J, open(SAL + 'arranque.json', 'w')); print('dibujos', len(D), 'triangulos', sum(len(v[0]) for v in D.values()), {k: len(v[0]) for k, v in D.items()}, '%.1f s' % (time.time() - t0))
    N = sorted(D); from geo import guarda
    V = [muestra(np.concatenate([D[a][0], D[b][0]]) if b in D else D[a][0], np.concatenate([D[a][1], D[b][1]]) if b in D else D[a][1], 740, 300, 1, cy=10) for e in 'AB' for i in range(30) for a, b in [(f'{e}n{i:02d}', f'{e}r{i:02d}')] if a in D]; V += [V[0] * 0] * (-len(V) % 4); guarda(os.path.join(AQUI, '../sal/arranque.jpg'), np.vstack([np.hstack(V[i:i + 4]) for i in range(0, len(V), 4)]))
if __name__ == '__main__': main()
