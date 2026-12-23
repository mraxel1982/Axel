"""Escena 11 (137.1-152.4 s): el final. Se quedan de la v9 la luna que sale, el titulo letra a letra, los farolillos, las grullas, las barcazas y los
fuegos. Nuevos y nitidos: la orilla, las nubes, el puente por el que vuelven los dos coches y el mirador bajo la luna: los pilotos bajan de sus
coches, dan un paso con cada letra de CLOSE TO MiZ y se abrazan cuando cae el corazon de la i. Al final la ciudad se duerme barrio a barrio."""
from n1 import *
A11, E11, HL = tq(72), 151.80, -20.0
LET = (144.66, 145.02, 145.37, 145.61, 145.97, 146.32, 146.56, 146.92, 147.28, 147.51); CAE = 147.97        # C L O S E T O M i Z y el corazon
KM = 27.0                                                                                                    # unidades por metro en el mirador
def orilla(sh, t0, E, lz, c0):
    """dos filas de ciudad con luces por barrios y reflejos rotos que tiemblan."""
    L, T = sh.L, sh.T; rnd = random.Random(1111); dis = [L.group() for _ in range(8)]; B = [-1e9, -300, -230, -160, -90, -20, 90, 290, 1e9]; di = lambda x: next(dis[i] for i in range(8) if B[i] <= x < B[i + 1])
    luz_ = lambda x: 92 < x < 292; env = lambda x: (9 if not 80 < x < 300 else 2.5) + 38 * math.exp(-((x + 255) / 62) ** 2) + 27 * math.exp(-((x + 70) / 46) ** 2) + 34 * math.exp(-((x - 395) / 62) ** 2) + 18 * math.exp(-((x + 400) / 50) ** 2)
    la, g = plano(sh, t0, E, .995, ch=c0); k = Ink(la, 2); x = -450
    while x < 500:
        w = rnd.uniform(14, 27); h = env(x) * rnd.uniform(.8, 1.25) + (7 if not luz_(x) else 3); k.box(x, HL - 5, x + w, HL + h, mix((.012, .034, .150), (.018, .052, .22), rnd.random()))
        if h > 24: k.rect(x + w * rnd.uniform(.3, .7), HL + h * rnd.uniform(.4, .85), w * .45, 1.4, sc(rnd.choice([BLC, AZC, AZC]), .75), gr=di(x), ch=rnd.choice(lz.w))
        x += w
    la, g = plano(sh, t0, E, .991, ch=c0); k = Ink(la, 120); x = -455
    while x < 560:
        w = rnd.uniform(18, 34); h = env(x + 16) * rnd.uniform(.6, .95) + (4 if not luz_(x) else 1.5); q = k.sub(); q.box(x, HL - 5, x + w, HL + h, mix((.005, .012, .058), (.008, .020, .085), rnd.random())); d = di(x)
        if h > 26:
            m = max(2, min(5, int(h / 8))); [q.rect(x + w / 2, HL + h * (i + .75) / (m + .5), w * rnd.choice([.72, .5, .72]), 2.1, sc(rnd.choice([AZC, AZC, ICEC, BLC]), rnd.uniform(.55, 1)), gr=d, ch=rnd.choice(lz.w)) for i in range(m)]
            if rnd.random() < .5: q.rect(x + w * .5, HL + h + 5, .9, 10, (.02, .05, .20)); q.disc(x + w * .5, HL + h + 10, 1.2, PKC, gr=d, ch=lz.sg)
        elif not luz_(x): [q.rect(x + w * rnd.uniform(.15, .85), HL + h * rnd.uniform(.25, .85), 2.4, 1.8, sc(rnd.choice([AZC, ICEC, BLC, PKC]), rnd.uniform(.6, 1)), gr=d, ch=rnd.choice(lz.w)) for _ in range(2)]
        k.z = q.z; x += w + rnd.choice([0, 0, 3])
    ga, gb = L.group(), L.group(); k = Ink(la.sub(zl=-3), -30)
    for i in range(18): x = -430 + 50 * i + rnd.uniform(-12, 12); reflejo(k.sub(gr=[di(x), ga if i % 2 else gb]), x, HL - 4, HL - rnd.uniform(30, 54), 2.4, 8, rnd.choice([AZC, AZC, CYC, BLC, PKC]), rnd, 6, ch=lz.w[i % 3])
    for j in range(2): reflejo(k.sub(gr=ga if j else gb), 187 + (j - .5) * 14, HL - 3, HL - 88, 40, 74, sc(ICEC, .62), rnd, 8, ch=lz.rf)
    for g_, s in ((ga, 1), (gb, -1)):
        def ag(m, g_=g_, s=s): [sh.spawned(m, 901, dly=round(j * .72, 3), k51=g_, k28=s * (2.2 if j == 0 else -2.2), k29=0, k10=.70, k30=1, k85=2) for j in (0, 1)]
        sh.loop(t0 + .3, E - .2, ag, 1.44)
    for i, o in enumerate((0, 7, 1, 6, 2, 5, 3, 4)): T.alpha(tq(78) + .29 * i, dis[o], 0, .22)              # la ciudad se duerme desde los bordes
    return dis
def vuelven(sh, t0, E, lz, c0, ad):
    """puente al fondo con trafico; los dos coches de la carrera lo cruzan hacia el mirador."""
    L, T = sh.L, sh.T; rnd = random.Random(1112); la, g = plano(sh, t0, E, .988, ch=c0); k = Ink(la, 400); y = HL + 10; X0, X1 = -470, 20; W = 520; tr = [L.group(), L.group()]
    for d, g_ in ((1, tr[0]), (-1, tr[1])):
        x = X0 - (W * .5 if d > 0 else 0)
        while x < X1 + (0 if d > 0 else W * .5): cocheto(k.sub(gr=g_, z=k.z + 1), x, y + (0 if d > 0 else .8), d, (.020, .050, .20), lz, .62); x += rnd.uniform(52, 96)
        T.move(140.2, g_, d * W * .5, 0, 11.4)
    T.toggle(.06, tr[0], False); T.toggle(.06, tr[1], False); T.toggle(140.1, tr[0], True); T.toggle(140.1, tr[1], True); k.z += 8
    for sk, o in (('azul', 0), ('rosa', 1)):
        g_ = L.group(); q = k.sub(gr=g_, z=k.z); s = .25; U_ = 38 * s; cx = -500; q.dib('r_lado', cx, y + .62 * U_, s, col=dict(chapa=sk), ch=dict(piloto=lz.tl, faro=lz.hl, drl=lz.hl), amin=.8, vmin=.10, gain=1.5); [(q.disc(cx + z * U_, y + .345 * U_, .36 * U_, (.002, .004, .014)), q.disc(cx + z * U_, y + .345 * U_, .20 * U_, sc(ICEC, .7))) for z in (-1.30, 1.34)]
        for j in range(3): q.rect(cx - 36 - 10 * j, y + 4 + 2.8 * j, 24 - 5 * j, 1.0, sc(AZC if sk == 'azul' else PKC, .9), ch=lz.tl)
        hz = Ink(la.sub(zl=-3, ch=ad), 40).sub(gr=g_); hz.tri((cx + 22, y + 6), (cx + 74, y + 1), (cx + 74, y + 11), (.09, .15, .30)); T.toggle(.06, g_, False); t = 137.50 + .34 * o; T.toggle(t, g_, True); T.move(t, g_, 600, 0, 2.0 - .10 * o, 1, 1.3); T.toggle(t + 2.02 - .10 * o, g_, False); k.z = q.z
    gl = [L.group() for _ in range(5)]; puente(sh, k, (-318, -138), y, 40, lz, gl, X0, X1, sag=18, hz=HL, s=.52, st=20)
    for i, g_ in enumerate(gl): T.alpha(tq(78) + .15 + .42 * i, g_, 0, .2)
def farol(k, ka, x, y, h, lz, d=1):
    """farola del mirador con cono de luz de borde limpio."""
    c = sc(STEEL, .9); k.rect(x, y + h / 2, 1.8, h, c); k.line(x, y + h, x + d * 9, y + h + 3, 1.5, c); k.rect(x, y + 1.5, 5, 3, c); X, Y = x + d * 10, y + h + 2.2; k.rect(X, Y, 8, 2.0, ICEC, ch=lz.lp); ka.tri((X, Y + 4), (X - 18, y + 1), (X + 18, y + 1), (.055, .095, .19)); ka.tri((X, Y + 4), (X - 9, y + 1), (X + 9, y + 1), (.05, .085, .16))
def aparca(sh, k, ka, sk, x, y, t, dur, DX, lz, s=KM / 38):
    """el coche llega frenando desde la derecha (morro a la izquierda): ruedas que se paran con el, morro que se hunde y luces que se apagan."""
    L, T = sh.L, sh.T; g, body, cen = L.group(), L.group(), L.group(); U_ = 38 * s; X = x + DX; q = k.sub(gr=g); q.disc(X, y - .4, 2.45 * U_, (.002, .004, .014), ry=4.0); o = q.la.put(GLOWS, X, y + .3 * U_, .05, .05, (0, 0, 0), gr=[g, cen]); o['135'] = '1'
    b = q.sub(gr=body); b.dib('r_lado', X, y + .62 * U_, s, flipx=True, col=dict(chapa=sk), ch=dict(piloto=lz.tl, faro=lz.hl, drl=lz.hl), amin=4.2, vmin=.12, gain=1.45); q.z = b.z; r = .345 * U_; wh = []
    for z in (-1.30, 1.34):
        wx, wy = X - z * U_, y + r; w, c = L.group(), L.group(); wh.append((w, c)); q.disc(wx, wy, r, (.004, .006, .016)); q.disc(wx, wy, r * .76, (.30, .42, .70)); q.disc(wx, wy, r * .64, (.008, .014, .040)); o = q.la.put(GLOWS, wx, wy, .05, .05, (0, 0, 0), gr=[g, c]); o['135'] = '1'; q.z += 1
        for i in range(5): A = math.radians(72 * i); q.line(wx, wy, wx + r * .68 * math.cos(A), wy + r * .68 * math.sin(A), r * .20, (.55, .70, 1), step=0, gr=w)
        q.z += 1; q.disc(wx, wy, r * .2, ICEC, step=0)
    k.z = q.z; hl = L.group(); h = ka.sub(gr=[g, hl]); hx, hy = X - 2.2 * U_, y + .58 * U_; h.tri((hx, hy), (hx - 74, y - 2), (hx - 74, hy + 6), (.09, .15, .30)); h.tri((hx, hy), (hx - 40, y + 2), (hx - 40, hy + 3), (.12, .19, .36))
    T.toggle(.06, g, False); T.toggle(t, g, True); T.move(t, g, -DX, 0, dur, 3, 1.9); [T.rot(t, w, c, -DX / (2 * math.pi * r) * 360, dur, 3, 1.9) for w, c in wh]; u = t + dur - .30; T.rot(u, body, cen, -1.7, .24, 1, 2); T.rot(u + .30, body, cen, 1.7, .34, 1, 2); return g, hl
def mirador(sh, t0, E, lz, c0, ad):
    """terraza con baranda bajo la luna, los dos coches y los pilotos."""
    L, T = sh.L, sh.T; la, g = plano(sh, t0, E, .990, zl=-1, ch=c0); off = (1 - .990) * 311.58 * (CAE - t0); X = lambda x: x + off; yb, yf, yp, x0, x1 = -33.0, -41.5, -36.5, X(-4), X(470); k = Ink(la, 100); ka = Ink(la.sub(ch=ad), 95)
    # pilares y su reflejo
    for x in (22, 108, 194, 280, 366, 450): k.box(X(x) - 4.5, -118, X(x) + 4.5, yf - 6, (.010, .026, .110)); k.rect(X(x) - 3.7, (yf - 124) / 2, 1.3, yf + 112, sc(AZC, .55)); [k.rect(X(x), -106 - 5 * i, 22 + 9 * i, 1.4, sc(AZC, .50 - .13 * i), ch=lz.rf) for i in range(3)]
    for a, b in ((22, 108), (108, 194), (194, 280), (280, 366), (366, 450)): k.line(X(a) + 4, yf - 9, X(a) + 26, yf - 9 - 0.01, 2, (.02, .05, .19)); k.line(X(a) + 4, yf - 30, X(a) + 24, yf - 10, 2.2, (.016, .040, .155)); k.line(X(b) - 4, yf - 30, X(b) - 24, yf - 10, 2.2, (.016, .040, .155))
    # suelo en perspectiva
    k.poly([(x0 + 7, yb), (x1, yb), (x1, yf), (x0, yf)], (.026, .068, .260)); [k.line(X(x) + 3, yb, X(x) - 3 + (x - 187) * .02, yf, .8, (.012, .032, .130), step=0) for x in range(24, 470, 30)]
    # baranda: detras de ellos, recortada contra la luna
    K = (.012, .030, .118)
    for x in range(6, 470, 26): k.rect(X(x), yb + 11.5, 1.6, 23, K, step=0)
    k.z += 1; k.rect((x0 + x1) / 2 + 3, yb + 23.4, x1 - x0, 2.3, K); k.rect((x0 + x1) / 2 + 3, yb + 24.3, x1 - x0, .8, sc(AZC, .8)); k.rect((x0 + x1) / 2 + 3, yb + 12, x1 - x0, 1.1, K)
    fa = L.group(); ka2 = ka.sub(gr=fa); farol(k, ka2, X(10), yp, 62, lz, 1); farol(k, ka2, X(382), yp, 62, lz, -1); T.toggle(.06, fa, False); T.toggle(tq(72, 6), fa, True); T.toggle(tq(72, 7), fa, False); T.toggle(tq(72, 8), fa, True)
    # los pilotos, por detras de los coches: salen, miran la luna, andan y se abrazan
    zf = k.z + 1; sp = KM / 50; y0 = yp + 1.1 * KM - .2; el, ella = L.group(), L.group(); he, sh0 = 177 - 9 * .473 * KM, 197 + 9 * .389 * KM; sE, sA = (177 - he) / 9, (sh0 - 197) / 9; CO = dict(ropa='azul', gorra='azul', piel='piel'); CA_ = dict(ropa='rosa', a_ropa='rosa', a_piel='piel', a_pelo='pelo', a_pantalon='tela', a_zapato='gris', a_silueta=(.004, .006, .020), gorra='azul', a_ojos=(.02, .015, .06), a_labios=(.7, .12, .26)); top = zf
    def cua(n, x, gr, col): 
        q = k.sub(gr=gr, z=zf); q.dib(n, X(x), y0, sp, col=col, vmin=.05); return q.z
    W1, W2 = [L.group() for _ in range(4)], [L.group() for _ in range(4)]; Q1, Q2, Q3 = L.group(), L.group(), L.group(); AB = [L.group() for _ in range(3)]
    for f_ in range(4): top = max(top, cua(f'wel{f_}', he, [el, W1[f_]], CO), cua(f'wella{f_}', sh0, [ella, W2[f_]], CA_))
    top = max(top, cua('qel0', he, [el, Q1], CO), cua('qella0', sh0, [ella, Q2], CA_), cua('qella1', sh0, [ella, Q3], CA_))
    for f_ in range(3): q = k.sub(gr=AB[f_], z=zf); q.dib(f'abr{f_}', X(187), y0, sp, col=dict(CA_, ropa='azul'), vmin=.05); top = max(top, q.z)
    k.z = top; [T.toggle(.06, w, False) for w in W1 + W2 + AB + [el, ella, Q3]]
    # borde delantero de la terraza: tapa sus pies mientras se agachan al bajar
    k.box(x0, yf - 9, x1, yf, (.007, .018, .078)); k.rect((x0 + x1) / 2, yf - .4, x1 - x0, 1.3, sc(CYC, .9), ch=lz.lp); k.rect((x0 + x1) / 2, yf - 9, x1 - x0, .9, sc(AZC, .4)); [k.rect(X(x), yf - 5, 9, 1.8, sc(ICEC if i % 3 == 0 else AZC, .95), ch=lz.w[i % 3]) for i, x in enumerate(range(12, 470, 24))]
    cb, hb = aparca(sh, k, ka, 'azul', X(66), yp, 139.62, 1.35, 430, lz); cr, hr = aparca(sh, k, ka, 'rosa', X(308), yp, 140.55, 1.35, 270, lz); T.alpha(141.15, hb, 0, .5); T.alpha(142.4, hr, .45, .6)
    ab = tq(75)                                                                                                      # se abren las puertas: sube uno, luego la otra
    for g_, t in ((el, ab), (ella, ab + BEAT)): T.move(.08, g_, 0, -19, 0); T.toggle(t, g_, True); T.move(t, g_, 0, 19, .50, 3, 2)
    sh.loop(ab + BEAT + .02, LET[0] - .52, lambda m: (sh.spawned(m, 1049, dly=.24, k51=Q3, k56=1), sh.spawned(m, 1049, dly=.24, k51=Q2, k56=0), sh.spawned(m, 1049, dly=.48, k51=Q2, k56=1), sh.spawned(m, 1049, dly=.48, k51=Q3, k56=0)), .48)
    # un paso por letra: la primera es para mirarse
    T.toggle(LET[0], Q1, False); T.toggle(LET[0], Q2, False); T.toggle(LET[0], Q3, False); T.toggle(LET[0], W1[0], True); T.toggle(LET[0], W2[0], True); PA = []
    for i in range(2):
        m = L.group(); PA.append(m); a, b, c = 2 * i, 2 * i + 1, (2 * i + 2) % 4
        for W, G_, dx in ((W1, el, sE), (W2, ella, -sA)): sh.spawned(m, 1049, k51=W[a], k56=0); sh.spawned(m, 1049, k51=W[b], k56=1); sh.spawned(m, 901, k51=G_, k28=dx, k29=0, k10=.22, k30=1, k85=1.4); sh.spawned(m, 1049, dly=.13, k51=W[b], k56=0); sh.spawned(m, 1049, dly=.13, k51=W[c], k56=1)
    for i, t in enumerate(LET[1:]): sh.fire(t, PA[i % 2])
    T.toggle(CAE, el, False); T.toggle(CAE, ella, False); T.toggle(CAE, AB[0], True); sq = (0, 1, 2, 1)
    def mece(m):
        for i in range(4): a, b = AB[sq[i]], AB[sq[(i + 1) % 4]]; d = round(.24 * (i + 1), 3); sh.spawned(m, 1049, dly=d, k51=b, k56=1); sh.spawned(m, 1049, dly=d, k51=a, k56=0)
    sh.loop(CAE + .05, E - .1, mece, .96)
    # corazones: uno por golpe desde el abrazo; el ultimo vuela al centro y se convierte en el corazon final
    H = []
    for i, (dx, s) in enumerate(((-13, .30), (12, .24), (3, .36))): h = L.group(); H.append((h, dx)); k._c(k.la.put(3623, X(187), y0 + 24, s, s, None, **k._kw(dict(zo=k.z + 2 + i, gr=h, ch=lz.sg))), PKC if i != 1 else (1, .44, .62)); T.alpha(.07, h, 0)
    def sube(m):
        for i, (h, dx) in enumerate(H): d = round(i * BEAT, 3); sh.spawned(m, 1007, dly=d, k51=h, k35=1, k10=.08); sh.spawned(m, 901, dly=d, k51=h, k28=dx, k29=34, k10=1.05, k30=3, k85=1.6); sh.spawned(m, 1007, dly=round(d + .62, 3), k51=h, k35=0, k10=.42); sh.spawned(m, 901, dly=round(d + 1.10, 3), k51=h, k28=-dx, k29=-34, k10=0)
    sh.loop(CAE + .02, 150.9, sube, round(BEAT * 3, 3))
    lf, gf = plano(sh, 150.80, 151.50, 1, 1, zl=11, ch=c0); kf = Ink(lf, 89); u = L.group(); kf._c(lf.put(3623, 187 * .9, y0 + 30, .36, .36, None, zo=90, gr=u, ch=lz.sg), PKC); T.alpha(.07, u, 0); T.alpha(150.95, u, 1, .06); T.move(150.95, u, -187 * .9, -(y0 + 30), .42, 1, 2); T.alpha(151.36, u, 0, .12)
def s11(sh):
    L, T = sh.L, sh.T; lz = Luces(L); c0 = L.channel(red(1)); ad = L.channel(red(1), blend=True); t0 = A11 + .02; E = E11; L.strip([6367, 6368, 6369, 6371, 5505])
    for kx, zo, seed, C in ((.996, -30, 5, ((-372, 150, 110), (-196, 164, 92), (36, 156, 100), (330, 148, 120), (470, 116, 96))), (.984, -26, 8, ((-450, 104, 120), (-40, 134, 82), (352, 86, 104), (560, 150, 120)))):
        r2 = random.Random(seed); la, g = plano(sh, t0, E, kx, ch=c0); k = Ink(la, zo)
        for x, y, w in C: k.z = zo; nubecita(k, x, y, w * .92, (.008, .020, .088), (.05, .15, .56), r2, r2.choice([-1, 1]))
    orilla(sh, t0, E, lz, c0); vuelven(sh, t0, E, lz, c0, ad); mirador(sh, t0, E, lz, c0, ad)
    ms = [sh.macro([('pulse', lz.w[i], 1.75, .03, .30), ('pulse', lz.w[(i + 1) % 3], 1.3, .03, .30)]) for i in range(3)]; bp = sh.macro([('pulse', lz.lp, 1.6, .03, .34), ('pulse', lz.sg, 1.7, .04, .40)]); i = 0
    for b in range(72, 79):
        for s in (0, 3, 6, 8, 11, 14): sh.fire(tq(b, s) + (.04 if b == 72 and s == 0 else 0), ms[i % 3]); i += 1
        sh.fire(tq(b) + .05, bp); sh.fire(tq(b, 8) + .01, bp)
