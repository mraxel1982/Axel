"""Escena 2 (15.2-30.5 s): persecucion por la avenida. Primer plano: vamos detras de los dos coches; segundo: carretera elevada vista de lado."""
from ciudad import *
A0, A1, A2 = 32 * BEAT, 48 * BEAT, 64 * BEAT
def s2a(sh):
    L, T = sh.L, sh.T; rnd = random.Random(12); lz = Luces(L); V = Via(sh, A0, A1, BEAT, vp=(0, 6)); base = V.la.sub(ch=L.channel(red(1))); k = Ink(base, -990); P = V.P
    cielo(k, rnd, 6); cl = L.channel(red(1)); vinilo(sh, k, 0, 74, 66, A0, A1, cl)
    # ciudad del fondo, al final de la avenida
    x = -150
    while x < 150: w = rnd.uniform(9, 20); h = rnd.uniform(10, 30) * (1.5 if abs(x) > 60 else .8); k.rect(x + w / 2, 6 + h / 2, w + .6, h, mix(K1, NAVY, rnd.random())); [k.rect(x + w * rnd.uniform(.2, .8), 6 + h * rnd.uniform(.2, .9), 1.3, 1.1, sc(AZC, .9), ch=rnd.choice(lz.w)) for _ in range(2)]; x += w
    # zocalo de tiendas, aceras y calzada: lineas que van al punto de fuga
    k.lim = (440, 220); k.z = -590; v = (0, 6); z0 = .19; zb = .06
    for s in (-1, 1):
        k.tri(P(s * 12, 7, z0), v, P(s * 12, 0, z0), (.007, .016, .062), soft=1, zo=-589); k.tri(P(s * 12, 4.1, z0), v, P(s * 12, .5, z0), (.010, .030, .125), soft=1, zo=-588); k.tri(P(s * 12, 7.2, z0), v, P(s * 12, 6.95, z0), sc(AZC, .62), soft=1, zo=-587); k.tri(P(s * 12, 4.45, z0), v, P(s * 12, 4.25, z0), sc(BLC, .7), soft=1, zo=-587, ch=lz.sg)
        k.tri(P(s * 7.9, 0, zb), v, P(s * 14, 0, zb), (.016, .036, .130), soft=1, zo=-556); k.tri(P(s * 7.85, 0, zb), v, P(s * 8.15, 0, zb), sc(AZC, .62), soft=1, zo=-548)
    k.tri(P(-8, 0, zb), v, P(8, 0, zb), (.009, .020, .078), soft=1, zo=-555); k.tri(P(-2.6, 0, zb), v, P(2.6, 0, zb), (.013, .032, .130), soft=1, zo=-554); k.tri(P(-1.1, 0, zb), v, P(1.1, 0, zb), (.018, .050, .20), soft=1, zo=-554)
    # modulos
    N = V.span()[-1]; ic = ['cor', 'bar', 'disc', 'tri', 'bar']
    for n in V.span():
        g = V.group(n); m = k.sub(gr=g)
        for s in (-1, 1):
            if rnd.random() < .86: torre(m, V, s, rnd.uniform(13.2, 16), rnd.uniform(9, 20), rnd.choice([16, 22, 30, 38, 52, 64]) * rnd.uniform(.9, 1.1), rnd, lz, z=-900 + (N - n) * 13)
            m.z = -585
            for q0, q1 in ((1.0, 1.15), (1.26, 1.52)):                                         # escaparates: cada uno con su luz, su montante y alguien delante
                y1 = rnd.choice([3.7, 3.7, 3.0]); c = sc(rnd.choice([BLC, BLC, AZC, AZC, CYC, PKC]), rnd.uniform(.35, .85)); m.quad(P(s * 12, .5, q0), P(s * 12, y1, q0), P(s * 12, y1, q1), P(s * 12, .5, q1), c, ch=rnd.choice(lz.w), zo=-584); qm = q0 + (q1 - q0) * rnd.uniform(.35, .65); m.quad(P(s * 12, .5, qm), P(s * 12, y1, qm), P(s * 12, y1, qm + .02), P(s * 12, .5, qm + .02), K1, zo=-583)
                if rnd.random() < .4: m.quad(P(s * 12, 5.2, q0), P(s * 12, 6.4, q0), P(s * 12, 6.4, q0 + .07), P(s * 12, 5.2, q0 + .07), sc(AZC, rnd.uniform(.4, .9)), ch=rnd.choice(lz.w), zo=-583)
            if (n + (s > 0)) % 2 == 0: m.z = -500 + (N - n) * 9; letrero(m, V, s, rnd.uniform(5.5, 9), 1.5, rnd.choice([1.5, 3.4]), rnd.choice([PKC, AZC, CYC, AZC]), lz, ic[n % 5])
            m.z = -500 + (N - n) * 9 + 4; farola(m, V, s, lz)
        m.z = -545; rayas(m, V, (-4, 0, 4))
        if n % 8 == 6:                                             # portico con flechas
            m.z = -500 + (N - n) * 9 + 1; u = V.n(1); a, b = P(-10, 7.6), P(10, 7.6); m.rect(0, a[1], b[0] - a[0], u * .35, STEEL); [m.rect(P(q, 0)[0], (P(0, 0)[1] + a[1]) / 2, u * .4, a[1] - P(0, 0)[1], STEEL) for q in (-10, 10)]
            for q in (-4.2, 3.6): c = P(q, 8.4); m.rect(c[0], c[1], u * 6.2, u * 2.5, sc(ICEC, .8), ch=lz.sg); m.rect(c[0], c[1], u * 5.9, u * 2.2, (.02, .09, .46)); [m.path([(c[0] + u * (e - .5), c[1] - u * .1), (c[0] + u * e, c[1] + u * .5), (c[0] + u * (e + .5), c[1] - u * .1)], u * .24, ICEC) for e in (-1.8, 0, 1.8)]; m.rect(c[0], c[1] - u * .6, u * 4.4, u * .22, ICEC)
        elif n % 4 == 1: m.z = -500 + (N - n) * 9 + 1; u = V.n(1); a, b = P(-12, 11), P(12, 10.2); m.line(*a, *b, u * .10, (.012, .026, .09)); [m.disc(a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e - u * .5, u * .42, sc(c, .9), ch=lz.sg) for e, c in ((.25, PKC), (.5, ICEC), (.75, AZC))]
    # los coches
    gc, sws = [], []
    for nm, skin, zz, x0, pal in (('tras2', 'rosa', -250, 84, 0), ('tras1', 'azul', -170, -89, 0)):
        g = L.group(); gc.append(g); c = k.sub(gr=g); c.z = zz; y = P(0, 0, (9.6 if nm == 'tras2' else 7.4) / 24)[1]; w = 27 if nm == 'tras2' else 36
        c.disc(x0, y + 1.5, w * 1.12, K0, ry=5); c.lin((x0 - w * .95, y + 1), (x0 + w * .95, y + 1), (x0 - w * .8, y - 30), (.34, .03, .12), ch=lz.tl); lg = [L.group() for _ in range(5)]
        c.dib(nm, col=dict(chapa=skin, **{f'luz{i}': (.80, .90, 1) for i in range(5)}), ch=dict(piloto=lz.tl), gr={f'luz{i}': lg[i] for i in range(5)}); [T.alpha(A0 - .06, q, 0) for q in lg]
        sw = sh.L.group(); sws.append(sw)
        for i in range(5): sh.spawned(sw, 1007, dly=round(i * .055, 3), k51=lg[i], k35=.85, k10=0); sh.spawned(sw, 1007, dly=round(i * .055 + .06, 3), k51=lg[i], k35=0, k10=.06)
        for q in range(16): sh.fire(A0 + (q + (.25 if nm == 'tras1' else .75)) * BEAT, sw)
    # oscurece los bordes para que el juego se lea
    f = Ink(base.sub(zl=-5), -20); f.lin((-430, -210), (430, -210), (-430, -90), K0)
    # ritmo
    k1 = sh.macro([('pulse', lz.w[0], 1.8, .04, .36), ('pulse', lz.lp, 1.35, .03, .30), ('pulse', lz.rf, 1.6, .03, .34), stage(47, 1.2), stage(61, 1.2)]); k2 = sh.macro([('pulse', lz.w[2], 1.8, .04, .36), ('pulse', lz.lp, 1.35, .03, .30), ('pulse', lz.rf, 1.6, .03, .34), stage(47, 1.15), stage(61, 1.15)]); cp = sh.macro([('pulse', lz.tl, 1.9, .06, .30), ('pulse', lz.sg, 1.8, .05, .34), ('pulse', cl, 1.6, .04, .3)]); ht = sh.macro([('pulse', lz.w[1], 1.6, .02, .16)])
    for b in range(8, 12):
        for i, q in enumerate(kick(b)): sh.fire(tq(b, q), k1 if i % 2 == 0 else k2)
        for q in clap(b): sh.fire(tq(b, q), cp)
        for q in hat(b): sh.fire(tq(b, q), ht)
        # los coches botan con el bombo y se adelantan por turnos
        for i in range(4): t = tq(b, i * 4); g = gc[i % 2]; T.move(t, g, 0, 1.6, .07, 3, 2); T.move(t + .07, g, 0, -1.6, .20, 1, 2)
    T.move(A0 + .1, gc[0], -30, 0, 3.6, 1, 2); T.move(A0 + .3, gc[1], 26, 0, 3.4, 1, 2); T.move(A0 + 3.9, gc[0], 44, 0, 3.4, 1, 2); T.move(A0 + 4.0, gc[1], -20, 0, 3.3, 1, 2)
    sh.rec['avenida'] = dict(V=V, sw=sws, k=k1, k2=k2, cp=cp, ht=ht)
    return V
def s2b(sh):
    """carretera elevada: los dos coches de lado, la ciudad en cuatro velocidades, tren, vallas animadas y lluvia."""
    L, T = sh.L, sh.T; rnd = random.Random(26); lz = Luces(L); t0, t1 = A1, A2; D = (t1 - t0) * 387.42; c0 = L.channel(red(1)); base, gb = plano(sh, t0, t1, ch=c0); k = Ink(base, -990); hz = -30
    k.rect(0, 0, 900, 460, (.004, .008, .030)); k.lin((-450, hz - 10), (450, hz - 10), (-450, hz + 170), (.030, .080, .44)); k.lin((-450, hz - 10), (450, hz - 10), (-450, hz + 60), (.05, .19, .80)); k.disc(150, 74, 47, (.10, .28, .92)); k.disc(150, 74, 45.4, (.62, .80, 1)); [k.disc(150 + a, 74 + b, r, (.42, .62, .98)) for a, b, r in ((-14, 12, 9), (10, -16, 12), (19, 14, 6), (-20, -12, 5))]
    # nubes de tormenta que se deslizan por delante de la luna
    la, g = plano(sh, t0, t1, .955, ch=c0); q = Ink(la, -985); x = -430; i = 0
    while x < 430 + D * .045: w = rnd.uniform(90, 150); nube(q, x, rnd.choice([58, 104, 128, 86]), w, w * .20, (.016, .040, .17), (.07, .20, .74), rnd); x += w * 1.15
    la, g = plano(sh, t0, t1, .93, ch=c0); q = Ink(la, -900); x = -430
    while x < 430 + D * .07: w = rnd.uniform(18, 44); edificio(q, x + w / 2, hz - 20, w + 1, rnd.uniform(34, 100), rnd, lz, 0, mix((.010, .026, .11), (.014, .036, .15), rnd.random()), .8); x += w
    la, g = plano(sh, t0, t1, .80, ch=c0); q = Ink(la, -800); x = -430; bb = 0
    while x < 430 + D * .20:
        w = rnd.uniform(44, 78); edificio(q, x + w / 2, hz - 24, w, rnd.uniform(38, 118), rnd, lz, 2); x += w + rnd.choice([2, 6, 26])
    # vallas de azotea: MIZ y ecualizador que baila
    la, g = plano(sh, t0, t1, .70, ch=c0); q = Ink(la, -700); eq = [L.group() for _ in range(3)]; ce = L.group()
    for i, x in enumerate((-250, 10, 300, 560, 860, 1160)):
        if x > 460 + D * .30: break
        y = 64 if i % 3 == 1 else 58 + 12 * (i % 2); [q.rect(x + s * 24, y - 48, 3, 70, (.010, .022, .080)) for s in (-1, 1)]; q.rect(x, y, 86, 40, sc(AZC, .85), ch=lz.sg); q.rect(x, y, 82, 36, (.006, .014, .060))
        if i % 3 == 0: texto(q, 'MIZ', x, y, 20, PKC, ch=lz.sg)
        elif i % 3 == 1:
            if i == 1: o = q.la.put(GLOWS, x, y - 14, .05, .05, (0, 0, 0), gr=ce); o['135'] = '1'                 # un solo punto de apoyo: todos los ecualizadores estan a la misma altura
            for j in range(8): h = rnd.uniform(6, 13); q.rect(x - 32 + j * 9.1, y - 14 + h / 2, 6, h, mix(AZC, ICEC, j / 9), gr=eq[j % 3], ch=lz.sg)
        else: q.z += 1; q._c(q.la.put(3623, x - 22, y, .9, .9, None, **q._kw(dict(ch=lz.tl, zo=q.z))), PKC); [q.rect(x + 14, y + 9 - 9 * j, 40 - 9 * j, 4, ICEC, ch=lz.sg) for j in range(3)]
    # tren elevado que cruza en sentido contrario
    k.z = -640; k.rect(0, 22, 900, 5, (.012, .030, .115)); k.rect(0, 25, 900, 1.2, sc(AZC, .6)); gt = L.group(); q = k.sub(gr=gt)
    for i in range(5):
        x = 470 + i * 104; q.box(x, 25, x + 100, 48, (.020, .055, .22)); q.rect(x + 50, 28.6, 100, 1.6, PKC, ch=lz.tl); q.rect(x + 50, 47, 100, 1.4, sc(ICEC, .7)); [q.rect(x + 13 + j * 18.6, 38.5, 13, 8, sc(ICEC, .95 if (i + j) % 3 else .6), ch=lz.w[j % 3]) for j in range(5)]
    q.tri((470, 25), (470, 48), (446, 25), (.020, .055, .22)); q.rect(464, 32, 8, 2.6, ICEC)
    # ciudad baja, por debajo de la autopista
    k.z = -636; k.rect(0, -130, 900, 200, (.006, .014, .055)); la, g = plano(sh, t0, t1, .45, ch=c0); q = Ink(la, -630); x = -430
    while x < 430 + D * .55: w = rnd.uniform(56, 96); edificio(q, x + w / 2, -190, w, rnd.uniform(74, 118), rnd, lz, 1, (.012, .030, .115), .75); x += w + rnd.choice([8, 14, 34])
    # tablero de la autopista
    la, g = plano(sh, t0, t1, 0, ch=c0); q = Ink(la, -590); x = -400
    while x < 400 + D: q.box(x - 13, -210, x + 13, -60, (.008, .018, .070)); q.rect(x - 11.5, -135, 2.4, 150, sc(BLC, .85)); q.poly([(x - 13, -84), (x - 34, -62), (x + 34, -62), (x + 13, -84)], (.008, .018, .070)); x += 260
    k.z = -560; k.rect(0, -21, 900, 3.4, (.040, .110, .42)); k.rect(0, -36, 900, 32, (.014, .030, .110)); k.rect(0, -44, 900, 12, (.020, .044, .155)); k.rect(0, -60, 900, 17, (.016, .036, .140)); k.rect(0, -51.6, 900, 2.2, sc(AZC, 1)); k.rect(0, -68, 900, 1.6, sc(BLC, .9)); q = Ink(la, -545); x = -400
    while x < 400 + D: q.rect(x, -15.5, 2.6, 13, (.040, .110, .42)); q.rect(x + 21, -40, 32, 1.8, sc(ICEC, .62)); q.rect(x + 40, -60, 2, 15, K1); q.rect(x + 12, -61, 9, 3, sc(AZC, .7), ch=lz.lp); x += 84
    la2, g = plano(sh, t0, t1, -.25, ch=c0); q = Ink(la2, -520); x = -380
    while x < 420 + D * 1.25:                                       # farolas de la mediana, por detras de los coches
        q.rect(x, 32, 3.2, 106, sc(STEEL, .85)); q.line(x, 84, x + 32, 90, 2.2, sc(STEEL, 1)); q.glow(x + 35, 87, 24, 19, sc(mix(ICEC, AZC, .5), .62), ch=lz.lp); q.rect(x + 35, 88, 19, 3.4, ICEC, ch=lz.lp); q.lin((x + 29, 86), (x + 41, 86), (x + 10, -32), sc(AZC, .22), ch=lz.lp); x += 262
    C1, C2 = (74, -48, 1.12), (-92, -36, .96); k.z = -470; g2 = coche_lado(sh, k, 'lado', *C2, 'rosa', t0, t1, lz); k.z = -390; g1 = coche_lado(sh, k, 'lado', *C1, 'azul', t0, t1, lz)
    for g, (x, y, s) in ((g1, C1), (g2, C2)): q = k.sub(gr=g); q.z = -330; q.lin((x + 82 * s, y + 21 * s), (x + 82 * s, y + 29 * s), (x + 210 * s, y + 4 * s), sc(AZC, .46), ch=lz.hl)      # haz de los faros
    lp = L.channel(red(1)); k.z = -300; lluvia(sh, k, rnd, 34, t0, t1, lp)
    f = Ink(base, -20); f.lin((-450, -200), (450, -200), (-450, -60), K0)
    # ritmo
    k1 = sh.macro([('pulse', lz.w[0], 1.8, .04, .36), ('pulse', lz.lp, 1.3, .03, .30), stage(47, 1.2), stage(61, 1.2)]); k2 = sh.macro([('pulse', lz.w[2], 1.8, .04, .36), ('pulse', lz.lp, 1.3, .03, .30), stage(47, 1.15), stage(61, 1.15)]); cp = sh.macro([('pulse', lz.tl, 1.9, .06, .30), ('pulse', lz.sg, 1.7, .05, .34), ('pulse', lz.hl, 1.5, .04, .3)]); ht = sh.macro([('pulse', lz.w[1], 1.6, .02, .16)])
    for b in range(12, 16):
        for i, q in enumerate(kick(b)): sh.fire(tq(b, q), k1 if i % 2 == 0 else k2)
        for q in clap(b): sh.fire(tq(b, q), cp)
        for q in hat(b): sh.fire(tq(b, q), ht)
        for i in range(4):
            t = tq(b, i * 4); g = (g1, g2)[i % 2]; T.move(t, g, 0, 1.7, .07, 3, 2); T.move(t + .07, g, 0, -1.7, .20, 1, 2); e = eq[i % 3]; T.scale(t, e, ce, 1, 2.1, .06, 3, 2); T.scale(t + .06, e, ce, 1, 2.1, .30, 1, 2, div=True)
    T.move(t0 + .1, g1, -110, 0, 3.5, 1, 2); T.move(t0 + .1, g2, 170, 0, 3.6, 1, 2); T.move(t0 + 3.8, g1, 130, 0, 3.6, 1, 2); T.move(t0 + 3.9, g2, -150, 0, 3.5, 1, 2); T.move(tq(13, 8), gt, -1500, 0, 2.6)
def s2(sh):
    L = sh.L; xm = L.x(A1); L.strip([794, 795], keep=lambda o: 815 in groups(o) and f(o, 2) > xm + 260); V = s2a(sh); s2b(sh); print('S2A triggers de avance', V.ntr)
