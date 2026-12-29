"""une a la carroceria los espejos laterales que en el dibujo quedaron flotando sin su brazo (un pedacito suelto junto al parabrisas).
uso: python3 islas.py [--escribe]   (lee siempre las mallas de la v11)"""
import sys, os, math, numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union, nearest_points
A = os.path.dirname(os.path.abspath(__file__)); D, S0 = A + '/../malla', A + '/../../v11/malla'
for nom in ('derrape', 'arranque', 'r1', 'r2', 'r3'):
    Z = dict(np.load(f'{S0}/{nom}.npz')); C = sorted(k[:-2] for k in Z if k.endswith('_t')); n = 0
    for c in C:
        t = Z[c + '_t'].astype(float)
        if len(t) < 40: continue
        P = [Polygon(p).buffer(.35, join_style=2) if Polygon(p).area > 1e-3 else None for p in t]; U = unary_union([p for p in P if p is not None]); G = sorted(getattr(U, 'geoms', [U]), key=lambda g: -g.area); B = G[0]; x0, y0, x1, y1 = B.bounds; al = c.endswith('_r'); T2, C2 = [], []
        for g in G[1:]:
            v = (g.centroid.y - y0) / (y1 - y0); v = 1 - v if al else v; d = g.distance(B)
            if not (.34 < v < 1.02 and d < .10 * (x1 - x0) and 4 < g.area < .012 * B.area and x0 + .02 * (x1 - x0) < g.centroid.x < x1 - .02 * (x1 - x0)): continue
            a, b = nearest_points(g, B); ce = np.array(g.centroid.coords[0]); b = np.array(b.coords[0]); u = b - ce; L = np.linalg.norm(u); u /= L; w = np.array((-u[1], u[0])) * .30 * math.sqrt(g.area); q = b + u * .5 * math.sqrt(g.area); K = np.array([p is not None and g.contains(p.representative_point()) for p in P]); col = Z[c + '_c'][K].mean(0) * .62
            T2 += [(ce - w, ce + w, q + w * .8), (ce - w, q + w * .8, q - w * .8)]; C2 += [col, col]; print(nom, c, 'espejo en', round(ce[0]), round(ce[1]), 'area', round(g.area), 'hueco', round(d, 1))
        if T2: n += 1; Z[c + '_t'] = np.concatenate([np.array(T2), Z[c + '_t']]).astype(np.float32); Z[c + '_c'] = np.concatenate([np.array(C2), Z[c + '_c']]).astype(np.float32); Z[c + '_l'] = np.concatenate([np.zeros(len(T2), Z[c + '_l'].dtype), Z[c + '_l']])
    print(nom, 'dibujos', len(C), 'con brazo nuevo', n)
    for c in (c for c in C if c.endswith('_r')):                                 # en el reflejo del piso los pedacitos sueltos parecen esquirlas: se quitan (menos las luces)
        t, l = Z[c + '_t'].astype(float), Z[c + '_l']; P = [Polygon(p).buffer(.35, join_style=2) if Polygon(p).area > 1e-3 else None for p in t]; U = unary_union([p for p in P if p is not None]); G = sorted(getattr(U, 'geoms', [U]), key=lambda g: -g.area); va = np.ones(len(t), bool)
        for g in G[1:]:
            K = np.array([p is not None and g.contains(p.representative_point()) for p in P])
            if g.area < .02 * G[0].area and not np.isin(l[K], (4, 5)).any(): va &= ~K
        print('  ', c, 'esquirlas fuera', int((~va).sum()), 'de', len(t))
        for k in 'tcl': Z[f'{c}_{k}'] = Z[f'{c}_{k}'][va]
    if '--escribe' in sys.argv: np.savez_compressed(f'{D}/{nom}.npz', **Z)
