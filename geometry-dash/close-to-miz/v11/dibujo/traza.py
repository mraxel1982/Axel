"""De un G-buffer a formas planas de borde limpio: tonos por material -> contornos -> poligonos -> triangulos, listos para Geometry Dash."""
import numpy as np, json, math, contourpy, mapbox_earcut as EC
from scipy.ndimage import gaussian_filter as GF, label
from shapely.geometry import Polygon, MultiPolygon
from shapely import set_precision
from shapely.ops import unary_union
def contour(F, win, res, t=0.0):
    """region F>=t (campo suave) -> lista de Polygon en unidades de pantalla"""
    h, w = F.shape; G = np.full((h + 2, w + 2), min(-1.0, float(F.min())), np.float32); G[1:-1, 1:-1] = F; q = contourpy.contour_generator(z=G, fill_type='OuterOffset').filled(t, 1e9); out = []
    for P, off in zip(*q):
        R = [P[a:b] for a, b in zip(off[:-1], off[1:])]; R = [np.stack([win[0] + (r[:, 0] - .5) / res, win[3] - (r[:, 1] - .5) / res], -1) for r in R]
        if len(R[0]) < 4: continue
        p = Polygon(R[0], [r for r in R[1:] if len(r) > 3])
        if not p.is_valid: p = p.buffer(0)
        out += [p] if isinstance(p, Polygon) else list(getattr(p, 'geoms', []))
    return [p for p in out if p.area > 0]
def tidy(ps, tol, amin, hole=None, grow=0.0):
    """simplifica, quita motas y agujeros chicos."""
    out = []; hole = amin if hole is None else hole
    for p in ps:
        if p.area < amin: continue
        p = Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area > hole])
        if grow: p = p.buffer(grow, join_style=2, mitre_limit=2)
        p = p.simplify(tol)
        for q in ([p] if isinstance(p, Polygon) else getattr(p, 'geoms', [])):
            if isinstance(q, Polygon) and not q.is_valid: q = q.buffer(0)
            for z in ([q] if isinstance(q, Polygon) else getattr(q, 'geoms', [])):
                if isinstance(z, Polygon) and z.area >= amin * .6 and len(z.exterior.coords) > 3: out.append(z)
    return out
def flip(V, T):
    """voltea aristas interiores para evitar astillas (maximiza el angulo minimo)."""
    T = [list(t) for t in T]
    def ang(a, b, c):
        A, B, C = V[a], V[b], V[c]; e = (math.dist(B, C), math.dist(A, C), math.dist(A, B)); ar = abs((B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])); return ar / max(1e-9, max(e) ** 2)
    cr = lambda a, b, c: (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0])
    for _ in range(12):
        E = {}; ch = 0
        for i, t in enumerate(T):
            for k in range(3): E.setdefault(frozenset((t[k], t[(k + 1) % 3])), []).append(i)
        dirty = set()
        for e, ts in E.items():
            if len(ts) != 2 or ts[0] in dirty or ts[1] in dirty or len(e) < 2: continue
            a, b = tuple(e); i, j = ts; c = next((v for v in T[i] if v not in e), None); d = next((v for v in T[j] if v not in e), None)
            if c is None or d is None or c == d: continue
            s1, s2 = cr(c, d, a), cr(c, d, b)
            if s1 * s2 >= -1e-9: continue
            if min(ang(c, d, a), ang(c, d, b)) > min(ang(a, b, c), ang(a, b, d)) + 1e-6: T[i], T[j] = [c, d, a], [c, d, b]; dirty |= {i, j}; ch += 1
        if not ch: break
    return T
def triang(p):
    """Polygon -> [(ax,ay,bx,by,cx,cy,mascara)] con el lado A-C blando interior si se puede; mascara: 1 AB, 2 BC, 4 CA interiores"""
    R = [np.array(p.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in p.interiors]; V = np.concatenate(R); ends = np.cumsum([len(r) for r in R]).astype(np.uint32); T = EC.triangulate_float64(V, ends).reshape(-1, 3); T = flip([tuple(v) for v in V], T); E = {}
    for t in T:
        for k in range(3): e = frozenset((t[k], t[(k + 1) % 3])); E[e] = E.get(e, 0) + 1
    out = []
    for t in T:
        A = [V[i] for i in t]; ar = abs((A[1][0] - A[0][0]) * (A[2][1] - A[0][1]) - (A[1][1] - A[0][1]) * (A[2][0] - A[0][0])) / 2
        if ar < .02: continue
        inn = [E[frozenset((t[k], t[(k + 1) % 3]))] > 1 for k in range(3)]; ln = [math.dist(A[k], A[(k + 1) % 3]) for k in range(3)]; k = max(range(3), key=lambda k: (inn[k], ln[k])); a, c, b = A[k], A[(k + 1) % 3], A[(k + 2) % 3]; m = (1 if inn[(k + 2) % 3] else 0) | (2 if inn[(k + 1) % 3] else 0) | (4 if inn[k] else 0); out.append([round(float(v), 2) for v in (*a, *b, *c)] + [m])
    return out
class Dib:
    """dibujo: lista ordenada (de atras adelante) de formas {tag, tono, T}"""
    def __init__(s): s.L = []
    def add(s, ps, tag, tono):
        T = [t for p in ps for t in triang(p)]
        if T: s.L.append(dict(tag=tag, v=tono, T=T))
        return s
    def line(s, pts, w, tag, tono): s.L.append(dict(tag=tag, v=tono, P=[[round(float(a), 2), round(float(b), 2)] for a, b in pts], w=round(w, 2))); return s
    def n(s): return sum(len(q.get('T', ())) + max(0, len(q.get('P', ())) - 1) for q in s.L)
    def save(s, fn): json.dump(s.L, open(fn, 'w'), separators=(',', ':')); return s
def cover(mask, res, sm=.18): return GF(mask.astype(np.float32), sm * res)
def smooth_in(T, mask, res, s=.35):
    """suaviza el tono solo dentro de su material (los bordes entre piezas quedan vivos)."""
    m = mask.astype(np.float32); a = GF(T * m, s * res); b = GF(m, s * res); return np.where(b > 1e-3, a / np.maximum(b, 1e-3), 0)
def levels(D, g, T, mask, tag, ts, vs, tol=.25, amin=2.0, sm=.35, base=True, grow=.0, cov=.18, hole=None):
    """pinta la zona mask con su base (vs[0]) y encima cada nivel T>=ts[i] (vs[i+1])."""
    C = cover(mask, g.res, cov) - .5
    if base: D.add(tidy(contour(C, g.win, g.res), tol, amin, hole, grow), tag, vs[0])
    if not len(ts): return D
    S = smooth_in(T, mask, g.res, sm)
    for t, v in zip(ts, vs[1:] if base else vs): D.add(tidy(contour(np.minimum(C, (S - t) * 6), g.win, g.res), tol, amin, hole), tag, v)
    return D
