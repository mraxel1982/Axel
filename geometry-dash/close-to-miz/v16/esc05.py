"""esc05.py: el avion (38.1-45.7 s). Se ve el avion completo, partido para ver al cubo adentro: corre por la pista, despega, cruza las nubes y al final se le prende la turbina."""
from gente17 import *
def giracam(T, t, deg, dur, e=1, r=2): T.at(2015, t, k68=deg, k10=dur, **({'k30': e, 'k85': r} if e else {}))
ATARD = [(-520, (.80, .50, .44)), (-150, (.98, .62, .40)), (-20, (1., .76, .48)), (90, (.92, .76, .62)), (210, (.52, .60, .72)), (380, (.27, .40, .62)), (560, (.15, .25, .46))]     # atardecer
NUB = ((1., .92, .80), (.93, .74, .66), (.66, .50, .58))
def fondo_cielo(lu, seed=1, dy=0):
    p = Plano(lu, 0, -5, -999, ky=1.); k = p.tinta(-999); cielo(k, [(y + dy, c) for y, c in ATARD]); sol(lu, k, 250, 24 + dy, 26, (1, .78, .44)); cirros(lu, k, -800, 800, 110 + dy, 420 + dy, 13, (1., .82, .66), (.62, .54, .66), seed=seed); return p
def avion(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t0, t1 = Bt(80) - .02, Bt(96) + .02; Y0 = 270; E_ = 1.12; tb = Bt(83); tn = Bt(86.5); sh.velo(t0, .12, .24, (.96, .95, .92), 1.); cam.z(t0 - .01, .60, 0); cam.y(t0 - .01, Y0 + 79 * E_, 0); cam.z(t0 + .3, .47, 1.3, 1, 2)
    lu = Lugar(sh, cam, 'avion', t0, t1); lu.cy = Y0 + 79 * E_; J = Juego(lu, M); r = lu.rnd; fondo_cielo(lu)
    # ---- la pista (hasta que se pierde abajo): terminal, pasto, asfalto, luces
    sb = 2.4; tp = tb + sb + .1
    gs, gn = L.group(), L.group(); T.toggle(tn + .05, gs, False); T.toggle(.05, gn, False); T.toggle(tn + .05, gn, True)
    def baja(p, dy): T.move(tb + .10, p.g_b, 0, dy, sb, 2, 2)
    def suelo(q, z, dy, zl=-5): p = Plano(lu, q, zl, z, tb=tp, ky=1.); p.g_b = L.group(); p.gr += [p.g_b, gs]; p.la.gr = list(p.gr); baja(p, dy); return p
    p = suelo(.0, -900, -260); k = p.tinta(-900); n = 4; [k.la.rect((i - 1.5) * 460, -57, 470, 94, (.58, .585, .575), zo=-895, gr=k.gr) for i in range(n)]
    for i in range(n): x = (i - 1.5) * 460; k.la.rect(x, -160, 470, 290, (.40, .42, .30), zo=-900, gr=k.gr); k.la.rect(x, -22, 470, 26, (.62, .58, .46), zo=-899, gr=k.gr); k.la.rect(x, -55, 470, 18, (.46, .46, .44), zo=-898, gr=k.gr); k.la.rect(x, -350, 470, 266, (.24, .235, .23), zo=-897, gr=k.gr); k.la.rect(x, -221, 470, 5, (.80, .78, .72), zo=-896, gr=k.gr); k.la.rect(x, -225, 470, 4, (.34, .33, .31), zo=-896, gr=k.gr)
    p = suelo(.33, -880, -300); p.imagen('a_fondo', 40, -36, ancho=300, poco=.5)
    k = p.tinta(-881)                                             # la plataforma sigue a los dos lados de la imagen: sin esto se veia un rectangulo pegado sobre el pasto
    for i in range(6): x = 40 + (i - 2.5) * 420; k.la.rect(x, -82, 424, 56, (.615, .62, .625), zo=-881.5, gr=k.gr); k.la.rect(x, -98.8, 424, 1.6, (.70, .67, .58), zo=-881.4, gr=k.gr)
    p = suelo(1., -870, -520, -3); k = p.tinta(-870); w = L.x(tp) - L.x(t0) + 1500; a = -w / 2 - 200
    # el plano q=1 va fijo al suelo: rayas y luces que pasan rapido
    for i in range(int(w / 130)):
        x = lu.cx(t0) - p.cm - 700 + i * 130; k.la.rect(x, -284, 62, 7, (.86, .84, .78), zo=-868, gr=k.gr); k.la.rect(x + 40, -230, 3, 7, (.55, .52, .46), zo=-868, gr=k.gr); k.la.disc(x + 40, -225, 3.4, (1, .86, .46), zo=-867, gr=k.gr); halo(lu, k, x + 40, -225, 20, 13, (1, .76, .36), .30)
        k.la.rect(x + r.uniform(0, 100), -316 + r.uniform(-30, 40), r.uniform(20, 60), 2, (.20, .195, .19), zo=-867, gr=k.gr, hd=True)
    # ---- arriba de las nubes
    for q, y, R, z, f, sd, fo in ((.05, -62, 40, -950, 2, 3, 40), (.16, -140, 74, -930, 2, 5, 60), (.34, -270, 120, -906, 2, 8, 260)): p = Plano(lu, q, -5, z, ta=tn, ky=1., gr=[gn]); w = (L.x(t1) - L.x(tn)) * q + 1720; cumulos(lu, p.tinta(z), -w / 2, w / 2, y, R, *(mez(c, (.99, .80, .62), .55 - q * 1.6) if q < .3 else c for c in NUB), z, f, seed=sd, fondo=fo)
    for i, (q, y, R, c) in enumerate(((.35, -230, 120, (1, .88, .76)), (.42, 210, 90, (1, .90, .80)), (.5, -160, 80, (1, .92, .84)))):          # jirones que pasan
        p = Plano(lu, q, -5, -880 + i * 10, ta=tn, ky=1.); k = p.tinta(-880); w = (L.x(t1) - L.x(tn)) * q + 1500
        for j in range(int(w / 420)): x = -w / 2 + (j + r.random()) * 420; [k.la.glow(x + a * R, y + b * R * .5 + r.uniform(-20, 20), R * u, R * .42 * u, c, ch=lu.ve(.30), zo=-880, gr=k.gr, hd=h == 2) for h, (a, b, u) in enumerate(((0, 0, 1), (.8, .3, .7), (-.7, -.2, .8)))]
    p = Plano(lu, 1.9, 7, 40, ta=tb + .8, ky=1.); k = p.tinta(40); w = (L.x(t1) - L.x(tb)) * 1.9                                              # y bien cerca de la camara
    for j in range(int(w / 760)): x = -w / 2 + (j + r.random()) * 760; y = r.choice((-270, -250, 250, 280)); [k.la.glow(x + a * 220, y + b * 60, 240 * u, 70 * u, (1, .94, .88), ch=lu.ve(.30), zo=40, gr=k.gr, hd=h == 1) for h, (a, b, u) in enumerate(((0, 0, 1), (.7, .3, .7)))]
    sh.velo(tn, .30, .34, (1, .93, .84), .9)
    # ---- cabina: solo se prende lo que pasa por el hueco
    izq, der = -308 * E_, 366 * E_
    def deja(x0, x1):
        """grupo que se ve solo mientras x0..x1 esta tapado por el casco o en el hueco."""
        a, b = L.t(x0 - der - 12 - lu.dx), L.t(x1 - izq + 12 - lu.dx)
        if b <= t0 + .02 or a >= t1: return None
        g = L.group()
        if a > t0 + .01: T.toggle(.05, g, False); T.toggle(a, g, True)
        if b < t1 - .01: T.toggle(b, g, False)
        return g
    c = absoluto(lu, -3, -600); x = X(80) - 460
    f = Plano(lu, 0, -3, -640, ky=1.); k = f.tinta(-640); k.la.rect(32, 46, 772, 46, (.50, .47, .42), zo=-640, gr=k.gr); k.la.rect(32, 27, 772, 3, (.30, .28, .25), zo=-639, gr=k.gr); [k.la.rect(-336 + i * 26, 48, 1.6, 40, (.36, .34, .30), zo=-638, gr=k.gr, hd=i % 2 == 1) for i in range(29)]
    x = X(80) - 460; PC = (.64, .61, .55)
    while x < X(96) + 360:                                                     # paredes con ventanas de verdad, compartimentos y respaldos, por pares
        g = deja(x, x + 90)
        if g:
            q = c.tinta(-600, gr=[g]); R_ = lambda a, b, w, h, c_, z=0, **kw: q.la.rect(x + a, Y0 + b, w, h, c_, zo=-600 + z, gr=q.gr, **kw); R_(45, 15.5, 90.4, 31, PC); R_(45, 66, 90.4, 16, PC); R_(45, 3, 90.4, 8, sc_(PC, .62), 1); R_(45, 96, 90.4, 44, (.78, .77, .74), 1); R_(45, 79, 90.4, 10, (.56, .54, .50), 2); R_(45, 74.4, 90.4, 2.6, (1, .95, .80), 3); R_(45, 113, 90.4, 6, (.92, .91, .88), 2, hd=True)
            for i in (0, 1):
                a = i * 45; R_(a + 5.5, 44, 12, 28, PC); R_(a + 39.5, 44, 12, 28, PC); [R_(a + 22.5 + sg * 11.6, 44.5, 2.4, 29, (.86, .85, .81), 1) for sg in (-1, 1)]; [R_(a + 22.5, 44.5 + sg * 13.6, 25.6, 2.4, (.86, .85, .81), 1) for sg in (-1, 1)]; R_(a + 22.5, 54, 21, 8, (.80, .78, .73), 1, hd=True); R_(a + 45, 95, 1.2, 40, (.40, .39, .37), 3); R_(a + 22, 84, 8, 2, (.34, .34, .33), 3, hd=True)
                S_ = lambda P, c_, z: q.la.quad(*[(x + a + u, Y0 + v) for u, v in P], c_, zo=-600 + z, gr=q.gr); S_([(8, 14), (17, 14), (9, 48), (1, 48)], (.21, .25, .31), 5); S_([(9, 14), (12, 14), (4, 48), (1, 48)], (.30, .35, .42), 6); S_([(1.5, 41), (10, 41), (8, 52), (0, 52)], (.56, .49, .42), 7); R_(a + 20, 14, 23, 7, (.24, .28, .34), 6); R_(a + 23, 24, 17, 2.6, (.66, .65, .62), 7); R_(a + 18, 6, 3.4, 12, (.18, .18, .19), 5)
        x += 90
    k = f.tinta(-560); [k.la.rect(32 + a * 380, -93, 384, 9, (.17, .19, .24), zo=-560, gr=k.gr) for a in (-.5, .5)]; [k.la.rect(32 + a * 380, -97.5, 384, 3, (.62, .62, .60), zo=-559, gr=k.gr) for a in (-.5, .5)]
    x = X(80) - 460
    while x < X(96) + 360:
        g = deja(x, x + 90)
        if g: q = c.tinta(-558, gr=[g]); [(q.la.rect(x + 22 + i * 45, Y0 - 8, 12, 2.4, (1, .92, .74), zo=-558, gr=q.gr), q.la.rect(x + 45 * i, Y0 - 3.5, 1.6, 7, (.10, .11, .14), zo=-557, gr=q.gr, hd=True)) for i in range(2)]
        x += 90
    sol = lambda a, b, y=Y0: J.solido(a, b, y - 60, y); sol(X(80) - 500, X(96) + 400)
    # ---- el casco
    s = Plano(lu, 0, 5, 10, ky=1.); s.imagen('p_avion', 0, 0, ancho=0, poco=.35, e=E_); k = s.tinta(60)
    for i, (x, y, c_) in enumerate(((-716 * E_, 247 * E_, (1, .20, .14)), (-300 * E_, -96 * E_, (1, 1, .92)))): g = L.group(); q = k.sub(gr=[g]); q.la.disc(x, y, 3, c_, zo=60, gr=q.gr); halo(lu, q, x, y, 34, 30, c_, .58); ciclo(lu, .95238, [(i * .3, 1007, alf_(g, 1, 0)), (i * .3 + .12, 1007, alf_(g, .05, .16))])
    # tren de aterrizaje
    g = L.group(); q = s.tinta(-20, gr=[g]); T.move(tb + 1.1, g, 0, 60, .9, 1, 2); T.alpha(tb + 1.8, g, 0, .2)
    for x, n_ in ((-66, 2), (580, 1)):
        q.la.rect(x, -196, 8, 78, (.36, .36, .36), zo=-20, gr=q.gr); q.la.rect(x - 1.6, -196, 2.2, 78, (.70, .69, .66), zo=-19, gr=q.gr); q.la.line(x + 28, -160, x + 3, -204, 4, (.30, .30, .30), zo=-20, gr=q.gr)
        for j in range(n_): a = x + (j - (n_ - 1) / 2) * 30; gw = L.group(); cen = lu.punto(q, a, -232, gw); w_ = q.sub(gr=[gw]); w_.la.disc(a, -232, 15.4, (.055, .055, .06), zo=-18, gr=w_.gr); w_.la.disc(a, -232, 7.6, (.56, .56, .55), zo=-17, gr=w_.gr); [w_.la.rect(a + 4.4 * math.cos(b), -232 + 4.4 * math.sin(b), 2.4, 2.4, (.16, .16, .17), zo=-16, gr=w_.gr) for b in (0, 2.1, 4.2)]; T.rot(t0 + .02, gw, cen, 720 * round((tb + 1.9 - t0) * 2.2), round(tb + 1.9 - t0, 2))
    q = s.tinta(-22, gr=[g]); humo(lu, q, -96, -236, 3, 14, -170, 18, (.80, .76, .70), .30, .4762, 5, t0, tb + .2)
    # turbina: aire caliente, luego fuego y humo
    ex, ey = -28 * E_, -154 * E_; q = s.tinta(70); humo(lu, q, ex - 10, ey, 3, 15, -260, 0, (.86, .80, .74), .18, .4762, 2, t0, Bt(92), 1.8); tf = Bt(92); gf = L.group(); T.alpha(.06, gf, 0, 0); T.alpha(tf, gf, 1, .1); q = s.tinta(64, gr=[gf]); flama(lu, q, ex + 12, ey, 150, 46, 3, 4, tf, t1); humo(lu, s.tinta(58, gr=[gf]), ex - 96, ey + 6, 8, 44, -620, 70, (.10, .09, .09), .58, .95238, 6, tf, t1, 3.)
    [flama(lu, s.tinta(72, gr=[gf]), ex + 90 + a, ey + 30, 44, 18, 2, 7 + a, tf, t1, 130) for a in (0, 34)]
    # alarma roja con el tiempo de la cancion
    ga = L.group(); q = s.tinta(5, gr=[ga]); [q.la.rect(32 + a * 380, -22, 380, 132, (1, .06, .03), ch=lu.ve(.30), zo=5, gr=q.gr) for a in (-.5, .5)]; T.alpha(.06, ga, 0, 0); b = 92
    while b < 96: T.alpha(Bt(b), ga, 1, .05); T.alpha(Bt(b) + .12, ga, .12, .26); b += 1
    # ---- lo que se juega
    P = lambda b, w=101: X(b) + w; NG = []
    CAL = lambda c, p: (min(1, c[2] * 1.12), c[1] * .78, c[0] * .62) if c[2] > c[0] * 1.15 else c                       # lo azul, en naranja: que se distinga de la cabina
    def cosa(n, x, w, y=Y0, z=-240): g = deja(x - w, x + w); J.cosa(n, x, y, z, gr=[g] if g else [], tono=CAL); return g
    def mal(x, y=Y0, w=11): J.mortal(x - w, x + w, y + 3, y + 27); return cosa('a_maleta', x, 26, y)
    def fila(x0, n): w = n * 33; J.solido(x0, x0 + w, Y0 + 14, Y0 + 30); return cosa(f'p_fila{n}', x0 + w / 2 + 3, w / 2 + 16)
    def carro(x): J.solido(x - 20, x + 20, Y0 + 6, Y0 + 30); return cosa('p_carro', x, 28)
    def chispa(x, y, h=26):
        """cables pelados: rayos que brincan."""
        J.mortal(x - 7, x + 7, y, y + h); g = deja(x - 30, x + 30); q = J.p.tinta(-236, gr=[g] if g else []); q.la.rect(x, y + h + 3, 24, 6, (.12, .12, .13), zo=-236, gr=q.gr)
        for i in range(3):
            gi = L.group(); a = [(x + r.uniform(-9, 9), y + h * (1 - j / 4)) for j in range(5)]; q2 = q.sub(gr=[gi]); [q2.la.line(*u, *v, 2.2, (.72, .90, 1), zo=-234, gr=q2.gr) for u, v in zip(a, a[1:])]; [q2.la.line(*u, *v, 5, (.24, .56, 1), ch=lu.ve(.42), zo=-235, gr=q2.gr) for u, v in zip(a, a[1:])]; ciclo(lu, .35714, [(0, 1007, alf_(gi, 1 if i == 0 else 0, 0)), (.119, 1007, alf_(gi, 1 if i == 1 else 0, 0)), (.238, 1007, alf_(gi, 1 if i == 2 else 0, 0))])
        halo(lu, q, x, y + h / 2, 34, 34, (.36, .66, 1), .42)
    mal(P(81)); a = llega(L, 82, 30) - 28; fila(a, 3); a2 = llega(L, 83, 0) - 26; assert a + 99 > X(83), 'fila corta'; fila(a2, 2); mal((a + 99 + a2) / 2); assert a2 + 66 > X(84)
    o, c_ = doble(L, 84, 84.5, -30, '141'); J.orbe(o[0], Y0 + 30 + 15 + o[1], '141'); mal(X(84) + 96); mal(X(84) + 190); mal(X(84) + 250) if c_ - X(84) > 320 else 0
    mal(P(86) - 12); mal(P(86) + 13); a = llega(L, 87, 30); carro(a + 2); carro(a + 42) if a + 26 < X(88) + 6 else 0; xp = X(88) + 4; J.pad(xp, Y0 + 30, '140'); g = deja(xp - 30, xp + 30); q = J.p.tinta(-232, gr=[g]); q.la.rect(xp, Y0 + 32, 30, 4, (.90, .20, .52), zo=-232, gr=q.gr); halo(lu, q, xp, Y0 + 38, 30, 14, (1, .40, .72), .42)
    fila(X(88) + 76, 3); mal(X(88) + 104, Y0 + 30); chispa(P(89), Y0)
    mal(P(90)); mal(P(91) + 8); mal(P(91) - 16)
    o, c_ = doble(L, 92, 92.5, 0, '141'); J.orbe(o[0], Y0 + 15 + o[1], '141')
    for x in np.arange(X(92) + 70, c_ - 60, 34): J.mortal(x - 12, x + 12, Y0 + 3, Y0 + 24); g = deja(x - 40, x + 40); q = J.p.tinta(-238, gr=[g] if g else []); llama(lu, q, x, Y0 - 1, 36, 24, 2, int(x) % 9)
    a = llega(L, 94, 30) - 30; fila(a, 2); mal(P(94, 40)); xe = X(95) + 2; fila(a + 66, 2); J.pad(xe, Y0 + 30); g = deja(xe - 30, xe + 30); q = J.p.tinta(-232, gr=[g]); q.la.rect(xe, Y0 + 32, 30, 4, (.92, .60, .08), zo=-232, gr=q.gr); halo(lu, q, xe, Y0 + 40, 34, 20, (1, .74, .24), .58); assert a + 132 > X(95) + 20; [(J.mortal(x - 13, x + 13, Y0 + 3, Y0 + 26), llama(lu, J.p.tinta(-238), x, Y0 - 1, 38, 26, 2, int(x) % 9)) for x in np.arange(a + 160, X(96) + 24, 34)]
    # el techo truena y el cubo sale volando
    tr = Bt(95) + .20; p = Plano(lu, 0, 7, 0, ky=1.); gx = L.group(); q = p.tinta(0, gr=[gx]); T.alpha(.06, gx, 0, 0); T.alpha(tr, gx, 1, .02); T.alpha(tr + .14, gx, 0, .5); [q.la.glow(-75, 74, a, b, c, ch=lu.ve(v), zo=0, gr=q.gr) for a, b, c, v in ((190, 150, (1, .40, .10), .58), (120, 100, (1, .66, .22), .76), (60, 60, (1, .96, .80), .76))]
    for i in range(12):
        an = math.radians(18 + 144 * i / 11 + r.uniform(-5, 5)); gd = L.group(); q = p.tinta(4, gr=[gd]); w = r.uniform(7, 20); T.alpha(.06, gd, 0, 0); T.alpha(tr, gd, 1, 0); x, y = -75 + 30 * math.cos(an), 74 + 10 * math.sin(an); q.la.tri((x - w, y - w * .3), (x + w * .7, y - w * .6), (x + w * .2, y + w * .7), r.choice(((.80, .79, .77), (.52, .51, .50), (.24, .24, .25), (.66, .12, .08))), zo=4, gr=q.gr); D = r.uniform(230, 420); T.move(tr, gd, D * math.cos(an) - 60, D * math.sin(an), .62, 3, 1.6); T.alpha(tr + .34, gd, 0, .24)
    # ---- como se siente: jalon al despegar, turbulencia y la caida
    giracam(T, t0, 0, 0, 0); giracam(T, tb - .05, -7, 1.3); giracam(T, tn, 0, 1.6); T.shake(t0 + .05, 1.1, round(tb - t0, 2)); T.shake(tb, 2.6, .30); s_ = 1
    for b in (88, 89, 90, 91): giracam(T, Bt(b), 1.6 * s_, .40); T.shake(Bt(b), 2.2, .16); s_ = -s_
    giracam(T, tf, 5, .7); giracam(T, tf + .75, 1, .6); giracam(T, Bt(95), 13, .9, 2); [T.shake(Bt(b), 4, .22) for b in (92, 93, 94)]; T.shake(Bt(95), 5, .46); sh.velo(Bt(96), .06, .34, (1, .62, .22), 1.); return lu, J
