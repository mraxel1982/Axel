"""Coche deportivo propio modelado por estaciones. Materiales: 1 chapa, 2 cristal, 3 negro, 4 goma, 5 llanta, 6 faro, 7 piloto, 8 bajo/hueco, 9 interior, 10 matricula, 11 freno, 12 linea de luz, 13 escape."""
from malla import *
from matplotlib.path import Path as MP
RW, FW, WR, TX = -1.30, 1.34, .345, .80
L0, L1 = -2.28, 2.30
hood = tab([(L0, .955), (-2.12, .985), (-1.85, .99), (-1.4, .985), (-.6, .96), (.3, .93), (.95, .895), (1.35, .835), (1.75, .755), (2.05, .665), (2.22, .575), (L1, .49)])     # centro
crest = tab([(L0, .925), (-2.12, .965), (-1.85, .985), (-1.45, .995), (-1.05, .965), (-.5, .925), (.3, .905), (.8, .90), (1.25, .895), (1.6, .845), (1.95, .735), (2.18, .61), (L1, .49)])  # lomo de la aleta
shH = tab([(L0, .86), (-2.12, .895), (-1.85, .915), (-1.45, .925), (-1.05, .895), (-.5, .862), (.3, .845), (.8, .838), (1.25, .82), (1.6, .765), (1.95, .665), (2.18, .56), (L1, .46)])
shW = tab([(L0, .70), (-2.12, .80), (-1.85, .865), (-1.45, .90), (-1.05, .875), (-.5, .825), (.3, .815), (.8, .835), (1.25, .862), (1.6, .835), (1.95, .735), (2.18, .58), (L1, .42)])
miW = tab([(L0, .78), (-2.12, .865), (-1.85, .925), (-1.45, .955), (-1.05, .93), (-.5, .868), (.3, .858), (.8, .885), (1.25, .925), (1.6, .915), (1.95, .845), (2.18, .70), (L1, .54)])
miH = tab([(L0, .66), (-1.85, .67), (-1.3, .66), (-.5, .60), (.3, .575), (1.3, .60), (1.95, .50), (L1, .42)])
siW = tab([(L0, .70), (-2.12, .80), (-1.85, .885), (-1.45, .915), (-1.05, .90), (-.5, .872), (.3, .866), (.8, .875), (1.25, .90), (1.6, .91), (1.95, .865), (2.18, .74), (L1, .58)])
siH = tab([(L0, .36), (-2.05, .27), (-1.7, .20), (-.8, .165), (.8, .16), (1.7, .165), (2.1, .16), (L1, .175)])
roC = tab([(-1.62, .985), (-1.25, 1.115), (-.8, 1.225), (-.35, 1.272), (.02, 1.265), (.34, 1.19), (.70, 1.055), (1.06, .90)])
roW = tab([(-1.62, .56), (-1.1, .575), (-.6, .565), (0, .565), (.34, .60), (.70, .665), (1.06, .73)])
beW = tab([(-1.62, .60), (-1.2, .73), (-.6, .775), (0, .78), (.6, .775), (1.06, .74)])
beH = tab([(-1.62, .975), (-1.2, .955), (-.6, .925), (0, .90), (.6, .885), (1.06, .885)])
def cr(P, n):
    """Catmull-Rom sobre una lista de curvas (k, nz, 2) -> (nz, m, 2)"""
    P = [A(p) for p in P]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-1]); return np.stack(out, 1)
def inp(pts, x, y): return MP(pts).contains_points(np.stack([x, y], -1))
FARO = [(.40, .565), (.62, .635), (.86, .705), (.90, .665), (.86, .60), (.62, .555), (.44, .52)]; DRL = [(.40, .572), (.62, .643), (.87, .712), (.88, .692), (.63, .62), (.42, .55)]
PIL = [(0, .775), (.62, .775), (.80, .805), (.90, .80), (.90, .64), (.86, .62), (.80, .64), (.80, .735), (.62, .735), (0, .735)]
PARR = [(0, .225), (.42, .225), (.56, .30), (.52, .43), (.40, .465), (0, .465)]; TOMA = [(.62, .24), (.84, .27), (.86, .44), (.74, .47), (.64, .40)]
DIF = [(0, .10), (.62, .10), (.74, .36), (.60, .43), (0, .43)]; HUE = [(0, .50), (.52, .50), (.58, .53), (.58, .69), (0, .69)]; MAT = [(0, .535), (.22, .535), (.22, .655), (0, .655)]
def body(M, dz=.012, arch=.40):
    z = np.unique(np.concatenate([np.arange(L0, L1, dz), [L1]])); S = lambda f: f(z)
    low = cr([np.stack([S(siW) - .10, S(siH) - .012], -1), np.stack([S(siW), S(siH) + .035], -1), np.stack([S(miW) * .5 + S(siW) * .5 - .012, S(siH) * .5 + S(miH) * .5], -1), np.stack([S(miW), S(miH)], -1), np.stack([S(shW) + .035, S(shH) - .055], -1), np.stack([S(shW), S(shH)], -1)], 14)
    up = cr([np.stack([S(shW), S(shH)], -1), np.stack([S(shW) * .86, S(crest)], -1), np.stack([S(shW) * .58, S(crest) * .55 + S(hood) * .45 + .002], -1), np.stack([S(shW) * .28, S(hood)], -1), np.stack([S(shW) * 0, S(hood)], -1)], 10)
    for sg in (1, -1):
        for Q, side in ((low, True), (up, False)):
            P = np.zeros((*Q.shape[:2], 3)); P[..., 0], P[..., 1], P[..., 2] = Q[..., 0], Q[..., 1], z[:, None]
            if side:
                for c in (RW, FW):
                    r = np.hypot(P[..., 2] - c, P[..., 1] - WR); P[..., 0] += .040 * np.exp(-((r - arch - .02) / .05) ** 2) + .016 * np.exp(-((r - arch - .12) / .10) ** 2) * (r > arch)
                g = np.exp(-((P[..., 1] - (.40 + .10 * (P[..., 2] + .2))) / .10) ** 2) * np.exp(-((P[..., 2] - .05) / .62) ** 4); P[..., 0] -= .050 * g        # hueco lateral de la puerta
            P[..., 0] *= sg
            mt = 1
            keep = (lambda c: ~((np.hypot(c[:, 2] - RW, c[:, 1] - WR) < arch) | (np.hypot(c[:, 2] - FW, c[:, 1] - WR) < arch))) if side else None
            M.grid(P, mt, flip=sg < 0, keep=keep)
        # pasos de rueda y bajos
        for c in (RW, FW): M.cyl((sg * .52, WR, c), (sg * .90, WR, c), arch + .01, 8, caps=False, n=48); M.cyl((sg * .50, WR, c), (sg * .53, WR, c), arch + .01, 8, n=48)
    # tapas de morro y cola
    n = 60
    for ze, dirz in ((L1, .035), (L0, -.03)):
        prof = np.concatenate([cr([[(siW(ze) - .10, siH(ze) - .012)], [(siW(ze), siH(ze) + .035)], [(miW(ze) * .5 + siW(ze) * .5 - .012, siH(ze) * .5 + miH(ze) * .5)], [(miW(ze), miH(ze))], [(shW(ze) + .035, shH(ze) - .055)], [(shW(ze), shH(ze))]], 14)[0], cr([[(shW(ze), shH(ze))], [(shW(ze) * .86, crest(ze))], [(shW(ze) * .58, crest(ze) * .55 + hood(ze) * .45)], [(shW(ze) * .28, hood(ze))], [(0, hood(ze))]], 10)[0]]); full = np.concatenate([prof, prof[::-1] * [-1, 1], prof[:1]]); c0 = A([0, (siH(ze) + hood(ze)) / 2]); k = np.linspace(1, 0, 40); G = c0 + (full[None] - c0) * k[:, None, None]; P = np.zeros((*G.shape[:2], 3)); P[..., :2] = G; P[..., 2] = ze + dirz * (1 - k[:, None] ** 2)
        M.grid(P, 1, flip=ze > 0)
    M.box((0, .20, 0), (1.55, .08, 3.6), 8)
def cabin(M, dz=.012):
    z = np.arange(-1.62, 1.061, dz); S = lambda f: f(z)
    Q = cr([np.stack([S(beW), S(beH)], -1), np.stack([S(beW) * .62 + S(roW) * .38 + .012, S(beH) * .60 + (S(roC) - .05) * .40], -1), np.stack([S(roW) + .018, S(roC) - .055], -1), np.stack([S(roW) * .80, S(roC) - .018], -1), np.stack([S(roW) * .4, S(roC) - .003], -1), np.stack([S(roW) * 0, S(roC)], -1)], 14)
    for sg in (1, -1):
        P = np.zeros((*Q.shape[:2], 3)); P[..., 0], P[..., 1], P[..., 2] = Q[..., 0] * sg, Q[..., 1], z[:, None]
        M.grid(P, 14, flip=sg < 0)
def zonas(p, m):
    """reparte la chapa (1) y la cabina (14) en materiales segun la posicion en el coche: bordes exactos por pixel. p: (n,3) locales; m: (n,)"""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; o = m.copy(); b = m == 1; c = m == 14; o[c] = 1
    fr = b & (z > 1.45); o[fr & inp(PARR, x, y) & (z > 1.98)] = 3; o[fr & inp(TOMA, x, y) & (z > 1.85)] = 3; o[fr & inp(FARO, x, y)] = 6; o[fr & inp(DRL, x, y)] = 12
    bk = b & (z < -1.93); o[bk & inp(DIF, x, y)] = 3; o[bk & inp(HUE, x, y) & (z < -2.2)] = 3; o[bk & inp(MAT, x, y) & (z < -2.2)] = 10; o[bk & inp(PIL, x, y)] = 7
    sd = b & (x > .7); o[sd & inp([(-.98, .60), (-.56, .565), (-.70, .43), (-.90, .37)], z, y)] = 3; o[sd & (y < .21) & (np.abs(z) < 1.0)] = 3
    e = roW(z) - .055; o[c & (z > .335) & (z < 1.0) & (x < e)] = 2; o[c & (z > -1.48) & (z < -.74) & (x < e - .02)] = 2
    W = [(.90, .905), (.40, 1.10), (.12, 1.185), (-.30, 1.205), (-.74, 1.15), (-1.12, 1.03), (-1.20, .985), (-1.05, .955), (-.6, .945), (0, .925)]; q = c & (x > roW(z) - .02); o[q & inp(W, z, y)] = 2; o[q & (np.abs(z + .42) < .022)] = 1; return o
def wheel(M, x, z, sg, spin=0.0, steer=0.0, n=10):
    """rueda completa: goma, llanta de radios, disco y pinza."""
    W = Mesh(); r, rr = WR, .262; a = np.linspace(0, 2 * np.pi, 73); pr = [(-.13, rr), (-.135, r - .03), (-.11, r - .004), (0, r), (.11, r - .004), (.135, r - .03), (.128, rr + .012), (.115, rr)]; P = np.stack([np.stack([np.full(73, p[0]), np.cos(a) * p[1], np.sin(a) * p[1]], -1) for p in pr]); W.grid(P, 4)
    pr = [(.115, rr), (.122, rr - .012), (.10, rr - .03), (.02, rr - .035)]; P = np.stack([np.stack([np.full(73, p[0]), np.cos(a) * p[1], np.sin(a) * p[1]], -1) for p in pr]); W.grid(P, 5); W.cyl((-.02, 0, 0), (.0, 0, 0), .20, 11, n=48); W.cyl((-.10, 0, 0), (-.06, 0, 0), rr, 8, n=48)
    for i in range(n):
        t = spin + 2 * np.pi * i / n
        for dt in (-.10, .10):
            u0, u1 = t + dt * .9, t + dt * 1.55; p0 = A([.075, math.cos(u0) * .05, math.sin(u0) * .05]); p1 = A([.105, math.cos(u1) * (rr - .02), math.sin(u1) * (rr - .02)]); d = p1 - p0; w = np.cross(d, [1, 0, 0]); w = w / np.linalg.norm(w); hw0, hw1 = .013, .019; t_ = A([.018, 0, 0]); V = [p0 - w * hw0, p0 + w * hw0, p1 + w * hw1, p1 - w * hw1]; V = A(V + [v - t_ for v in V]); W.add(V, [[0, 1, 2], [0, 2, 3]], 5, np.tile([1, 0, 0], (8, 1))); W.add(V, [[0, 4, 5], [0, 5, 1], [2, 6, 7], [2, 7, 3], [1, 5, 6], [1, 6, 2], [3, 7, 4], [3, 4, 0]], 5)
    W.cyl((.03, 0, 0), (.088, 0, 0), .052, 5, n=24); V, N, T, Ma = W.join(); R = rot(yaw=steer); S = A([sg, 1, 1]); M.add((V * S) @ R.T + A([x, WR, z]), T if sg > 0 else T[:, ::-1], Ma, (N * S) @ R.T)
def car(spin=0.0, steer=0.0, wing=True, wheels=True, fins=True):
    M = Mesh(); body(M); cabin(M)
    if wheels:
        for sg in (1, -1): wheel(M, sg * TX, RW, sg, spin); wheel(M, sg * TX, FW, sg, spin, steer)
    for sg in (1, -1):
        M.ell((sg * .955, .985, .66), (.10, .062, .075), 1); M.box((sg * .85, .945, .69), (.16, .025, .05), 3); M.cyl((sg * .46, .305, -2.16), (sg * .46, .305, -2.36), .062, 13, n=28, mc=3)
        # asientos (se ven por la luna)
        M.ell((sg * .33, .92, -.28), (.17, .22, .07), 9); M.ell((sg * .33, 1.09, -.30), (.09, .08, .05), 9)
    if wing:
        z = np.linspace(-2.34, -1.98, 9); x = np.linspace(-.80, .80, 21); X, Z_ = np.meshgrid(x, z, indexing='ij'); u = (Z_ + 2.34) / .36; Y = 1.165 - .040 * (X / .8) ** 4 + .030 * (1 - u) ** 2; P = np.stack([X, Y, Z_], -1); M.grid(P, 1, flip=True); P2 = P.copy(); P2[..., 1] -= .022; M.grid(P2, 3); M.box((0, 1.183, -2.335), (1.58, .024, .012), 1)
        for sg in (1, -1): M.box((sg * .805, 1.135, -2.16), (.016, .10, .38), 1); M.box((sg * .50, 1.06, -2.12), (.022, .20, .14), 3)
    # paragolpes: labio delantero y difusor
    a = np.linspace(-1, 1, 31); P = np.zeros((31, 2, 3)); e = 2.36 - .42 * np.abs(a) ** 3.2; P[:, 0] = np.stack([a * .84, np.full(31, .135), e], -1); P[:, 1] = np.stack([a * .84, np.full(31, .165), e - .01], -1); M.grid(P, 3); Q = P.copy(); Q[:, 0] = P[:, 1]; Q[:, 1] = P[:, 1] - [0, -.004, .30]; M.grid(Q, 3)
    for i in range(-3, 4) if fins else (): M.box((i * .15, .25, -2.20), (.014, .20, .22), 3)
    return M
