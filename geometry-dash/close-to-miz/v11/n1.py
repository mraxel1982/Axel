"""Escena 1 (0-15.24 s): la bahia. Se quedan la luna, la salpicadura, los farolillos y el agua de la v9; nuevos: ciudad nitida que se enciende por barrios con la
musica, puente colgante con trafico y los dos coches que lo cruzan persiguiendose."""
from ciudad import *
HZ = 13.0
def cocheto(k, x, y, d, c, lz, s=1.0):
    """coche lejano: carroceria, cabina, luces. d: sentido."""
    k.rect(x, y + 2.0 * s, 9.5 * s, 2.6 * s, c); k.rect(x - d * .4 * s, y + 4.0 * s, 5.0 * s, 2.0 * s, c); k.rect(x + d * 5.2 * s, y + 2.3 * s, 1.9 * s, 1.5 * s, ICEC, ch=lz.hl); k.rect(x - d * 5.0 * s, y + 2.3 * s, 1.3 * s, 1.5 * s, PKC, ch=lz.tl)
def puente(sh, k, xs, y, H, lz, gl, x0, x1, sag=34, hz=HZ, s=1.0, st=25):
    """puente colgante de perfil. xs: torres; gl: grupos de luces de izquierda a derecha; hz: linea del agua; s: tamano de las piezas."""
    body, edge = (.012, .030, .125), (.10, .28, .86); L_ = lambda x: gl[max(0, min(len(gl) - 1, int((x - xs[0]) / (xs[-1] - xs[0] + 1e-6) * len(gl))))] if gl else None
    tow = [xs[0] - (xs[1] - xs[0])] + list(xs) + [xs[-1] + (xs[1] - xs[0])]
    def cab(x):
        for a, b in zip(tow, tow[1:]):
            if a <= x <= b: m = (a + b) / 2; return y + sag * .34 + (H - sag * .34) * ((x - m) / ((b - a) / 2)) ** 2
        return y + H
    n0, n1 = math.ceil((x0 - xs[0]) / st), math.floor((x1 - xs[0]) / st); X = [xs[0] + st * i for i in range(n0, n1 + 1)]
    for x in X: k.rect(x, (y + cab(x)) / 2, max(.6, .9 * s), cab(x) - y, (.035, .085, .33))
    for a, b in zip(X, X[1:]): k.line(a, cab(a), b, cab(b), 2.4 * s, body); k.line(a, cab(a) + .9 * s, b, cab(b) + .9 * s, max(.6, .8 * s), edge)
    for t in xs:
        for q in (-1, 1): k.box(t + s * (q * 9 - 2.6), hz - 24 * s, t + s * (q * 9 + 2.6), y + H + 5 * s, body); k.rect(t + s * (q * 9 - 2.0), (hz - 24 * s + y + H + 5 * s) / 2, 1.1 * s, H + y + 29 * s - hz, edge)
        for q in (.18, .48, .78, 1.02): k.rect(t, y + H * q, 20 * s, 4.2 * s, body); k.rect(t, y + H * q + 1.7 * s, 20 * s, .8 * s, edge)
        for q in (.18, .48): [k.line(t - e * 8 * s, y + H * q, t + e * 8 * s, y + H * (q + .30), 1.3 * s, body) for e in (-1, 1)]
        k.poly([(t - 17 * s, hz - 22 * s), (t + 17 * s, hz - 22 * s), (t + 13 * s, hz - 12 * s), (t - 13 * s, hz - 12 * s)], (.020, .050, .19)); [k.disc(t + e * 9 * s, y + H + 8 * s, max(1.4, 2.0 * s), PKC, ch=lz.sg) for e in (-1, 1)]
    k.box(x0, y - 5.5 * s, x1, y, body); k.rect((x0 + x1) / 2, y - .2 * s, x1 - x0, max(.9, 1.3 * s), edge); k.rect((x0 + x1) / 2, y - 5.4 * s, x1 - x0, .8 * s, (.05, .14, .48))
    for i, x in enumerate(X):
        g = L_(x); k.disc(x, cab(x) + 1 * s, max(1.25, 1.75 * s), ICEC, gr=g, ch=lz.w[i % 3])
        if i % 2: k.disc(x, y - 8.2 * s, max(1.1, 1.5 * s), CYC if i % 4 == 1 else BLC, gr=g, ch=lz.lp)
    return X, cab
def s1(sh):
    L, T = sh.L, sh.T; rnd = random.Random(101); lz = Luces(L); c0 = L.channel(red(1)); ad = L.channel(red(1), blend=True); E = tq(8); t0 = .14; L.strip([6186, 6187] + list(range(6188, 6196)));
    for o in L.objs:                                            # el resplandor del horizonte, mas fino: tapaba la orilla
        if o['1'] == '1888' and o.get('24') == '-3' and o.get('21') == '282': o['129'] = num(f(o, 129, 1) * .5)
    print('saltitos de la luna', brinca(L, 35, 2.4))
    # nubes de dibujo delante de la luna
    for (kx, seed, n, zo) in ((.978, 5, 5, -19), (.945, 9, 5, -14)):
        r2 = random.Random(seed); la, g = plano(sh, t0, E, kx, ch=c0); k = Ink(la, zo)
        for x, y, w in (((-330, 132, 120), (-168, 118, 96), (-20, 143, 84), (226, 136, 110), (372, 112, 96)) if kx > .96 else ((-330, 92, 110), (-190, 74, 78), (262, 96, 70), (392, 120, 120), (520, 78, 90))): k.z = zo; nubecita(k, x, y - 6, w * .92, (.008, .020, .088), (.05, .15, .56), r2, r2.choice([-1, 1]))
    # ciudad en dos filas; cada barrio espera su turno para encenderse
    dis = [L.group() for _ in range(8)]; B = [-1e9, -215, -130, -62, 0, 66, 140, 230, 1e9]; di = lambda x: next(dis[i] for i in range(8) if B[i] <= x < B[i + 1])
    env = lambda x: 15 + 56 * math.exp(-((x + 62) / 78) ** 2) + 22 * math.exp(-((x - 268) / 60) ** 2) + 20 * math.exp(-((x + 275) / 60) ** 2)
    la, g = plano(sh, t0, E, .986, ch=c0); k = Ink(la, 2); x = -400
    while x < 470:
        w = rnd.uniform(12, 25); h = env(x) * rnd.uniform(.75, 1.25) + 6; k.box(x, HZ - 6, x + w, HZ + h, mix((.012, .034, .150), (.018, .052, .22), rnd.random()))
        for i in range(2 if h > 26 else 1): k.rect(x + w * rnd.uniform(.25, .75), HZ + h * rnd.uniform(.35, .85), w * .45, 1.5, sc(rnd.choice([BLC, AZC, AZC]), .75), gr=di(x), ch=rnd.choice(lz.w))
        x += w
    la, g = plano(sh, t0, E, .972, ch=c0); k = Ink(la, 120); x = -410
    while x < 560:
        w = rnd.uniform(17, 33); h = env(x + 20) * rnd.uniform(.55, .95) + 5; q = k.sub(); q.box(x, HZ - 6, x + w, HZ + h, mix((.005, .012, .058), (.008, .020, .085), rnd.random())); d = di(x)
        if h > 40:
            m = max(3, min(6, int(h / 9))); [q.rect(x + w / 2, HZ + h * (i + .75) / (m + .5), w * rnd.choice([.72, .5, .72]), 2.3, sc(rnd.choice([AZC, AZC, ICEC, BLC]), rnd.uniform(.55, 1)), gr=d, ch=rnd.choice(lz.w)) for i in range(m)]; q.rect(x + w * .5, HZ + h + 6, 1, 12, (.02, .05, .20)); q.disc(x + w * .5, HZ + h + 12, 1.3, PKC, gr=d, ch=lz.sg)
        else: [q.rect(x + w * rnd.uniform(.15, .85), HZ + h * rnd.uniform(.25, .85), 2.6, 1.9, sc(rnd.choice([AZC, ICEC, BLC, PKC]), rnd.uniform(.6, 1)), gr=d, ch=rnd.choice(lz.w)) for _ in range(3)]
        k.z = q.z; x += w + rnd.choice([0, 0, 3])
    # reflejos rotos que tiemblan
    ga, gb = L.group(), L.group(); k = Ink(la.sub(zl=-3), -30)
    for i in range(20): x = -390 + 46 * i + rnd.uniform(-12, 12); reflejo(k.sub(gr=[di(x), ga if i % 2 else gb]), x, HZ - 4, HZ - rnd.uniform(34, 62), 2.4, 8, rnd.choice([AZC, AZC, CYC, BLC, PKC]), rnd, 7, ch=lz.w[i % 3])
    for g_, s in ((ga, 1), (gb, -1)):
        def ag(m, g_=g_, s=s): [sh.spawned(m, 901, dly=round(j * .72, 3), k51=g_, k28=s * (2.2 if j == 0 else -2.2), k29=0, k10=.70, k30=1, k85=2) for j in (0, 1)]
        sh.loop(t0 + .3, E - .2, ag, 1.44)
    for i, (g_, o) in enumerate(zip(dis, (6, 4, 2, 0, 1, 3, 5, 7))): T.alpha(.06, g_, 0, 0); T.alpha(.952 * (o + 1), g_, 1, .22); T.alpha(tq(7) + .04 * (7 - o), g_, 0, .06)
    # puente
    la, g = plano(sh, t0, E, .955, ch=c0); k = Ink(la, 400); gl = [L.group() for _ in range(6)]; y = 27; X0, X1 = -430, 640; tr = [L.group(), L.group()]; W = 16 * 62
    for d, g_ in ((1, tr[0]), (-1, tr[1])):                       # trafico: dos filas que cruzan sin parar
        x = X0 - (W * .45 if d > 0 else -20)
        while x < X1 + (0 if d > 0 else W * .45): cocheto(k.sub(gr=g_, z=k.z + 1), x, y + (0 if d > 0 else 1.4), d, (.020, .050, .20), lz); x += rnd.uniform(64, 120)
        T.move(5.2, g_, d * W * .42, 0, E - 5.2)
    k.z += 8; T.toggle(.06, tr[0], False); T.toggle(.06, tr[1], False); T.toggle(tq(4, 8), tr[0], True); T.toggle(tq(4, 8), tr[1], True); T.toggle(tq(7) + .02, tr[0], False); T.toggle(tq(7) + .02, tr[1], False)
    he = []
    for nm, sk, o in (('r', 'azul', 0), ('r', 'rosa', 1)):
        g_ = L.group(); he.append(g_); q = k.sub(gr=g_, z=k.z); s = .40; U_ = 38 * s; cx = -480; q.dib('r_lado', cx, y + .62 * U_, s, col=dict(chapa=sk), ch=dict(piloto=lz.tl, faro=lz.hl, drl=lz.hl), amin=.5, vmin=.06, gain=1.5); [(q.disc(cx + z * U_, y + .345 * U_, .36 * U_, (.002, .004, .014)), q.disc(cx + z * U_, y + .345 * U_, .20 * U_, sc(ICEC, .7))) for z in (-1.30, 1.34)]
        for j in range(3): q.rect(cx - 54 - 14 * j, y + 6 + 4.5 * j, 34 - 7 * j, 1.3, sc(AZC if sk == 'azul' else PKC, .9), ch=lz.tl)
        hz = Ink(la.sub(zl=-3, ch=ad), 40).sub(gr=g_); hz.tri((cx + 36, y + 9), (cx + 118, y + 1), (cx + 118, y + 17), (.09, .15, .30)); hz.tri((cx + 36, y + 9), (cx + 84, y + 4), (cx + 84, y + 14), (.14, .22, .40))
        T.toggle(.06, g_, False); t = tq(6) + .02 + .30 * o; T.toggle(t, g_, True); T.move(t, g_, 1000, 0, 1.80 - .10 * o, 1, 1.35); T.toggle(t + 1.82 - .10 * o, g_, False); k.z = q.z
    k.z += 2; puente(sh, k, (-95, 405), y, 92, lz, gl, X0, X1)
    for i, g_ in enumerate(gl): T.alpha(.06, g_, 0, 0); T.alpha(tq(5, (0, 3, 6, 8, 11, 14)[i]), g_, 1, .10); T.alpha(tq(7) + .05 * i, g_, 0, .05)
    # ritmo: las notas pulsadas hacen titilar ventanas y perlas del puente
    ms = [sh.macro([('pulse', lz.w[i], 1.75, .03, .30), ('pulse', lz.w[(i + 1) % 3], 1.3, .03, .30)]) for i in range(3)]; bp = sh.macro([('pulse', lz.lp, 1.6, .03, .34), ('pulse', lz.sg, 1.7, .04, .40)]); i = 0
    for b in range(1, 7):
        for s in (0, 3, 6, 8, 11, 14): sh.fire(tq(b, s), ms[i % 3]); i += 1
        sh.fire(tq(b) + .01, bp); b > 3 and sh.fire(tq(b, 8) + .01, bp)
