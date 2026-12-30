"""lp.py : coche de pocas caras (arte geometrico) sacado de las superficies de coche3d. Caras planas con material, luz de noche por cara y orden de pintado exacto."""
import sys, math, numpy as np, cv2, shapely
sys.path.insert(0, '../dibujo')
from noche3d import *
from scipy.spatial import Delaunay
from shapely.geometry import Polygon, Point
_c = {}
def _dens():
    if 'g' not in _c:
        M = Mesh(); body(M); d = Mesh(); cabin(d); R = 260
        _c['f'] = GBuf(M, ml.Cam((0, .5, 6), look=(0, .5, 0), f=1, ortho=True), (-1.1, -.6, 1.1, .8), R); _c['r'] = GBuf(M, ml.Cam((0, .5, -6), look=(0, .5, 0), f=1, ortho=True), (-1.1, -.6, 1.1, .8), R)
        _c['s'] = GBuf(d, ml.Cam((6, .9, 0), look=(0, .9, 0), f=1, ortho=True), (-2, -.4, 2, .6), R); _c['g'] = 1
    return _c
def _busca(g, a, b, ejes):
    """punto de la superficie densa visto en proyeccion: a, b = coordenadas del plano (ejes: indices)."""
    P = np.zeros((len(a), 3)); P[:, ejes[0]] = a; P[:, ejes[1]] = b; q = g.cam(P); i = np.clip(((g.win[3] - q[:, 1]) * g.res).astype(int), 0, g.h - 1); j = np.clip(((q[:, 0] - g.win[0]) * g.res).astype(int), 0, g.w - 1); on = g.z < 1e8
    out = []
    for y, x, p in zip(i, j, P):
        if not on[y, x]:
            for r in range(1, 40):
                Y, X = np.mgrid[max(0, y - r):min(g.h, y + r + 1), max(0, x - r):min(g.w, x + r + 1)]; m = on[Y, X]
                if m.any(): k = np.argmin(np.where(m, (Y - y) ** 2 + (X - x) ** 2, 1e9)); y, x = Y.flat[k], X.flat[k]; break
        q = g.p[y, x].astype(float).copy(); q[ejes[0]] = p[ejes[0]]; q[ejes[1]] = p[ejes[1]]; out.append((q, g.n[y, x].astype(float)))
    return np.array([o[0] for o in out]), np.array([o[1] for o in out])
def _lado(z, y):
    """x del costado en (z, y)."""
    S = lambda f: float(f(z)); C = cr([[(S(siW) - .10, S(siH) - .012)], [(S(siW), S(siH) + .035)], [(S(miW) * .5 + S(siW) * .5 - .012, S(siH) * .5 + S(miH) * .5)], [(S(miW), S(miH))], [(S(shW) + .035, S(shH) - .055)], [(S(shW), S(shH))]], 14)[0]; C = C[14:]; x = float(np.interp(y, C[:, 1], C[:, 0]))
    for c in (RW, FW): r = math.hypot(z - c, y - WR); x += .040 * math.exp(-((r - .42) / .05) ** 2) + .016 * math.exp(-((r - .52) / .10) ** 2) * (r > .40)
    return x - .050 * math.exp(-((y - (.40 + .10 * (z + .2))) / .10) ** 2) * math.exp(-((z - .05) / .62) ** 4)
def _alto(x, z):
    S = lambda f: float(f(z)); C = cr([[(S(shW), S(shH))], [(S(shW) * .86, S(crest))], [(S(shW) * .58, S(crest) * .55 + S(hood) * .45 + .002)], [(S(shW) * .28, S(hood))], [(0, S(hood))]], 10)[0]; return float(np.interp(x, C[::-1, 0], C[::-1, 1]))
def _techo(z):
    S = lambda f: float(f(z)); return cr([[(S(beW), S(beH))], [(S(beW) * .62 + S(roW) * .38 + .012, S(beH) * .60 + (S(roC) - .05) * .40)], [(S(roW) + .018, S(roC) - .055)], [(S(roW) * .80, S(roC) - .018)], [(S(roW) * .4, S(roC) - .003)], [(0, S(roC))]], 14)[0]
class Caras:
    """bolsa de triangulos 3D: T (n,3,3), m material, g prioridad de calco (se pinta encima de su superficie)."""
    def __init__(s): s.T, s.m, s.g, s.s = [], [], [], []
    def tri(s, a, b, c, m, g=0, sup=0): s.T.append([a, b, c]); s.m.append(m); s.g.append(g); s.s.append(sup)
    def quad(s, a, b, c, d, m, g=0, sup=0, alt=False):
        if alt: s.tri(a, b, d, m, g, sup); s.tri(b, c, d, m, g, sup)
        else: s.tri(a, b, c, m, g, sup); s.tri(a, c, d, m, g, sup)
    def rej(s, P, m, g=0, sup=0, flip=False):
        """rejilla P[i][j] de puntos; m numero o funcion(i,j)."""
        for i in range(len(P) - 1):
            for j in range(len(P[0]) - 1): q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]; s.quad(*(q[::-1] if flip else q), m(i, j) if callable(m) else m, g, sup, alt=(i + j) % 2 == 1)
    def arr(s):
        T, m, g, p = np.array(s.T, float), np.array(s.m), np.array(s.g), np.array(s.s); c = T.mean(1); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); o = np.stack([c[:, 0] * 0, np.full(len(c), .52), np.clip(c[:, 2], -1.7, 1.7)], 1); q = np.isin(p, (1, 2)) & (((c - o) * N).sum(1) < 0); T[q] = T[q][:, ::-1]; return T, m, g, p
def _nube(poly, pts, h, rnd):
    """triangula un poligono 2D con sus vertices de borde y puntos interiores."""
    P = Polygon(poly).buffer(0); B = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        n = max(1, int(round(math.dist(a, b) / h))); B += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    I = [p for p in pts if P.contains(Point(p)) and P.exterior.distance(Point(p)) > h * .34]; X = np.array(B + I, float); D = Delaunay(X + rnd.normal(0, 1e-5, X.shape)).simplices; c = X[D].mean(1); k = shapely.contains_xy(P, c[:, 0], c[:, 1]); return X, D[k]
def coche_lp(d=1, spin=0.0, steer=0.0, radios=10, sem=2):
    """d: 0 derrape, 1 carrera, 2 primer plano."""
    C = Caras(); rnd = np.random.default_rng(sem); g = _dens(); hs = (.34, .24, .150)[d]; Z0, Z1 = L0, L1
    # costado: nube de puntos en (z, y) con los pasos de rueda recortados
    ys = lambda z: [float(siH(z)) + .035, float(siH(z)) * .5 + float(miH(z)) * .5, float(miH(z)), float(shH(z)) - .055, float(shH(z))]; bajo, alto = [], []; n = (13, 19, 25)[d]; zz = np.linspace(Z0, Z1, n)
    for z in zz: bajo.append((z, ys(z)[0])); alto.append((z, ys(z)[4]))
    arc = []; na = (8, 10, 14)[d]
    contorno = []
    for z in zz:
        if all(abs(z - c) > .41 for c in (RW, FW)): contorno.append((z, ys(z)[0]))
        for c in (RW, FW):
            if abs(z - c) <= .41 and c not in arc: arc.append(c); a0 = math.asin((float(siH(c)) + .035 - WR) / .405); contorno += [(c - .405 * math.cos(a), WR + .405 * math.sin(a)) for a in np.linspace(a0, math.pi - a0, na)]
    contorno += alto[::-1]; pts = [(z + rnd.normal(0, .030), y + rnd.normal(0, .014)) for i, z in enumerate(zz) for y in ys(z)[1:4]]
    X, D = _nube(contorno, pts, hs, rnd); P = np.array([(_lado(z, y), y, z) for z, y in X])
    for sg in (1, -1): [C.tri(*(P[t] * (sg, 1, 1)), 1, 0, 1) for t in D]
    # lomo, capo y tapa trasera
    fs = (0, .30, .60, .86, 1.0) if d else (0, .55, .86, 1.0); zt = np.linspace(Z0, Z1, (9, 13, 21)[d])
    for sg in (1, -1): C.rej([[(sg * f * float(shW(z)), _alto(f * float(shW(z)), z), z) for f in fs] for z in zt], 1, 0, 1)
    # tapas de morro y cola
    for ze, dz in ((L1, .035), (L0, -.03)):
        q = [(float(siW(ze)) - .10, float(siH(ze)) - .012), (float(siW(ze)), float(siH(ze)) + .035), (float(miW(ze)), float(miH(ze))), (float(shW(ze)), float(shH(ze))), (float(shW(ze)) * .5, float(crest(ze)) * .5 + float(hood(ze)) * .5), (0, float(hood(ze)))]; c0 = np.array((0, (float(siH(ze)) + float(hood(ze))) / 2)); full = [np.array(p) for p in q] + [np.array((-p[0], p[1])) for p in q[-2::-1]]; full.append(full[0]); G = [[(*(c0 + (p - c0) * k), ze + dz * (1 - k * k)) for p in full] for k in (1, .55, .02)]; C.rej(G, 1, 0, 1)
    C.quad((-.80, .16, 2.2), (.80, .16, 2.2), (.80, .16, -2.1), (-.80, .16, -2.1), 8)
    # pasos de rueda (hueco oscuro)
    for sg in (1, -1):
        for c in (RW, FW): a = np.linspace(-.5, math.pi + .5, 9); C.rej([[(sg * x, WR + .40 * math.sin(t), c - .40 * math.cos(t)) for t in a] for x in (.90, .55)], 8, 0, 5); [C.tri((sg * .55, WR, c), (sg * .55, WR + .40 * math.sin(t), c - .40 * math.cos(t)), (sg * .55, WR + .40 * math.sin(u), c - .40 * math.cos(u)), 8, 0, 5) for t, u in zip(a, a[1:])]
    # cabina
    zc = [-1.62, -1.40, -1.10, -.74, -.40, .02, .335, .66, 1.0, 1.06] if d else [-1.62, -1.2, -.74, -.2, .335, .7, 1.03]; J = (0, 14, 28, 42, 70)
    for sg in (1, -1):
        G = []
        for z in zc: Q = _techo(z); e = float(roW(z)) - .055; ye = float(np.interp(e, Q[::-1][:, 0], Q[::-1][:, 1])); ym = float(np.interp(e * .5, Q[::-1][:, 0], Q[::-1][:, 1])); G.append([(sg * Q[0, 0], Q[0, 1], z), (sg * Q[14, 0], Q[14, 1], z), (sg * Q[28, 0], Q[28, 1], z), (sg * e, ye, z), (sg * e * .5, ym, z), (0, Q[-1, 1], z)])
        C.rej(G, lambda i, j: 2 if j >= 3 and ((zc[i] >= .33 and zc[i + 1] <= 1.04) or (zc[i] >= -1.45 and zc[i + 1] <= -.70)) else 1, 0, 2)
        W = [(.90, .905), (.40, 1.10), (.12, 1.185), (-.30, 1.205), (-.74, 1.15), (-1.12, 1.03), (-1.20, .985), (-1.05, .955), (-.6, .945), (0, .925)]; f = ([W], [W], [[(.90, .905), (.40, 1.10), (.12, 1.185), (-.30, 1.205), (-.39, 1.192), (-.39, .937), (0, .925)], [(-.44, 1.185), (-.74, 1.15), (-1.12, 1.03), (-1.20, .985), (-1.05, .955), (-.6, .945), (-.44, .938)]])[d]
        for w in f: X, D = _nube(w, [(z, y) for z in np.arange(-1.1, .9, .22) for y in (1.02, 1.10)], .30, rnd); q, _ = _busca(g['s'], X[:, 1], X[:, 0], (1, 2)); q[:, 0] += .008; [C.tri(*(q[t] * (sg, 1, 1)), 2, 1, 2) for t in D]
        C.quad((sg * .33, .80, -.28), (sg * .33 + .16, .80, -.28), (sg * .33 + .13, 1.12, -.34), (sg * .33 - .13, 1.12, -.34), 9)
    # calcos: faros, linea de luz, parrilla, tomas, pilotos, difusor, matricula
    def calco(poly, m, ej, gv, off, h, esp=True, pr=1):
        X, D = _nube([tuple(p) for p in poly], [(x, y) for x in np.arange(-.9, .95, h) for y in np.arange(.1, .9, h * .7)], h, rnd); q, nn = _busca(g[gv], X[:, 0], X[:, 1], (0, 1)); q += nn * off
        for sg in ((1, -1) if esp else (1,)): [C.tri(*(q[t] * (sg, 1, 1)), m, pr, 1) for t in D]
    sim = lambda Q: Q + [(-x, y) for x, y in Q[::-1] if x > 0]; h = (.34, .24, .15)[d]
    calco(sim([p for p in PARR if p[0] > 0] ), 3, 0, 'f', .006, h, False); calco(TOMA, 3, 0, 'f', .006, h); calco(FARO, 6, 0, 'f', .008, h * .8); calco(DRL, 12, 0, 'f', .012, h, pr=2)
    calco(sim([p for p in DIF if p[0] > 0]), 3, 0, 'r', .006, h, False); calco(sim([p for p in HUE if p[0] > 0]), 3, 0, 'r', .006, h, False); calco([(-.22, .535), (.22, .535), (.22, .655), (-.22, .655)], 10, 0, 'r', .012, .5, False, 2); calco(sim([p for p in PIL if p[0] > 0]), 7, 0, 'r', .010, h, False, 2)
    if d == 2:
        for y, w in ((.275, .47), (.325, .50), (.375, .50), (.425, .44)):
            x = np.linspace(-w, w, 7); q, nn = _busca(g['f'], x, x * 0 + y, (0, 1)); q += nn * .012; [C.quad(q[i] + (0, .004, 0), q[i + 1] + (0, .004, 0), q[i + 1] - (0, .004, 0), q[i] - (0, .004, 0), 15, 2, 1) for i in range(6)]
        for sg in (1, -1): q, nn = _busca(g['f'], np.array((.64, .84, .84, .64)), np.array((.335, .345, .335, .325)), (0, 1)); q += nn * .012; C.quad(*(q * (sg, 1, 1)), 15, 2, 1)
    # ruedas
    for sg in (1, -1):
        for c, st in ((RW, 0), (FW, steer)):
            n = (12, 16, 24)[d]; R = rot(yaw=st); a = np.linspace(0, 2 * math.pi, n + 1); F = lambda x, r, t: tuple(np.array((sg * x, r * math.cos(t), r * math.sin(t))) @ R.T + (sg * TX, WR, c)); f = [(-.125, .335), (.105, .338), (.130, .322), (.126, .272)] if d else [(-.125, .335), (.12, .335), (.126, .272)]; C.rej([[F(x, r, t) for t in a] for x, r in f], 4, 0, 4); C.rej([[F(x, r, t) for t in a] for x, r in ((.126, .272), (.110, .238))], 5, 0, 4); [C.tri(F(.03, 0, 0), F(.03, .245, t), F(.03, .245, u), 8, 0, 4) for t, u in zip(a, a[1:])]
            nr = radios
            for i in range(nr): t = spin + 2 * math.pi * i / nr; w0, w1 = .24, .075 if nr > 7 else .16; C.quad(F(.075, .045, t - w0 * 2), F(.105, .245, t - w1), F(.105, .245, t + w1), F(.075, .045, t + w0 * 2), 5, 1, 4)
            [C.tri(F(.088, 0, 0), F(.082, .055, t), F(.082, .055, u), 5, 2, 4) for t, u in zip(np.linspace(0, 2 * math.pi, 7), np.linspace(0, 2 * math.pi, 7)[1:])]
    # espejos, aleron, labio y escapes
    for sg in (1, -1):
        o = np.array((sg * .955, .985, .66)); r = np.array((.105, .060, .085)); V = [o + r * v for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1), (.75, .6, .55), (.75, -.5, .55))]; [C.tri(V[a], V[b], V[c], 1, 0, 6) for a, b, c in ((2, 6, 1), (6, 0, 1), (6, 2, 7), (6, 7, 0), (7, 2, 4), (7, 4, 0), (1, 0, 5), (0, 4, 5), (1, 5, 3), (4, 3, 5), (2, 1, 3), (2, 3, 4))]
        x = np.array((0, .28, .56, .80)) if d else np.array((0, .45, .80)); u = (0, .5, 1); alt_ = lambda x, v: 1.165 - .040 * (x / .8) ** 4 + .030 * (1 - v) ** 2; C.rej([[(sg * a, alt_(a, v), -2.34 + .36 * v) for v in u] for a in x], 1, 0, 7); C.rej([[(sg * a, alt_(a, v) - .024, -2.34 + .36 * v) for v in (0, 1)] for a in x], 3, 0, 8); C.rej([[(sg * a, alt_(a, 0) + y, -2.34) for y in (0.012, -.030)] for a in x], 1, 0, 9)
        C.quad((sg * .815, 1.20, -2.36), (sg * .815, 1.20, -1.97), (sg * .815, 1.075, -1.97), (sg * .815, 1.075, -2.36), 1, 0, 10); C.quad((sg * .50, 1.16, -2.20), (sg * .50, 1.15, -2.06), (sg * .50, .955, -2.02), (sg * .50, .955, -2.22), 3, 0, 11); C.quad((sg * .53, 1.16, -2.20), (sg * .47, 1.16, -2.20), (sg * .47, .955, -2.22), (sg * .53, .955, -2.22), 3, 0, 11)
        a = np.linspace(0, 1, 6); e = lambda v: 2.36 - .42 * abs(v) ** 3.2; C.rej([[(sg * v * .84, y, e(v) - o_) for y, o_ in ((.165, .0), (.135, .0), (.150, .20))] for v in a], 3, 1, 12)
        b = np.linspace(0, 2 * math.pi, 7); [C.tri((sg * .46, .305, -2.35), (sg * .46 + .062 * math.cos(t), .305 + .062 * math.sin(t), -2.35), (sg * .46 + .062 * math.cos(v), .305 + .062 * math.sin(v), -2.35), 13, 2, 1) for t, v in zip(b, b[1:])]
    return C.arr()
def giro_y(P, a, pos=(0, 0, 0)): c, s = math.cos(a), math.sin(a); return np.stack([P[..., 0] * c + P[..., 2] * s, P[..., 1], -P[..., 0] * s + P[..., 2] * c], -1) + np.array(pos)
def pinta_lp(T, m, g, s, cam, chapa=(.020, .019, .027), faros=1.0, pilotos=1.0, giro=0.0, rojo=1.0, metal=.55, esp=1.0, amb=1.0, min_px=2.0, k=2.0, ruido=.05, sem=3, near=.25, gris=.55, brillo=1.0, ventana=None):
    """proyecta, da luz por cara y ordena de lejos a cerca. Devuelve (t2d (n,3,2), color (n,3), material)."""
    c3 = T.mean(1); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(N, axis=1); ok = (ar > 1e-7) & ~(np.isin(s, (1, 2)) & ((N * (cam.p - c3)).sum(1) <= 0) & (m != 9)) & ~((m == 8) & (s == 0) & (cam.p[1] > .16)); N = N / np.maximum(ar, 1e-9)[:, None]; V = cam.p - c3; dv = np.linalg.norm(V, axis=1); V = V / dv[:, None]; nv = (N * V).sum(1)
    cen = np.array([T[:, :, 0].mean(), .5, T[:, :, 2].mean()]); fuera = ((c3 - cen) * N).sum(1) > 0; una = np.isin(m, (3, 7, 6, 12, 10, 13, 8, 9)) | (g > 0) | (s >= 7); cerr = (~una) & (s != 5)
    eje = np.stack([np.zeros(len(T)), np.full(len(T), .52), np.clip(c3 @ np.array((0, 0, 1.0)), -9, 9)], 1) if False else None; flip = nv < 0; N[flip] *= -1; nv = np.abs(nv); Z = (T - cam.p) @ cam.d; ok &= Z.min(1) > near
    # caras traseras: solo las superficies cerradas (chapa, cabina, goma) se descartan por su lado
    d_ = ((c3 - cen) * np.where(flip[:, None], -N, N)).sum(1)
    P2 = cam(T.reshape(-1, 3)).reshape(-1, 3, 2); A2 = np.abs((P2[:, 1, 0] - P2[:, 0, 0]) * (P2[:, 2, 1] - P2[:, 0, 1]) - (P2[:, 1, 1] - P2[:, 0, 1]) * (P2[:, 2, 0] - P2[:, 0, 0])) / 2; ok &= A2 > .05; I = np.where(ok)[0]
    # luz
    r = 2 * nv[:, None] * N - V; rg = np.random.default_rng(sem); jit = np.random.default_rng(sem).normal(0, ruido, (len(T), 3)); r2 = r + jit; r2 /= np.linalg.norm(r2, axis=1, keepdims=True); F = (.045 + .955 * (1 - np.clip(nv, 0, 1)) ** 5)[:, None]; E = np.clip(cielo_(r2, giro, rojo), 0, 1.6); E = E * (1 - gris) + gris * E.mean(1, keepdims=True) * np.array((1.02, .96, 1.06)); lisa = cielo_(r2, giro, rojo, 2); sh = np.clip(.30 + .70 * c3[:, 1] / .5, .15, 1)[:, None]; ch = np.array(chapa)
    dif = np.clip(N[:, 1], 0, 1)[:, None] * np.array((.30, .27, .34)) + np.clip(.6 * N[:, 0] + .3, 0, 1)[:, None] * np.array((.12, .05, .06)) + .10; mx = max(chapa); C = np.zeros((len(T), 3)); q = m == 1; C[q] = ((ch * dif * 3.4 * brillo + F * E * esp + metal * lisa * (ch / mx * .75 + .25 * ch.mean() / mx) * mx * 6.6 * brillo + .07 * E * brillo) * sh)[q]
    q = m == 2; C[q] = (.010 + F * E * .9 + .085 * E)[q]; q = (m == 3) | (m == 8); C[q] = (np.array((.012, .010, .015)) * (1 + 1.6 * dif) + .10 * F * E)[q]; q = m == 8; C[q] *= .45; q = m == 4; C[q] = (np.array((.020, .018, .023)) * (.6 + 2.2 * dif) + .05 * F * lisa)[q]; q = m == 5; C[q] = (np.array((.42, .40, .44)) * lisa.mean(1, keepdims=True) * 1.5 + np.array((.085, .080, .092)) * dif * 3)[q]
    q = m == 6; C[q] = np.array((.20, .19, .22)) * .6 + .52 * faros; q = m == 12; C[q] = np.array((1, .98, 1)) * (.12 + .95 * faros); q = m == 7; C[q] = np.array((.95, .045, .115)) * (.14 + .92 * pilotos); q = m == 9; C[q] = (.014, .012, .016); q = m == 10; C[q] = (.42, .40, .42); q = m == 13; C[q] = (.05, .045, .05); q = m == 15; C[q] = (.115, .105, .125); C = np.clip(C * amb, 0, 1)
    # orden exacto por parejas que se tapan
    T2, z = P2[I], Z[I]; w = 1 / z; G = shapely.polygons(T2); G = np.where(shapely.is_valid(G), G, shapely.buffer(G, 0)); tr = shapely.STRtree(G); a, b = tr.query(G, predicate='intersects'); k_ = a < b; a, b = a[k_], b[k_]; X = shapely.intersection(G[a], G[b]); q = shapely.area(X) > .02 + .002 * np.minimum(A2[I][a], A2[I][b]); a, b, X = a[q], b[q], X[q]; ce = shapely.centroid(X); cx, cy = shapely.get_x(ce), shapely.get_y(ce)
    M_ = np.concatenate([T2, np.ones((len(T2), 3, 1))], 2); K = np.linalg.solve(M_ + np.eye(3) * 1e-9, w[..., None])[..., 0]; wa = K[a, 0] * cx + K[a, 1] * cy + K[a, 2]; wb = K[b, 0] * cx + K[b, 1] * cy + K[b, 2]; ga, gb, sa, sb = g[I][a], g[I][b], s[I][a], s[I][b]
    cerca_a = wa > wb; mis = (sa == sb) & (ga != gb) & (np.abs(1 / wa - 1 / wb) < .16); cerca_a = np.where(mis, ga > gb, cerca_a); n = len(I); suc = [[] for _ in range(n)]; ind = np.zeros(n, int)
    for i, j, c in zip(a, b, cerca_a): lej, cer = (j, i) if c else (i, j); suc[lej].append(cer); ind[cer] += 1
    import heapq
    pr = -z.mean(1); H = [(pr[i], i) for i in range(n) if ind[i] == 0]; heapq.heapify(H); hecho = np.zeros(n, bool); O = []; resto = sorted(range(n), key=lambda i: pr[i]); p_ = 0
    while len(O) < n:
        if H: _, i = heapq.heappop(H)
        else:
            while hecho[resto[p_]]: p_ += 1
            i = resto[p_]
        if hecho[i]: continue
        hecho[i] = True; O.append(i)
        for j in suc[i]:
            ind[j] -= 1
            if ind[j] == 0 and not hecho[j]: heapq.heappush(H, (pr[j], j))
    # quita lo que no se ve
    lo = T2.reshape(-1, 2).min(0) - 2; hi = T2.reshape(-1, 2).max(0) + 2; lo, hi = (lo, hi) if ventana is None else (np.maximum(lo, ventana[:2]), np.minimum(hi, ventana[2:])); W_, H_ = np.ceil((hi - lo) * k).astype(int); im = np.zeros((min(H_, 3000), min(W_, 3000)), np.int32)
    for e, i in enumerate(O): cv2.fillConvexPoly(im, np.round((T2[i] - lo) * k).astype(np.int32), e + 1)
    vis = np.bincount(im.ravel(), minlength=n + 1)[1:]; O = [i for e, i in enumerate(O) if vis[e] >= min_px]; return T2[O], C[I][O], m[I][O]
def muestra(T2, C, W=480, H=220, k=2, fondo=(.05, .045, .06), cy=0):
    im = np.full((H * k, W * k, 3), fondo, np.float32)
    for t, c in zip(T2, C): q = np.stack([(t[:, 0] + W / 2) * k, (H / 2 - t[:, 1] + cy) * k], -1); cv2.fillConvexPoly(im, np.round(q * 16).astype(np.int32), [float(v) for v in c], cv2.LINE_AA, 4); cv2.polylines(im, [np.round(q * 16).astype(np.int32)], True, [float(v) for v in c], 1, cv2.LINE_AA, 4)
    return im
