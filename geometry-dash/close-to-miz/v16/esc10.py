"""esc10.py: el cubo sale de la fiesta, se sube al autobus, viaja y se baja en la calle de la ciudad (76.2-83.9 s)."""
from esc09 import *
import json, os
from vidrio import cubo3d
from urbe17 import edificios
def charco(lu, J, x, y, w=40):
    """cable de luz caido en un charco: chispas y rayitos que brincan."""
    L = lu.L; J.mortal(x - w / 2, x + w / 2, y, y + 20); k = J.p.tinta(-236); k.la.disc(x, y + 1.6, w * .72, (.045, .055, .075), ry=3.6, zo=-236, gr=k.gr); k.la.disc(x - 2, y + 2.2, w * .52, (.12, .19, .28), ry=1.8, zo=-235, gr=k.gr)
    P = [(x + w * .34, y + 4), (x + w * .60, y + 9), (x + w * .74, y + 24), (x + w * .72, y + 60), (x + w * .78, y + 190)]; [k.la.line(*a, *b, 2.6, (.020, .020, .024), zo=-234, gr=k.gr) for a, b in zip(P, P[1:])]; k.la.line(P[0][0], P[0][1], P[0][0] - 5, P[0][1] + 1, 2., (.86, .48, .22), zo=-233, gr=k.gr)
    G = [L.group() for _ in range(3)]; r = random.Random(int(x))
    for g in G:
        q = J.p.tinta(-232, gr=[g]); a = (P[0][0] - 5, y + 5); q.la.glow(x, y + 9, w * .7, 17, (.42, .70, 1), ch=lu.ve(.58), zo=-233, gr=q.gr)
        for sg in (-1, -.5):
            b = a
            for i in range(4): c = (b[0] + sg * w * r.uniform(.12, .24), y + r.uniform(3, 23) * (1 if i % 2 == 0 else .4)); q.la.line(*b, *c, 1.5, (.88, .95, 1), zo=-231, gr=q.gr); q.la.line(*b, *c, 4.2, (.36, .62, 1), ch=lu.ve(.42), zo=-232, gr=q.gr); b = c
        [q.la.disc(a[0] + r.uniform(-16, 12), y + r.uniform(8, 30), 1., (1, .92, .70), zo=-231, gr=q.gr) for _ in range(4)]
    ciclo(lu, BEAT, [((i * .16 + d) % BEAT, 1007, alf_(g, v, 0)) for i, g in enumerate(G) for d, v in ((0, 1), (.09, 0))]); [lu.T.alpha(lu.t0 + .02, g, 0, 0) for g in G]
from calle import texto, LET
LET.setdefault('J', [(2, 4), (2, 1), (1.5, 0), (.5, 0), (0, 1)])
LUZ = dict(e_ambar=(1, .66, .28), e_rosa=(1, .34, .60), e_verde=(.24, 1, .50), e_rojo=(1, .20, .16), e_azul=(.30, .60, 1), e_blanca=(.92, .95, 1))
def adornos(lu, p, n, x0, u, y0, V, Z=-690):
    """lo que en la imagen saldria borroso se dibuja pieza por pieza: ventanas con su marco y cortinas, escaleras de incendios y letreros de neon. x0: centro de la imagen; u: unidades por metro; y0: el suelo."""
    R = json.load(open(os.path.dirname(os.path.abspath(__file__)) + f'/pz/{n}.json')); r = random.Random(len(n) + int(x0)); K = {}
    def pin(x, z=Z, a=0., **k_):
        i = int((x - x0) // 210); c = (i, z); 
        if c not in K: K[c] = p.tinta(z, tramo=(x0 + i * 210 - 34, x0 + i * 210 + 244))
        return K[c]
    for x, z, w, h, luz, q in R['vent']:
        X, Y, w, h = x0 + x * u, y0 + z * u, w * u, h * u; k = pin(X)
        if not k.vive: continue
        ym = Y + h / 2; re = lambda a, b, c, d, co, z_, hd=False, gr=(): k.la.rect(X + a, ym + b, c, d, co, zo=z_, gr=k.gr + list(gr), hd=hd)
        re(0, 0, w + 1.6, h + 1.4, (.020, .021, .027), Z)
        if luz:
            c1, c2 = {1: ((.94, .70, .40), (.70, .44, .22)), 2: ((.86, .54, .26), (.58, .33, .15)), 3: ((.66, .76, .90), (.40, .50, .66))}[luz]; m = r.uniform(.78, 1.); c1, c2 = sc1(c1, m), sc1(c2, m); g = [r.choice(V.g)] if r.random() < .22 else []
            re(0, 0, w - 1.8, h - 1.8, c1, Z + 1, gr=g); re(0, h * .29, w - 1.8, h * .34, c2, Z + 2, gr=g)
            if q < .5: [re(sg * w * .33, 0, w * .22, h - 1.8, sc1(c2, .74), Z + 3, gr=g) for sg in (-1, 1)]
            elif q < .72: re(0, h * .20, w - 1.8, h * .52, sc1(c2, .80), Z + 3, gr=g)
            elif q < .84: k.la.disc(X + w * .12, Y + h * .40, 2.1, (.075, .055, .050), zo=Z + 3, gr=k.gr + g); re(w * .12, -h * .36, w * .38, h * .24, (.075, .055, .050), Z + 3, gr=g)
        else:
            re(0, 0, w - 1.8, h - 1.8, (.050, .064, .092), Z + 1); k.la.quad((X - w * .42, Y + h * .52), (X - w * .10, Y + h * .94), (X + w * .30, Y + h * .94), (X - w * .42, Y + h * .22), (.092, .114, .152), zo=Z + 2, gr=k.gr, hd=True)
        re(0, 0, 1., h - 1, (.10, .095, .095), Z + 4, True); re(0, h * .02, w - 1, 1.4, (.10, .095, .095), Z + 4); re(0, -h / 2 - 1.4, w + 5, 2.6, (.185, .175, .172), Z + 5); re(0, h / 2 + 2., w + 4.4, 3.8, (.150, .142, .140), Z + 5); re(0, h / 2 + 3.4, w + 4.4, .9, (.225, .213, .208), Z + 6, True)
    for x, z, n_, hp, w in R['esc']:
        fe = (.030, .029, .032); fl = (.115, .105, .102)
        for j in range(n_):
            X, Y = x0 + x * u, y0 + (z + j * hp) * u; W, H = w * u, hp * u; k = pin(X, Z + 20)
            if not k.vive: continue
            Q = lambda a, b, c, d, co=fe, hd=False, dz=0: k.la.rect(X + a, Y + b, c, d, co, zo=Z + 20 + dz, gr=k.gr, hd=hd)
            k.la.rect(X, Y - 5, W + 6, 8, (0, 0, 0), ch=lu.ve(.42) if 0 else None, zo=Z + 19, gr=k.gr, hd=True) if 0 else None
            Q(0, 0, W, 2.2); Q(0, 1.4, W, .7, fl, dz=1); Q(0, 17, W, 1.1); Q(0, 9, W, .8, hd=True); [Q(a * W, 8.5, .8, 17, hd=i % 2 == 1) for i, a in enumerate(np.linspace(-.495, .495, 9))]
            if j < n_ - 1:
                sg = 1 if j % 2 else -1; a = (X - sg * W * .36, Y); b = (X + sg * W * .36, Y + H); [k.la.line(a[0] + d, a[1], b[0] + d, b[1], 1.3, fe, zo=Z + 22, gr=k.gr) for d in (-2.6, 2.6)]; [k.la.rect(a[0] + (b[0] - a[0]) * i / 8, a[1] + H * i / 8, 5.4, 1., fl, zo=Z + 23, gr=k.gr, hd=i % 2 == 0) for i in range(1, 8)]
    for t, m, x, z, h, an in R['letras']:
        X, Y, h_ = x0 + x * u, y0 + z * u, h * u; k = pin(X, Z + 40)
        if not k.vive: continue
        osc = m == 'oscuro'; c = (.05, .05, .06) if osc else LUZ[m]; hh = min(h_ * (1. if len(t) > 1 else .98), an * u / max(1, len(t)) * 1.52 if not osc else 99); hh = h_ * .72 if osc else hh; q = k.sub(); q.z = Z + 42; texto(q, t, X, Y + h_ * .5, hh, 1.0 if osc else max(1.25, hh * .16), c if osc else mez(c, (1, 1, 1), .58), sp=1.0)
        if not osc: k.la.glow(X, Y + h_ * .45, max(h_ * 1.5, len(t) * hh * .46 + 6), h_ * 1.5, c, ch=lu.ve(.58), zo=Z + 41, gr=k.gr)
def autobus(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t0, t1 = Bt(160) + .02, 83.9; Y0 = 795; CY = 868.344; cam.y(t0 - .01, CY, 0); cam.z(t0 - .01, .8604, 0); sh.velo(t0, .10, .34, (.10, .13, .20), 1.)
    lu = Lugar(sh, cam, 'autobus', t0, t1); lu.cy = CY; J = Juego(lu, M); r = lu.rnd; W = lambda q: (L.x(t1) - L.x(t0)) * q + 830; J.salto_y(X(160) + 14, 825, 14)
    # cielo: la misma luna y las mismas nubes de la calle que sigue
    p = Plano(lu, 0, -5, -999, ky=1.); k = p.tinta(-999); cielo(k, [(-390, (.10, .115, .145)), (-40, (.105, .125, .160)), (40, (.075, .092, .125)), (130, (.045, .060, .088)), (390, (.024, .034, .054))])
    k = p.tinta(-985); xl, yl = -29, 168; k.la.glow(xl, yl, 150, 140, (.50, .58, .68), ch=lu.ve(.30), zo=-986, gr=k.gr); k.la.disc(xl, yl, 43, (.86, .86, .82), zo=-985, gr=k.gr); [k.la.disc(xl + a, yl + b, c, sc1((.86, .86, .82), v), zo=-984, gr=k.gr, hd=c < 5) for a, b, c, v in ((-14, 8, 11, .90), (10, 14, 8, .91), (16, -8, 10, .89), (-8, -16, 7, .92), (-24, -8, 5, .91), (4, -2, 4, .93), (24, 8, 4, .92))]
    cumulos(lu, k, -420, -60, 92, 38, (.200, .225, .265), (.115, .135, .168), (.070, .086, .112), -970, 2, seed=4, fondo=0); cumulos(lu, k, 40, 430, 116, 34, (.225, .245, .280), (.120, .140, .172), (.074, .090, .118), -960, 2, seed=9, fondo=0); g = L.group(); q = p.tinta(-940, gr=[g]); cirros(lu, q, -120, 60, 128, 176, 4, (.24, .27, .32), (.10, .12, .15), z=-940, seed=6, L_=120, op=.58); T.move(t0 + .05, g, 60, 0, round(t1 - t0, 2)); aves(lu, p, [(120, 60, .5), (134, 66, .45), (146, 58, .5)], -935, -260, 20, (.03, .035, .045))
    N1 = [(.055, .070, .098), (.062, .076, .104), (.048, .062, .090)]; Ve = Vent(lu, 4, 3, BEAT)
    p = Plano(lu, .10, -5, -900); edificios(lu, p, -W(.10) / 2, W(.10) / 2, -46, lambda x: (90, 150 + 60 * math.sin(x / 90.) ** 2), N1, -900, r, Ve, (34, 62), (.085, .105, .140), .30, .30, 18, base=True, celda=(4.6, 5.4))
    N2 = [(.040, .046, .060), (.052, .046, .050), (.036, .042, .058)]; p = Plano(lu, .28, -5, -880); edificios(lu, p, -W(.28) / 2, W(.28) / 2, -46, lambda x: (110, 170), N2, -880, r, Ve, (54, 96), (.085, .105, .140), .10, .34, 20, base=True, celda=(6.4, 7.4))
    # tiendas de enfrente, y su reflejo en la calle mojada
    q0 = .6; p = Plano(lu, q0, -5, -840); xi = -W(q0) / 2; xa = xi + 262 + 603; xs = (xa, xa + 1206); [p.imagen(n, x, 68, z=-840, ancho=270, poco=.45) for n, x in zip(('u_calle_a', 'u_calle_b'), xs)]; [adornos(lu, p, n, x, 18, -46, Ve) for n, x in zip(('u_calle_a', 'u_calle_b'), xs)]
    xc = xi + 134; H = piezas('h_club')[2]; e = .62; p.imagen('h_club', xc, -46 + (H['h'] / H['px'] / 2 - 4) * e, z=-700, e=e, ancho=0, poco=.4, tono=lambda c, _: sc1(c, .78)); club_vivo(lu, p, xc, -46, -660, e); g = L.group(); q = p.tinta(-640, gr=[g]); q.la.glow(xc, 84, 80, 60, (1, .16, .42), ch=lu.ve(.42), zo=-640, gr=q.gr); q.la.glow(xc, -22, 50, 40, (1, .30, .44), ch=lu.ve(.42), zo=-640, gr=q.gr); ciclo(lu, BEAT, [(0, 1007, alf_(g, 1, .04)), (.10, 1007, alf_(g, .35, .34))])
    k = p.tinta(-705); [(k.la.rect(x, -51.5, 134, 11, (.150, .135, .125), zo=-705, gr=k.gr), k.la.rect(x, -57.6, 134, 1.6, (.24, .21, .19), zo=-704, gr=k.gr), k.la.rect(x, -72, 134, 28, (.046, .044, .052), zo=-705, gr=k.gr)) for x in np.arange(xi + 60, xi + 262, 130)]; k.la.glow(xc, -54, 74, 16, (1, .22, .46), ch=lu.ve(.58), zo=-703, gr=k.gr); k.la.glow(xc, -70, 60, 12, (1, .20, .44), ch=lu.ve(.30), zo=-703, gr=k.gr)
    for i, (x, h, a) in enumerate(((-62, 32, 'platica'), (-44, 31, 'espera'), (54, 32, 'espera'))): Persona(lu, p.tinta(-630 + i * 25), xc + x, -50, h, a, seed=20 + i, luz=(.80, .62, .66))
    pr = Plano(lu, q0, -3, -600); [pr.imagen(n, x, -46 - 72, z=-600, ancho=300, poco=.4) for n, x in zip(('u_refl_a', 'u_refl_b'), xs)]; k = pr.tinta(-602); [k.la.rect(x, -118, 304, 146, (.030, .034, .044), zo=-602, gr=k.gr) for x in np.arange(xi, xi + 262, 260)]; k = pr.tinta(-540); k.la.glow(xc, -100, 100, 60, (.70, .14, .28), ch=lu.ve(.42), zo=-540, gr=k.gr)
    LAM = [(xa, a) for a in (-17.2, .9, 24.4)] + [(xa + 1206, a) for a in (-26., -3.6, 15.2)]
    for x_, a in LAM:                                                           # faroles prendidos y su luz en el agua
        x, y = x_ + (a + 1.1) * 18, 6.7 * 18 - 46; q = p.tinta(-600, tramo=(x - 60, x + 60)); q.vive and (q.la.glow(x, y, 34, 24, (1, .72, .38), ch=lu.ve(.58), zo=-600, gr=q.gr), q.la.tri((x, y), (x - 44, -44), (x + 44, -44), (1, .70, .38), ch=lu.ve(.12), zo=-601, gr=q.gr)); q = pr.tinta(-520, tramo=(x - 30, x + 30)); q.vive and [q.la.glow(x, -92 - y + b, c, 16, (1, .72, .38), ch=lu.ve(.42), zo=-520, gr=q.gr, hd=c < 10) for b, c in ((0, 13), (-26, 10), (26, 9))]
    for x_, a, c, s_ in ((xa, 7., (1, .16, .10), 60), (xa, -14.1, (.10, 1, .38), 34), (xa + 1206, -21.4, (.16, .55, 1), 30)): g = L.group(); x = x_ + a * 18; q = p.tinta(-598, gr=[g], tramo=(x - 70, x + 70)); q.vive and (q.la.glow(x, 78, s_, 62, c, ch=lu.ve(.42), zo=-598, gr=q.gr), ciclo(lu, 1.90476, [(0, 1007, alf_(g, 1, .05)), (.9, 1007, alf_(g, .35, .04)), (.99, 1007, alf_(g, 1, .04)), (1.07, 1007, alf_(g, .45, .05)), (1.2, 1007, alf_(g, 1, .1))]))
    pg = Plano(lu, .64, -5, -560)                                              # gente con paraguas en la otra banqueta
    for i, (b, d) in enumerate(((161.5, 1), (163.5, -1), (166., 1), (168.4, -1), (171., 1), (173.6, -1))): t = Bt(b); v = 26 * d; g = L.group(); x = (lu.cx(t) - pg.cm) * pg.q + 40 - v * (t - t0); q = pg.tinta(-560 + i * 20); Persona(lu, q, x, -49, 33, 'camina', dir=d, seed=i + 71, gr=[g], luz=(.70, .60, .58)); c = ((.42, .07, .06), (.08, .12, .20), (.30, .24, .10))[i % 3]; k = pg.tinta(-430, gr=[g]); xx = x + 3 * d; k.la.rect(xx, -14, .9, 20, (.10, .10, .11), zo=-430, gr=k.gr); [k.la.tri((xx, 1.5), (xx + a, -5 - abs(a + 3.5) * .16), (xx + a + 7, -5 - abs(a + 3.5) * .16), sc1(c, 1.35 - .11 * j), zo=-429, gr=k.gr) for j, a in enumerate((-14, -7, 0, 7))]; T.move(t0 + .05, g, v * (t1 - t0), 0, round(t1 - t0, 2))
    pc = Plano(lu, .76, -3, -500); TN = ((1.35, 1.0, .25), (.55, .60, .75), (1.1, .16, .12), (.9, .9, .9), (.35, .75, .55))        # coches que cruzan, con faros y reflejo
    for i, (b, sg) in enumerate(((161.2, -1), (164.3, 1), (166.6, -1), (169.4, -1), (172.6, 1), (175., -1))):
        t = Bt(b); v = (190 if sg > 0 else 150) * sg; x = (lu.cx(t) - pc.cm) * pc.q; g = L.group(); X0 = x - v * (t - t0); c = TN[i % 5]; tn = lambda q_, _, c=c: (min(1, q_[0] * .8 * c[0]), min(1, q_[0] * .8 * c[1]), min(1, q_[0] * .8 * c[2])) if q_[0] > q_[1] * 1.6 and q_[0] > .12 else sc1(q_, .62); pc.imagen('h_carro', X0, -54, z=-480, e=.72, ancho=0, poco=.4, gr=[g], espejo=sg < 0, tono=tn); k = pc.tinta(-420, gr=[g]); f = X0 + sg * 54; k.la.glow(f, -57, 15, 10, (1, .92, .70), ch=lu.ve(.76), zo=-420, gr=k.gr); k.la.tri((f, -57), (f + sg * 130, -46), (f + sg * 130, -76), (1, .86, .58), ch=lu.ve(.20), zo=-421, gr=k.gr); k.la.glow(X0 - sg * 54, -54, 11, 8, (1, .10, .06), ch=lu.ve(.76), zo=-420, gr=k.gr)
        q = pc.tinta(-400, gr=[g], zl=-3); [q.la.glow(a, -112, 9, 26, c_, ch=lu.ve(.42), zo=-400, gr=q.gr) for a, c_ in ((f, (1, .88, .60)), (X0 - sg * 54, (1, .10, .06)))]; T.move(t0 + .05, g, v * (t1 - t0), 0, round(t1 - t0, 2))
    # textura del asfalto: partes rugosas que rompen el reflejo, gotas y ondas
    x0, x1 = X(160) - 460, L.x(t1) + 520; k = J.p.tinta(-420, zl=-1); R_ = [L.group() for _ in range(3)]
    for i in range(int((x1 - x0) / 15)): x = r.uniform(x0, x1); y = Y0 - r.uniform(22, 112); w = r.uniform(26, 90); k.la.disc(x, y, w / 2, r.choice(((.020, .023, .030), (.026, .029, .037), (.017, .020, .026))), ry=r.uniform(.8, 2.4), zo=-420, gr=k.gr, hd=i % 2 == 0)
    for i in range(int((x1 - x0) / 34)): q = J.p.tinta(-415, gr=[R_[i % 3]], zl=-1); x = r.uniform(x0, x1); y = Y0 - r.uniform(24, 108); w = r.uniform(4, 8); q.la.disc(x, y, w, (.36, .42, .50), ry=w * .24, zo=-415, gr=q.gr); q.la.disc(x, y, w - 1.1, (.060, .068, .084), ry=w * .24 - .5, zo=-414, gr=q.gr)
    ciclo(lu, .95238, [((i * .317 + d) % .95238, 1007, alf_(g, v, e_)) for i, g in enumerate(R_) for d, v, e_ in ((0, .8, .03), (.06, 0, .32))])
    x = x0; i = 0
    while x < x1: J.cosa('u_piso', x + 180, Y0, -410 + (i % 2) * 12, poco=.35); x += 360; i += 1
    J.solido(x0, x1, Y0 - 60, Y0)
    # lluvia
    pl = Plano(lu, 0, 5, 10, ky=1.); GL = [L.group() for _ in range(3)]
    for i in range(66): q = pl.tinta(10, gr=[GL[i % 3]]); x, y = r.uniform(-440, 470), r.uniform(-190, 200); q.la.line(x, y, x + 3.4, y + r.uniform(13, 22), .75, (.62, .70, .80), ch=lu.ve(.42), zo=10, gr=q.gr, hd=i % 2 == 0)
    ciclo(lu, .47619, [((i * .15873 + d) % .47619, *a) for i, g in enumerate(GL) for d, *a in ((0, 1007, alf_(g, 1, .04)), (0, 901, mov_(g, -9, -52, .18, 0)), (.14, 1007, alf_(g, 0, .05)), (.22, 901, mov_(g, 9, 52, 0, 0)))])
    # ---------------------------------------------------------------- el autobus
    ti, to = Bt(162.5), Bt(171); ts, te = Bt(162.5) + .06, Bt(170.5); A = 3 * BEAT; xp = L.x(ti); D = L.x(to) - xp; v = D / (te - ts - A); xb = xp + 26.2; Gb = L.group(); zb = -330; yb = Y0 + 5; B = lambda z, *g, zl=1: J.p.tinta(z, gr=[Gb, *g], zl=zl)
    P2 = lambda q: 0.; Mb = piezas('u_bus')[2]; J.p.imagen('u_bus', xb, yb + Mb['h'] / Mb['px'] / 2 - 4, z=zb, ancho=0, poco=.25, gr=[Gb], zl=1); Mr = piezas('u_busr')[2]; J.p.imagen('u_busr', xb, yb - 7 - Mr['h'] / Mr['px'] / 2 + 4, z=-560, ancho=0, poco=.4, gr=[Gb], zl=-1); k = B(-331); k.la.disc(xb, Y0 + 3, 176, (.014, .015, .019), ry=4, zo=-345, gr=k.gr)
    for c in (-3.55, 1.75):
        g = L.group(); ce = lu.punto(B(-160), xb + c * 30, yb + 15); Mz = piezas('u_rueda')[2]; J.p.imagen('u_rueda', xb + c * 30, yb + Mz['h'] / Mz['px'] / 2 - 2, z=-170, ancho=0, poco=0, gr=[Gb, g], zl=1); gi = -360 / (2 * math.pi * 15)
        T.rot(ts, g, ce, gi * v * A / 2, round(A, 3), 2, 2); T.rot(ts + A, g, ce, gi * v * (te - ts - 2 * A), round(te - ts - 2 * A, 3)); T.rot(te - A, g, ce, gi * v * A / 2, round(A, 3), 3, 2)
    T.move(ts, Gb, v * A / 2, 0, round(A, 3), 2, 2); T.move(ts + A, Gb, v * (te - ts - 2 * A), 0, round(te - ts - 2 * A, 3)); T.move(te - A, Gb, v * A / 2, 0, round(A, 3), 3, 2)
    Mp = piezas('u_puerta')[2]; hp = Mp['h'] / Mp['px']                         # puertas de dos hojas que se doblan
    for c, abre in ((-.875, 1), (3.625, 0)):
        for sg in (-1, 1):
            g = L.group(); x = xb + c * 30 + sg * 10.1; J.p.imagen('u_puerta', x, yb + 12 + hp / 2 - 2, z=-150, ancho=0, poco=0, gr=[Gb, g], zl=1, espejo=sg > 0)
            if abre: ce = lu.punto(B(-150), xb + c * 30 + sg * 20.3, yb + 40); T.scale(.07, g, ce, .10, 1., 0); T.scale(ti, g, ce, .10, 1., .30, 1, 2, True); T.scale(te, g, ce, .10, 1., .30, 1, 2)
    k = B(-120); f = xb + 171; k.la.glow(f, yb + 24, 18, 13, (1, .92, .70), ch=lu.ve(.76), zo=-120, gr=k.gr); k.la.tri((f, yb + 25), (f + 190, yb + 48), (f + 190, yb - 8), (1, .86, .58), ch=lu.ve(.20), zo=-121, gr=k.gr); k.la.tri((f, yb + 25), (f + 190, yb + 30), (f + 190, yb - 4), (1, .86, .58), ch=lu.ve(.12), zo=-121, gr=k.gr); k.la.glow(f + 90, Y0 + 2, 90, 7, (1, .86, .58), ch=lu.ve(.42), zo=-119, gr=k.gr); k.la.glow(xb - 26, yb + 58, 190, 34, (1, .84, .56), ch=lu.ve(.20), zo=-118, gr=k.gr)
    gf = L.group(); k = B(-117, gf); k.la.glow(xb - 173, yb + 27, 20, 16, (1, .08, .04), ch=lu.ve(.76), zo=-117, gr=k.gr); k.la.glow(xb - 176, yb - 32, 12, 30, (1, .08, .04), ch=lu.ve(.42), zo=-117, gr=k.gr); T.alpha(ts, gf, .30, .3); T.alpha(te - A, gf, 1, .06)
    # el cubo adentro: brinca de la puerta a la ventana y de regreso
    gp, gc = L.group(), L.group(); q = J.p.tinta(-140, gr=[Gb, gp, gc], zl=1); xq, yq = xb - 26.2, yb + 27; e_ = .62; n0 = len(L.new); cubo3d(q.sub(la=Lay(L, (xq, yq), q.gr, zl=1, ch=lu.ch)), []); T.toggle(.05, gp, False); T.toggle(ti - .01, gp, True); T.toggle(to, gp, False); [mov for mov in (T.move(ti + .04, gc, 58, 0, .42, 1, 2), T.move(ti + .04, gc, 0, 26, .21, 3, 2), T.move(ti + .26, gc, 0, -9, .20, 2, 2), T.move(te - .10, gc, -58, 0, .42, 1, 2), T.move(te - .10, gc, 0, 9, .20, 3, 2), T.move(te + .11, gc, 0, -26, .21, 2, 2))]
    for b in range(165, 170): T.move(Bt(b), gc, 0, 6, .11, 3, 2); T.move(Bt(b) + .12, gc, 0, -6, .11, 2, 2)     # brinca con la musica
    T.at(2899, ti, k162=1); T.at(2899, to, k162=-1); M.oculto.append((ti, to))
    for t, dx, n in ((ts + .1, -60, 3), (te - A + .2, -90, 3)): g = L.group(); q = J.p.tinta(-110, gr=[Gb]); humo(lu, q, xb - 170, yb + 8, 3, 12, dx, 22, (.20, .21, .24), .30, .95238, seed=int(t), t0=t, t1=t + 1.4)
    for c in (-3.55, 1.75): q = J.p.tinta(-108, gr=[Gb]); humo(lu, q, xb + c * 30 - 12, yb + 4, 3, 9, -70, 15, (.34, .38, .44), .42, .47619, seed=int(c * 9), t0=ts + .8, t1=te - .5)      # agua que levantan las llantas
    # paradas
    for x in (xp + 150, L.x(to) + 128): J.cosa('u_parada', x, Y0 + 3, -400, zl=-1, poco=.35); k = J.p.tinta(-380, zl=-1); k.la.glow(x, Y0 + 62, 74, 30, (1, .92, .76), ch=lu.ve(.30), zo=-300, gr=k.gr)
    [Persona(lu, J.p.tinta(-290 + i * 25, zl=-1), x, Y0 + 5, 46, a, seed=31 + i, dir=-1, luz=(.86, .80, .74)) for i, (x, a) in enumerate(((xp + 128, 'espera'), (xp + 172, 'platica'), (L.x(to) + 150, 'espera')))]
    for x in np.arange(X(160) + 300, x1, 560):                                  # faroles de este lado, pasan enfrente
        q = J.p.tinta(-100, zl=5); q.la.rect(x, Y0 + 88, 4.6, 176, (.035, .037, .044), zo=-100, gr=q.gr); q.la.rect(x, Y0 + 14, 9, 28, (.045, .047, .054), zo=-99, gr=q.gr); q.la.rect(x - 1.5, Y0 + 88, 1, 170, (.16, .14, .12), zo=-98, gr=q.gr); q.la.line(x, Y0 + 174, x + 34, Y0 + 184, 3.4, (.035, .037, .044), zo=-100, gr=q.gr); q.la.rect(x + 36, Y0 + 182, 24, 5, (.05, .05, .058), zo=-99, gr=q.gr); q.la.rect(x + 36, Y0 + 179, 19, 2, (1, .92, .72), zo=-98, gr=q.gr); q.la.glow(x + 36, Y0 + 177, 46, 30, (1, .74, .42), ch=lu.ve(.58), zo=-97, gr=q.gr); q.la.tri((x + 36, Y0 + 180), (x - 34, Y0), (x + 106, Y0), (1, .74, .42), ch=lu.ve(.12), zo=-101, gr=q.gr); q.la.glow(x + 36, Y0 - 3, 80, 7, (1, .74, .42), ch=lu.ve(.42), zo=-101, gr=q.gr)
    # lo que se juega
    def reja(x, y=Y0): J.mortal(x - 20, x + 20, y, y + 22); J.cosa('u_reja', x, y, -234)
    charco(lu, J, X(161) + 72, Y0)
    xt = X(171) + 3; J.pad(xt, Y0 + 1, '140'); k = J.p.tinta(-238); k.la.rect(xt, Y0 + 1.4, 34, 3, (.24, .24, .26), zo=-238, gr=k.gr)
    charco(lu, J, X(173) + 72, Y0); c = llega(L, 174, 30); m = 2; l = (X(175) + 8 - (c - 40)) / m; J.solido(c - 40, X(175) + 8, Y0, Y0 + 30); [J.cosa('u_cajas', c - 40 + (i + .5) * l, Y0, -260 + i * 4) for i in range(m)]; xm = X(175) + 38; reja(xm)
    xq = X(175) + 66; J.solido(xq, 32124, Y0, Y0 + 30); k = J.p.tinta(-255)     # muro de ladrillo negro con luz roja, como los de la calle que sigue
    for j in range(3):
        for i in range(-1, 8): a = xq + 26 * i + 13 * (j % 2) + 13; u, w_ = max(xq, a - 12.4), min(xq + 190, a + 12.4); w_ > u and k.la.rect((u + w_) / 2, Y0 + 4.8 + j * 9.2, w_ - u, 8.2, sc1((.085, .086, .094), r.uniform(.8, 1.3)), zo=-254, gr=k.gr)
    k.la.rect(xq + 95, Y0 + 14, 190, 28, (.030, .030, .035), zo=-255, gr=k.gr); k.la.rect(xq + 95, Y0 + 29, 192, 2.6, (.95, .20, .26), zo=-250, gr=k.gr); k.la.glow(xq + 95, Y0 + 28, 120, 10, (1, .10, .18), ch=lu.ve(.58), zo=-249, gr=k.gr); [(k.la.rect(xq + a, Y0 + 14, 22, 2.4, (1, .24, .30), zo=-249, gr=k.gr), k.la.glow(xq + a, Y0 + 14, 26, 12, (1, .10, .18), ch=lu.ve(.58), zo=-248, gr=k.gr)) for a in (46, 140)]
    sh.velo(83.86, .10, .001, (.62, .30, .30), .62); return lu, J
