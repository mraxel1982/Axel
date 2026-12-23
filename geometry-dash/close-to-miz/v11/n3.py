"""Escena 3 (30.5-45.7 s): el concierto. Se queda el jefe radiocasete de la v9; nuevos: publico que salta, pantallas con la carrera y, en la segunda mitad,
la pantalla gigante con la carretera de luz que avanza."""
from ciudad import *
C0, C1, C2 = tq(16), tq(20), tq(24)
def pantalla(sh, la, t0, t1, lz):
    """pantalla lateral: por turnos el coche corriendo, el corazon que late y el ecualizador."""
    L, T = sh.L, sh.T; k = Ink(la, 5); X, Y, W, H = -236, 44, 196, 104; k.rect(X, Y, W + 12, H + 12, (.016, .040, .150)); k.rect(X, Y, W + 4, H + 4, sc(AZC, .9), ch=lz.lp); k.rect(X, Y, W, H, (.004, .010, .045)); [k.line(X + s * (W / 2 - 14), Y + H / 2 + 6, X + s * (W / 2 - 26), Y + H / 2 + 60, 2.2, sc(STEEL, .9)) for s in (-1, 1)]
    A, B, C = (L.group() for _ in range(3)); z = k.z
    # A: el coche de lado con la ciudad corriendo
    q = k.sub(gr=A, z=z); q.lin((X - W / 2, Y - 22), (X + W / 2, Y - 22), (X - W / 2, Y + 34), (.03, .11, .56)); q.disc(X + 48, Y + 22, 19, (1, .20, .46)); [q.rect(X + 48, Y + 22 - d, 40, 1.8, (.012, .045, .24)) for d in (2, 7, 11.5, 15.5)]
    rnd = random.Random(4); x = X - W / 2
    while x < X + W / 2 - 6: w = rnd.uniform(9, 17); w = min(w, X + W / 2 - x); h = rnd.uniform(8, 25); q.box(x, Y - 24, x + w, Y - 24 + h, (.006, .018, .085)); q.rect(x + w / 2, Y - 24 + h * .6, 2, 2, AZC, ch=lz.w[1]); x += w
    q.rect(X, Y - 38, W, 28, (.008, .022, .090)); q.rect(X, Y - 25, W, 1.4, sc(CYC, .9), ch=lz.sg); r = L.group(); [q.rect(X - 80 + 40 * i, Y - 46, 17, 2, ICEC, gr=r) for i in range(5)]; sh.loop(t0 + .02, t1, lambda m: (sh.spawned(m, 901, k51=r, k28=-20, k29=0, k10=.10), sh.spawned(m, 901, dly=.11, k51=r, k28=20, k29=0, k10=0)), .12)
    g = coche_lado(sh, q, 'r_lado', X - 4, Y - 44, .66, 'azul', t0, t1, lz, vel=700, vmin=.1); est = L.group(); [q.rect(X - 70 + rnd.uniform(-20, 20), Y - 34 + j * 7.5, rnd.uniform(18, 34), 1.4, sc(ICEC, .8), gr=est) for j in range(5)]; sh.loop(t0 + .04, t1, lambda m: (sh.spawned(m, 901, k51=g, k28=0, k29=1.2, k10=.08), sh.spawned(m, 901, dly=.10, k51=g, k28=0, k29=-1.2, k10=.12), sh.spawned(m, 901, k51=est, k28=-14, k29=0, k10=.2), sh.spawned(m, 901, dly=.21, k51=est, k28=14, k29=0, k10=0)), .238)
    # B: corazon que late sobre rayos
    q = k.sub(gr=B, z=z); q.rect(X, Y, W, H, (.10, .008, .050)); [q.poly([(X, Y - 2), clip_(X, Y, W, H, a - 7), clip_(X, Y, W, H, a + 7)], (.30, .015, .12)) for a in range(0, 360, 30)]; hc, hg = L.group(), L.group(); o = q.la.put(GLOWS, X, Y, .05, .05, (0, 0, 0), gr=[B, hc]); o['135'] = '1'
    for s, c in ((2.75, (1, .74, .84)), (2.45, PKC), (1.35, (1, .50, .68))): q.z += 1; q._c(q.la.put(3623, X, Y, s, s, None, **q._kw(dict(gr=hg, zo=q.z, ch=lz.tl))), c)
    # C: ecualizador
    q = k.sub(gr=C, z=z); eg, ec = [L.group() for _ in range(3)], L.group(); o = q.la.put(GLOWS, X, Y - 42, .05, .05, (0, 0, 0), gr=[C, ec]); o['135'] = '1'
    for j in range(13): h = rnd.uniform(16, 34); q.rect(X - 84 + j * 14, Y - 42 + h / 2, 10, h, mix(BLC, CYC, j / 12) if j % 4 else PKC, gr=eg[j % 3], ch=lz.w[j % 3])
    for i in range(1, 9): q.rect(X, Y - 44 + i * 10.4, W, 1.6, (.004, .010, .045))
    T.toggle(.06, B, False); T.toggle(.06, C, False); return A, B, C, hg, hc, eg, ec
def clip_(X, Y, W, H, a):
    """punto del borde del rectangulo en la direccion a."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); r = min(W / 2 / abs(c) if abs(c) > 1e-6 else 9e9, H / 2 / abs(s) if abs(s) > 1e-6 else 9e9); return (X + c * r, Y + s * r)
def s3(sh):
    L, T = sh.L, sh.T; rnd = random.Random(33); lz = Luces(L); c0 = L.channel(red(1)); L.strip([1807, 1808, 1809, 1811, 1812, 1813]); print('saltitos del jefe', brinca(L, 1326, 5))
    # publico: dos filas a distinta velocidad
    D = (C2 - C0) * 387.42; G = [[L.group() for _ in range(3)] for _ in range(2)]
    la, g = plano(sh, C0, C2, .975, zl=-1, ch=c0); k = Ink(la, -12); xs = []; x = -400
    while x < 400 + D * .025: xs.append(x); x += rnd.uniform(38, 50)
    publico(k, xs, -106, .90, rnd, G[0], (.010, .028, .120), names=7, lejos=True); f0, _ = plano(sh, C0, C2, 1, zl=-1, ch=c0); q = Ink(f0, 30); q.rect(0, -178, 900, 104, (.010, .028, .120), zo=-13)
    la, g = plano(sh, C0, C2, .95, zl=-1, ch=c0); k = Ink(la, 34); xs = []; x = -410
    while x < 410 + D * .05: xs.append(x); x += rnd.uniform(56, 74)
    publico(k, xs, -148, 1.36, rnd, G[1], (.002, .004, .016), lambda i: sc(PKC, .8) if i % 5 == 2 else sc(AZC, .9), ch=lz.w[0], tel=lz.lp); q = Ink(f0, 34); q.rect(0, -232, 900, 116, (.002, .004, .016), zo=33)
    rebota(sh, G[0], C0, C2, 3.4); sh.rec['masa'] = (g, rebota(sh, G[1], C0, C2, 6.0))
    # primera mitad: pantalla lateral
    la, g = plano(sh, C0, C1, 1, ch=c0); A, B, C, hg, hc, eg, ec = pantalla(sh, la, C0, C1, lz); cur = A
    for t, g in ((tq(17, 8), B), (tq(18), C), (tq(18, 8), A), (tq(19), B)): T.toggle(t, cur, False); T.toggle(t, g, True); cur = g
    for b in range(16, 20):
        for i in range(4): t = tq(b, i * 4); T.scale(t, hg, hc, 1.14, 1.14, .05, 3, 2); T.scale(t + .06, hg, hc, 1.14, 1.14, .28, 1, 2, div=True); e = eg[(b * 4 + i) % 3]; T.scale(t, e, ec, 1, 2.2, .05, 3, 2); T.scale(t + .06, e, ec, 1, 2.2, .36, 1, 2, div=True)
    # segunda mitad: pantalla gigante, la carretera de luz avanza detras del jefe
    muro = L.group(); gone = set()
    for o in L.objs:
        if o['1'] in TRIG: continue
        G_ = groups(o)
        if 6221 in G_ and abs(f(o, 2) - 11278.2 + 236) < 96 and abs(f(o, 3) - 301.2 - 44) < 50: gone.add(id(o))          # lucecitas que quedan tapadas por la pantalla
        elif 6221 in G_ or (o.get('24') == '-5' and {1307, 1323} & set(G_) and o['1'] in ('1888', '1011') and o.get('21') in ('307', '312')): o['57'] += f'.{muro}'
    L.objs = [o for o in L.objs if id(o) not in gone]; print('lucecitas tapadas', len(gone))
    T.toggle(C1, muro, False); V = Via(sh, C1, C2, BEAT, vp=(-112, -6), f=190, h=1.7, D=9, S=7, near=.2, cuts=(2.6, .8)); base = V.la.sub(ch=c0, zl=-5); k = Ink(base, -200); v = V.vp; P = V.P
    k.rect(0, 0, 900, 460, (.004, .009, .040)); k.lin((-450, -6), (450, -6), (-450, 170), (.030, .080, .46)); k.lin((-450, -6), (450, -6), (-450, 40), (.16, .10, .60)); [k.disc(rnd.uniform(-400, 400), rnd.uniform(30, 180), rnd.choice([.6, .8, 1.1]), sc(ICEC, rnd.uniform(.4, 1)), ch=lz.w[i % 3]) for i in range(34)]
    sx, sy, r = v[0], v[1] + 40, 56; k.glow(sx, sy, r * 1.7, r * 1.7, (.42, .03, .22), ch=lz.tl); k.disc(sx, sy, r, (1, .15, .44), ch=lz.tl); k.disc(sx, sy + 6, r * .86, (1, .34, .56), ch=lz.tl); [k.rect(sx, sy + 10 - 8.4 * i, r * 2.1, 1.4 + 1.25 * i, (.050, .070, .42)) for i in range(6)]
    x = -430
    while x < 430: w = rnd.uniform(16, 34); h = rnd.uniform(14, 66) * (.4 if abs(x - sx) < 70 else 1); k.box(x, -6, x + w, -6 + h, mix((.006, .016, .070), (.012, .030, .13), rnd.random())); [k.rect(x + w * rnd.uniform(.2, .8), -6 + h * rnd.uniform(.2, .9), 2.2, 1.8, sc(AZC, .95), ch=rnd.choice(lz.w)) for _ in range(2)] if h > 18 else 0; x += w
    k.rect(0, -126, 900, 240, (.006, .012, .060)); k.rect(0, -6, 900, 1.8, CYC, ch=lz.lp); zb = .1
    k.lim = (440, 220)
    for a in (-44, -30, -20, -13, 13, 20, 30, 44): k.z += 1; w = .10; k.tri(P(a - w, 0, zb), v, P(a + w, 0, zb), sc(BLC, .95), soft=1, ch=lz.sg)
    k.tri(P(-6.2, 0, zb), v, P(6.2, 0, zb), (.014, .030, .135), soft=1, zo=k.z + 1); k.z += 2
    for s in (-1, 1): k.z += 1; k.tri(P(s * 6.0, 0, zb), v, P(s * 6.35, 0, zb), sc(CYC if s < 0 else PKC, 1), soft=1, ch=lz.lp)
    N = V.span()[-1]
    for n in V.span():
        m = k.sub(gr=V.group(n)); m.z = -120; m.la = k.la; [m.quad(P(a, 0, 1), P(b, 0, 1), P(b, 0, 1.022), P(a, 0, 1.022), sc(BLC, .95), ch=lz.sg, zo=-121) for a, b in ((-70, -34), (-34, -14), (-14, -6.4), (6.4, 14), (14, 34), (34, 90))]; m.z = -118; rayas(m, V, (0,), L_=.40, w=.13, col=ICEC); m.z = -110 + (N - n) * 2; [palma(m, V, s * 8.4, rnd.uniform(6.5, 8), -s * rnd.uniform(.2, 1.1), (.004, .010, .050), (.05, .18, .66)) for s in (-1, 1) if (n + (s > 0)) % 2 == 0]
    E = .46; cg = L.group(); q = Ink(base.sub(bx=base.bx + v[0] + 165 * E, by=base.by - 30), -60).sub(gr=cg); q.disc(-165 * E, -80 * E, 120 * E, (.001, .002, .008), ry=12 * E); q.dib('r_azul', 0, 0, E, col=dict(chapa='azul'), ch=dict(piloto=lz.tl), gain=1.25, vmin=.1, amin=2)
    for i, (t, dx) in enumerate(((C1 + .1, -22), (C1 + 2.0, 40), (C1 + 4.0, -34), (C1 + 5.9, 20))): T.move(t, cg, dx, 0, 1.7, 1, 2)
    # fuego azul a los lados del jefe, en los cortes y al principio de cada dos compases
    fl = [L.group(), L.group()]; fa, _ = plano(sh, C0, C2, 1, zl=-3, ch=c0); q = Ink(fa, 6)
    for i, g in enumerate(fl): [llama(q.sub(gr=g), x, -84, 40 if (j + i) % 2 else 46, 84 if (j + i) % 2 else 66, (.05, .26, 1), (.70, .90, 1), sg=1 if (i + j) % 2 else -1) for j, x in enumerate((-8, 250))]; T.toggle(.07, g, False)
    fm = L.group()
    for i in range(6): d = round(i * .07, 3); (sh.spawned(fm, 1049, dly=d, k51=fl[i % 2], k56=1), sh.spawned(fm, 1049, dly=d, k51=fl[1 - i % 2], k56=0)) if d else sh.spawned(fm, 1049, k51=fl[0], k56=1)
    sh.spawned(fm, 1049, dly=.42, k51=fl[1], k56=0); [sh.fire(tq(b, s) + .01, fm) for b, s in ((16, 0), (17, 12), (18, 0), (19, 12), (20, 0), (21, 12), (22, 0), (23, 8))]
    # ritmo
    K = sh.macro([('pulse', lz.w[0], 1.8, .04, .34), ('pulse', lz.lp, 1.5, .03, .28)]); cp = sh.macro([('pulse', lz.tl, 1.6, .05, .30), ('pulse', lz.sg, 1.7, .04, .30)]); ht = sh.macro([('pulse', lz.w[1], 1.7, .02, .16), ('pulse', lz.w[2], 1.6, .02, .16)])
    for b in range(16, 24): [sh.fire(tq(b, s), K) for s in kick(b)]; [sh.fire(tq(b, s), cp) for s in clap(b)]; [sh.fire(tq(b, s), ht) for s in hat(b)]
