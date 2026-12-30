"""esc09.py: la fiesta por dentro (64.8-76.2 s). Todos bailan; al fondo dos se conocen, ella lo toma de la mano y se van."""
from esc08 import *
from actor17 import Actor
AMB, ROS, AZU, VER = (1, .60, .20), (1, .20, .46), (.26, .62, 1), (.30, 1, .56)
def rayo_luz(lu, pl, z, x, y, a, L_, w, c, b, t2=None, fase=0., amp=24, per=3.80952):
    """reflector que barre: cono de dos hojas y su boca; b: grupos extra."""
    g = lu.L.group(); k = pl.tinta(z, gr=[g] + list(b)); cen = lu.punto(pl.tinta(z), x, y); u = lambda q, l: (x + l * math.sin(math.radians(q)), y - l * math.cos(math.radians(q))); k.la.tri((x, y), u(a - w, L_), u(a + w, L_), c, ch=lu.ve(.12), zo=z, gr=k.gr); k.la.tri((x, y), u(a - w * .5, L_), u(a + w * .5, L_), c, ch=lu.ve(.12), zo=z, gr=k.gr); k.la.glow(x, y, 26, 26, mez(c, (1, 1, 1), .5), ch=lu.ve(.58), zo=z + 1, gr=k.gr); f = fase % per; ciclo(lu, per, [(f, 1346, rot_(g, cen, amp, per / 2, 1)), ((f + per / 2) % per, 1346, rot_(g, cen, -amp, per / 2, 1))])
def fiesta(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t0, t1 = Bt(136) + .02, Bt(160); Y0 = 270; CY = Y0 + 130; cam.y(t0 - .01, CY, 0); cam.z(t0 - .01, 1., 0); sh.velo(t0, .10, .34, (1, .52, .62), 1.)
    lu = Lugar(sh, cam, 'fiesta', t0, t1); lu.cy = CY; J = Juego(lu, M); r = lu.rnd; P = lambda b, w=101: X(b) + w; W = lambda q: (L.x(t1) - L.x(t0)) * q + 760; Q0 = .06; ti = lambda b: Bt(b)
    p = Plano(lu, Q0, -5, -990); sx = lambda q, b, x: x + (lu.cx(Bt(b)) - q.cm) * q.q; p.imagen('d_escena', 0, 0, z=-990, ancho=0, poco=.40, sale=None)
    k = p.tinta(-900); G4 = [L.group() for _ in range(4)]                       # losetas de la pista que se prenden con la musica
    U = lambda x, y: (x * 46 * 16 / (16 + y), 35 - 1.96 * 46 * 16 / (16 + y)); cc = (ROS, AMB, AZU, ROS, VER)
    for i in range(-9, 9):
        for j in range(5):
            if (i * 7 + j * 5) % 3 == 0: continue
            a, b = i * 1.9 + .06, (i + 1) * 1.9 - .06; y0, y1 = -3.44 + j * 1.4, -2.16 + j * 1.4; V = [U(a, y0), U(b, y0), U(b, y1), U(a, y1)]
            if max(abs(v[0]) for v in V) > 545: continue
            q = p.tinta(-900 + j, gr=[G4[(i + 2 * j) % 4]]); q.la.quad(*V, cc[(i * 3 + j) % 5], ch=lu.ve(.30), zo=-900, gr=q.gr)
    ciclo(lu, 2 * BEAT, [((i + d) * BEAT / 2, 1007, alf_(g, v, e)) for i, g in enumerate(G4) for d, v, e in ((0, 1, .03), (.4, .08, .38)) if (i + d) < 4])
    # pantalla gigante: tres dibujos que se turnan cada compas
    kp = lambda z, *g: p.tinta(z, gr=list(g)); VI = [L.group() for _ in range(3)]; S_ = 235
    EQ = [L.group() for _ in range(4)]; q = kp(-880, VI[0]); [q.la.rect(0, 95, S_, 100, (.055, .012, .040), zo=-880, gr=q.gr)]
    CE = [lu.punto(p.tinta(-880), 0, 46) for _ in EQ]
    for i in range(15): q = kp(-878, VI[0], EQ[i % 4]); h = 22 + 34 * abs(math.sin(i * 1.7 + .5)); x = (i - 7) * 15.4; q.la.rect(x, 46 + h / 2, 11, h, mez(ROS, AMB, i / 14), zo=-878, gr=q.gr); q.la.rect(x, 46 + h - 2, 11, 3, (1, .94, .82), zo=-877, gr=q.gr)
    ciclo(lu, BEAT, [(a, 2067, esc_(g, c, 1, (1.5, 1.25, 1.62, 1.35)[i], d, 1, inv)) for i, (g, c) in enumerate(zip(EQ, CE)) for a, d, inv in ((i * .03, .07, False), (i * .03 + .09, .30, True))])
    q = kp(-880, VI[1]); q.la.rect(0, 95, S_, 100, (.030, .016, .060), zo=-880, gr=q.gr); an = L.group(); ce = lu.punto(p.tinta(-880), 0, 95); q = kp(-878, VI[1], an); [q.la.disc(0, 95, 47 - i * 8, (ROS, (.12, .03, .10), AMB, (.12, .04, .04), (1, .90, .70), ROS)[i], zo=-879 + i, gr=q.gr) for i in range(6)]; ciclo(lu, BEAT, [(0, 2067, esc_(an, ce, 1.06, 1.06, .05, 0)), (.06, 2067, esc_(an, ce, 1.06, 1.06, .34, 1, True))]); q = kp(-874, VI[1]); [q.la.rect(sg * x, 95, 4, h, AZU, zo=-874, gr=q.gr) for sg in (-1, 1) for x, h in ((62, 60), (72, 84), (82, 46), (92, 70), (102, 30))]
    q = kp(-880, VI[2]); q.la.rect(0, 95, S_, 100, (.060, .022, .012), zo=-880, gr=q.gr); an = L.group(); q = kp(-878, VI[2], an); [q.la.tri((0, 95), tuple(np.array((0, 95.)) + 49 * np.array((math.cos(a), math.sin(a)))), tuple(np.array((0, 95.)) + 49 * np.array((math.cos(a + .26), math.sin(a + .26)))), (AMB, ROS)[i % 2], zo=-878, gr=q.gr) for i, a in enumerate(np.arange(0, 6.2, .5236))]; ce = lu.punto(p.tinta(-880), 0, 95); T.rot(t0 + .05, an, ce, 360, round(t1 - t0, 2)); q = kp(-874, VI[2]); q.la.disc(0, 95, 15, (.98, .92, .80), zo=-874, gr=q.gr); [q.la.disc(sg * 80, 95, 20 - i * 6, (AMB, (.10, .03, .03), ROS)[i], zo=-875 + i, gr=q.gr) for sg in (-1, 1) for i in range(3)]
    for i, b in enumerate(range(136, 160, 4)): [T.toggle(max(t0 + .01, ti(b)), VI[j], j == i % 3) for j in range(3)] if i else [T.toggle(.05, VI[j], j == 0) for j in range(3)]
    k = p.tinta(-870); [k.la.rect(0, 45.6 + i * 9.9, S_, .9, (.02, .01, .02), zo=-868, gr=k.gr, hd=i % 2 == 1) for i in range(11)]; k.la.glow(0, 95, 200, 110, (1, .40, .50), ch=lu.ve(.20), zo=-867, gr=k.gr)
    for sg in (-1, 1):                                                          # pantallas de los lados
        for j in range(8): q = kp(-880, G4[j % 4]); q.la.rect(sg * 181.7, 37 + j * 13.4, 52, 9, mez(ROS if sg < 0 else AMB, AZU, j / 9), zo=-880, gr=q.gr)
    # DJ
    Persona(lu, p.tinta(-860), 0, -1, 62, 'platica', per=2 * BEAT, seed=3, mujer=False, ropa=(.16, .15, .17), luz=(1.1, .8, .8)); k = p.tinta(-800); k.la.rect(0, 17, 131, 36, (.045, .040, .046), zo=-800, gr=k.gr); [q_.la.rect((i - 6) * 9.6, 17, 7, 24 - 3 * abs(i - 6), mez(ROS, AMB, abs(i - 6) / 6), zo=-798, gr=q_.gr) for i in range(13) for q_ in (kp(-798, G4[abs(i - 6) % 4]),)]; k.la.disc(-9.5, 56, 3, (.06, .06, .07), ry=4.4, zo=-790, gr=k.gr); k.la.disc(9.5, 56, 3, (.06, .06, .07), ry=4.4, zo=-790, gr=k.gr)
    # todos bailan, en dos filas
    FA = [(-352, 66, 'baila2'), (-226, 62, 'baila0'), (-168, 60, 'baila3'), (-104, 63, 'baila1'), (118, 61, 'baila4'), (172, 64, 'baila0'), (232, 60, 'baila2'), (292, 63, 'baila3')]
    for i, (x, h, a) in enumerate(FA): Persona(lu, p.tinta(-780 + i * 30), x, -32, h, a, seed=60 + i, fase=(i % 4) * BEAT / 2, luz=(.92, .66, .68) if x < 0 else (1., .74, .58)); k = p.tinta(-785); k.la.disc(x, -32, h * .30, (.03, .015, .03), ry=3, zo=-785, gr=k.gr)
    FB = [(-300, 82, 'baila3'), (-186, 80, 'baila4'), (-66, 84, 'baila2'), (150, 82, 'baila0'), (250, 80, 'baila1')]
    for i, (x, h, a) in enumerate(FB): Persona(lu, p.tinta(-520 + i * 30), x, -47, h, a, seed=80 + i, fase=((i * 3 + 1) % 4) * BEAT / 2, luz=(.98, .70, .72) if x < 0 else (1., .78, .62)); k = p.tinta(-525); k.la.disc(x, -47, h * .30, (.03, .015, .03), ry=3.6, zo=-525, gr=k.gr)
    # la salida: puerta que da a la noche
    k = p.tinta(-660); xd = 356; k.la.rect(xd, 12, 96, 152, (.050, .036, .040), zo=-660, gr=k.gr); k.la.rect(xd, 5, 76, 126, (.060, .085, .16), zo=-658, gr=k.gr); k.la.lin(xd, -20, 76, 76, (.85, .58, .34), zo=-657, gr=k.gr); [k.la.glow(xd + a, b, R, R, c, ch=lu.ve(.58), zo=-655, gr=k.gr) for a, b, R, c in ((-22, 26, 9, AMB), (12, 34, 7, (1, .9, .7)), (26, 14, 10, ROS), (-6, 8, 6, AZU))]; k.la.rect(xd, 78, 50, 13, (.03, .16, .08), zo=-640, gr=k.gr); [k.la.rect(xd - 15 + i * 6, 78, 3.4, 7, (.55, 1, .70), zo=-639, gr=k.gr) for i in range(6)]; k.la.glow(xd, 78, 50, 24, (.25, 1, .5), ch=lu.ve(.30), zo=-638, gr=k.gr); [k.la.rect(xd + sg * 41, 5, 7, 128, (.12, .085, .080), zo=-430, gr=k.gr) for sg in (-1, 1)]
    g, ce = L.group(), lu.punto(p.tinta(-655), xd + 38, 5); q = p.tinta(-650, gr=[g]); q.la.rect(xd, 5, 76, 126, (.26, .040, .050), zo=-650, gr=q.gr); q.la.rect(xd, 34, 52, 46, (.18, .028, .036), zo=-649, gr=q.gr); q.la.rect(xd, -26, 52, 46, (.18, .028, .036), zo=-649, gr=q.gr); q.la.rect(xd - 28, 2, 4, 16, (.80, .72, .60), zo=-648, gr=q.gr); T.scale(ti(156.4), g, ce, .10, 1., .55, 2, 2) if hasattr(T, 'scale') else None; q = p.tinta(-425, gr=[L.group()]); gl = q.gr[-1]; q.la.glow(xd, -8, 110, 100, (.80, .74, .80), ch=lu.ve(.42), zo=-425, gr=q.gr); T.alpha(.05, gl, 0, 0); T.alpha(ti(156.4), gl, 1, .6)
    # los dos
    HB, HG = 106, 100; YB = -57; xb, xg = 12, 68; Z = -350; NOV = dict(mujer=False, seed=5, ropa=(.20, .30, .44), pant=(.10, .10, .14), piel=(.80, .56, .42), pelo=(.10, .06, .045), falda=False); ELLA = dict(mujer=True, seed=9, ropa=(.82, .16, .22), piel=(.86, .63, .50), pelo=(.20, .09, .05), falda=True)
    def turno(a, b):
        g = L.group(); a > 136 and (T.toggle(.05, g, False), T.toggle(ti(a), g, True)); b < 160 and T.toggle(ti(b), g, False); return g
    def va(g, a, b, dx): T.move(ti(a), g, dx, 0, round(ti(b) - ti(a), 3))
    x0 = -262
    Actor(lu, p.tinta(Z), x0, YB, HB, 'mira', gr=[turno(136, 140)], brazos=(None, [(18, 104), (24, 122)]), vaso=True, **NOV); g = turno(140, 146.5); Actor(lu, p.tinta(Z), x0, YB, HB, 'camina', per=.95238, gr=[g], **NOV); va(g, 140, 146.5, xb - x0)
    Actor(lu, p.tinta(Z), xb, YB, HB, 'mira', per=.95238, gr=[turno(146.5, 150)], brazos=(None, [(12, 60), (22, 96)]), **NOV); Actor(lu, p.tinta(Z), xb, YB, HB, 'mira', gr=[turno(150, 152)], brazos=(None, [(56, 74), (57, 76)]), **NOV)
    Actor(lu, p.tinta(Z + 60), xg, YB, HG, 'baila2', gr=[turno(136, 145)], **ELLA); Actor(lu, p.tinta(Z + 60), xg, YB, HG, 'mira', dir=-1, per=.95238, gr=[turno(145, 150)], brazos=(None, [(6, 40), (14, 78)]), **ELLA); Actor(lu, p.tinta(Z + 60), xg, YB, HG, 'mira', dir=-1, gr=[turno(150, 152)], brazos=(None, [(56, 72), (57, 74)]), **ELLA)
    g = turno(152, 159); dx = xd - xg + 14; Actor(lu, p.tinta(Z), xb, YB, HB, 'jalado', per=.95238, gr=[g], brazos=(None, [(52, 62)] * 8), **NOV); Actor(lu, p.tinta(Z + 60), xg, YB, HG, 'jala', per=.95238, gr=[g], brazos=([(-54, -48)] * 8, None), **ELLA); va(g, 152, 159, dx); T.alpha(ti(158.2), g, 0, .36)
    k = p.tinta(Z - 5); q = p.tinta(Z - 6, gr=[turno(145, 152)]); q.la.glow(40, YB, 90, 16, (1, .84, .70), ch=lu.ve(.58), zo=Z - 6, gr=q.gr); q.la.tri((30, 176), (-34, YB - 6), (112, YB - 6), (1, .84, .72), ch=lu.ve(.20), zo=Z - 7, gr=q.gr)      # la luz los encuentra
    for i, (b, dx_) in enumerate(((147, -4), (148, 7), (149, -8), (150.5, 5))):  # corazoncitos que suben
        g, ce = L.group(), L.group(); x, y = 40 + dx_, 62; q = p.tinta(Z + 110, gr=[g]); c = (1, .30, .44); [q.la.disc(x + sg * 3.1, y + 2.4, 3.8, c, zo=Z + 110, gr=q.gr) for sg in (-1, 1)]; q.la.tri((x - 6.6, y + 1), (x + 6.6, y + 1), (x, y - 7.4), c, zo=Z + 110, gr=q.gr); q.la.disc(x - 3.6, y + 3.6, 1.1, (1, .80, .84), zo=Z + 111, gr=q.gr); T.alpha(.05, g, 0, 0); T.alpha(ti(b), g, 1, .15); T.move(ti(b), g, dx_ * 1.5, 38, 1.3, 2, 2); T.alpha(ti(b) + .8, g, 0, .5)
    # reflectores, bola de espejos y puntos de luz
    pr = Plano(lu, Q0, -3, -420); GA, GB = L.group(), L.group(); ciclo(lu, 2 * BEAT, [(0, 1007, alf_(GA, 1, .04)), (BEAT * .6, 1007, alf_(GA, .30, .4)), (BEAT, 1007, alf_(GB, 1, .04)), (BEAT * 1.6, 1007, alf_(GB, .30, .38))])
    [rayo_luz(lu, pr, -420, x, 172, (-14, 18, -20, 12, -10, 20, -16, 14)[i], 250, 7, (ROS, AMB, AZU, ROS, AMB, ROS, AZU, AMB)[i], [GA if i % 2 else GB], fase=i * .47, amp=(26, -30)[i % 2]) for i, x in enumerate(np.linspace(-430, 430, 8))]
    bx, by = 118, 120; k = p.tinta(-540); k.la.rect(bx, by + 40, 1.4, 60, (.3, .3, .32), zo=-541, gr=k.gr); k.la.disc(bx, by, 23, (.20, .18, .22), zo=-540, gr=k.gr); DS = [L.group() for _ in range(3)]
    for j in range(-4, 5):
        rr = 23 * math.cos(j * .34); n = max(3, int(rr / 2.9))
        for i in range(n): a = -1.35 + 2.7 * (i + .5) / n; x = bx + rr * math.sin(a); q = p.tinta(-538, gr=[DS[(i * 5 + j * 3) % 3]] if (i + j) % 2 else []); v = max(.12, .55 + .5 * math.cos(a + .6) * math.cos(j * .34 - .5) - .3 * r.random()); q.la.rect(x, by + 23 * math.sin(j * .34), 2.7 * rr * math.cos(a) / n * .92, 6.6 * math.cos(j * .34) + .8, mez(sc1((.72, .66, .74), v), (ROS, AMB, (1, 1, 1))[(i + j) % 3], .25), zo=-538, gr=q.gr)
    ciclo(lu, BEAT * 1.5, [(i * BEAT / 2 + d, 1007, alf_(g, v, .1)) for i, g in enumerate(DS) for d, v in ((0, 1), (.12, .25))]); k.la.glow(bx - 7, by + 8, 15, 13, (1, 1, 1), ch=lu.ve(.42), zo=-536, gr=k.gr)
    PT = [L.group() for _ in range(2)]
    for i in range(30): q = p.tinta(-545, gr=[PT[i % 2]]); q.la.disc(-560 + i * 41 + r.uniform(-12, 12), r.uniform(-20, 150), r.uniform(2, 3.6), (1, .92, .84), ry=2.1, ch=lu.ve(.42), zo=-545, gr=q.gr, hd=i % 3 == 0)
    [T.move(t0 + .05, g, d, 0, round(t1 - t0, 2)) for g, d in zip(PT, (260, -260))]
    # humo de pista y confeti en los golpes fuertes
    pk = Plano(lu, .16, -3, -400); k = pk.tinta(-400); [k.la.glow(x, r.uniform(-84, -62), 110, 17, (.62, .34, .44) if i % 2 else (.64, .44, .30), ch=lu.ve(.30), zo=-400, gr=k.gr, hd=i % 2 == 1) for i, x in enumerate(np.arange(-W(.16) / 2, W(.16) / 2, 84))]
    pc = Plano(lu, .1, 5, 20)
    for b in (136, 144, 152):
        for j in range(3): g = L.group(); q = pc.tinta(20, gr=[g]); x0_ = (lu.cx(max(t0, ti(b))) - pc.cm) * pc.q; T.toggle(.05, g, False); T.toggle(max(t0 + .01, ti(b)), g, True); [q.la.rect(x0_ + r.uniform(-350, 350), 172 + r.uniform(0, 130), r.uniform(2, 3.6), r.uniform(3.4, 6), r.choice((ROS, AMB, AZU, (1, .95, .85), VER)), rot=r.uniform(0, 90), zo=20, gr=q.gr, hd=i % 2 == 1) for i in range(12)]; T.move(max(t0 + .03, ti(b) + .02), g, (-40, 30, 10)[j], -480, 2.4 + j * .5, 0, 1); T.toggle(ti(b) + 3.7, g, False)
    # publico de espaldas con las manos arriba (siluetas con filo de luz)
    pf = Plano(lu, .30, -1, -200); GF = [L.group() for _ in range(4)]; x = -W(.3) / 2; i = 0
    while x < W(.3) / 2:
        q = pf.tinta(-200 + (i % 2) * 20, gr=[GF[i % 4]]); h = r.uniform(-6, 8); y = -92 + h; c = ((.050, .024, .040), (.060, .032, .030), (.040, .026, .050))[i % 3]; cl = (ROS, AMB, AZU, AMB)[(i * 5) % 4]; R = r.uniform(10, 12)
        q.la.disc(x, y, R * 1.08, mez(c, cl, .60), ry=R * 1.26, zo=q.z, gr=q.gr); q.la.disc(x + .6, y - 1.6, R, c, ry=R * 1.18, zo=q.z + 1, gr=q.gr); q.la.disc(x, y - 27, R * 2.15, mez(c, cl, .42), ry=17, zo=q.z, gr=q.gr); q.la.disc(x, y - 29, R * 2.1, c, ry=17, zo=q.z + 1, gr=q.gr); q.la.rect(x, y - 44, R * 4.1, 30, c, zo=q.z + 1, gr=q.gr)
        for sg in {0: (-1, 1), 1: (), 2: (1,)}[i % 3]:                          # brazos en alto: codo doblado, mano con dedos, algun celular
            o = (x + sg * R * 1.7, y - 21); e = (x + sg * R * 2.25, y + r.uniform(-4, 4)); d = (x + sg * R * r.uniform(1.35, 1.9), y + r.uniform(25, 34)); hueso(q, o, e, 7.6, 5.4, c); hueso(q, e, d, 5.4, 3.6, c); z_ = q.z + 2; q.la.disc(d[0], d[1] + 2.4, 2.6, c, ry=3.4, zo=z_, gr=q.gr); q.la.line(e[0] + sg * 2.6, e[1], d[0] + sg * 1.7, d[1], .9, mez(c, cl, .6), zo=z_, gr=q.gr, hd=True)
            if (i + sg) % 4 == 1: q.la.rect(d[0], d[1] + 9, 9.4, 15, (.03, .03, .04), rot=sg * 8, zo=z_ + 1, gr=q.gr); q.la.rect(d[0], d[1] + 9, 7.6, 12.6, (.72, .40, .50), rot=sg * 8, zo=z_ + 2, gr=q.gr); q.la.rect(d[0], d[1] + 11, 5.4, 4, (1, .78, .50), rot=sg * 8, zo=z_ + 3, gr=q.gr)
            else: [q.la.line(d[0], d[1] + 3, d[0] + a_, d[1] + 9.4 - abs(a_) * .5, 1.35, c, zo=z_, gr=q.gr) for a_ in (-3, -1, 1.2, 3.4)]
        x += r.uniform(38, 50); i += 1
    for i, g in enumerate(GF): f = i % 2 * BEAT; d = BEAT / 2; ciclo(lu, 2 * BEAT, [(f, 901, mov_(g, 2 if i > 1 else -2, 8, d * .8, 2)), (f + d, 901, mov_(g, -2 if i > 1 else 2, -8, d * .8, 3))])
    # columnas, mesitas y bocinas que pasan mas cerca
    pm = Plano(lu, .46, -1, -120); H = piezas('d_col')[2]; hh = H['h'] / H['px'] * 1.28; ww = H['w'] / H['px'] * 1.28; t_ = lambda c, _: sc1(c, .72); cz = lambda P: cajas(P)[2]; en = lambda b: 40 + (lu.cx(Bt(b)) - pm.cm) * .40
    for b in (130.2, 139.4, 148.6, 157.8): pm.imagen('d_col', en(b) + ww * .5 - 53 * 1.28 / H['px'], -172 + hh / 2, z=-120, ancho=0, poco=.4, e=1.28, tono=t_, sel=lambda P: cz(P) < 130)
    for b in (143.9, 161.6): pm.imagen('d_col', en(b), -128 + hh / 2, z=-120, ancho=0, poco=.4, e=1.28, tono=t_, sel=lambda P: cz(P) > 130)
    # suelo y bloques
    x = X(136) - 420; i = 0
    while x < X(160) + 420: J.cosa('d_piso', x + 180, Y0, -420 + (i % 2) * 20, poco=.4); x += 360; i += 1
    J.solido(X(136) - 400, X(160) + 500, Y0 - 60, Y0); GL = [L.group(), L.group()]; ciclo(lu, 2 * BEAT, [(0, 1007, alf_(GL[0], 1, .03)), (.12, 1007, alf_(GL[0], .35, .36)), (BEAT, 1007, alf_(GL[1], 1, .03)), (BEAT + .12, 1007, alf_(GL[1], .35, .36))])
    for i, a in enumerate(np.arange(X(136) - 350, X(160) + 420, 90)): q = J.p.tinta(-300, gr=[GL[i % 2]]); q.la.rect(a, Y0 - 8, 74, 5, (ROS, AMB)[i // 2 % 2], zo=-300, gr=q.gr); q.la.glow(a, Y0 - 8, 56, 12, (ROS, AMB)[i // 2 % 2], ch=lu.ve(.42), zo=-299, gr=q.gr, hd=True)
    def filo(x0, x1, y, i):
        c = (ROS, AMB)[i % 2]; q = J.p.tinta(-226, gr=[GL[i % 2]]); q.la.rect((x0 + x1) / 2, y - 1.4, x1 - x0, 2.8, mez(c, (1, 1, 1), .35), zo=-226, gr=q.gr); q.la.glow((x0 + x1) / 2, y - 1, (x1 - x0) * .56, 9, c, ch=lu.ve(.42), zo=-225, gr=q.gr)
    nb = [0]
    def bloque(x0, x1, h, tipo=None):
        nb[0] += 1; J.solido(x0, x1, Y0 + h - 30 if h > 60 else Y0, Y0 + h); w = x1 - x0; n, a = {30: ('d_subs', 92), 60: ('d_case2', 61), 90: ('d_mesa', 92)}[h] if not tipo else tipo; m = max(1, round(w / a)); l = w / m
        for j in range(m): J.cosa(n, x0 + (j + .5) * l, Y0 + (h - 30 if h == 90 else 0), -260 + j * 3, e=1.)
        if n == 'd_mesa':                                                       # la pata llega hasta el piso
            k = J.p.tinta(-264)
            for j in range(m): a = x0 + (j + .5) * l; k.la.rect(a, Y0 + 32, 6, 62, (.150, .110, .125), zo=-264, gr=k.gr); k.la.rect(a - 1.6, Y0 + 32, 1.5, 62, (.52, .40, .44), zo=-263, gr=k.gr); k.la.disc(a, Y0 + 3, 21, (.120, .088, .100), ry=3.6, zo=-264, gr=k.gr); k.la.disc(a, Y0 + 4.4, 18, (.34, .25, .28), ry=2., zo=-263, gr=k.gr)
        filo(x0, x1, Y0 + h, nb[0])
    def copa(x, y=Y0, n=3):
        """botellas rotas: fondo con la orilla dentada y picos de vidrio."""
        w = 24 if n == 3 else 16; J.mortal(x - w, x + w, y, y + 17); k = J.p.tinta(-230); q_ = random.Random(int(x)); k.la.disc(x, y + 1.2, w * 1.15, (.16, .10, .13), ry=2.4, zo=-231, gr=k.gr)
        for j in range(n - 1):
            a = x + (j - (n - 2) / 2) * 21; c, l = ((.12, .40, .26), (.40, .90, .62)) if (j + int(x)) % 2 else ((.42, .20, .06), (.98, .62, .26)); h = q_.uniform(9, 12); k.la.rect(a, y + h / 2, 11, h, c, zo=-228, gr=k.gr); [k.la.tri((a + u, y + h - .2), (a + u + 3.7, y + h - .2), (a + u + d, y + h + v), c, zo=-228, gr=k.gr) for u, d, v in ((-5.5, .6, 12), (-1.8, 2.4, 6), (1.8, 3.2, 10))]; k.la.rect(a - 3.6, y + h / 2 + 1, 1.5, h - 1, l, zo=-226, gr=k.gr); k.la.line(a - 5.5, y + h, a - 4.9, y + h + 12, .9, l, zo=-226, gr=k.gr); k.la.line(a + 5.5, y + h, a + 5., y + h + 10, .8, l, zo=-226, gr=k.gr, hd=True); k.la.rect(a + 1.5, y + h * .45, 6.4, 5.2, (.86, .80, .68), zo=-227, gr=k.gr)
        for j in range(n + 2): a = x - w + 5 + j * (2 * w - 10) / (n + 1); h = q_.uniform(9, 17) * (1 if j % 2 else .7); d = q_.uniform(-4, 4); k.la.tri((a - 3.2, y), (a + 3.2, y), (a + d, y + h), (.50, .66, .74), zo=-225, gr=k.gr); k.la.tri((a, y), (a + 3.2, y), (a + d, y + h), (.86, .95, 1), zo=-224, gr=k.gr)
        g = L.group(); q = k.sub(gr=[g]); q.la.glow(x - 6, y + 17, 8, 8, (1, 1, 1), ch=lu.ve(.58), zo=-223, gr=q.gr); ciclo(lu, 2 * BEAT, [(0, 1007, alf_(g, 1, .05)), (.1, 1007, alf_(g, .1, .3))])
    def fuego(x, y=Y0): J.mortal(x - 9, x + 9, y, y + 40); J.cosa('d_lanza', x, y, -232); llama(lu, J.p.tinta(-228), x, y + 9, 46, 15, 2, int(x) % 9)
    def laser(x0, x1, y, c=ROS, i=0):
        """rayo laser acostado entre dos cajitas: solo mata si saltas a destiempo."""
        J.mortal(x0, x1, y - 2, y + 2); k = J.p.tinta(-231); k.la.rect((x0 + x1) / 2, y, x1 - x0, 1.8, (1, .90, .92), zo=-229, gr=k.gr); g = L.group(); q = k.sub(gr=[g]); q.la.rect((x0 + x1) / 2, y, x1 - x0, 5, c, ch=lu.ve(.58), zo=-230, gr=q.gr); q.la.glow((x0 + x1) / 2, y, (x1 - x0) * .55, 11, c, ch=lu.ve(.42), zo=-230, gr=q.gr); ciclo(lu, BEAT / 2, [(0, 1007, alf_(g, 1, .03)), (.06, 1007, alf_(g, .45, .16))])
        for a in (x0, x1): k.la.rect(a, y, 12, 14, (.10, .09, .10), zo=-228, gr=k.gr); k.la.rect(a, y + 5.6, 12, 2.4, (.55, .50, .50), zo=-227, gr=k.gr); k.la.disc(a, y, 3.4, c, zo=-227, gr=k.gr); k.la.rect(a, y + 90, 1.6, 166, (.20, .18, .19), zo=-233, gr=k.gr)
    copa(P(137)); c = llega(L, 138, 30); bloque(c - 42, X(139) + 8, 30); copa(c - 74, n=2); c = llega(L, 139, 30); bloque(c - 42, X(140) + 8, 60); o, c = doble(L, 140, 140.5, 0); J.orbe(o[0], Y0 + 75 + o[1]); [fuego(a) for a in np.arange(X(140) + 62, c - 66, 62)]; bloque(c - 42, X(142) + 8, 60); copa(P(141), Y0 + 60, 2)
    c = llega(L, 142, -30); bloque(c - 40, X(143) + 8, 30); copa(c - 78, n=2); o, c2 = doble(L, 143, 143.5, -30, '141'); J.orbe(o[0], Y0 + 45 + o[1], '141'); [copa(a) for a in np.arange(X(143) + 58, c2 - 70, 56)]; laser(X(144) + 90, X(145) - 60, Y0 + 62, AZU)
    fuego(P(145)); copa(P(146)); xp = X(147); J.pad(xp, Y0 + 2); k = J.p.tinta(-230); k.la.disc(xp, Y0 + 3, 17, (1, .80, .30), ry=4.5, zo=-230, gr=k.gr); k.la.rect(xp, Y0 + 1, 40, 3, (.20, .17, .18), zo=-229, gr=k.gr); halo(lu, k, xp, Y0 + 9, 34, 22, AMB, .58)
    c = llega(L, 147, 90, 864.); bloque(c - 44, X(149) + 8, 90); [fuego(a) for a in np.arange(X(147) + 74, c + 30, 60)]; c = llega(L, 149, -30); bloque(c - 40, X(150) + 8, 60); o, c = doble(L, 150, 150.5, 0, '36'); J.orbe(o[0], Y0 + 75 + o[1]); [copa(a) for a in np.arange(X(150) + 58, c - 66, 56)]; bloque(c - 42, X(152) + 8, 60); fuego(P(151) - 3, Y0 + 60)
    c = llega(L, 152, -60); copa(c - 92, n=2); laser(c + 20, X(154) - 50, Y0 + 60, ROS); fuego(X(154) + 66); o, c = doble(L, 154, 154.5, 30); J.orbe(o[0], Y0 + 15 + o[1]); [copa(a) for a in np.arange(X(154) + 124, c - 66, 56)]; bloque(c - 42, X(156) + 8, 30); c = llega(L, 156, 30); bloque(c - 42, X(157) + 8, 60); c = llega(L, 157, -60); copa(c - 100); fuego(P(158)); copa(P(159))
    k = J.p.tinta(-240); xs = X(160) + 30; k.la.rect(xs, Y0 + 62, 92, 126, (.06, .04, .045), zo=-241, gr=k.gr); k.la.rect(xs, Y0 + 58, 72, 116, (.10, .13, .20), zo=-240, gr=k.gr); k.la.lin(xs, Y0 + 34, 72, 68, (.85, .60, .38), zo=-239, gr=k.gr)
    return lu, J
