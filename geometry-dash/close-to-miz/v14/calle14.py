"""La calle de la v14: tres lugares de las fotos del usuario (el cruce, el callejon y el puente) hechos por capas. Los edificios de cerca tapan el cambio de un lugar al siguiente."""
from placa import *
KN, KV, KL, KM, KG = .31, .78, .89, 1., (.58, .52, .57)                         # cerca, viaducto, lejos, luna; las tres capas de en medio
DA, DB, DC = 0., 1181., 2362.                                                  # avance con el que cada lugar se ve igual que en su foto
HA, HB, HC = hueco_cerca(345, 1168), hueco_cerca(1734, 2262), hueco_cerca(2831, 9999)
def fondo(s):
    s.cuenta = []; s.pl = pl = {}; p = lambda n, *a, nom=None, **q: pl.__setitem__(nom or n, placa(s, n, *a, **q))
    p('cielo', KM, 0, -5, -990, ancho=9999, poco=.30); s.capas = [(g, 'fija' if g == pl['cielo'].g else z) for g, z in s.capas + [(pl['cielo'].g, 0)]]
    p('lejos_a', KL, DA, -5, -940, HA, vent=.10); p('lejos_b', KL, DB, -5, -940, HB, vent=.10); p('lejos_c', KL, DC, -5, -940, HC, vent=.10)
    p('agua_c', KL, DC, -5, -890, HC); p('via_a', KV, DA, -3, -960, HA); s.gt = [s.L.group(), s.L.group()]; p('tren', KV, DA, -3, -910, HA, ancho=0, gr=[s.gt[0]], mg=190); p('puente_c', .80, DC, -3, -960, HC); p('via_c', KV, DC, -3, -930, HC); p('tren_c', KV, DC, -3, -900, HC, ancho=0, gr=[s.gt[1]], mg=150)
    p('medio_a', KG[0], DA, -1, -950, HA, vent=.22); p('medio_b', KG[1], DB, -1, -950, HB, vent=.22); p('medio_c', KG[2], DC, -1, -950, HC, vent=.22)
    p('cerca_a', KN, DA, 1, -950, dentro=(-400, 700), nom='cerca_a1', vent=.25); p('cerca_a', KN, DA, 1, -950, dentro=(700, 1700), nom='cerca_a2', vent=.25)
    p('cerca_b', KN, DB, 1, -840, dentro=(-400, 620), nom='cerca_b1'); p('cerca_b', KN, DB, 1, -840, dentro=(620, 1700), nom='cerca_b2'); p('cerca_c', KN, DC, 1, -720, vent=.25)
    p('metro', .20, 1010, 1, -600)
    pega(pl['medio_a'], 'r_medio_a', 1, -985); pega(pl['medio_b'], 'r_medio_b', 1, -985); pega(pl['medio_c'], 'r_medio_c', 1, -985)
    pega(pl['cerca_a1'], 'r_cerca_a', 1, -940, (-400, 700)); pega(pl['cerca_a2'], 'r_cerca_a', 1, -940, (700, 1700)); pega(pl['cerca_b1'], 'r_cerca_b', 1, -840, (-400, 620)); pega(pl['cerca_b2'], 'r_cerca_b', 1, -840, (620, 1700)); pega(pl['cerca_c'], 'r_cerca_c', 1, -720); pega(pl['metro'], 'r_metro', 1, -600)
def faroles_():
    """donde esta cada luz fuerte: (plano, columna de la foto, D0, color, fuerza, ancho). Sirve para sus destellos en el agua."""
    O_, B_, R_ = (1, .64, .27), (.86, .92, 1.), (1, .20, .26)
    return [('cerca_a1', 325, DA, O_, 1., 20), ('cerca_a2', 1158, DA, O_, .9, 18), ('cerca_a2', 1285, DA, O_, 1., 20), ('cerca_b1', 200, DB, O_, 1., 20), ('cerca_b2', 1300, DB, O_, 1., 20), ('cerca_b1', 372, DB, O_, .55, 14), ('cerca_c', 200, DC, O_, .9, 18), ('cerca_c', 40, DC, (1, .82, .52), .8, 34), ('cerca_a1', 120, DA, (1, .80, .50), .75, 46), ('cerca_a1', 20, DA, (1, .80, .50), .75, 40),
            ('medio_a', 430, DA, (1, .80, .50), .6, 24), ('medio_a', 530, DA, (.92, .40, .95), .6, 18), ('medio_a', 878, DA, O_, .8, 16), ('medio_a', 905, DA, (.34, .60, 1), .7, 26), ('medio_a', 965, DA, (.34, .60, 1), .6, 22), ('medio_c', 325, DC, O_, .8, 14), ('medio_c', 443, DC, O_, .55, 9), ('medio_c', 275, DC, (.90, .34, .88), .55, 16), ('metro', 60, 1010, B_, .6, 40)]
def destellos(s):
    """el camino de luz que cada farol y cada vitrina dejan en el asfalto mojado: un velo que baja y astillas horizontales que tiemblan en dos turnos."""
    r = random.Random(12); G = s.rizos
    for n, q, D0, c, v, w in faroles_():
        pl = s.pl.get(n)
        if not pl or not pl.ok: continue
        f = Foto(pl, 1, -485, tramo=(q - 3 * w, q + 3 * w))
        if not f.vive: continue
        f.glow(q, 560, w * 2.1, 52, c, .20 if v > .7 else .12, step=0); f.glow(q, 548, w * .85, 44, c, .30 if v > .7 else .20, step=0); y = 522 + r.uniform(0, 4); i = 0
        while y < 602:
            u = (y - 522) / 80; e = w * (.35 + .75 * r.random()) * (1.15 - .5 * abs(u - .45)); x = q + r.uniform(-.55, .55) * w * (.4 + u); h = r.uniform(.9, 1.9) * (1 + .7 * u); k = 1 if r.random() < .42 else .80; cc = tuple(min(1, a * k * (1.02 if r.random() < .5 else .86)) for a in c)
            f.sub(gr=[G[i % 3]], hd=i % 3 == 2).poly([(x - e, y), (x - e * .35, y - h * .5), (x + e * .5, y - h * .45), (x + e, y + h * .1), (x + e * .25, y + h * .5), (x - e * .5, y + h * .4)], cc, ch=s.ve(.58 if v * r.random() > .28 else .42), step=0); y += r.uniform(2.6, 7.4); i += 1
    s.bucle(.66, [a for g, d in zip(G, (0, .22, .44)) for a in ((d, 901, mov_(g, 1.5, 0, .11, 13)), (d + .11, 901, mov_(g, -1.5, 0, .11, 13)))])
def piedra_(pl, i):
    """un tramo del bordillo con su tira de neon."""
    pega(pl, 'bordillo', 3, -990, ancho=0); f = Foto(pl, 3, -968); f.box(1, 621.4, 80, 629.6, (.030, .016, .022)); f.box(3, 623, 78, 628, NEO, ch=pl.C.lz.r); f.box(4, 624.4, 77, 626.2, (1, .60, .66), ch=pl.C.lz.r); f.glow(40, 626, 62, 17, NEO, .42); f.glow(40, 641, 50, 13, NEO, .30)
def suelo(s):
    """de abajo hacia arriba: agua que refleja el cielo, reflejos de cada capa (en fondo), la luna, asfalto aspero, rayas, bordillo y banqueta."""
    pb = Plano(s, KM, 0, -80, 1445, 1); k = Foto(pb, 1, -999); W0, W1 = -90, 1455
    for a, b, c in ((486, 700, (.158, .156, .172)), (486, 520, (.196, .194, .212))): k.box(W0, a, W1, b, c)
    k.lin((W0, 610), (W1, 610), (W0, 520), (.105, .105, .120), .76); s.pl['luna'] = pb; pega(pb, 'luna1', 1, -962, ancho=0)
    pg = Plano(s, KN, 0, 300, 1210, 1); k = Foto(pg, 1, -999)                   # la avenida del cruce, hacia el fondo
    for a, b, c in ((452, 488, (.170, .176, .196)), (452, 461, (.196, .204, .226)), (478, 488, (.152, .158, .178))): k.box(300, a, 1210, b, c)
    pr = Plano(s, 0, 0, -90, 5400, 1); r = random.Random(21)
    for i in range(4): pega(pr, 'asf%d' % (1 + i % 2), 1, -500, dq=-120 + 1396 * i, ch=s.ve(.58), ancho=360, poco=.3)
    for j in range(-1, 14):                                                    # rayas de la calle gastadas y granitos que brillan, por tramos
        q0 = 400 * j; f = Foto(pr, 1, -470, tramo=(q0, q0 + 400))
        if not f.vive: continue
        for y, c, lo, hi in ((520.8, (.46, .46, .50), 70, 200), (600.2, (.52, .53, .57), 60, 180)):
            q = q0 + r.uniform(0, 8)
            while q < q0 + 392: w = min(r.uniform(lo, hi), q0 + 398 - q); f.box(q, y, q + w, y + 2.2, c, ch=s.ve(.58), step=0); q += w + r.uniform(2, 9)
        for i in range(3): a = q0 + 133.3 * i + 20; f.quad((a + 1, 551), (a + 52, 551), (a + 54, 553.4), (a, 553.4), (.50, .50, .54), ch=s.ve(.58), step=0)
        for _ in range(16): y = r.uniform(524, 598); f.sub(hd=True).disc(q0 + r.uniform(0, 400), y, r.uniform(.7, 1.7), (.62, .66, .74), ry=.62, ch=s.ve(.42), step=0)
    noria14(s, -.62, 492, 5, 3, piedra_); noria14(s, -.80, 492, 5, 3, lambda pl, i: pega(pl, 'banqueta', 3, -999, ancho=0)); pega(pb, 'luna2', 3, -970, ancho=0); avenida(s); destellos(s)
def franja(s):
    """entre los edificios y la calle, pegado al plano de cerca: banquetas, paso peatonal, piso del callejon, tablas y baranda del muelle."""
    p = lambda n, **q: s.pl.__setitem__(n, placa(s, n, KN, 0, 1, -560, **q)); [p(n) for n in ('fr1', 'fr2', 'fr3', 'fr4', 'fr5', 'fr6')]; r = random.Random(5)
    pl = Plano(s, KN, 0, 400, 920, 1); f = Foto(pl, 1, -565, tramo=(400, 920))      # paso peatonal del cruce (entra entero a la vista)
    for i in range(-7, 8) if f.vive else ():
        b, w = 32.4 * i, 9.2; t0, t1 = .814, 1.; t = r.uniform(.84, 1.06); f.quad((655 + b * t0 - w * t0, 487), (655 + b * t0 + w * t0, 487), (655 + b + w, 500), (655 + b - w, 500), tuple(x * t for x in (.42, .43, .47)), step=0)
        if r.random() < .8: u = r.uniform(.2, .8); x = 655 + b * (t0 + (t1 - t0) * u) + r.uniform(-4, 4); y = 487 + 13 * u; f.box(x - r.uniform(3, 7), y - .8, x + r.uniform(3, 7), y + .8, (.17, .18, .21), step=0)
    if f.vive: f.box(418, 502.6, 892, 504.6, (.43, .44, .48)); f.box(560, 502.4, 604, 504.8, (.16, .17, .20), ch=s.ve(.58)); f.box(700, 502.4, 722, 504.8, (.16, .17, .20), ch=s.ve(.42))
    pl = Plano(s, KN, 0, 2831, 4180, 1); O_, L_ = (.050, .050, .060), (.205, .195, .200)      # baranda del muelle, por tramos que entran enteros
    for c in range(4):
        a0, a1 = 2836 + 352 * c, 2836 + 352 * (c + 1); f = Foto(pl, 1, -556, tramo=(a0 - 30, a1 - 30))
        if not f.vive: continue
        for i in range(4):
            a = a0 + 88 * i; f.sub(hd=False).box(a, 462, a + 88, 465.4, O_, step=0); f.box(a, 461.4, a + 88, 462.6, L_, step=0); f.box(a, 479.2, a + 88, 481.2, O_, step=0); f.box(a, 494.0, a + 88, 495.8, O_, step=0); f.k.z += 1; f.box(a - 2.6, 460, a + 2.6, 498, O_, step=0); f.box(a - 2.6, 460, a - 1.4, 498, L_, step=0); f.k.z -= 1
        f.k.z += 2
        for x in (3161, 3431, 3702, 3960):
            if a0 - 30 <= x < a1 - 30: f.box(x - 5, 484, x + 5, 503, (.070, .070, .082)); f.box(x - 7.5, 481, x + 7.5, 485.5, (.105, .104, .118)); f.box(x - 5, 484, x - 3.2, 503, (.20, .19, .20)); f.disc(x, 504, 11, (.03, .03, .04), ry=2.6, ch=s.ve(.58))
        x = 3297
        if a0 - 30 <= x < a1 - 30: f.quad((x - 25, 484), (x + 23, 484), (x + 27, 504), (x - 27, 504), (.105, .104, .115)); f.quad((x - 23, 482.5), (x + 21, 482.5), (x + 23, 487), (x - 25, 487), (.20, .195, .21)); f.disc(x, 505, 30, (.02, .02, .03), ry=2.6, ch=s.ve(.58))
def avenida(s):
    """el cruce visto hacia el fondo: aceras, la primera cebra, la raya que se va a la niebla y las luces de las tiendas en el piso mojado."""
    pl = s.pl['medio_a']; f = Foto(pl, 1, -997, tramo=(300, 1010)); r = random.Random(5); V = 656
    if not f.vive: return
    f.box(300, 452, 1010, 488.5, (.150, .152, .168)); f.lin((V - 175, 488.5), (V - 175, 452), (V + 10, 488.5), (.130, .132, .146), .30); f.glow(V, 456, 150, 34, (.42, .48, .56), .42); f.glow(V, 470, 70, 40, (.46, .52, .60), .30)
    for e in (-1, 1):                                                          # aceras de las esquinas, con su bordillo
        x = lambda d: V + e * d
        f.poly([(x(108), 451.5), (x(360), 451.5), (x(360), 461), (x(150), 457.6), (x(118), 454.4)], (.172, .158, .158)); f.path([(x(108), 451.8), (x(118), 454.6), (x(150), 458), (x(360), 461.4)], 1.5, (.36, .33, .33)); f.path([(x(112), 454.2), (x(120), 456.4), (x(152), 459.8), (x(360), 463.4)], 1.7, (.050, .048, .055))
        for q, w, cc in ((205, 34, (1, .76, .44)), (150, 18, (1, .70, .40)), (262, 26, (1, .78, .48)), (318, 20, (1, .74, .44))): f.glow(x(q), 455, w, 5, cc, .30, step=0)
    f.k.z += 1; f.path([(V - 1.6, 452), (V - 3.6, 488)], 1.3, (.46, .47, .50)); f.path([(V + 1.6, 452), (V + 3.6, 488)], 1.3, (.40, .41, .45))
    for i in range(13):                                                        # cebra lejana
        d = (i - 6) * 17.6; t, b = d * .94, d * 1.10
        if abs(i - 6) < .5: continue
        f.quad((V + b - 5.4, 465.4), (V + b + 5.4, 465.4), (V + t + 4.4, 458.6), (V + t - 4.4, 458.6), (.44, .44, .47) if r.random() < .7 else (.37, .37, .40), step=0)
    f.k.z += 1
    for q, cc, n in ((-128, (1, .74, .42), 5), (-104, (1, .28, .26), 4), (-86, (.82, .42, 1), 4), (88, (1, .34, .72), 4), (112, (1, .24, .26), 6), (134, (1, .30, .28), 5), (208, (1, .62, .32), 6), (252, (.40, .64, 1), 5), (-186, (1, .70, .40), 6), (-232, (1, .72, .42), 5), (300, (.40, .64, 1), 4)):
        for j in range(n): w = r.uniform(3, 9); y = 464 + 25 * (j + r.random()) / n; X = V + q * (1 + .004 * (y - 452)) + r.uniform(-3, 3); f.sub(gr=[s.rizos[j % 3]]).box(X - w, y, X + w, y + r.uniform(1., 1.9), cc, ch=s.ve(.30 if j % 2 else .42), step=0)
def cuentas(s): [print('  %-10s piezas %5d trozos %d capa %2d escalon %d..%d  de %.2f a %.2f s' % q) for q in s.cuenta]
