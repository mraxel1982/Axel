"""esc03.py: la vecindad (20.2-30.5 s). Amanece: sale del pozo a la calle empedrada, un toldo lo sube a las azoteas y brinca de casa en casa entre tinacos, ropa tendida y papel picado."""
from vida17 import *
from esc02 import chorro
ROPA = [(.74, .70, .62), (.56, .16, .12), (.16, .30, .36), (.70, .50, .14), (.50, .52, .56), (.24, .34, .16), (.66, .34, .34)]
def cerros(lu):
    """sierra lejana y un cerro lleno de casitas."""
    r = random.Random(5); p = Plano(lu, .03, -5, -960); k = p.tinta(-960)
    for c, b, a, n, s_ in (((.72, .50, .42), 34, 30, 9, 1), ((.56, .38, .34), 14, 26, 11, 4)):
        P = [(-480 + 960 * i / n, b + a * (.5 + .5 * math.sin(i * 1.9 + s_)) * r.uniform(.6, 1.1)) for i in range(n + 1)]
        for (x0, y0), (x1, y1) in zip(P, P[1:]): lo = min(y0, y1); k.la.rect((x0 + x1) / 2, (lo - 70) / 2, x1 - x0 + .5, lo + 70, c, zo=-960 + s_, gr=k.gr); k.la.tri((x0, lo), (x1, lo), (x0 if y0 > y1 else x1, max(y0, y1)), c, zo=-960 + s_, gr=k.gr)
    p = Plano(lu, .14, -5, -930); k = p.tinta(-930); f = lambda x: 30 + 40 * math.exp(-((x + 160) / 150) ** 2) + 30 * math.exp(-((x - 300) / 120) ** 2) + 5 * math.sin(x / 40.); w = 26
    for i in range(-24, 25): x = i * w; k.la.rect(x, f(x) / 2 - 80, w + .5, f(x) + 160, (.47, .34, .26), zo=-930, gr=k.gr); k.la.disc(x, f(x) - 2, w * .62, (.52, .38, .29), ry=5, zo=-930, gr=k.gr); [k.la.disc(x + r.uniform(-13, 13), f(x) * r.uniform(.1, .95) - 6, r.uniform(5, 12), r.choice([(.40, .33, .20), (.36, .32, .17), (.56, .40, .29)]), ry=r.uniform(1.6, 3.4), zo=-928, gr=k.gr, hd=j_ % 2 == 1) for j_ in range(4)]
    C = [(.70, .42, .24), (.62, .50, .38), (.54, .26, .18), (.42, .46, .42), (.72, .56, .30), (.60, .36, .32), (.66, .60, .52)]
    for j in range(9):
        for i in range(-34, 35):
            x = i * 18.5 + r.uniform(-5, 5) + j * 8; y = f(x) * (1 - j * .19) - 3 - j * 3 if j < 6 else -26 - (j - 6) * 15 + 4 * math.sin(x / 50.)
            if (y < -20 and j < 6) or r.random() < .16: continue
            a, h = r.uniform(9, 15), r.uniform(6, 11); c = mz_(r.choice(C), (.80, .56, .42), .30 - j * .05); z = -925 + j * 4; k.la.rect(x, y + h / 2, a, h, tuple(.80 * v for v in c), zo=z, gr=k.gr); k.la.rect(x + a * .36, y + h / 2, a * .30, h, tuple(min(1, 1.18 * v) for v in c), zo=z + 1, gr=k.gr); k.la.rect(x, y + h + .3, a + 1, 1.1, tuple(.5 * v for v in c), zo=z + 1, gr=k.gr, hd=True)
            q = (1, .84, .48) if r.random() < .3 else (.16, .13, .13); k.la.rect(x - a * .2, y + h * .5, 1.8, 2.2, q, zo=z + 2, gr=k.gr, hd=True)
            if r.random() < .35: k.la.disc(x + r.uniform(-.2, .3) * a, y + h + 2, r.uniform(1.6, 3.6), (.20, .24, .11), zo=z + 1, gr=k.gr, hd=True)
def mz_(a, b, k): return tuple(u + (v - u) * k for u, v in zip(a, b))
def tendedero(lu, J, x0, x1, y, seed, z=-420, h=58):
    """mecate con ropa que ondea: cada prenda gira un poco desde la pinza."""
    r = random.Random(seed); k = J.p.tinta(z); L = lu.L; la = k.la
    for x in (x0, x1): la.rect(x, y + h / 2, 2.6, h, (.22, .14, .09), zo=z, gr=k.gr); la.rect(x - .8, y + h / 2, .7, h, (.52, .34, .20), zo=z + 1, gr=k.gr, hd=True); la.rect(x, y + h - 3, 13, 2, (.22, .14, .09), zo=z, gr=k.gr)
    f = lambda x: y + h - 3 - 9 * (1 - ((2 * x - x0 - x1) / (x1 - x0)) ** 2); n = max(3, int((x1 - x0) / 24)); P = [x0 + (x1 - x0) * i / 8 for i in range(9)]; [la.line(a, f(a), b, f(b), .7, (.80, .74, .64), zo=z + 4, gr=k.gr) for a, b in zip(P, P[1:])]
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n; c = r.choice(ROPA); o_ = tuple(.62 * v for v in c); b = f(x); g = L.group(); q = J.p.tinta(z + 5, gr=[g]); cen = lu.punto(J.p.tinta(z), x, b, g); m = r.randrange(4); w = (x1 - x0) / n * r.uniform(.66, .82); R = lambda u, v, a, e, cc, zz=5, **kk: q.la.rect(x + u, b - v, a, e, cc, zo=z + zz, gr=q.gr, **kk)
        if m == 0: R(0, 12, w * .62, 22, c); R(-w * .40, 6, w * .26, 9, c); R(w * .40, 6, w * .26, 9, c); R(w * .20, 12, w * .16, 21, o_, 6); q.la.disc(x, b - 1, w * .13, o_, ry=2, zo=z + 6, gr=q.gr)
        elif m == 1: R(-w * .2, 15, w * .30, 29, c); R(w * .2, 15, w * .30, 29, o_); R(0, 4, w * .74, 7, c, 6)
        elif m == 2: R(0, 15, w, 29, c); [R(u * w, 15, w * .13, 29, o_, 6, hd=j == 1) for j, u in enumerate((-.32, .02, .34))]; R(0, 28.4, w, 1.6, tuple(min(1, 1.3 * v) for v in c), 7)
        else: R(0, 8, w * .5, 15, c); R(w * .12, 8, w * .16, 15, o_, 6); q.la.tri((x - w * .25, b - 14), (x + w * .25, b - 14), (x + w * .38, b - 27), c, zo=z + 5, gr=q.gr); q.la.tri((x - w * .25, b - 14), (x + w * .38, b - 27), (x - w * .38, b - 27), c, zo=z + 5, gr=q.gr)
        d = r.uniform(5, 9); p = 1.90476; f_ = i * .17 % .9; ciclo(lu, p, [(f_, 1346, rot_(g, cen, d, p / 2, 1)), (f_ + p / 2, 1346, rot_(g, cen, -d, p / 2, 1))])
def picado(lu, J, x0, x1, y0, y1, seed, z=-430):
    """papel picado de lado a lado de la calle: tres grupos que ondean a destiempo."""
    r = random.Random(seed); C = [(.86, .22, .32), (.96, .64, .14), (.20, .50, .46), (.92, .86, .74), (.52, .24, .50), (.36, .54, .22)]; f = lambda u: y0 + (y1 - y0) * u - 30 * (1 - (2 * u - 1) ** 2); n = int((x1 - x0) / 17); k = J.p.tinta(z); G_3 = [lu.L.group() for _ in range(3)]
    for i in range(10): a, b = i / 10, (i + 1) / 10; k.la.line(x0 + (x1 - x0) * a, f(a), x0 + (x1 - x0) * b, f(b), .6, (.30, .22, .18), zo=z, gr=k.gr)
    for i in range(n):
        u = (i + .5) / n; x, y = x0 + (x1 - x0) * u, f(u); c = C[(i + seed) % 6]; q = J.p.tinta(z + 1, gr=[G_3[i % 3]]); q.la.rect(x, y - 6, 13.4, 11.4, c, zo=z + 1, gr=q.gr); q.la.rect(x + 4.4, y - 6, 3.4, 11.4, tuple(.72 * v for v in c), zo=z + 2, gr=q.gr); [q.la.tri((x + s_ * 4.4 - 2.2, y - 11.6), (x + s_ * 4.4 + 2.2, y - 11.6), (x + s_ * 4.4, y - 14.6), c, zo=z + 1, gr=q.gr) for s_ in (-1, 0, 1)]; q.la.put(1888 if 0 else DISC, x - .8, y - 6, .16, .16, tuple(.45 * v for v in c), zo=z + 3, gr=q.gr, hd=True)
    for i, g in enumerate(G_3): mece(lu, g, 3.4, 1.4, .95238, fase=i * .3)
def vecindad(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t0, t1 = Bt(42) + .22, Bt(64) - .02; Y0 = 270; xs = X(42) - 26
    sh.velo(t0, .10, .22, (.99, .84, .60), .92); cam.z(t0 + .02, 1.06, .5, 2, 2)
    # ---- por donde pasa: (x0, x1, alto) de cada azotea
    o1, c1 = doble(L, 51, 51.5, 30); o2, c2 = doble(L, 57, 57.5, 0)
    AZ = [(X(48) - 74, X(49) + 34, 360), (X(49) + 112, X(51) + 34, 360), (c1 - 62, X(54) + 34, 390), (llega(L, 54, 30) - 48, X(56) + 26, 420), (llega(L, 56, -30) - 38, X(57) + 30, 390), (c2 - 66, X(59) + 26, 390)]; fin = llega(L, 59, -60) - 40
    AZ.append((fin, X(60) + 34, 330))
    for (a, b, y), tt in zip(AZ, (47.2, 0, 51.6, 54.1, 56.1, 0, 59.1)):
        if tt: cam.y(Bt(tt), y + 100, .62, 1, 2)
    cam.y(Bt(60.2), Y0 + 126, .6, 1, 2)
    lu = Lugar(sh, cam, 'vecindad', t0, t1); J = Juego(lu, M); r = lu.rnd
    # ---- cielo, cerros y la otra acera
    s0 = Plano(lu, 0, -5, -990); s0.imagen('v_cielo', poco=.3, ancho=0); k = s0.tinta(-964); g = L.group(); [k.la.glow(160, -24, a, b, (1, .78, .44), ch=lu.ve(.30), zo=-964, gr=k.gr + ([g] if i else [])) for i, (a, b) in enumerate(((210, 110), (120, 60)))]; ciclo(lu, 1.90476, [(0, 1007, alf_(g, .4, .9)), (.95, 1007, alf_(g, 1, .9))])
    for i, (x, y, rx, ry, dx) in enumerate(((-210, 118, 90, 11, 60), (90, 140, 120, 13, 46), (300, 92, 80, 8, 74))): g = L.group(); q = k.sub(gr=[g]); [q.la.glow(x + a * rx, y + b * ry, rx * c, ry * d, (1, .80, .62), ch=lu.ve(.42), zo=-963, gr=q.gr, hd=j == 2) for j, (a, b, c, d) in enumerate(((0, 0, 1, 1), (.6, .7, .7, .8), (-.7, -.5, .6, .7)))]; T.move(t0 + .03, g, dx, 0, round(t1 - t0, 2))
    cerros(lu); p = Plano(lu, .63, -5, -860, dy=0); w = (L.x(t1) - L.x(t0)) * p.q / 2 + 380; m = int(w / 1026) + 1
    for i in range(-m, m + 1): p.imagen('v_fila' if i % 2 else 'v_fila2', i * 1026, 2.5, z=-860 + (i % 2) * 30, ancho=210, poco=.5)
    k = p.tinta(-800); r2 = random.Random(9)                                    # humo de cocina que sale de las azoteas
    for i in range(-3, 4): x = i * 330 + r2.uniform(-60, 60); k2 = p.tinta(-800, tramo=(x - 40, x + 60)); k2.vive and vapor(lu, k2, x, 36, 52, 9, seed=i + 20, op=.42, c=(.86, .74, .66), dx=22, per=2.857)
    # postes y cables (pasan mas despacio que las azoteas)
    pc = Plano(lu, .80, -5, -720); w = (L.x(t1) - L.x(t0)) * pc.q / 2 + 380; xs_ = np.arange(-w, w + 1, 300); k = pc.tinta(-720)
    for i, x in enumerate(xs_):
        k.la.rect(x, 0, 6, 250, (.20, .125, .080), zo=-718, gr=k.gr); k.la.rect(x + 1.9, 0, 1.6, 250, (.52, .33, .19), zo=-717, gr=k.gr); [k.la.rect(x, h, 52, 3, (.22, .14, .09), zo=-717, gr=k.gr) for h in (112, 96)]; [k.la.disc(x + a, h + 3, 1.7, (.34, .48, .46), zo=-716, gr=k.gr, hd=True) for a in (-23, -11, 11, 23) for h in (112, 96)]
        if i % 2: k.la.rect(x + 8.6, 76, 12, 20, (.36, .34, .32), zo=-716, gr=k.gr); k.la.rect(x + 11.6, 76, 4, 20, (.58, .52, .46), zo=-715, gr=k.gr); k.la.disc(x + 8.6, 86, 6, (.46, .43, .40), ry=2, zo=-714, gr=k.gr)
        if i:
            for a, h in ((-23, 115), (11, 115), (23, 99)):
                q = [(xs_[i - 1] + a + 300 * u / 7, h - 15 * (1 - (2 * u / 7 - 1) ** 2)) for u in range(8)]; [k.la.line(*u, *v, .75, (.10, .075, .065), zo=-719, gr=k.gr) for u, v in zip(q, q[1:])]
            for u in (.3, .36, .43): xx = xs_[i - 1] + 11 + 300 * u; y = 115 - 15 * (1 - (2 * u - 1) ** 2); k.la.disc(xx, y + 2.6, 2.6, (.07, .055, .05), ry=2, zo=-713, gr=k.gr); k.la.disc(xx + 1.8, y + 4.8, 1.4, (.07, .055, .05), zo=-713, gr=k.gr); k.la.tri((xx - 1.5, y + 3), (xx - 5.4, y + .8), (xx - 1.5, y + 1.4), (.07, .055, .05), zo=-713, gr=k.gr)
    aves(lu, s0, [(-260, 92, 1.), (-236, 101, .85), (-288, 104, .9), (-316, 94, .8), (-212, 110, .75), (-342, 106, .7)], -700, 520, 40, (.10, .07, .07), s=1.)
    # ---- calle y pozo
    a = X(42) - 420; cor = [(xs + 48, xs + 176)]; x = a; i = 0
    while x < X(64) + 420: J.cosa('v_piso', x + 180, Y0, -500 + i % 2, poco=.5) if not AZ[0][0] + 240 < x < AZ[-1][0] - 420 else 0; x += 360; i += 1
    J.solido(xs + 176, AZ[0][0] + 60, Y0 - 60, Y0); J.solido(AZ[-1][1] - 100, X(64) + 400, Y0 - 60, Y0); k = J.p.tinta(-470); xc = xs + 112
    k.la.rect(xc, 212, 128, 118, (.030, .020, .016), zo=-470, gr=k.gr); k.la.put(LIN, xc, 212, 118 / 30, 128 / 30, (.34, .18, .09), rot=90, ch=lu.ve(.58), zo=-469, gr=k.gr)
    for sg in (-1, 1): [k.la.rect(xc + sg * (60 + i % 2 * 2), 262 - i * 11, 14, 10, tuple(v * r.uniform(.8, 1.2) for v in (.36, .19, .11)), zo=-468, gr=k.gr) for i in range(10)]; k.la.rect(xc + sg * 63, 268, 22, 5, (.24, .22, .20), zo=-466, gr=k.gr); k.la.rect(xc + sg * 63, 270, 22, 1.3, (.70, .58, .44), zo=-465, gr=k.gr)
    chorro(lu, J, xs, Bt(42) - .055, r, 34, Bt(42) + .50); g = L.group(); J.cosa('m_tapa', xc + 30, 296, -200, gr=[g], poco=.5); cen = lu.punto(J.p.tinta(-201), xc + 30, 296 + 30, g); tt = t0 + .06; T.move(tt, g, 150, 0, .95); T.move(tt, g, 0, 92, .36, 3, 2); T.move(tt + .37, g, 0, -118, .42, 2, 2); T.rot(tt, g, cen, 720, .80); T.shake(tt + .80, 1.2, .12)
    # ---- obstaculos y bloques
    PI = lambda b, w=83: X(b) + w
    def nopal(x, y, n=3): J.cosa(f'v_nopal{n}', x, y, -240); w = {2: 14, 3: 23}[n]; J.mortal(x - w, x + w, y + 4, y + 34)
    def vidrio(x, y, n=3): J.cosa(f'v_vidrio{n}', x, y, -240); w = {2: 17, 3: 26}[n]; J.mortal(x - w, x + w, y + 4, y + 21)
    nopal(PI(44), Y0); J.cosa('v_cajas', X(45) + 158, Y0, -260); J.solido(X(45) + 127, X(45) + 189, Y0, Y0 + 30); nopal(X(46) + 100, Y0, 2)
    xt = X(47) + 6; J.cosa('v_toldo', xt, Y0 + 8, -250); J.pad(xt, Y0 + 2); k = J.p.tinta(-255); k.la.rect(xt, Y0 - 1, 60, 5, (.22, .14, .09), zo=-256, gr=k.gr); halo(lu, k, xt, Y0 + 10, 40, 22, (1, .80, .40), .42)
    B = ('v_azul', 'v_rojo', 'v_amar'); M_ = [M_ for M_ in ()]; bi = 0
    for i, (a, b, y) in enumerate(AZ):
        J.solido(a, b, y - 8 if i else y - 40, y); w = b - a; Z = -560 + 0 * i; ps = [a + 120, b - 120] if w > 300 else [a + w / 2]
        for j, x in enumerate(ps):
            n = 'v_rosa' if w < 200 else B[bi % 3]; bi += w >= 200; e = 1.
            J.cosa(n, x, y, Z + j * 34, poco=.5)
        k = J.p.tinta(-460); k.la.rect(a + 1, y - 4, 2.2, 9, (.95, .78, .56), zo=-460, gr=k.gr, hd=True)
        J.mortal(a - 4, a + 10, Y0 if i else y - 60, y - 14)
    J.mortal(AZ[0][0] + 70, AZ[-1][1] - 110, Y0 - 64, Y0 - 20)
    A = AZ; vidrio(PI(50), 360, 2); J.orbe(o1[0], 360 + 15 + o1[1]); nopal(PI(53) + 2, 390, 2); vidrio(PI(55) + 2, 420, 3); J.orbe(o2[0], 390 + 15 + o2[1]); vidrio(PI(58) - 12, 390, 2)
    for x, y, n in ((A[0][0] + 60, 360, 'v_antena'), (A[1][0] + 40, 360, 'v_tinaco'), (A[2][0] + 200, 390, 'v_antena'), (A[3][0] + 34, 420, 'v_tinaco'), (A[5][0] + 28, 390, 'v_antena')): J.cosa(n, x, y + 8, -540 + 100, poco=.4)
    for i, (x, y) in enumerate(((A[0][1] - 24, 360), (A[1][1] - 40, 360), (A[2][0] + 24, 390), (A[3][1] - 30, 420), (A[6][0] + 22, 330))): J.cosa('v_mata', x, y + 5, -436, poco=.45)
    tendedero(lu, J, A[1][0] + 90, A[1][1] - 74, 374, 1); tendedero(lu, J, A[3][0] + 74, A[3][1] - 60, 434, 2); tendedero(lu, J, A[5][0] + 60, A[5][1] - 30, 404, 3); tendedero(lu, J, X(60) + 60, X(61) + 190, 283, 5)
    picado(lu, J, X(43) + 40, X(45) + 60, 420, 436, 0); picado(lu, J, X(45) + 60, X(47) + 60, 436, 410, 3); picado(lu, J, X(61) + 40, X(63) + 40, 430, 420, 2)
    # ---- de vuelta en la calle: saltos dobles hasta el aeropuerto
    nopal(PI(61), Y0); nopal(PI(62), Y0, 2); vidrio(PI(63), Y0, 3); J.cosa('v_lavadero', X(60) + 150, Y0 + 6, -430); J.cosa('v_mata', X(63) + 190, Y0 + 6, -430)
    lu.AZ = AZ; return lu, J
