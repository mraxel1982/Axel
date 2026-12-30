"""muelle15.py: el muelle: rio, orilla de enfrente, puente con torres de verdad (frente, costado y arcos huecos), casas en fila, malecon y baranda."""
from callejon15 import *
MU = 'muelle'; KM = 1.; HAG = -30.                                                      # el agua esta un poco mas abajo que la calle
XEJE, XPEN = 4438.9, 133.3                                                     # por donde va el puente: X = XEJE - XPEN / a (una recta que se aleja)
XP = lambda a, lado=0.: XEJE + lado - XPEN / a
HTO, HTA = 1240., 554.                                                         # altura de las torres y del tablero
def h_tab(a): return HTA if a >= .11 else HTA - (.11 - a) / .04 * 345
def h_cable(a):
    z, zn, zl = 1 / a, 1 / .22, 1 / .11
    if z < zn: t = (zn - z) / (zn - 2.3); return 590 + 590 * (1 - t) ** 2
    if z <= zl: t = (z - zn) / (zl - zn); return 622 + 558 * (2 * t - 1) ** 2
    t = min(1., (z - zl) / (1 / .071 - zl)); b = h_tab(a) + 12; return b + (1180 - b) * (1 - t) ** 2
bru = lambda c, a, k=.52: mix(c, (.150, .178, .222), k * max(0., 1 - a / .30))
def para(f, A, B, D, c, z, **k):
    """paralelogramo por tres esquinas (columnas y renglones de la foto)."""
    f.k.z = z; A, B, D = [f.p(*p) for p in (A, B, D)]; hd = k.pop('hd', None); q = f.k if hd is None else f.k.sub(hd=hd); return q.aff(SOLID, (B[0] + D[0]) / 2, (B[1] + D[1]) / 2, B[0] - A[0], B[1] - A[1], D[0] - A[0], D[1] - A[1], c, **k)
def rio(C):
    """el agua: color de fondo quieto, el camino de la luna y renglones de brillos, cada uno a su distancia."""
    f = Foto(Plano(C, KM, 0, -80, 1445, -5), -5, -905); f.box(-90, 401, 1455, 502, (.098, .122, .158)); f.k.z += 1; f.k.lin(f.p(1455, 401), f.p(-90, 401), f.p(1455, 470), (.182, .216, .268), step=0); f.k.z += 1; f.glow(632, 446, 330, 66, (.40, .48, .58), .30, step=0); f.glow(632, 440, 120, 74, (.62, .70, .80), .42, step=0); r = random.Random(7); G = C.rizos
    for i in range(8): x = r.gauss(0, 1) * 34; f.sub(gr=[G[i % 3]], z=f.k.z + 1).glow(632 + x, 446 + r.uniform(-6, 14), r.uniform(8, 20), r.uniform(26, 44), (.80, .86, .92), .30, step=0)
    for i in range(46):                                                        # destellos de la luna: gotas de luz de puntas finas, mas juntas y mas claras al centro
        u = r.random() ** .8; y = 407 + 88 * u; o = r.gauss(0, 1); e = (5 + 15 * u) * r.uniform(.5, 1.2) * math.exp(-o * o * .18); x = 632 + o * (12 + 40 * u); f.sub(gr=[G[i % 3]], z=f.k.z + 2, hd=True if i % 3 == 2 else None).disc(x, y, e, (.90, .94, .98) if i % 3 else (.62, .70, .80), ry=.7 + .9 * u, ch=C.ve(.58 if abs(o) < .9 and i % 3 else .42), step=0)
    v = velo(C, 1150, FIN)
    for i, a in enumerate((.11, .13, .15, .18, .21, .25, .29, .34, .39, .45, .51)):
        g = Foto(hoja(C, MU, a, -5, v), -5, -890 + i); y = VC.y(HAG, a); q0, q1 = VC.q(1500, a) if a < .3 else VC.q(1900, a), VC.q(2345 + (1365 - 640) / (E_ * a), a); n = int((q1 - q0) / (46 + 60 * a))
        for j in range(n): x = q0 + (q1 - q0) * (j + r.random()) / n; e = r.uniform(5, 15) * (.5 + 3 * a); c = (.36, .42, .50) if r.random() < .55 else (.052, .066, .090); g.sub(gr=[G[(i + j) % 3]], hd=True if j % 2 else None).disc(x, y, e * 1.2, c, ry=.7 + 1.6 * a, ch=C.ve(.30 if c[0] > .1 else .58), step=0)
def orilla_lejos(C):
    """la ciudad del otro lado del rio: dos filas de casas con sus luces y su reflejo que tiembla."""
    v = velo(C, 1150, FIN); r = random.Random(19); G = C.rizos
    for a, c0, h0, h1, z, w0, w1 in ((.07, (.118, .136, .170), 260, 620, -935, 20, 46), (.09, (.086, .098, .126), 130, 330, -925, 16, 44)):
        f = Foto(hoja(C, MU, a, -5, v), -5, z); q, q1 = VC.q(1250, a), VC.q(2345 + (1380 - 640) / (E_ * a), a); base = VC.y(HAG, a) + .6
        while q < q1:
            w = r.uniform(w0, w1); h = r.uniform(h0, h1) * (1.25 if r.random() < .12 else 1); y = VC.y(h, a); c = mul(c0, r.uniform(.86, 1.16)); f.box(q, y, q + w + .4, base, c, step=0); f.k.z += 1; f.box(q, y, q + w, y + 1., mul(c, 1.35), step=0); f.k.z -= 1
            if r.random() < .30: x = q + w * r.uniform(.25, .75); f.box(x - 2.4, y - 4.6, x + 2.4, y, c, step=0)
            for _ in range(int(w * (base - y) / 105)): x, yy = r.uniform(q + 1.5, q + w - 3), r.uniform(y + 2.5, base - 4); k = r.random(); u = f.sub(hd=None if k < .5 else True); u.k.z += 2; u.box(x, yy, x + r.uniform(1.3, 2.4), yy + 1.5, (.98, .74, .42) if k < .55 else (.62, .70, .80) if k < .9 else (1, .34, .30), step=0)
            q += w
    f = Foto(hoja(C, MU, .09, -5, v), -5, -915); y = VC.y(HAG, .09); q0 = VC.q(1450, .09); n = 62; f2 = f.sub()
    for i in range(n):                                                         # luces de la orilla y su camino en el agua
        x = q0 + (q1 - q0) * (i + r.uniform(.2, .8)) / n; c = (1, .76, .42) if r.random() < .78 else (.74, .86, 1) if r.random() < .6 else (1, .30, .26); f.k.z = -913; f.box(x - .9, y - 3, x + .9, y - 1.2, mix(c, (1, 1, 1), .35), step=0)
        h = r.uniform(9, 17); f.sub(gr=[G[i % 3]], z=-880, hd=True if i % 3 == 1 else None).glow(x, y + 1 + h * .8, r.uniform(1.8, 3.2), h, c, .42 if i % 2 else .58, step=0)
    f.k.z = -884; f.box(q0, y - .6, q0 + (q1 - q0) / 3 + .5, y + .9, (.045, .055, .075), step=0); f.box(q0 + (q1 - q0) / 3, y - .6, q0 + (q1 - q0) * 2 / 3 + .5, y + .9, (.045, .055, .075), step=0); f.box(q0 + (q1 - q0) * 2 / 3, y - .6, q1, y + .9, (.045, .055, .075), step=0)
def torre(C, a, zt, G, cerca=True):
    """una torre del puente: tres pilares, dos arcos en punta por los que se ve el cielo, cornisa y su costado. """
    W = VC; Xc = XP(a); L = 508.; x0 = Xc - L / 2 / E_; v = velo(C, max(1150, XEJE - 1010 / (E_ * a)), FIN); r = random.Random(int(a * 100)); PI = ((0, 104), (206, 302), (404, 508)); AR = ((104, 206), (302, 404)); h_s, h_a = 900., 1060.
    def cara(b, z, tono, dx=0., ext=0.):
        f = Foto(hoja(C, MU, b, -3, v), -3, z); q = lambda x: W.q(x0 + (x + dx) / E_, b); y = lambda h: W.y(h, b); bx = lambda x_, x1, h0, h1, k, dz=0, **o: (setattr(f.k, 'z', z + dz), f.box(q(x_), y(h1), q(x1), y(h0), k, step=0, **o))
        for i, (p, s) in enumerate(PI): bx(p, s + ext, 540, HTO, tono(.8, i), 0)
        bx(-14, L + 14 + ext, HAG, 545, tono(.45, 1), 0); bx(100, 408 + ext, h_a - 4, HTO, tono(.95, 1), 0); f.k.z = z
        for i, (p, s) in enumerate(AR):                                        # los arcos
            m = (p + s) / 2; N = 4
            for sg, e in ((1, p), (-1, s)):
                K = [(e + sg * (m - p) * (1 - math.cos(t * math.pi / 2 / N * 1.0)) , h_s + (h_a - h_s) * math.sin(t * math.pi / 2 / N)) for t in range(N + 1)]; [f.poly([(q(e), y(h_a)), (q(A[0]), y(A[1])), (q(B[0]), y(B[1]))], tono(.9, 1), step=0) for A, B in zip(K, K[1:]) if abs(A[1] - B[1]) > .01]
        return f, q, y, bx
    fr = lambda u, i: bru(mix((.070, .070, .090), (.122, .118, .142), u), a); at = lambda u, i: bru(mix((.125, .138, .170), (.190, .208, .250), u), a, .4)
    cara(a, zt, at, dx=-34., ext=34.)                                          # costado (a la izquierda) y cara de atras
    f, q, y, bx = cara(a, zt + 4, fr); st = lambda k: bru(k, a)
    for p, s in ((-10, 10), (84, 104), (206, 222), (286, 302), (404, 420), (492, 518)): bx(p, s, 300, HTO - 60, st((.168, .162, .188)) if p in (-10, 206, 404) else st((.060, .060, .078)), 2)
    for h, k, e in ((HTO - 6, 1.9, 16), (HTO - 60, 1.35, 10), (560, 1.5, 12), (486, .5, 14), (300, 1.25, 16), (90, 1.2, 18)): bx(-e, L + e, h - 9, h, mul(st((.112, .108, .132)), k), 3)
    for i in range(34 if cerca else 14): x, h = r.uniform(4, L - 60), r.choice((r.uniform(-10, 520), r.uniform(1075, 1170))); w = r.uniform(24, 58); bx(x, min(L, x + w), h, h + r.uniform(12, 20), mul(st((.112, .108, .134)), r.choice((.72, .85, 1.25, 1.4))), 1, hd=True if i % 2 else None)
    for i in range(4): bx(16 + 128 * i, 100 + 128 * i, 110, 280, st((.056, .056, .074)), 1)
    f.k.z = zt + 9; [f.glow(q(x), y(h), 46 * a / .22, 60 * a / .22, (1, .66, .36), .30, step=0) for x, h in ((52, 610), (256, 610), (456, 610))]; u = f.sub(gr=[G[0]]); u.k.z += 1; [(u.disc(q(x), y(HTO + 16), 2.1 * a / .22, (1, .28, .24), step=0), u.glow(q(x), y(HTO + 16), 12 * a / .22, 10 * a / .22, (1, .2, .2), .42, step=0)) for x in (18, 490)]; f.line(q(254), y(HTO), q(254), y(HTO + 92), 1.1, st((.07, .07, .09)))
    # su reflejo: rebanadas oscuras que se mueven, siempre debajo de la torre
    g = Foto(hoja(C, MU, a, -3, v), -3, -999); yw = W.y(HAG, a); n = 11 if cerca else 13; H = 502 - yw
    c = (.046, .055, .076); k = a / .22; g.box(q(-14) - 3, yw - .3, q(L + 14) + 3, yw + H * .52, c, ch=C.ve(.76), step=0); g.k.lin(g.p(q(L + 14) + 3, yw + H * .52), g.p(q(-14) - 3, yw + H * .52), g.p(q(L + 14) + 3, 505), c, ch=C.ve(.76), step=0)
    for i, (u, e) in enumerate(((q(-14) - 3, -1), (q(L + 14) + 3, 1)) * 2): w = r.uniform(3, 8) * k; b = sorted((u - e, u + e * w)); g.sub(gr=[C.rizos[i % 3]]).k.lin(g.p(b[1], yw), g.p(b[0], yw), g.p(b[1], yw + H * r.uniform(.4, .95)), c, ch=C.ve(.58), step=0)
    for i in range(n): x = r.uniform(10, L - 10); g.sub(gr=[C.rizos[(i + 1) % 3]], z=-997, hd=True if i % 2 else None).glow(q(x), yw + H * r.uniform(.25, .75), 3.4 * k, H * r.uniform(.14, .30), (.24, .28, .35) if i % 3 else (.95, .66, .36), .30 if i % 3 else .42, step=0)
def puente15(C):
    """el puente: el tablero son tiras que se van al fondo (viga, armadura, parte de abajo y luces), los cables cuelgan entre las torres y sus focos titilan."""
    W = VC; G = [C.L.group() for _ in range(3)]; r = random.Random(3); C.compas([(m + d, 1007, alf_(g, u, .12)) for m, g in zip((0, 3, 5), G) for d, u in ((0, .42), (1, 1))], 2); y = W.y
    for i in range(29, 6, -1):
        a = i / 100; De = max(1200., XEJE - 990 / (E_ * a))
        if De > 2340: continue
        z = -985 + 3 * (i - 7) if i < 22 else -924 + 3 * (i - 22); f = Foto(hoja(C, MU, a, -3, velo(C, De, FIN)), -3, z); b = a + .01; e = lambda lado, D: .01 * E_ * (XEJE + lado - D)
        for lado, prin in ((-88, True), (92, False)):
            x = W.q(XP(a, lado), a); wx, wm = e(lado, De) + .8, e(lado, (De + 2345) / 2); Y = lambda fn, k=0: (y(fn(a) + k, a), y(fn(b) + k, b))
            if prin:
                for h0, h1, c, dz in ((-104, -56, (.050, .052, .068), 0), (-58, 0, (.118, .104, .112), 1), (-6, 4, (.36, .27, .20), 2), (-60, -53, (.225, .180, .160), 2)): (t0, t1), (b0, b1) = Y(h_tab, h1), Y(h_tab, h0); s = ((t1 - t0) + (b1 - b0)) / 2 / wm; para(f, (x, b0), (x + wx, b0 + s * wx), (x, t0), bru(c, a), z + dz)
                if a > .125: (t0, t1), (b0, b1) = Y(h_tab, -8), Y(h_tab, -52); n = 2 if a < .19 else 3; f.k.z = z + 2; [(f.line(x + wm * j / n, b0 + (b1 - b0) * j / n, x + wm * (j + .5) / n, t0 + (t1 - t0) * (j + .5) / n, .55 + a, bru((.052, .050, .062), a), step=0), f.line(x + wm * (j + .5) / n, t0 + (t1 - t0) * (j + .5) / n, x + wm * (j + 1) / n, b0 + (b1 - b0) * (j + 1) / n, .55 + a, bru((.052, .050, .062), a), step=0)) for j in range(n)]
                for j in range(2): u = (j + .5) / 2; q = f.sub(gr=[G[(i + j) % 3]]) if j else f; q.k.z = z + 2; q.disc(x + wm * u, y(h_tab(a + .01 * u) + 17, a + .01 * u), .55 + 4.4 * a, (1, .84, .56), step=0)
            N = 3 if a > .1 else 2; K = [(x + wm * j / N, y(h_cable(a + .01 * j / N), a + .01 * j / N)) for j in range(N + 1)]; f.k.z = z; cc = bru((.200, .192, .208) if prin else (.110, .110, .130), a)
            for (p0, q0), (p1, q1) in zip(K, K[1:]): f.line(p0, q0, p1 + .5, q1, (.9 + 4 * a) * (1 if prin else .7), cc, step=0)
            for j in range(3 if prin else 0):                                  # tirantes y focos del cable
                u = (j + .5) / 3; b_ = a + .01 * u; xx, yc, yt = x + wm * u, y(h_cable(b_), b_), y(h_tab(b_), b_)
                if yt - yc > 5: f.sub(hd=True if j == 1 else None).line(xx, yc, xx, yt, .5 + .8 * a, bru((.128, .126, .146), a), step=0)
                if j != 1 or a > .15: q = f.sub(gr=[G[(i * 2 + j) % 3]]); q.k.z = z + 2; q.disc(xx, yc, .6 + 5 * a, (1, .94, .78), step=0); q.glow(xx, yc, 2 + 26 * a, 2 + 26 * a, (1, .74, .42), .42, step=0) if j == 0 else None
    torre(C, .11, -971, G, False); torre(C, .22, -940, G)
    f = Foto(hoja(C, MU, .13, -5, velo(C, 1200, FIN)), -5, -876); f.k.z = -876         # la sombra del tablero en el agua
    for i in range(14): a = .085 + .006 * i; x = W.q(XP(a, -88), .13) + (a - .13) * E_ * -2100; yy = 390 + (200 + h_tab(a)) * a; f.sub(gr=[C.rizos[i % 3]]).glow(x, yy, 58, 11, (.040, .050, .070), .42, step=0) if yy < 494 and i % 2 == 0 else None
def borde_m(a): return 2040 + 157 * (1 / a - 1.316) if a >= .32 else 1915.
def piso_muelle(C):
    """el malecon: renglones de piso, cada uno a su distancia, con el muro bajo que lo separa del agua."""
    W = VC; r = random.Random(5); v = velo(C, 1150, FIN)
    for i in range(14, 76):
        a = i / 100; zl = -1 if a < .69 else 1; f = Foto(hoja(C, MU, a, zl, v), zl, -999 + (2 * (i - 14) if zl < 0 else 0)); X = borde_m(a); y0, y1 = W.y(0, a), W.y(0, a + .01); u = (a - .14) / .62; c = mix((.168, .160, .176), (.112, .104, .110), u ** .7); q0, q1 = W.q(1690, a), W.q(X, a); f.box(q0, y0 - .1, q1 + 3, y1 + .2, c, step=0); m = W.q(1862, a); f.box(q0, y0 - .1, m, y1 + .2, mul(c, 1.22), step=1)
    S = C.suelo4 = Suelo(C, W, MU, -1, -870)
    for X, a, w, c, vv, h in ((1885, .47, 120, (1, .66, .36), .42, 26), (1880, .40, 110, (1, .34, .28), .30, 24), (1880, .33, 110, (.80, .40, .95), .30, 24), (1882, .29, 100, (.36, .66, 1), .30, 24), (1890, .22, 130, (1, .70, .38), .30, 30), (1950, .52, 170, (1, .66, .34), .30, 22), (2010, .60, 150, (.42, .50, .60), .20, 18), (2120, .40, 160, (.42, .50, .60), .20, 22), (1850, .60, 110, (1, .72, .42), .42, 24)): S.charco(X, a, w * E_, c, vv, 2, ry=h)
    for i in range(26): X, a = r.uniform(1850, 2080), round(r.uniform(.24, .66), 2); w = r.uniform(12, 34); f = S.lam(a); f.k.z = S.z + 5; q, yy = W.q(X, a), W.y(0, a); f.sub(hd=True if i % 2 else None).glow(q, yy, w * a * 1.5, 7 * a + 2.4, (.90, .66, .40) if i % 3 == 0 else (.52, .54, .62), .30, step=0)
def casas_muelle(C):
    """la fila de casas del muelle: libreria, casa alta con sus dos locales, un baldio con su poste y la heladeria."""
    W = VC; X = 1800.; amb = (.35, .325, .375); v1, v3 = C.v1, C.v3; D0 = 1500.; gn = ((.12, .30, .24), (.52, .52, .46))
    A = [dict(a0=.44, a1=.37, H=287, alb=(.50, .37, .33), pisos=((172, 246),), luces=.5, tienda=((1., .76, .44), gn, None)), dict(a0=.37, a1=.27, H=393, alb=(.47, .35, .33), pisos=((172, 238), (280, 350)), luces=.45, tienda=((1., .74, .46), ((.26, .13, .36), (.36, .20, .48)), None))]
    M = C.casas['MU1'] = pared_larga(C, W, X, 1, A, zm(.27), amb, D0, FIN, sem=23, zona=MU, nieb=.45)
    B = [dict(a0=.26, a1=.19, H=276, alb=(.48, .37, .34), pisos=((170, 236),), luces=.55, tienda=((1., .74, .44), gn, None)), dict(a0=.19, a1=.13, H=236, alb=(.44, .36, .36), pisos=((160, 212),), luces=.5, tienda=((1., .72, .42), ((.40, .14, .16), (.50, .42, .38)), None))]; M2 = C.casas['MU2'] = pared_larga(C, W, X, 1, B, zm(.13), amb, D0, FIN, sem=29, zona=MU, nieb=.5)
    for M_, t, a0, a1, h, c, ch in ((M, 'BOOKS', .435, .378, 139, (1, .22, .24), v1), (M, 'DISCO', .366, .325, 139, (.80, .36, 1), v3), (M, 'CAFE', .315, .275, 139, (.34, .70, 1), v3), (M2, 'BERRY', .256, .20, 139, (1, .74, .24), v1)):
        for s in M_:
            if a1 - .006 < s.a < a0 - .004: s.banda(h - 17, h + 17, (.045, .025, .035), 5, sal=3); [s.filo(k, k + 2.4, c, 6, sal=3, ch=ch) for k in (h - 17, h + 14.6)]
        letras_lado(M_, None, t, a0 - .003, a1 + .003, h, 19, mix(c, (1, 1, 1), .62), None, dz=8, sal=3.)
    def frente(x0, a, H, V, puerta, sem, al):
        F = Frente(C, W, x0, X, a, -1, zm(a) + 8, zona=MU); F.amb = (.30, .27, .305); L = F.L; col = lambda x, h: aire_(ilum(al, F.X0 + x / E_, h, a, FRE, F.amb, 0), a, .35); p = lambda h, k: mul(aire_(ilum(PIED, F.X0 + 60, h, a, FRE, F.amb, 0), a, .35), k); vv = [(x - 16, x + 16, h0, h1) for x, h0, h1, _ in V] + ([(puerta - 19, puerta + 19, 0, 96)] if puerta else [])
        fachada(F, col, 0, H - 22, vv, hil=14, sueltos=.12, sem=sem, tol=.03); [ventanitas(F, [x], h0, h1, 32, col, {0} if l else set(), sem + i) for i, (x, h0, h1, l) in enumerate(V)]; F.r(0, L, H - 36, H - 16, p(H, .5), 0, 5); losa(F, H - 17, H, p); F.r(L - 10, L, 0, H - 20, p(150, .75), 0, 6); F.r(0, L, 0, 14, p(8, .55), 0, 6)
        if puerta: F.r(puerta - 19, puerta + 19, 0, 96, (.09, .065, .055), 0, 1); F.r(puerta - 13, puerta + 13, 34, 88, (.98, .74, .42), 0, 2); F.r(puerta - 1.5, puerta + 1.5, 34, 88, (.10, .07, .055), 0, 3); toldo(F, puerta - 28, puerta + 28, 122, 100, aire_((.12, .30, .24), a, .3), 2, 8, 30, aire_((.10, .24, .20), a, .3), 1.)
        cajon(F, L * .30, L * .30 + 34, H, H + 34, p); return F
    C.casas['LIB'] = frente(1668., .44, 287, ((60, 172, 246, True), (150, 172, 246, False)), 172, 101, (.50, .37, .33)); C.casas['BER'] = frente(1690., .26, 276, ((40, 170, 236, False), (120, 170, 236, True)), None, 103, (.48, .37, .34))
    # poste con cables en el baldio
    f = Foto(hoja(C, MU, .27, -1, velo(C, 1500, FIN)), -1, zm(.26) + 40); q = W.q(1838, .27); y = lambda h: W.y(h, .27); f.line(q, y(0), q, y(520), 2.6, (.060, .050, .052)); f.line(q - .8, y(0), q - .8, y(520), .8, (.20, .15, .12)); [f.line(q - 13, y(h), q + 13, y(h + 6), 1.6, (.065, .056, .058)) for h in (500, 462)]; f.box(q + 2, y(430), q + 7, y(388), (.090, .090, .102))
def orillas_muelle(C):
    """el murete del agua y el bordillo de la banqueta. Vistos de lado son lineas casi acostadas: cada renglon se dibuja con la inclinacion justa de cada tramo del camino, y solo un tramo esta prendido."""
    W = VC; V = [((d0 + d1) / 2, velo(C, d0, d1, True), None, (d1 - d0) / 2) for d0, d1 in ((1150., 1340.), (1340., 1510.), (1510., 1660.), (1660., 1730.), (1730., 1800.))]; vd = velo(C, 1800., FIN, True); V += [(1800. + o, vd, g, .21 * o) for o, g in C.casas['MU1'].V]
    TAPA, CARA, FUERA, LUZ_M = (.200, .185, .192), (.120, .110, .118), (.070, .070, .084), (.36, .325, .315)
    for i in range(14, 76):
        a, b = i / 100, round(i / 100 + .01, 2); zl = -1 if a < .69 else 1; z = -999 + (2 * (i - 14) if zl < 0 else 0) + 1; X0, X1 = borde_m(a), borde_m(b); pa, ca, fu, lu = [aire_(c, a, .45) for c in (TAPA, CARA, FUERA, LUZ_M)]; hb = HAG if a < .69 else 0
        for D, v, g, me in V:                                                    # me: cuanto se aleja la camara del centro del tramo; ahi los renglones se separan, asi que cada uno se alarga lo que falta
            f = Foto(hoja(C, MU, a, zl, v), zl, z); f = f.sub(gr=[g]) if g else f; f.k.z = z; P = lambda x, h: (W.q(x, a), W.y(h, a)); S = lambda x, h: (W.q(x, b) - D * E_ * .01, W.y(h, b) + .25)
            def mas(A, B): e = 1 + min(1.5, (me * E_ * .01 + .3) / max(abs(B[0] - A[0]), .4)); return A[0] + (B[0] - A[0]) * e, A[1] + (B[1] - A[1]) * e
            q = f.p(*P(X0, 0))[0]; e0, e1 = X0 - 10, X1 - 10
            if S(e1, 0)[0] > P(e0, 0)[0]: para(f, P(e0, 0), mas(P(e0, 0), S(e1, 0)), P(e0, 26), ca, z)                      # la cara de aca
            else: para(f, P(X0, hb), mas(P(X0, hb), S(X1, hb)), P(X0, 26), fu, z)                                          # o la que da al agua
            para(f, P(e0, 26), P(X0, 26), mas(P(e0, 26), S(e1, 26)), pa, z); (x0, y0), (x1, y1) = P(e0, 26), mas(P(e0, 26), S(e1, 26)); f.k.line(*f.p(x0, y0), *f.p(x1, y1), .95 / E_, lu, step=0)
            k0, k1, k2 = 1862 - 7, 1862 + 2, 1862 + 9; para(f, P(k0, 0), P(k1, 0), mas(P(k0, 0), S(k0, 0)), aire_((.29, .255, .245), a, .4), z); para(f, P(k1, 0), P(k2, 0), mas(P(k1, 0), S(k1, 0)), (.056, .051, .057), z)
def cosas_muelle(C):
    """faroles, baranda de enfrente, bolardos, la parada y las bancas."""
    W = VC; [farol(C, W, X, a, h, 1, Da=1200, Db=FIN, zona=MU, z=(zm(a) + 60)) for X, a, h in ((1946, .50, 364), (1908, .28, 364), (1892, .17, 362), (1885, .11, 350))]
    a = .76; O_, L_ = (.060, .058, .068), (.27, .255, .265); X0 = 2040; n = 5
    for i in range(12):                                                        # baranda pegada al agua, por tramos
        u, w = X0 + 110 * i, X0 + 110 * (i + 1); D0 = u - (ANCHO - W.V + 10) / (E_ * a)
        if D0 > 2340: break
        f = Foto(hoja(C, MU, a, 1, velo(C, max(1150, D0), FIN)), 1, -565); q0, q1 = W.q(u, a), W.q(w, a); y = lambda h: W.y(h, a); f.box(q0, y(46), q1 + .4, y(42), O_, step=0); f.box(q0, y(46.6), q1 + .4, y(45), L_, step=1); [f.box(q0, y(h), q1 + .4, y(h - 2.6), O_, step=0) for h in (30, 16)]; f.k.z += 2
        for j in range(2): x = q0 + (q1 - q0) * j / 2; f.box(x - 2.4, y(48), x + 2.4, y(0), O_, step=0); f.box(x - 2.4, y(48), x - 1.2, y(0), L_, step=1); f.box(x - 4, y(5), x + 4, y(0), O_, step=0)
        f.k.z -= 3; f.box(q0, y(3), q1 + .4, y(-1.4), (.29, .275, .285), step=0); [f.sub(hd=True).box(q0 + (q1 - q0) * (j + .5) / 9, y(42), q0 + (q1 - q0) * (j + .5) / 9 + 1.1, y(2), (.075, .072, .084), step=0) for j in range(9)]
    for X, t in ((2140, 0), (2262, 1), (2372, 0), (2600, 0), (2790, 1), (2960, 0)):
        F = Frente(C, W, X - 12 if t == 0 else X - 34, X + 12 if t == 0 else X + 34, .80, 1, -556, zona=MU); L = F.L; F.disco(L / 2, 0, L * .72, (.020, .019, .025), 0, 0, rh=5, ch=C.ve(.58))
        if t == 0: F.r(L * .2, L * .8, 0, 22, (.072, .070, .080), 0, 2); F.r(L * .2, L * .34, 0, 22, (.21, .20, .21), 0, 3); F.disco(L / 2, 25, L * .50, (.115, .112, .125), 0, 4, rh=6.5); F.disco(L / 2, 27, L * .38, (.24, .235, .25), 0, 5, rh=3)
        else: F.caja(4, L - 4, 0, 22, (.112, .108, .118), (.07, .068, .076), None, .01, 2, encima=(.23, .22, .235)); F.r(0, L, 18, 24, (.205, .198, .212), .01, 8)
    F = Frente(C, W, 2092, 2168, .34, -1, zm(.34) + 40, zona=MU); L = F.L; k = lambda c: aire_(c, .34, .4)                        # la parada
    F.disco(L / 2, 0, L * .6, (.02, .02, .026), 0, 0, rh=6, ch=C.ve(.58)); F.r(4, L - 4, 14, 108, k((.30, .36, .42)), -.01, 0, ch=C.ve(.30)); F.r(6, L - 6, 100, 106, (1, .88, .66), -.01, 3, ch=C.lz.c); [F.r(x, x + 4, 0, 112, k((.075, .073, .082)), 0, 3) for x in (2, L * .36, L * .68, L - 6)]; F.r(-6, L + 6, 110, 122, k((.115, .110, .122)), .01, 12); F.r(-6, L + 6, 119, 122, k((.30, .28, .29)), .01, 13); x0, x1 = L * .70, L - 7; F.r(x0 - 2, x1 + 2, 16, 102, k((.06, .058, .066)), 0, 2); F.r(x0, x1, 20, 98, (.90, .74, .58), 0, 3); F.r(x0, x1, 56, 98, (.80, .27, .30), 0, 4, ch=C.v3); F.disco((x0 + x1) / 2, 60, 9, (1., .88, .66), 0, 5, rh=9); F.r(x0, x1, 40, 58, (.20, .15, .20), 0, 6); [F.r(x0 + 3, x0 + 3 + v, h, h + 3, (.32, .20, .20), 0, 6) for h, v in ((31, 24), (25, 17))]; F.r(12, L * .62, 26, 32, k((.20, .14, .10)), 0, 4); F.brillo(L / 2, 60, 90, 80, (1, .82, .56), .30, 0, 1)
def riel15(C):
    """el riel elevado que pasa detras de las casas y llega al puente: viga, columnas en la sombra y su orilla de luz."""
    W = VC; amb = (.30, .29, .35); M = Lado(C, W, 1690., .46, .08, 1, -3, -978, paso=2, Da=1500., Db=FIN, des=.62, A=pasos(.46, .08, .25)); C.casas['RIEL'] = M; k = lambda c, a, v=.62: aire_(c, a, v)
    for t in M:
        a = t.a; ab = min(612., 330 + 2300 * (a - .08)) if a < .20 else 612.; H = ab; t.banda(150, H - 52, k((.046, .047, .062), a), 0)
        if t.i % 3 == 0 or t.d > .015: t.banda(150, H - 52, k((.092, .086, .100), a), 1, u0=.25, u1=.62); t.banda(150, H - 52, k((.16, .135, .13), a), 1, u0=.25, u1=.34)
        t.banda(H - 56, H - 12, k((.120, .108, .118), a), 1); t.filo(H - 57, H - 50, k((.060, .056, .068), a), 1); t.filo(H - 35, H - 31, k((.070, .064, .076), a), 1); t.filo(H - 14, H, k((.165, .145, .148), a), 1, sal=6); t.filo(H - 2.4, H, k((.42, .31, .235), a), 1, sal=6)
        if a > .16: t.filo(H + 26, H + 29, k((.100, .094, .108), a), 1, sal=4); t.banda(H, H + 28, k((.100, .094, .108), a), 1, u0=.45, u1=.62, sal=4)
def muelle(s): rio(s); riel15(s); orilla_lejos(s); puente15(s); piso_muelle(s); casas_muelle(s); orillas_muelle(s); cosas_muelle(s)
