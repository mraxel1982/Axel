"""esc02.py: la cloaca (15.24-20.49 s). Boveda de ladrillo con arcos que dan a otros tuneles, canal de acido, tubos, vapor, goteras; al final un chorro de agua lo dispara a la calle."""
from vida17 import *
P_ = 15.2 * 30.
PZ = [(0., 0), (35, 30), (37, 60)]
def chorro(lu, J, xs, tp, r, i0=0, fin=None):
    """chorro de agua que sale de la valvula y sigue el vuelo del cubo. fin: cuando se corta."""
    L, T = lu.L, lu.T; VX_ = L.x(tp + .4) * 2 - L.x(tp - .1) * 2; f = lambda t: (xs + VX_ * t, 104 + 1080. * t - G * t * t / 2); C_ = [(.34, .50, .54), (.55, .72, .74), (.24, .38, .43), (.80, .92, .93), (.44, .62, .65)]; gs = [L.group() for _ in range(5)]; br = [L.group() for _ in range(2)]
    for i in range(i0, 78):
        t = i / 78 * .34; x, y = f(t); an = math.degrees(math.atan2(1080. - G * t, VX_)); an_ = math.radians(an); w = 9 + 34 * t; u = r.uniform(-1, 1); q = J.p.tinta(-245, gr=[gs[min(4, int(i / 78 * 5))]] + ([br[i % 2]] if i % 5 == 3 else [])); q.la.put(DISC, x - math.sin(an_) * w * u, y + math.cos(an_) * w * u, r.uniform(16, 26) / 15, (w * r.uniform(.26, .42)) / 15, C_[i % 5], rot=-an, zo=-250 + (i % 5 == 3) * 6 + i % 3, gr=q.gr, hd=i % 3 == 1)
    for i in range(30):
        t = r.uniform(max(.02, i0 / 78 * .34), .36); x, y = f(t); q = J.p.tinta(-243, gr=[gs[min(4, int(t / .34 * 5))], br[i % 2]]); q.la.disc(x + r.uniform(-1, 1) * (16 + 46 * t), y - r.uniform(0, 30) * (i0 == 0), r.uniform(1.2, 3.2), C_[1 + 2 * (i % 2)], zo=-243, gr=q.gr, hd=i % 2 == 1)
    if not i0:
        for i in range(12): a = math.pi * (i + .5) / 12; q = J.p.tinta(-242, gr=[gs[0]]); q.la.disc(xs + math.cos(a) * 26, 98 + math.sin(a) * 9, r.uniform(5, 9), C_[(i % 2) * 2 + 1], ry=r.uniform(4, 7), zo=-242, gr=q.gr)
    for i, g_ in enumerate(gs):
        if not i0: T.alpha(lu.t0 + .02, g_, 0, 0); T.alpha(tp + i * .055, g_, 1, .04); T.move(tp + i * .055, g_, 0, 5, .12, 1); T.move(tp + i * .055 + .14, g_, 0, -5, .14, 1)
        if fin: T.move(fin + (4 - i) * .04, g_, 0, -120, .42, 2, 2); T.alpha(fin + .12 + (4 - i) * .04, g_, 0, .26)
def pozo(lu, J, x, w, y0, y1, c, seed, z, piso):
    """boca de alcantarilla vista por dentro: brocal de ladrillo y luz de la calle que cae con polvo."""
    r = random.Random(seed); k = J.p.tinta(z); la = k.la; la.rect(x, (y0 + y1) / 2, w, y1 - y0 + 8, tuple(.16 * v for v in c), zo=z, gr=k.gr); la.put(LIN, x, (y0 + y1) / 2, (y1 - y0 + 8) / 30, w / 30, tuple(.62 * v for v in c), rot=90, zo=z + 1, gr=k.gr)
    H_ = y1 - y0 + 8; my = (y0 + y1) / 2; m3 = lambda a, b, q: tuple(u * (1 - q) + v * q for u, v in zip(a, b)); hi = .0
    for i in range(int(H_ / 7.6) + 1):                                          # la pared del fondo del tiro: hiladas curvas de ladrillo que se pierden en la sombra
        yy = y0 + 2 + i * 7.6; q = .30 + .55 * (yy - y0) / H_; la.rect(x, yy, w - 12, .8, tuple(.34 * q * v for v in c), zo=z + 2, gr=k.gr, hd=i % 2 == 1)
        for j in range(-3, 4): u = (j + (i % 2) * .5) / 3.6; abs(u) < .96 and la.rect(x + math.sin(u * 1.5) * (w / 2 - 6), yy + 3.8, .8 * math.cos(u * 1.5) + .2, 7, tuple(.34 * q * v for v in c), zo=z + 2, gr=k.gr, hd=(i + j) % 2 == 0)
    for sg in (-1, 1):                                                          # el canto del tiro: dos hiladas trabadas, con mortero y sombra hacia adentro
        la.rect(x + sg * (w / 2 + 3), my, 24, H_, (.085, .066, .052), zo=z + 3, gr=k.gr)
        for i in range(int(H_ / 7.6) + 1):
            yy = y0 + i * 7.6 + 3.8; p_ = i % 2
            for a, b, f in (((-9, 1, 1.25), (2, 15, .92)) if p_ else ((-9, 5, 1.2), (6, 15, .86))): v = r.uniform(.82, 1.16) * f; la.rect(x + sg * (w / 2 + (a + b) / 2), yy, b - a, 6.5, m3((.30 * v, .205 * v, .140 * v), tuple(.5 * v * u for u in c), .22 if a < 0 else .06), zo=z + 4, gr=k.gr); a < 0 and la.rect(x + sg * (w / 2 + (a + b) / 2), yy + 2.7, b - a, 1.0, tuple(.42 * u for u in c), zo=z + 5, gr=k.gr, hd=i % 2 == 0)
        la.rect(x + sg * (w / 2 + 3), y0 - 1, 29, 8, (.255, .235, .200), zo=z + 6, gr=k.gr); la.rect(x + sg * (w / 2 + 3), y0 + 2.2, 29, 1.6, (.40, .375, .32), zo=z + 7, gr=k.gr); la.rect(x + sg * (w / 2 + 3), y0 - 4.4, 29, 1.6, (.10, .09, .075), zo=z + 7, gr=k.gr); la.disc(x + sg * (w / 2 - 4), y0 - 7, 5, (.13, .20, .07), ry=6, zo=z + 5, gr=k.gr)
    for i in range(int(H_ / 13) + 1): yy = y0 + 8 + i * 13; la.rect(x + w * .24, yy, 15, 1.7, tuple(.62 * v for v in c), zo=z + 6, gr=k.gr); la.rect(x + w * .24, yy - 1.4, 15, 1.1, (.03, .028, .026), zo=z + 5, gr=k.gr); [la.rect(x + w * .24 + s_ * 7, yy + 1.4, 1.6, 4, tuple(.45 * v for v in c), zo=z + 6, gr=k.gr, hd=True) for s_ in (-1, 1)]      # escalones de fierro
    for i in range(3): e = 1 - i * .24; h = y0 - piso; la.aff(LIN, x, piso + h / 2, 0, -h, w * e + 60 * e, 0, tuple(v * .75 for v in c), ch=lu.ve(.18), zo=z - 20 + i, gr=k.gr) if 0 else la.glow(x, piso + h * .52, (w * .62 + 26) * e, h * .72, tuple(v * .75 for v in c), ch=lu.ve(.30), zo=z - 20 + i, gr=k.gr)
    la.disc(x, piso + 1, w * .8, c, ry=5, ch=lu.ve(.18), zo=-300, gr=k.gr); g = lu.L.group(); q = k.sub(gr=[g])
    for i in range(16): q.la.disc(x + r.uniform(-.5, .5) * w, piso + r.uniform(20, y0 - piso - 6), r.uniform(.5, 1.1), c, ch=lu.ve(.58), zo=z - 10, gr=q.gr, hd=i % 2 == 0)
    mece(lu, g, 9, -8, 2.8571)
def cloaca(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t0, t1 = Bt(32) - .14, Bt(42) + .22; lz = X(32) - 220
    TE = [(lz, 0), (X(37) + 108, 30), (X(39) + 116, 60), (X(41) - 30, 90)]
    cam.y(t0 - .24, 84, .44, 2, 2); cam.z(t0 - .10, 1.22, .5, 2, 2)
    for (x, y) in TE[1:]: cam.y(L.t(x) - .2, y + 84, .5, 1, 2)
    sh.velo(t0, .09, .14); lu = Lugar(sh, cam, 'cloaca', t0, t1); J = Juego(lu, M); r = lu.rnd
    # ---- fondo: tuneles hondos, canal, pared con arcos (tres profundidades)
    qh, qc, qp = .72, .84, .86; f0 = Plano(lu, 0, -5, -999); k = f0.tinta(-999); k.la.rect(0, 0, 800, 460, (.010, .012, .008), zo=-999, gr=k.gr); k.la.glow(120, 20, 330, 190, (.10, .13, .05), ch=lu.ve(.42), zo=-998, gr=k.gr)
    dy = (190 - 24) / 2 - 84                                                    # la imagen trae el piso a 24 u de su orilla de abajo
    for n, q, z, per in (('clo_hondo', qh, -960, P_ * 30 / 42), ('clo_canal', qc, -900, 420.), ('clo_pared', qp, -860, P_ * 30 / 35)):
        p = Plano(lu, q, -5, z, ky=1.); w = (L.x(t1) - L.x(t0)) * p.q / 2 + 320; m = int(w / per) + 1
        for i in range(-m, m + 1): p.imagen(n, i * per, dy, z=z + (i % 2) * 2, poco=.45, ancho=0)
        if n == 'clo_pared': pp, mp = p, m
    dintel = pp.tinta(-862); [(dintel.la.rect(i * 300, 134, 300.6, 74, (.105, .088, .050), zo=-864, gr=dintel.gr), dintel.la.rect(i * 300, 108, 300.6, 3, (.21, .175, .10), zo=-862, gr=dintel.gr)) for i in range(-int(mp * 1.31) - 1, int(mp * 1.31) + 2)]          # la viga de arriba: donde el techo sube no queda un hueco negro
    k = pp.tinta(-800); lum = [i * P_ * 30 / 35 + s * 0 for i in range(-mp, mp + 1) for s in (0,)] + [(i + .5) * P_ * 30 / 35 for i in range(-mp, mp)]
    g = L.group()
    for x in lum: halo(lu, k, x, dy + (3.8 - 3.17) * 25.7 + 22, 92, 80, (1, .60, .26), .30, gr=g); halo(lu, k, x, dy + 36, 26, 26, (1, .78, .45), .58, gr=g)
    ciclo(lu, 1.90476, [(0, 1007, alf_(g, 1, .04)), (.62, 1007, alf_(g, .55, .03)), (.68, 1007, alf_(g, 1, .05)), (.78, 1007, alf_(g, .7, .03)), (.86, 1007, alf_(g, 1, .06))])
    for i in range(-mp, mp):                                                    # bajante de fierro en cada columna doble
        bajante = pp.tinta(-815); xb = (i + .5) * P_ * 30 / 35; la = bajante.la; yb, ya = dy + 86, dy - 46; my = (ya + yb) / 2; la.rect(xb, my, 7.4, yb - ya, (.085, .064, .046), zo=-815, gr=bajante.gr); la.rect(xb - .6, my, 4.4, yb - ya, (.200, .140, .088), zo=-814, gr=bajante.gr); la.rect(xb - 1.5, my, 1.2, yb - ya, (.46, .315, .185), zo=-813, gr=bajante.gr)
        for v in (.08, .5, .92): la.rect(xb, ya + (yb - ya) * v, 11, 4.2, (.125, .092, .064), zo=-812, gr=bajante.gr); la.rect(xb - .4, ya + (yb - ya) * v + 1.2, 10, 1.1, (.42, .29, .175), zo=-811, gr=bajante.gr)
    k = pp.tinta(-880)                                                          # brillo que corre por el acido del canal
    gg = [L.group() for _ in range(3)]
    for i in range(150): q = k.sub(gr=[gg[i % 3]]); q.la.disc(r.uniform(-1, 1) * (mp + .5) * 390, dy - 67 - r.uniform(0, 16), r.uniform(4, 15), r.choice([(.42, .80, .12), (.62, .95, .30), (.25, .55, .06)]), ry=r.uniform(.35, .9), zo=-880, gr=q.gr, hd=i % 5 > 2)
    for i, a in enumerate(gg): mece(lu, a, 14, 0, 1.90476, fase=i * .6); ciclo(lu, 1.42857, [(i * .47, 1007, alf_(a, .3, .4)), ((i * .47 + .7) % 1.42857, 1007, alf_(a, 1, .4))])
    # ---- piso, techo y obstaculos
    pozas = []
    def poza(x, y): J.cosa('c_poza3', x, y, -330); pozas.append((x, y)); J.mortal(x - 42, x + 42, y - 40, y - 12)
    P = lambda b, w=84: X(b) + w
    def reja(x, y, n=3): J.cosa(f'c_reja{n}', x, y, -250); w = {2: 18, 3: 27}[n]; J.mortal(x - w, x + w, y + 4, y + 21)
    def cuelga(x, y): J.p.imagen('c_cuelga', x, y + 165 - 20 + 0, z=-250, ancho=0); J.mortal(x - 27, x + 27, y + 137, y + 165)
    def tubo(x, y, n=2): J.cosa('c_tubo' if n == 2 else 'c_tubo1', x, y, -260); w = 75 if n == 2 else 45; J.solido(x - w, x + w, y, y + 30 * n)
    def tambo(x, y): J.cosa('c_tambo', x, y, -250); J.mortal(x - 12, x + 12, y + 3, y + 30)
    poza(P(33), 0); reja(P(34), 0); tambo(P(35) - 14, 0); tambo(P(35) + 14, 0); tubo(X(36) + 170, 0, 1); reja(P(38), 30); poza(P(40) - 6, 60)
    huecos = [(x - 45, x + 45) for x, _ in pozas]
    for i, (a, y) in enumerate(TE):
        b = TE[i + 1][0] if i + 1 < len(TE) else X(43) + 260; ed = [a] + [v for h in huecos if a < h[0] < b for v in h] + [b + (30 if i + 1 < len(TE) else 0)]
        for u, v in zip(ed[::2], ed[1::2]): J.solido(u, v, y - 60 if y else -60, y)
        x = a + 180
        while x - 180 < b: J.cosa('c_piso', x, y, -470 + i * 26 if i and x == a + 180 else -496, poco=.5); x += 360
        if i: q = J.p.tinta(-470 + i * 26 + 24); q.la.rect(a - .6, y - 46, 1.8, 90, (.012, .012, .008), zo=q.z, gr=q.gr)
    x = lz + 80; j = 0; xs = X(42) - 26
    while x < X(43) + 460:
        y = [h for a, h in TE if x - 100 >= a or a == lz][-1]; y = 60 if x > xs - 200 else y
        J.p.imagen('c_techo', x, y + 165 + (276 - 165) / 2 + 3, z=-440 + j % 2, ancho=0, poco=.6); x += 456; j += 1
    pozo(lu, J, X(32) - 34, 104, 165, 330, (.62, .66, .74), 7, -418, 0); pozo(lu, J, xs + 112, 128, 225, 340, (1, .80, .52), 9, -418, 90)
    k = J.p.tinta(-225); [(halo(lu, k, x, y + 4, 74, 46, (.45, .95, .12), .30), halo(lu, k, x, y - 14, 44, 16, (.80, 1, .35), .42)) for x, y in pozas]
    for i, (x, y) in enumerate(pozas):                                          # burbujas que suben y revientan
        for j in range(3): g, c = L.group(), L.group(); xx = x - 28 + j * 26 + r.uniform(-6, 6); q = J.p.tinta(-222, gr=[g]); o = q.la.put(GLOWS, xx, y - 12, .05, .05, (0, 0, 0), gr=q.gr + [c]); o['135'] = '1'; q.la.disc(xx, y - 12, 4.6, (.66, 1, .24), zo=-222, gr=q.gr); q.la.disc(xx - 1.2, y - 10.8, 1.4, (.95, 1, .80), zo=-221, gr=q.gr); f = j * .32; ciclo(lu, .95238, [(f, 1007, alf_(g, 1, 0)), (f, 2067, esc_(g, c, .1, .1, 0, 0)), ((f + .02) % .95, 2067, esc_(g, c, 11, 11, .5, 3)), ((f + .56) % .95, 1007, alf_(g, 0, .06)), ((f + .75) % .95, 2067, esc_(g, c, 1 / 1.1, 1 / 1.1, 0, 0))])
    k = J.p.tinta(-300); [vapor(lu, k, x, y, 74, 13, seed=i, op=.20, c=(.46, .50, .36), dx=10) for i, (x, y) in enumerate(((X(34) - 20, 30), (X(37) + 20, 60), (X(39) + 10, 60)))]
    # ---- salida: la valvula revienta y un chorro de agua sigue el vuelo del cubo hasta la tapa
    xr = xs + 160; J.solido(xr - 9, xr + 40, 90, 224); J.mortal(xr - 5, xr + 30, 92, 222); k = J.p.tinta(-470); la = k.la        # el tunel termina en un muro: solo se sale por el tiro
    J.p.imagen('c_techo', xr + 14 + 296, 90 + 44, z=-524, ancho=0, poco=.6, e=1.3); [la.rect(xr + 16 + 148 + i * 296, 205, 296.5, 60, (.355, .238, .135), zo=-526, gr=k.gr) for i in range(2)]; [la.disc(xr + 40 + i * 47 + r.uniform(-14, 14), 205 + r.uniform(-12, 14), r.uniform(4, 9), (.46, .40, .31), ry=r.uniform(3, 6), zo=-525, gr=k.gr) for i in range(9)]; la.glow(xr + 40, 157, 60, 90, (.03, .02, .012), ch=lu.ve(.42), zo=-479, gr=k.gr); la.rect(xr + 3, 157, 26, 140, (.085, .066, .052), zo=-478, gr=k.gr)
    for i in range(18):
        yy = 90 + i * 7.6 + 3.8
        for a, b, f in (((-9, 1, 1.25), (2, 15, .92)) if i % 2 else ((-9, 5, 1.2), (6, 15, .86))): v = r.uniform(.82, 1.16) * f; la.rect(xr + (a + b) / 2, yy, b - a, 6.5, (.34 * v, .235 * v, .150 * v), zo=-477, gr=k.gr); a < 0 and la.rect(xr + (a + b) / 2, yy + 2.7, b - a, 1.0, (.52, .39, .25), zo=-476, gr=k.gr, hd=i % 2 == 0)
    la.disc(xr - 8, 93, 9, (.13, .20, .07), ry=5, zo=-475, gr=k.gr); la.disc(xr - 2, 96, 5, (.20, .30, .09), ry=7, zo=-474, gr=k.gr)
    J.pad(xs, 90, '1332'); lu.salida = xs; k = J.p.tinta(-235)
    k.la.rect(xs, 93, 40, 6, (.16, .13, .11), zo=-237, gr=k.gr); k.la.rect(xs, 95.4, 40, 1.2, (.42, .35, .28), zo=-236, gr=k.gr); k.la.disc(xs, 97, 15, (.62, .20, .10), ry=3.6, zo=-235, gr=k.gr); k.la.disc(xs, 98, 11, (.92, .42, .20), ry=2.3, zo=-234, gr=k.gr); halo(lu, k, xs, 106, 26, 24, (.95, .35, .15), .42); [k.la.disc(xs + a, 93, 1.6, (.50, .42, .34), zo=-234, gr=k.gr) for a in (-17, 17)]
    chorro(lu, J, xs, Bt(42) - .055, r); cam.y(Bt(42) - .02, 396, .46, 2, 2)
    lu.TE = TE; return lu, J
