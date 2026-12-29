"""donde cae en pantalla cada detalle del coche (parrilla, tomas de aire, labio, parabrisas, cofre, escapes, difusor, placa) en cada dibujo: los puntos salen del mismo modelo 3D y de la misma camara que la malla, asi el detalle sigue al coche exacto.
uso: python3 detalles.py (lo llama mallas14.sh)"""
import os, sys, math, json
AQUI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(AQUI, '../../v11/geo'); os.chdir(G); sys.path.insert(0, G); sys.path.insert(0, AQUI)
import numpy as np
from lp import *
from lp import _dens, _busca, _alto, _techo
import e_arranque as A
import e_carrera as E
g = _dens(); sim = lambda Q: [p for p in Q if p[0] > 0] + [(-x, y) for x, y in Q[::-1] if x > 0]
def fina(P, h=.10): return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for a, b in zip(P, P[1:] + P[:1]) for n in (max(1, int(math.dist(a, b) / h)),) for i in range(n)]
def sup(P, gv, off=.014): X = np.array(P, float); q, n = _busca(g[gv], X[:, 0], X[:, 1], (0, 1)); return q + n * off
esp = lambda q: q * (-1, 1, 1)
from shapely.geometry import Polygon, box
def lamas(P, n, gv, h=.12):
    """lamas horizontales de una toma de aire, pegadas a la superficie: cara (0) y filo que agarra la luz (1)."""
    P = Polygon(P).buffer(0); y0, y1 = P.bounds[1], P.bounds[3]; a = (y1 - y0) / n; R = []
    for i in range(n):
        for c, u, v in ((0, .30, .64), (1, .64, .76)):
            q = P.intersection(box(-2, y0 + a * (i + u), 2, y0 + a * (i + v)))
            for p in (getattr(q, 'geoms', None) or [q]):
                if not p.is_empty and p.area > 1e-5: R.append((c + 2 * i, sup(fina(list(p.exterior.coords)[:-1], h), gv, .018)))
    return R
F = {'parr': sup(fina(sim(PARR)), 'f'), 'toma0': sup(fina(TOMA), 'f'), 'drl0': sup(fina(DRL, .2), 'f'), 'faro0': sup(fina(FARO, .2), 'f')}
for k in ('toma', 'drl', 'faro'): F[k + '1'] = esp(F[k + '0'])
def nucleo(P, d):
    """centro encendido de una luz: el contorno metido hacia adentro."""
    q = Polygon(P).buffer(0).buffer(-d, join_style=2); return [sup(fina(list(p.exterior.coords)[:-1]), 'r', .018) for p in (getattr(q, 'geoms', None) or [q]) if p.area > 2e-4]
e = lambda v: 2.36 - .42 * abs(v) ** 3.2; F['labio'] = np.array([(v * .84, .150, e(v) + .004) for v in np.linspace(-1, 1, 11)])
def cris(zz):
    L = []
    for z in zz: Q = _techo(z); w = float(roW(z)) - .055; L.append((w, float(np.interp(w, Q[::-1][:, 0], Q[::-1][:, 1])), z))
    top = zz[-1]; Q = _techo(top); w = L[-1][0]; T = [(x, float(np.interp(abs(x), Q[::-1][:, 0], Q[::-1][:, 1])), top) for x in np.linspace(w, -w, 6)[1:-1]]
    b = zz[0]; Q = _techo(b); wb = L[0][0]; B = [(x, float(np.interp(abs(x), Q[::-1][:, 0], Q[::-1][:, 1])), b) for x in np.linspace(-wb, wb, 6)[1:-1]]
    return np.array(L + T + [(-x, y, z) for x, y, z in L[::-1]] + B)
F['vidrio'] = cris([1.0, .78, .56, .335]); al = lambda x, z: (x, _alto(abs(x), z) + .008, z)
F['cofre'] = np.array([al(x, z) for x, z in ((-.62, 1.15), (-.66, 1.6), (-.60, 2.0), (-.3, 2.12), (.3, 2.12), (.60, 2.0), (.66, 1.6), (.62, 1.15))])
for s, k in ((1, '0'), (-1, '1')): F['rejilla' + k] = np.array([al(s * x, z) for x, z in ((.20, 1.32), (.44, 1.38), (.40, 1.62), (.22, 1.58))])
LA = {'parr': lamas(sim(PARR), 6, 'f', .22), 'toma0': lamas(TOMA, 4, 'f', .3), 'dif': []}; LA['toma1'] = [(c, esp(q)) for c, q in LA['toma0']]
R = {'dif': np.array([(-.70, .415, -2.335), (.70, .415, -2.335), (.60, .205, -2.30), (-.60, .205, -2.30)]), **{f'ale{i}': np.array([(x, .395, -2.35), (x * 1.10, .190, -2.315)]) for i, x in enumerate((-.33, -.22, -.11, 0, .11, .22, .33))}, 'hue': sup(fina(sim(HUE)), 'r'), 'pil': sup(fina(sim(PIL)), 'r'), **{f'pin{i}': q for i, q in enumerate(nucleo(sim(PIL), .017))}, 'placa': sup([(-.22, .535), (.22, .535), (.22, .655), (-.22, .655)], 'r', .016), 'esc': np.array([(-.46, .305, -2.37), (.46, .305, -2.37)]), 'luneta': cris([-1.42, -1.2, -.95, -.74])}
def ralo(q, k, tol=.28):
    """quita los puntos que en pantalla no cambian nada: de lejos una lama es un cuadrilatero; de cerca conserva su curva."""
    from shapely.geometry import LineString
    P = [(float(a), float(b)) for a, b in q]
    if k != 'esc' and k[:3] != 'ale': g = (LineString(P) if k == 'labio' else Polygon(P)); h = g.simplify(tol) if g.is_valid else g; P = list(h.coords) if k == 'labio' else list(h.exterior.coords)[:-1]
    return [[round(a, 2), round(b, 2)] for a, b in P]
def saca(yaw, pos, cam, mueve=None):
    d = giro_y(np.array([[0., 0, 1]]), yaw)[0]; D = {}
    for K, cen, sg in ((F, (0, .5, 2.2), 1), (R, (0, .5, -2.3), -1)):
        c = giro_y(np.array([cen], float), yaw, pos)[0]; v = np.array(cam.p) - c; cs = float((d * sg) @ v / np.linalg.norm(v))
        if cs < .22: continue
        for k, P in K.items():
            P = mueve(P) if mueve else P; Q = giro_y(P, yaw, pos); z = (Q - np.array(cam.p)) @ cam.d
            if z.min() < .35: continue
            if k[-1] in '01' and k[:3] not in ('ale', 'pin'):                                                      # calco de un solo lado: se quita si su cara mira a otra parte
                n = np.cross(Q[len(Q) // 3] - Q[0], Q[2 * len(Q) // 3] - Q[0]); n *= np.sign(n @ (d * sg)) or 1
                if n @ (np.array(cam.p) - Q.mean(0)) < .10 * np.linalg.norm(n) * np.linalg.norm(np.array(cam.p) - Q.mean(0)): continue
            D[k] = ralo(cam(Q), k)
            if LA.get(k): D['l_' + k] = [[c, ralo(cam(giro_y(mueve(q) if mueve else q, yaw, pos)), 'l')] for c, q in LA[k]]
        D['cara' if sg > 0 else 'cola'] = round(cs, 3)
        if sg < 0 and 'esc' in D: Q = giro_y(np.array([[0, .305, -2.37]]), yaw, pos)[0]; D['m'] = round(float(cam.f / ((Q - np.array(cam.p)) @ cam.d)), 3)
        if sg > 0 and 'parr' in D: Q = giro_y(np.array([[0, .4, 2.2]]), yaw, pos)[0]; D['m'] = round(float(cam.f / ((Q - np.array(cam.p)) @ cam.d)), 3)
    return D
O = {}
cam = ml.Cam((0, 1.35, 0), yaw=0, f=330, cx=0, cy=0)
for n, x, z, y in (('rojo', 1.70, 7.0, -.035), ('negro', -1.75, 6.2, .035)): O['r1/' + n] = saca(y, (x, 0, z), cam)
cam = ml.Cam((0, .62, 0), yaw=0, f=330, cx=0, cy=0)
for n, x, z, y in (('rojo', 2.1, 8.2, math.pi - .10), ('negro', -1.15, 5.4, math.pi + .12)): O['r3/' + n] = saca(y, (x, 0, z), cam)
def cab(ang, baja, lado):
    a = math.radians(ang)
    def f(P):
        P = np.array(P, float); y, z = P[:, 1] - WR, P[:, 2] - RW; P[:, 1] = WR + y * math.cos(a) + z * math.sin(a) - baja; P[:, 2] = RW - y * math.sin(a) + z * math.cos(a)
        if lado: b = math.radians(lado); x, y = P[:, 0].copy(), P[:, 1] - .3; P[:, 0] = x * math.cos(b) - y * math.sin(b); P[:, 1] = .3 + x * math.sin(b) + y * math.cos(b)
        return P
    return f
for q in 'nr':
    cam = ml.Cam((0, A.HA, 0), yaw=0, f=A.F, cx=0, cy=0)
    for i, t in enumerate(A.corta(q, A.TA)):
        z = A.za(q, t)
        if z + 2.3 < .45: break
        O[f'arranque/A{q}{i:02d}'] = saca(math.pi + math.radians(1.6 * math.sin(t * 21) * max(0, 1 - t / .45)), (A.xa(q, t), 0, z), cam, cab(A.pitch(t), .035 * min(1, t / .1), .9 * math.sin(t * 30) * max(0, 1 - t / .5) * (1 if q == 'n' else -1)))
    cam = ml.Cam((0, A.HB, 0), yaw=0, f=A.F, cx=0, cy=0)
    for i in range(11): t = A.TB * (i / 11) ** 1.12; O[f'arranque/B{q}{i:02d}'] = saca(math.radians(A.yb(q, t)), (A.xb(q, t), 0, A.zb(q, t)), cam, cab(1.7 * math.exp(-t / .9), .03, 0.))
cam = ml.Cam(E.CAMD['pos'], yaw=0, f=E.CAMD['f'], cx=0, cy=0)
for i in range(int(round(E.TD * E.FPS))): x, z, a = E.pista_(E.TA + i / E.FPS); O[f'derrape/f{i:02d}'] = saca(a, (x, 0, z), cam)
json.dump(O, open(os.path.join(AQUI, '../malla/detalles.json'), 'w')); print(len(O), {k: sorted(v) for k, v in list(O.items())[:4]}); print({k: ('cara' in v, 'cola' in v, v.get('m')) for k, v in O.items() if k.startswith('derrape')})
