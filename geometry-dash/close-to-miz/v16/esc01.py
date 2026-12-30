"""esc01.py: inicio (0-15.24 s). Ciudad, puente y agua de noche; malecon en obras que sube en terrazas; dos orbes y, donde iba el tercero, una alcantarilla abierta."""
from urbe17 import *
S16 = BEAT / 4
def terreno(L):
    """alturas del malecon: [(x donde empieza, altura)], al ritmo de los saltos."""
    X = lambda b: L.x(Bt(b)); return [(-450, 0), (X(4) + 88, 30), (X(8) + 96, 60), (X(16) + 118, 150), (X(21) + 112, 180), (X(24) + 88, 210), (X(27) + 88, 240)]
def baranda(k, x0, x1, y, h=44):
    """barandal de fierro: dos largueros, postes y barrotes."""
    c0, c1, c2 = (.024, .021, .023), (.060, .051, .046), (.130, .102, .078); w = x1 - x0; R = k.la.rect; z = k.z; n = max(1, round(w / 62)); p = w / n
    for a in np.arange(x0, x1, 300): b = min(x1, a + 300); m = (a + b) / 2; l = b - a + .4; [R(m, y + v, l, t, c, zo=z + q, gr=k.gr, hd=h_) for v, t, c, q, h_ in ((h, 3.0, c1, 3, False), (h + 1.0, .8, c2, 4, True), (h - 7, 1.6, c0, 2, False), (5, 1.8, c1, 3, False), (5.7, .5, c2, 4, True))]
    for i in range(n * 6):
        if i % 6: R(x0 + i * p / 6, y + h / 2 - 1, .95, h - 12, c0, zo=z + 1, gr=k.gr, hd=i % 2 == 1)
    for i in range(n + 1): x = x0 + i * p; R(x, y + h / 2 + 1, 3.6, h + 5, c0, zo=z + 4, gr=k.gr); R(x - 1.0, y + h / 2 + 1, .7, h + 3, c2, zo=z + 5, gr=k.gr, hd=True); k.la.disc(x, y + h + 5, 2.6, c1, zo=z + 5, gr=k.gr); R(x, y + 1.6, 6.2, 3.4, c1, zo=z + 5, gr=k.gr)
def patas(k, x, y):
    """patas de fierro de la banca, con su luz y su sombra, para que no se vea en el aire."""
    k.la.disc(x, y + 1, 36, (.030, .024, .020), ry=2.6, zo=k.z - 2, gr=k.gr)
    for sg in (-1, 1): k.la.rect(x + sg * 24, y + 11, 3.4, 21, (.115, .095, .080), zo=k.z, gr=k.gr); k.la.rect(x + sg * 24 - .9, y + 11, .9, 21, (.34, .26, .19), zo=k.z + 1, gr=k.gr); k.la.rect(x + sg * 24, y + 1.4, 9, 2.6, (.15, .12, .10), zo=k.z + 1, gr=k.gr)
def puente(lu, p, z):
    """puente colgante con la geometria de b3/s01.py (torres en 98 m, tablero a 15 m), proyectada: cada cable, tirante y viga es una pieza."""
    k = p.tinta(z); TX, HT, ZT = 98., 60., 15.; r = random.Random(6)
    def ct(a, b, q): return HT - 1 - (HT - ZT - 5) * (1 - (2 * q - 1) ** 2) if abs(a) == TX and abs(b) == TX else (HT - 1) * (1 - q) ** 1.9 + (ZT + 1) * (1 - (1 - q) ** 1.9)
    for f_, yy in ((0, 272.), (1, 262.)):
        e = 900 / (30 + yy); P = lambda X, Z: (X * e, (Z - 4.5 + 2.2) * e - 5 + (0 if f_ else 0)); zz = z + f_ * 12; ca = (.24, .160, .115) if f_ else (.130, .095, .078)
        for a, b, n in ((-TX, TX, 22), (-TX, -TX - 170, 17), (TX, TX + 170, 17)):
            Q = [P(a + (b - a) * i / n, ct(a, b, i / n)) for i in range(n + 1)]
            for i, (A_, B_) in enumerate(zip(Q, Q[1:])): t = 1 - .45 * math.sin(math.pi * min(i, n - i) / n); k.la.line(*A_, *B_, 2.1, tuple(v * t for v in ca), zo=zz + 2, gr=k.gr); f_ and k.la.line(A_[0], A_[1] + .7, B_[0], B_[1] + .7, .6, tuple(min(1, v * 1.7 * t) for v in ca), zo=zz + 3, gr=k.gr, hd=True)
            m = 30 if a * b < 0 and abs(b) == TX else 26
            for i in range(1, m): X = a + (b - a) * i / m; x, y0 = P(X, ZT); y1 = P(X, ct(a, b, i / m))[1]; t = .55 + .45 * abs(2 * i / m - 1); k.la.rect(x, (y0 + y1) / 2, .55, y1 - y0, tuple(v * t * (1. if f_ else .7) for v in (.20, .140, .105)), zo=zz + 1, gr=k.gr, hd=not f_)
    e = 900 / 292.
    for x in range(-750, 751, 300): k.la.rect(x, 36, 300.4, 6.2, (.150, .112, .097), zo=z + 20, gr=k.gr); k.la.rect(x, 38.6, 300.4, 1.1, (.29, .215, .165), zo=z + 21, gr=k.gr); k.la.rect(x, 33.4, 300.4, 1.0, (.075, .057, .052), zo=z + 21, gr=k.gr); k.la.rect(x, 26.6, 300.4, 1.4, (.165, .124, .107), zo=z + 20, gr=k.gr)
    n = 0
    for x in np.arange(-820, 820, 11.4): a, b = (26.8, 33.2) if n % 2 else (33.2, 26.8); k.la.line(x, a, x + 11.4, b, .95, (.145, .108, .092), zo=z + 19, gr=k.gr, hd=n % 4 > 1); n += 1
    for sg in (-1, 1): p.imagen('i_torre', sg * -300, 216 - 135, z=z + 26, ancho=0, poco=.4, espejo=sg < 0, sel=lambda P: ~((P[:, 7:10].max(1) < .04) & (P[:, [2, 4]].min(1) > 600) | (P[:, 7:10].max(1) < .04) & (P[:, 0] != 1) & (P[:, 2] > 645)))
    for x in range(-804, 805, 54): k.la.rect(x, 48, .8, 18, (.24, .18, .14), zo=z + 22, gr=k.gr); k.la.disc(x, 57.4, 1.2, (1, .90, .70), zo=z + 23, gr=k.gr); halo(lu, k.sub(z=z + 23), x, 57, 10, 10, (.95, .70, .38), .4, hd=x % 108 == 0)
    g = lu.L.group()                                                           # focos de los cables, prendidos en cadena
    for i in range(1, 11):
        for a, b in ((-TX, TX), (-TX, -TX - 170), (TX, TX + 170)): q_ = i / 11; x, y = (a + (b - a) * q_) * e, (ct(a, b, q_) - 2.3) * e - 5; k.la.disc(x, y + 1.6, 1.1, (1, .95, .82), zo=z + 24, gr=k.gr); halo(lu, k.sub(z=z + 24), x, y + 1.6, 6, 6, (.9, .75, .5), .4, hd=True)
def reflejo_puente(lu, p, z):
    r = random.Random(8); k = p.tinta(z); g = [lu.L.group() for _ in range(3)]
    kp = p.tinta(z + 60)                                                       # el pie de cada torre entra al agua: su orilla mojada y su reflejo partido por las olas
    for cx in (-298, 298):
        for i in range(12): q = i / 11; kp.la.disc(cx + r.uniform(-1.5, 1.5), -15.5 - 38 * q ** 1.25, 32 * (1 - .22 * q) * r.uniform(.9, 1.05), tuple(v * (1 - .72 * q) for v in (.150, .122, .108)), ry=1.9 - .7 * q, zo=z + 60, gr=kp.gr)
    for cx in (-298, 298):
        for i in range(34): q = (i + r.random()) / 34; w = 30 * (1 + .35 * q); k.la.disc(cx + r.uniform(-.22, .22) * w, -20 - 156 * q, w * r.uniform(.42, .60), tuple(v * r.uniform(.7, 1.15) for v in (.100, .073, .060)), ry=1.3 + 1.8 * q, zo=z, gr=k.gr, hd=i % 3 == 1)
    for j, x in enumerate(range(-800, 801, 54)):
        for i in range(5): q = (i + r.random()) / 5; w = 3 + 9 * q; e = k.sub(gr=[g[(i + j) % 3]]); e.la.disc(x + r.gauss(0, 1) * (1 + 3 * q), -12 - 90 * q, w / 2 * r.uniform(.6, 1.2), tuple(v * (1 - .5 * q) for v in (.98, .70, .36)), ry=.45 + .7 * q, zo=z + 2, gr=e.gr, hd=i % 2 == 1)
    for i, a in enumerate(g): f = i * .47; ciclo(lu, 1.42857, [(f, 1007, alf_(a, .15, .4)), ((f + .7) % 1.42857, 1007, alf_(a, 1, .4))])
def fondo(lu):
    L, T, sh = lu.L, lu.T, lu.sh; t0, t1 = lu.t0, lu.t1; Ve = Vent(lu, 5, 3, 1.4)
    s0 = Plano(lu, 0, -5, -990); s0.imagen('i_cielo', poco=.3, ancho=0)
    k = s0.tinta(-988); [k.la.glow(x, 6, a, b, c, ch=lu.ve(v), zo=-988, gr=k.gr) for x, a, b, c, v in ((-40, 470, 120, (.46, .29, .17), .42), (-60, 260, 74, (.60, .37, .20), .30), (330, 220, 60, (.42, .28, .18), .30))]          # resplandor de la ciudad en el cielo bajo
    k = s0.tinta(-955)                                                          # jirones de nube que pasan por delante de la luna
    for i, (x, y, rx, ry, dx) in enumerate(((150, 118, 88, 7, 90), (330, 136, 70, 5, 70), (-190, 96, 120, 8, 80), (40, 70, 130, 6, 60))): g = L.group(); q = k.sub(gr=[g]); [q.la.glow(x + a * rx, y + b * ry, rx * c, ry * d, (.235, .220, .225), ch=lu.ve(.30), zo=-955, gr=q.gr, hd=j == 2) for j, (a, b, c, d) in enumerate(((0, 0, 1, 1), (.6, .7, .7, .8), (-.7, -.5, .6, .7)))]; T.move(t0 + .03, g, dx, 0, round(t1 - t0, 2))
    for i, (x, y) in enumerate(((-300, 150), (-120, 172), (60, 158), (-420, 122), (300, 170))): g = L.group(); q = k.sub(gr=[g]); q.la.disc(x, y, .9, (1, .97, .90), zo=-954, gr=q.gr); q.la.glow(x, y, 5, 5, (.55, .55, .60), ch=lu.ve(.42), zo=-954, gr=q.gr); ciclo(lu, 1.90476, [((i * .43) % 1.9, 1007, alf_(g, .2, .25)), ((i * .43 + .5) % 1.9, 1007, alf_(g, 1, .35))])
    av = L.group(); q = k.sub(gr=[av]); q.la.disc(-330, 96, .9, (1, .25, .15), zo=-953, gr=q.gr); q.la.disc(-326, 96.4, .7, (.95, .95, 1), zo=-953, gr=q.gr); q.la.glow(-330, 96, 5, 5, (1, .2, .1), ch=lu.ve(.58), zo=-953, gr=q.gr); T.move(t0 + .03, av, 420, 46, round(t1 - t0, 2)); ciclo(lu, .95238, [(0, 1007, alf_(av, 1, 0)), (.12, 1007, alf_(av, .15, .1))])
    r = random.Random(11); lz = []; N1 = [(.085, .075, .074), (.102, .082, .069), (.072, .072, .084), (.112, .088, .072), (.080, .067, .060)]
    lib = lambda x, a: a * (.62 if 178 < x < 318 else 1.)                       # delante de la luna los edificios son bajos
    c3 = Plano(lu, .03, -5, -945); T3 = edificios(lu, c3, -560, 560, -4, lambda x: (lib(x, 38), lib(x, 60 + 74 * math.exp(-((x + 60) / 190) ** 2))), N1, -945, r, Ve, (15, 30), (.125, .102, .092), .48, .34, 14, luces=lz)
    c2 = Plano(lu, .04, -5, -900); T2 = edificios(lu, c2, -600, 600, -4, lambda x: (lib(x, 26), lib(x, 44 + 66 * math.exp(-((x - 60) / 130) ** 2) + 46 * math.exp(-((x + 330) / 80) ** 2))), N1, -900, r, Ve, (18, 36), (.118, .095, .083), .26, .44, 22, luces=lz)
    c1 = Plano(lu, .05, -5, -855); edificios(lu, c1, -620, 620, -4, lambda x: (12, 30 + 14 * math.sin(x / 70.) ** 2), [(.120, .090, .068), (.098, .082, .075), (.138, .099, .068), (.082, .072, .072), (.108, .073, .057)], -855, r, Ve, (20, 46), (.110, .088, .074), .08, .52, 26, luces=lz, celda=(3.9, 4.4), hueco=5); orilla(lu, c1, -620, 620, -5, -850, r, lz)
    k = c2.tinta(-862); g = L.group()                                           # luces rojas de las antenas
    for x, y, a in T2 + T3:
        if a: q = k.sub(gr=[g]); q.la.disc(x, y, .9, (1, .16, .10), zo=-862, gr=q.gr); q.la.glow(x, y, 6, 6, (.9, .10, .06), ch=lu.ve(.42), zo=-862, gr=q.gr)
    ciclo(lu, 1.90476, [(0, 1007, alf_(g, 1, .1)), (.7, 1007, alf_(g, .08, .4))])
    ra = Plano(lu, .05, -5, -815); agua(lu, ra, lz, -5, -180, -815, r, 400, 300, 1240)
    mx = 236; g = L.group(); r = random.Random(4)                               # camino de luna sobre el agua (la luna esta en el infinito)
    k0 = s0.tinta(-788)
    for i in range(30): p = (i + .5) / 30; q = k0.sub(gr=[g]); w = (5 + 26 * p) * r.uniform(.5, 1.1); q.la.disc(mx + r.uniform(-1, 1) * (4 + 15 * p), -9 - 120 * p, w / 2, (.80, .74, .64), ry=(.35 + .75 * p), ch=lu.ve(.58), zo=-788 + i % 2, gr=q.gr, hd=i % 3 == 2)
    ciclo(lu, .95238, [(0, 1007, alf_(g, .45, .45)), (.476, 1007, alf_(g, 1, .45))])
    p = Plano(lu, .10, -5, -760); puente(lu, p, -758); k = p.tinta(-728); reflejo_puente(lu, p, -782)    # coches que cruzan el puente
    for sg, c, y, v in ((1, (1, .93, .78), 40.6, 300), (-1, (1, .14, .08), 41.6, -260)):
        g = L.group(); q = k.sub(gr=[g]); x = -820
        while x < 820: x += r.uniform(26, 78); q.la.disc(x, y, .85, c, zo=-728, gr=q.gr); q.la.glow(x, y, 4.5, 3, tuple(.8 * e for e in c), ch=lu.ve(.42), zo=-728, gr=q.gr, hd=True)
        T.move(t0 + .03, g, v, 0, round(t1 - t0, 2))
    g = L.group(); [(q := k.sub(gr=[g])).la.disc(x, 182, 1.1, (1, .18, .10), zo=-727, gr=q.gr) and q.la.glow(x, 182, 9, 9, (.95, .12, .06), ch=lu.ve(.42), zo=-727, gr=q.gr) for x in (-298, 298)]; ciclo(lu, .95238, [(0, 1007, alf_(g, 1, .08)), (.4, 1007, alf_(g, .1, .3))])
    aves(lu, s0, [(-150, 84, .9), (-128, 92, .75), (-176, 97, .8), (-200, 88, .7), (-100, 100, .65)], -720, 330, 60, (.030, .028, .032), s=.9)
    return dict(s0=s0, p=p)
def inicio(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t1 = Bt(32) - .14; TE = terreno(L); x3 = L.x(Bt(28) + 3 * S16); Z0 = x3 + 10; H0, H1 = Z0 + 352, Z0 + 452
    for (x, y), (_, ya) in zip(TE[1:], TE): cam.y(L.t(x) - .24, y + 130, .62, 1, 2)
    lu = Lugar(sh, cam, 'inicio', 0., t1); lu.hoyo = (Z0, H0, H1); fondo(lu); J = Juego(lu, M); NM = piezas('m_muro'); px = NM[2]['px']; hasta = lambda v: (lambda P: np.where(P[:, 0] == 1, P[:, [2, 4, 6]].min(1), P[:, 2] - np.abs(P[:, 4] * np.cos(P[:, 5])) - np.abs(P[:, 3] * np.sin(P[:, 5]))) < (24 + v) * px)
    k = J.p.tinta(-560); kb = J.p.tinta(-600)
    for i, (a, y) in enumerate(TE):                                             # ---- terrazas: la de adelante tapa lo que le sobra a la anterior
        b, y2 = TE[i + 1] if i + 1 < len(TE) else (Z0 - 15, y); x = a + 150; J.solido(a, Z0 if i == len(TE) - 1 else b + 40, y - 40, y)
        while x - 150 < b: d = i and y - TE[i - 1][1]; J.p.imagen('m_muro', x, y - 51, z=-540 + i * 28 if i and x == a + 150 else -568, ancho=0, poco=.5, sel=hasta(134 if d > 40 else 74)); x += 300       # el primer muro de cada terraza va adelante; los demas son iguales y se reciclan
        if i: k.la.rect(a - .6, y - 62, 1.6, 128, (.012, .010, .010), zo=-540 + i * 28 + 27, gr=k.gr); k.la.put(LIN, a - 13, y - 34, 68 / 30, 26 / 30, (0, 0, 0), rot=270, ch=lu.ve(.42), zo=-540 + i * 28 - 1, gr=k.gr)
        baranda(kb.sub(z=-580 + i * 2 - 40), a + 4 if i else a, b - 2, y + 11)
    P = lambda b: X(b) + 67; at = lambda a, b=None: next(y for x, y in reversed(TE) if a >= x)
    # ---- obstaculos al ritmo (cada salto cae en un tiempo)
    def var(x, n, z=-250): y = at(x); J.cosa(f'm_varilla{n}', x, y, z); w = {2: 15, 3: 25}[n]; J.mortal(x - w, x + w, y + 4, y + 21)
    def tambo(x, z=-250): y = at(x); J.cosa('m_tambo', x, y, z); llama(lu, J.p.tinta(z + 20), x, y + 28, 20, 24, seed=int(x)); J.mortal(x - 12, x + 12, y + 3, y + 37)
    def valla(x, z=-250):
        y = at(x); J.cosa('m_valla', x, y, z); J.mortal(x - 22, x + 22, y + 4, y + 30); g = L.group(); q = J.p.tinta(z + 25, gr=[g]); [q.la.glow(x + a, y + 40, 13, 13, (1, .46, .06), ch=lu.ve(.58), zo=z + 25, gr=q.gr) for a in (-19.5, 19.5)]; ciclo(lu, BEAT, [(0, 1007, alf_(g, 1, 0)), (.05, 1007, alf_(g, .1, .3))])
    def caja(n, x, w, h, y=None, z=-260): y = at(x) if y is None else y; J.cosa(n, x, y, z); J.solido(x - w / 2, x + w / 2, y, y + h)
    var(P(2), 2); var(P(6), 3); caja('m_jersey', X(7) + 160, 120, 30)
    tambo(P(10)); valla(P(11)); caja('m_cajon1', X(12) + 128, 34, 30); caja('m_cajon2', X(13) + 130, 62, 60); var(X(14) + 105, 2); tambo(P(15) + 13)
    J.pad(X(16) + 6, 60); valla(P(18)); var(P(19), 3); caja('m_tubos', X(20) + 152, 150, 60); tambo(P(22)); var(P(23), 3); valla(P(25)); tambo(P(26) + 2)
    pd = J.p.tinta(-240); x = X(16) + 6; pd.la.disc(x, 61, 14, (.95, .74, .16), ry=4.5, zo=-240, gr=pd.gr); pd.la.disc(x, 62.4, 11, (1, .93, .50), ry=2.6, zo=-239, gr=pd.gr); halo(lu, pd, x, 72, 22, 20, (.9, .65, .12), .4)
    # ---- final: zanja abierta, dos orbes y la alcantarilla sin tapa
    NC = piezas('corte')[2]; J.p.imagen('corte', Z0 - 15.5 + 278, 240 + (24 - 110) / 2, z=-330, ancho=0, poco=.4); J.solido(Z0 + 315, H0, 130, 240); J.solido(H1, H1 + 90, 130, 240); J.mortal(Z0 + 6, Z0 + 308, 128, 158)
    for i in range(3): J.p.imagen('m_muro', H1 + 88 + 150 + i * 300, 189, z=-360 - i, ancho=0, poco=.5, sel=hasta(66))
    baranda(kb.sub(z=-600), H1 + 60, H1 + 900, 251); J.cosa('m_farol', H1 + 210, 241, -480, poco=.4); halo(lu, J.p.tinta(-445), H1 + 210, 241 + 134, 44, 30, (.95, .74, .42), .4); J.cosa('m_arbol', H1 + 340, 241, -520, poco=.45)
    J.orbe(L.x(Bt(28) + 6 * S16) + 12, 240 + 15 + 44, '36'); J.orbe(L.x(Bt(28) + 9 * S16) + 12, 240 + 15 + 82, '36'); J.cosa('m_tapa', H0 - 62, 240, -200); J.cosa('m_cono', H0 - 118, 240, -190); lu.x3 = x3
    # ---- lo de atras: faroles, arboles, bancas y macetas
    x = -120; j = 0; col = []; malos = [(a - 26, b + 26) for a, b, *_ in M.S if b - a < 200 and a < Z0] + [(a - 10, b + 10) for a, b, *_ in M.M]
    while x < Z0 - 40:
        y = at(x) + 1; J.cosa('m_farol', x, y, -480, poco=.4); q = J.p.tinta(-445); [halo(lu, q, x + s_ * 17.5, y + 134, 30, 30, (.95, .74, .42), .4) for s_ in (-1, 1)]; halo(lu, q, x, y + 6, 74, 15, (.42, .30, .16), .4); j += 1; m = x + 128
        if m < Z0 - 90:
            y = at(m) + 1
            if at(m - 40) == at(m + 40): J.cosa(('m_arbol', 'm_banca', 'm_maceta')[j % 3], m, y, -520 if j % 3 == 0 else -470, poco=.45, **({'espejo': j % 2 == 0} if j % 3 == 0 else {})); j % 3 == 1 and patas(J.p.tinta(-475), m, y + 5)
        x += 262
    x0 = 350                                                                    # ramas oscuras que pasan pegadas a la camara
    pl = Plano(lu, 1.4, 1, 40, ky=1.)
    for i, t in enumerate((2.4, 6.1, 9.7, 13.2)): xx = (lu.cx(t) - pl.cm) * pl.q; pl.imagen('m_arbol', xx, 150 + (12 if i % 2 else 0), ancho=0, poco=1., e=1.55, espejo=i % 2 == 1, tono=lambda c, p: tuple(.50 * v for v in c), sel=lambda P: np.where(P[:, 0] == 1, P[:, [2, 4, 6]].mean(1), P[:, 2]) < 196)
    return lu, J
