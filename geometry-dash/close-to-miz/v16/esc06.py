"""esc06.py: la caida (45.7-53.3 s). El avion se va para abajo echando humo; se abre el paracaidas y baja despacio entre globos, aves y nubes de tormenta hasta el bosque."""
from esc05 import *
from vidrio import cubo3d
YPARA = 414.
def paracaidas(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t0, t1 = Bt(96) + .02, Bt(112) + .02; Y0 = 270; CY = 400; giracam(T, t0, 0, 0, 0); cam.z(t0 - .01, .72, 0); cam.y(t0 - .01, CY, 0); cam.z(Bt(97.5), .80, 1.6, 1, 2); cam.z(Bt(111) - .1, 1.0, .75, 1, 2)
    lu = Lugar(sh, cam, 'paracaidas', t0, t1); lu.cy = CY; J = Juego(lu, M); r = lu.rnd; D_ = round(t1 - t0, 2); fondo_cielo(lu, 4, 60); M.oculto.append((t0, t1))
    def sube(p, dy, ta=None): g = L.group(); p.gr.append(g); p.la.gr = list(p.gr); T.move(ta or t0 + .03, g, 0, dy, round(t1 - (ta or t0 + .03), 2)); return p
    # nubes que se quedan arriba, y la tierra que se acerca
    for q, y, R, z, up in ((.03, -100, 40, -960, 330), (.10, -190, 80, -940, 620)): p = sube(Plano(lu, q, -5, z, ky=1.), up); w = (L.x(t1) - L.x(t0)) * q + 1150; cumulos(lu, p.tinta(z), -w / 2, w / 2, y, R, *NUB, z, 2, seed=int(R), fondo=0)
    p = sube(Plano(lu, .08, -5, -985, ky=1.), 185); p.imagen('g_sierra', 0, -290, ancho=0, poco=.4); k = p.tinta(-990); [k.la.rect(x, -520, 421, 300, (.10, .16, .09), zo=-990, gr=k.gr) for x in (-420, 0, 420)]
    p = sube(Plano(lu, .30, -5, -900, ky=1.), 420, Bt(102)); k = p.tinta(-900)                                                                # copas de los arboles que van subiendo
    for j in range(3):
        for i in range(-34, 35): x = i * 26 + r.uniform(-8, 8); y = -640 + (2 - j) * 26 + r.uniform(-10, 16); h = r.uniform(60, 104) * (1 + j * .12); c = ((.26, .32, .20), (.17, .25, .12), (.10, .17, .075))[j]; q = tuple(v * r.uniform(.85, 1.2) for v in c); [(k.la.tri((x - w_, y + a), (x + w_, y + a), (x, y + b), q, zo=-900 + j * 6, gr=k.gr), k.la.tri((x, y + a), (x + w_, y + a), (x, y + b), tuple(v * 1.45 for v in q), zo=-899 + j * 6, gr=k.gr, hd=True)) for w_, a, b in ((h * .24, 0, h * .55), (h * .18, h * .30, h * .82), (h * .11, h * .58, h * 1.04))]
        [k.la.rect(x, -760 + (2 - j) * 26, 421, 250, ((.24, .30, .19), (.15, .22, .11), (.08, .14, .06))[j], zo=-901 + j * 6, gr=k.gr) for x in (-840, -420, 0, 420, 840)]
    for i, (q, y, R) in enumerate(((.24, -120, 90), (.34, 60, 110), (.5, -220, 130))):
        p = sube(Plano(lu, q, -5, -870 + i, ky=1.), 420 + 200 * i); k = p.tinta(-870); w = (L.x(t1) - L.x(t0)) * q + 1000
        for j in range(int(w / 330)): x = -w / 2 + (j + r.random()) * 330; yy = y - r.uniform(0, 420); [k.la.glow(x + a * R, yy + b * R * .5, R * u, R * .40 * u, (1, .90, .80), ch=lu.ve(.42), zo=-870, gr=k.gr, hd=h == 2) for h, (a, b, u) in enumerate(((0, 0, 1), (.8, .3, .7), (-.7, -.2, .8)))]
    # el avion que se cae, con humo; al rato truena detras del cerro
    p = Plano(lu, 0, -5, -850, ky=1.); g, gz_ = L.group(), L.group(); cen = lu.punto(p.tinta(-850), -30, 40, g); p.imagen('p_avionc', -30, 40, ancho=0, poco=.3, e=.52, gr=[g, gz_]); q = p.tinta(-820, gr=[g, gz_]); flama(lu, q, -50, -38, 120, 40, 3, 3, t0, t0 + 2.8, 150); humo(lu, q, -110, 0, 6, 34, -330, 230, (.12, .10, .10), .58, .7143, 9, t0, t0 + 2.8, 3.); T.rot(t0 + .02, g, cen, 38, 1.4, 2, 1.6); T.move(t0 + .02, g, 300, -560, 2.6, 2, 1.8); T.alpha(t0 + 2.6, gz_, 0, .1)
    tx = Bt(103); p = Plano(lu, .08, -5, -987, ky=1.); g = L.group(); q = p.tinta(-987, gr=[g]); T.alpha(.06, g, 0, 0); T.alpha(tx, g, 1, .04); T.alpha(tx + .3, g, 0, 1.1); [q.la.glow(250, -20, a, b, c, ch=lu.ve(v), zo=-987, gr=q.gr) for a, b, c, v in ((330, 240, (1, .50, .16), .58), (150, 130, (1, .86, .50), .8 if 0 else .58))]; T.shake(tx, 4, .35)
    # ---- el cubo con su paracaidas (sigue la altura del jugador)
    p = Plano(lu, 0, 5, 0, ky=0.); yp = 0; g, gg = L.group(), L.group(); T.at(901, t0 + .03, k51=g, k28=0, k29=0, k10=D_, k59=1, k144=1); lu.gpara = g; lu.ypara = None; k = p.tinta(0, gr=[g, gg]); cen = lu.punto(p.tinta(0, gr=[g]), -lu.dx, 70); xj = -lu.dx
    lu.pone = lambda y: None; gp = L.group(); y_ = lambda y: y - CY; YP = YPARA; p.imagen('g_para', xj, y_(YP) + 62 - 12, z=0, ancho=0, poco=.25, gr=[g, gg, gp], zl=5); cp = lu.punto(p.tinta(0, gr=[g, gg]), xj, y_(YP) + 10, gp); T.scale(.07, gp, cp, .16, .10, 0); T.scale(Bt(97), gp, cp, 1 / .16, 1 / .10, .22, 6 if 0 else 2, .5 if 0 else 1.4); la = Lay(L, (p.x0 + xj, p.y0 + y_(YP)), p.gr + [g, gg], zl=5, ch=lu.ch); cubo3d(Tinta(la, 30), []) ; lu.YP = YP
    T.at(2899, t0, k162=1); T.at(2899, t1, k162=-1); cc = lu.punto(p.tinta(0, gr=[g]), xj, y_(YP) + 90, gg); T.rot(t0 + .02, gg, cc, 0, 0); ciclo(lu, 1.90476, [(0, 1346, rot_(gg, cc, 7, .95, 1)), (.95238, 1346, rot_(gg, cc, -7, .95, 1))], Bt(98)); T.shake(Bt(97), 3, .2)
    # ---- por donde pasa
    xt = L.x(t0) + 28; J.salto_y(xt, 430, 12); J.modo(xt + 6, 'nave', y=430); Tch = lambda a, b, y: J.solido(a, b, y, y + 40); Pi = lambda a, b, y: J.solido(a, b, y - 40, y); Tch(X(96) - 300, X(112) + 100, 596); Pi(X(96) + 40, X(112), 244)
    def globo(x, y, n=1, e=.62):
        """y: centro de la bola."""
        g = L.group(); J.p.imagen(f'g_globo{n}', x, y - 47 * e, z=-280 + int(x) % 7 * 4, ancho=0, poco=.45, e=e, gr=[g]); mece(lu, g, 0, 3, 3.80952, fase=x % 3); R = 92 * e; J.mortal(x - R * .92, x + R * .92, y - R * .45, y + R * .5); J.mortal(x - R * .62, x + R * .62, y - R * .95, y + R * .9); J.mortal(x - 17 * e, x + 17 * e, y - 190 * e, y - 155 * e); q = J.p.tinta(-270, gr=[g]); f = y - 126 * e; llama(lu, q, x, f, 30 * e, 14 * e, 2, int(x) % 9)
    YN = 556
    def tormenta(x, y, b):
        """nube negra pegada al borde de arriba, con un rayo que baja hasta la altura y."""
        k = J.p.tinta(-290); J.mortal(x - 50, x + 50, YN - 14, YN + 60); yb, y = y, YN; H = YN - 12 - yb
        for a, c, u in ((-56, -5, .5), (56, -5, .5), (-34, 0, .74), (36, 1, .78), (0, 6, 1), (-15, 17, .72), (20, 18, .68)): R = 28 * u + 3; k.la.disc(x + a, y + c, R, (.20, .19, .235), ry=R * .78, zo=-290, gr=k.gr); k.la.glow(x + a - R * .2, y + c + R * .30, R * .95, R * .58, (.46, .42, .47), ch=lu.ve(.76), zo=-289, gr=k.gr); k.la.glow(x + a - R * .25, y + c + R * .52, R * .6, R * .3, (.86, .70, .62), ch=lu.ve(.42), zo=-288, gr=k.gr, hd=u < .7); k.la.glow(x + a + R * .1, y + c - R * .5, R * .95, R * .4, (.09, .085, .12), ch=lu.ve(.58), zo=-288, gr=k.gr)
        gr_ = L.group(); q = k.sub(gr=[gr_]); rr = random.Random(int(x)); m = max(3, int(H / 26)); FM = [[(x + (rr.uniform(-9, 9) if 0 < j < m else 0), y - 12 - H * j / m) for j in range(m + 1)] for _ in (0, 1)]; J.mortal(x - 7, x + 7, yb, y - 12)
        for f, P in enumerate(FM):                                                 # dos formas que se turnan: el rayo siempre esta, pero vibra
            gz = L.group(); qz = k.sub(gr=[gz]); [qz.la.line(*u, *v, 9, (.36, .56, 1), ch=lu.ve(.42), zo=-287, gr=qz.gr) for u, v in zip(P, P[1:])]; [qz.la.line(*u, *v, 3.4, (.92, .97, 1), zo=-286, gr=qz.gr) for u, v in zip(P, P[1:])]; ciclo(lu, .23810, [(0, 1007, alf_(gz, 1 - f, 0)), (.11905, 1007, alf_(gz, f, 0))])
        halo(lu, q, x, y - 50, 80, 90, (.50, .66, 1), .42); d = b % 2 * BEAT; ciclo(lu, 1.90476 / 2, [(d, 1007, alf_(gr_, 1, 0)), ((d + .12) % .95238, 1007, alf_(gr_, .35, .10)), ((d + .24) % .95238, 1007, alf_(gr_, 1, .02)), ((d + .34) % .95238, 1007, alf_(gr_, .22, .25))])
    def parvada(x, y, n=5):
        q = [(x + (i - n // 2) * 21, y - abs(i - n // 2) * 9 + 9, 1.35) for i in range(n)]; aves(lu, J.p, q, -262, -.01, 0, (.08, .065, .075), per=.4762); J.mortal(x - n * 9, x + n * 9, y - 9, y + 12)
    # zigzag: cada dos tiempos el hueco cambia de altura
    H_ = 63
    def abajo(b, c, n, e=.62): globo(X(b), c - H_ - 46 * e / .62, n, e); J.mortal(X(b) - 14, X(b) + 14, 244, max(250, c - H_ - 60))
    def arriba(b, c, n, e=.62): globo(X(b), c + H_ + 118 * e, n, e)
    def par(b, c, n, e=.62): abajo(b, c, n, e); tormenta(X(b), c + H_, 0) if c < 400 else parvada(X(b) + 6, c + H_ + 16, 7)
    par(98.8, 450, 1); par(100.7, 372, 2, .5); parvada(X(101.7), 520, 5); par(102.7, 455, 1); par(104.5, 360, 2, .5); parvada(X(105.6), 330, 5); par(106.3, 445, 2); par(108.0, 365, 1, .5); par(109.6, 440, 2); parvada(X(110.7), 540, 5)
    # troncos y ramas al llegar
    k = Plano(lu, 1.3, 7, 20, ta=Bt(109), ky=1.).tinta(20); J.modo(X(112), 'cubo', y=CY); sh.velo(t1, .30, .30, (.30, .38, .16), 1.)
    return lu, J
