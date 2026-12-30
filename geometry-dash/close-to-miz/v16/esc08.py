"""esc08.py: calle de casas normales al anochecer (61-64.8 s) hasta la puerta de la fiesta."""
from esc07 import *
import json, os
from gente17 import Persona
HC_ = 3.6
CAS = None
def arboles_lejos(lu, k, x0, x1, y, seed, c, luz=(1, .74, .40)):
    """hilera lejana: copas y techos en sombra con ventanitas prendidas."""
    r = random.Random(seed); x = x0
    while x < x1:
        if r.random() < .55: R = r.uniform(13, 24); [k.la.disc(x + a * R, y + R * b, R * e, sc1(c, r.uniform(.8, 1.25)), ry=R * e * .85, zo=k.z + 1, gr=k.gr, hd=e < .7) for a, b, e in ((0, .9, 1), (-.6, .5, .66), (.62, .55, .7), (.1, 1.5, .62))]; k.la.rect(x, y + R * .2, 3, R, sc1(c, .7), zo=k.z, gr=k.gr); x += R * 1.5
        else:
            w, h = r.uniform(44, 66), r.uniform(20, 34); q = sc1(c, 1.35); k.la.rect(x + w / 2, y + h / 2, w, h, q, zo=k.z + 2, gr=k.gr); k.la.tri((x - 4, y + h), (x + w + 4, y + h), (x + w / 2, y + h + 17), sc1(c, .8), zo=k.z + 3, gr=k.gr); [k.la.rect(x + w * u, y + h * .55, 5, 7, luz if r.random() < .7 else sc1(c, .6), zo=k.z + 4, gr=k.gr) for u in (.25, .5, .75)]; x += w + 6
    [k.la.rect(a + 150, y - 30, 303, 62, c, zo=k.z, gr=k.gr) for a in np.arange(x0 - 40, x1, 300)]
def ventanas_casa(lu, p, x0, yh, n, Z, HC=HC_, V=None):
    """ventanas con marco, cortinas y persianas, dibujadas pieza por pieza donde las puso el modelo. yh: el horizonte."""
    r = random.Random(7 + int(x0))
    for x, y, z, w, h, m, pe in json.load(open(os.path.dirname(os.path.abspath(__file__)) + f'/pz/{n}.json')):
        s = 900. / (30 + y); X, Y, w, h = x0 + x * s, yh + (z + h / 2 - HC) * s, w * s, h * s; k = p.tinta(Z, tramo=(X - w / 2 - 14, X + w / 2 + 14))
        if not k.vive: continue
        re = lambda a, b, c, d, co, z_, hd=False, gr=(): k.la.rect(X + a, Y + b, c, d, co, zo=Z + z_, gr=k.gr + list(gr), hd=hd); bl = (.47, .43, .42)
        re(0, 0, w + 3.4, h + 3.4, bl, 0); re(0, -h / 2 - 2.2, w + 6, 1.8, (.56, .51, .49), 1); re(0, -h / 2 - 3.6, w + 5, 1., (.14, .12, .13), 1, True)
        if pe: [(re(sg * (w / 2 + 5.4), 0, 6., h + 2, (.055, .115, .120), 0), re(sg * (w / 2 + 5.4), 0, 4.2, h - 1, (.080, .155, .160), 1, True)) for sg in (-1, 1)]
        if m == 'vid': re(0, 0, w, h, (.060, .066, .094), 1); k.la.quad((X - w * .40, Y - h * .1), (X - w * .1, Y + h * .46), (X + w * .24, Y + h * .46), (X - w * .40, Y - h * .42), (.20, .17, .22), zo=Z + 2, gr=k.gr)
        else:
            a, b, c = dict(v_luz=((1., .74, .42), (.80, .46, .20), (.62, .33, .16)), v_luz2=((1., .82, .56), (.86, .58, .32), (.64, .40, .22)), v_tele=((.30, .42, .66), (.16, .22, .40), (.12, .15, .28)))[m]; re(0, 0, w, h, a, 1); re(0, h * .27, w, h * .46, b, 2)
            [re(sg * w * .37, 0, w * .24, h, c, 3) for sg in (-1, 1)]
            if r.random() < .5: k.la.disc(X + w * .12, Y + h * .02, 2.3, (.12, .07, .06), zo=Z + 3, gr=k.gr); re(w * .12, -h * .30, 7, h * .40, (.12, .07, .06), 3)
            m != 'v_tele' and k.la.glow(X, Y, w * 1.05, h, (1, .62, .30), ch=lu.ve(.20), zo=Z + 6, gr=k.gr)
        re(0, 0, 1., h, bl, 4); re(0, 0, w, 1., bl, 4)
        w > 24 and [re(sg * w / 4, 0, .8, h, bl, 4, True) for sg in (-1, 1)]
def club_vivo(lu, p, x, y, Z, e=1., gr=()):
    """neon de la nota, y la puerta abierta con luces y gente bailando adentro. (x, y): el piso de la puerta."""
    L = lu.L; s = 29.2 * e; g = L.group(); G = [L.group() for _ in range(2)]; k = p.tinta(Z, gr=list(gr)); q = p.tinta(Z + 6, gr=[g, *gr]); PT = lambda a, z: (x + a * s, y + z * s); cz = 6.9
    tr = lambda P, w, c, zo, tin, **kv: [tin.la.line(*PT(*a), *PT(*b), w * e, c, zo=zo, gr=tin.gr, **kv) for a, b in zip(P, P[1:])]
    N = [(-.25, cz - .55), (-.25, cz + .75), (.90, cz + 1.), (.90, cz - .35)]; N2 = [(-.25, cz + .45), (.90, cz + .70)]
    for c, w, zo, t in (((.30, .05, .14), 5.4, Z, k), ((1, .20, .48), 4.4, Z + 6, q), ((1, .82, .90), 1.8, Z + 8, q)):
        tr(N, w, c, zo, t); tr(N2, w, c, zo, t); [t.la.disc(*PT(a, b), (.36 * s if w > 2 else .24 * s), c, zo=zo, gr=t.gr) for a, b in ((-.55, cz - .55), (.60, cz - .35))]
    for j in range(2):
        A = [(.15 + (1.55 + j * .28) * math.cos(a), cz + .1 + (1.55 + j * .28) * math.sin(a)) for a in np.linspace(.6 + j * .1, 2.5 - j * .1, 9)]; tr(A, 3.4, (.16, .46, .95), Z + 6, q); tr(A, 1.2, (.80, .93, 1), Z + 8, q)
    [q.la.glow(*PT(a, b), c * s, d * s, co, ch=lu.ve(v), zo=Z + 5, gr=q.gr) for a, b, c, d, co, v in ((.3, cz + .1, 2.7, 2., (1, .16, .42), .42), (.15, cz + 1.7, 2.2, .9, (.18, .50, 1), .30))]
    # puerta
    k.la.rect(x, y + 1.55 * s, 2.36 * s, 3.1 * s, (.105, .018, .055), zo=Z, gr=k.gr); k.la.glow(x, y + 1.9 * s, 1.2 * s, 1.5 * s, (.95, .16, .42), ch=lu.ve(.42), zo=Z + 1, gr=k.gr)
    for i, h in enumerate(G):
        t = p.tinta(Z + 2, gr=[h, *gr]); c = ((1, .24, .55), (.26, .60, 1))[i]; [t.la.tri(PT(a, 3.08), PT(b - .22, .1), PT(b + .22, .1), c, ch=lu.ve(.42), zo=Z + 2, gr=t.gr) for a, b in (((-.5, .5), (.7, -.8)) if i else ((.1, -.6), (.6, .85)))]; t.la.glow(x, y + .3 * s, 1.1 * s, .5 * s, c, ch=lu.ve(.58), zo=Z + 2, gr=t.gr)
    ciclo(lu, 2 * BEAT, [(d + i * BEAT, 1007, alf_(h, v, u)) for i, h in enumerate(G) for d, v, u in ((0, 1, .03), (.12, .12, .3))]); ciclo(lu, BEAT, [(0, 1007, alf_(g, 1, .03)), (.09, 1007, alf_(g, .62, .34))])
    for i, a in enumerate((-.72, -.1, .62)):                                    # siluetas que brincan con la musica
        h = L.group(); t = p.tinta(Z + 4, gr=[h, *gr]); c = (.035, .012, .028); f = 1.32 + .1 * (i % 2); t.la.disc(*PT(a, f + .18), .15 * s, c, zo=Z + 4, gr=t.gr); t.la.quad(PT(a - .24, f), PT(a + .24, f), PT(a + .17, .55), PT(a - .17, .55), c, zo=Z + 4, gr=t.gr); [t.la.line(*PT(a + sg * .1, .6), *PT(a + sg * .15, 0), .15 * s, c, zo=Z + 4, gr=t.gr) for sg in (-1, 1)]; sg = 1 if i % 2 else -1; t.la.line(*PT(a + sg * .2, f - .05), *PT(a + sg * .42, f + .42), .10 * s, c, zo=Z + 4, gr=t.gr); t.la.line(*PT(a - sg * .2, f - .05), *PT(a - sg * .44, f - .32), .10 * s, c, zo=Z + 4, gr=t.gr)
        ciclo(lu, BEAT, [((i % 2) * BEAT / 2, 901, mov_(h, 0, 3.2 * e, BEAT * .25, 3)), ((i % 2) * BEAT / 2 + BEAT * .25, 901, mov_(h, 0, -3.2 * e, BEAT * .25, 2))])
    k.la.glow(x, y + 2, 2.4 * s, .5 * s, (1, .22, .46), ch=lu.ve(.42), zo=Z + 9, gr=k.gr)
def casas(sh, cam, M):
    L, T = sh.L, sh.T; X = lambda b: L.x(Bt(b)); t0, t1 = Bt(128) + .04, Bt(136); Y0 = 270; CY = Y0 + 130; cam.y(t0 - .01, CY, 0); cam.z(t0 - .01, 1., 0); sh.velo(t0, .16, .30, (.26, .16, .14), 1.)
    lu = Lugar(sh, cam, 'casas', t0, t1); lu.cy = CY; J = Juego(lu, M); r = lu.rnd; P = lambda b, w=101: X(b) + w; W = lambda q: (L.x(t1) - L.x(t0)) * q + 760; Pl = lambda q, zl, z, **k: Plano(lu, q, zl, z, **k)
    # cielo del anochecer
    p = Plano(lu, 0, -5, -999, ky=1.); k = p.tinta(-999); cielo(k, [(-330, (.60, .30, .17)), (-60, (.93, .52, .27)), (-10, (.80, .44, .33)), (60, (.46, .31, .38)), (140, (.23, .20, .33)), (330, (.10, .11, .22))]); cirros(lu, k, -360, 360, 20, 130, 9, (.98, .56, .36), (.40, .24, .30), z=-980, seed=4, L_=130, op=.42); G = [L.group() for _ in range(3)]
    for i in range(26): q = p.tinta(-985, gr=[G[i % 3]]); q.la.disc(r.uniform(-355, 355), r.uniform(80, 165), r.uniform(.5, 1.05), (1, .95, .88), zo=-985, gr=q.gr, hd=i % 3 == 0)
    [ciclo(lu, 1.90476, [(i * .5, 1007, alf_(g, .35, .7)), ((i * .5 + .95) % 1.9, 1007, alf_(g, 1, .7))]) for i, g in enumerate(G)]; aves(lu, p, [(-60, 70, .7), (-78, 77, .6), (-92, 72, .62), (-44, 78, .58)], -960, 330, 26, (.10, .07, .09))
    p = Pl(.22, -5, -930); arboles_lejos(lu, p.tinta(-930), -W(.22) / 2, W(.22) / 2, -52, 3, (.17, .125, .15)); k = p.tinta(-915); [k.la.glow(x, -44, 190, 30, (.86, .46, .28), ch=lu.ve(.30), zo=-915, gr=k.gr) for x in np.arange(-W(.22) / 2, W(.22) / 2, 170)]
    p = Pl(.37, -5, -905); arboles_lejos(lu, p.tinta(-905), -W(.37) / 2, W(.37) / 2, -62, 11, (.105, .085, .10))
    # casas de enfrente
    p = Pl(.56, -5, -860); m = int(math.ceil(W(.56) / 1030)); xs = [(i - (m - 1) / 2) * 1030 for i in range(m)]
    for x in xs:
        p.imagen('h_fila', x, 2, z=-860, ancho=260, poco=.45); ventanas_casa(lu, p, x, -22, 'h_fila', -835); p.imagen('h_arbs', x, 2, z=-825, ancho=260, poco=.4); k = p.tinta(-800)
        for a in (-405, 229): k.la.glow(x + a, 13, 26, 20, (1, .74, .42), ch=lu.ve(.58), zo=-800, gr=k.gr); k.la.tri((x + a - 1, 12), (x + a + 1, 12), (x + a + 34, -58), (1, .70, .38), ch=lu.ve(.12), zo=-801, gr=k.gr); k.la.tri((x + a - 1, 12), (x + a - 34, -58), (x + a + 34, -58), (1, .70, .38), ch=lu.ve(.12), zo=-801, gr=k.gr); k.la.glow(x + a, -60, 60, 12, (1, .70, .38), ch=lu.ve(.30), zo=-801, gr=k.gr)
        for a, b in ((-476, 8), (-346, -40), (171, -40), (430, -40)): g = L.group(); q = p.tinta(-802, gr=[g], tramo=(x + a - 20, x + a + 20)); q.vive and (q.la.glow(x + a, b, 17, 15, (.45, .66, 1), ch=lu.ve(.42), zo=-802, gr=q.gr), ciclo(lu, .95238, [(0, 1007, alf_(g, .2, .08)), (.21, 1007, alf_(g, .9, .1)), (.44, 1007, alf_(g, .4, .05)), (.62, 1007, alf_(g, 1, .12))]))
        for a, b in ((-328, 70), (-196, 25), (44, 70)): q = p.tinta(-870, tramo=(x + a - 20, x + a + 60)); q.vive and vapor(lu, q, x + a, b, 46, 7, seed=int(a) % 7, op=.42, c=(.62, .46, .44), dx=20, per=2.857)
    # quien pasa por la banqueta de enfrente y un coche con los faros prendidos
    p = Pl(.67, -5, -790)
    for i, (b, d) in enumerate(((129.5, 1), (131.3, -1), (133.2, 1), (135., -1))): t = Bt(b); x = (lu.cx(t) - p.cm) * p.q + (60 if d > 0 else 150); g = L.group(); Persona(lu, p.tinta(-790 + i * 20), x, -94, 34, 'camina', dir=d, seed=i + 40, gr=[g], luz=(.80, .62, .58)); T.move(t0 + .05, g, d * 30 * (t1 - t0), 0, round(t1 - t0, 2))
    p = Pl(.79, -3, -700)
    for i, (b, sg) in enumerate(((130.6, 1), (133.6, -1))):
        t = Bt(b); x = (lu.cx(t) - p.cm) * p.q; v = 150 * sg; g = L.group(); X0 = x - v * (t - t0); k = p.tinta(-690, gr=[g]); p.imagen('h_carro', X0, -92, z=-700, e=.78, ancho=0, poco=.3, gr=[g], espejo=sg < 0, tono=None); f = X0 + sg * 58; k.la.glow(f, -94, 15, 10, (1, .90, .66), ch=lu.ve(.76), zo=-660, gr=k.gr); k.la.tri((f, -94), (f + sg * 150, -76), (f + sg * 150, -118), (1, .84, .56), ch=lu.ve(.20), zo=-661, gr=k.gr); k.la.glow(f + sg * 80, -116, 80, 8, (1, .84, .56), ch=lu.ve(.42), zo=-661, gr=k.gr); k.la.glow(X0 - sg * 58, -92, 11, 8, (1, .10, .06), ch=lu.ve(.58), zo=-660, gr=k.gr); T.move(t0 + .05, g, v * (t1 - t0), 0, round(t1 - t0, 2))
    # cerca blanca, jardin y pasto
    p = Pl(.86, -3, -600); m = int(math.ceil(W(.86) / 754)); H = piezas('h_cerca')[2]; [p.imagen('h_cerca', (i - (m - 1) / 2) * 754 + 60, -120 + H['h'] / H['px'] / 2 - 12, z=-600 + i % 2 * 30, ancho=190, poco=.4) for i in range(m)]; luciernagas(lu, Pl(.9, -3, -520), -520, [(r.uniform(-W(.9) / 2, W(.9) / 2), r.uniform(-100, -40)) for _ in range(9)], (1, .86, .36))
    x = X(128) - 420; i = 0
    while x < X(136) + 420: J.cosa('h_suelo', x + 180, Y0, -420 + (i % 2) * 20, poco=.4); x += 360; i += 1
    J.solido(X(128) - 400, X(136) + 500, Y0 - 60, Y0); k = J.p.tinta(-425); [k.la.rect(a, Y0 + 5, 402, 12, (.20, .22, .09), zo=-425, gr=k.gr) for a in np.arange(X(128) - 300, X(136) + 500, 400)]
    # lo que se juega
    def rosal(x, y=Y0): J.mortal(x - 23, x + 23, y, y + 23); g = L.group(); J.cosa('h_rosal', x, y, -230, gr=[g]); mece(lu, g, 1.6, 0, 1.90476, fase=x % 1.8)
    def asador(x, y=Y0): J.mortal(x - 11, x + 11, y, y + 36); J.cosa('h_asador', x + 4, y, -230); llama(lu, J.p.tinta(-228), x, y + 23, 30, 20, 3, int(x) % 9)
    def seto(x0, x1, h):
        n = 'h_seto' if h == 30 else 'h_seto2'; m = max(1, round((x1 - x0) / 90)); l = (x1 - x0) / m; J.solido(x0, x1, Y0, Y0 + h); [J.cosa(n, x0 + (j + .5) * l, Y0, -260 + j * 3, espejo=j % 2 == 1) for j in range(m)]
    rosal(P(129)); c = llega(L, 130, 30); seto(c - 46, X(131) + 8, 30); rosal(c - 78); xc = llega(L, 131, 30) + 22; J.cosa('h_carro', xc, Y0, -250); J.solido(xc - 66, xc + 8, Y0, Y0 + 60); J.solido(xc + 8, xc + 72, Y0, Y0 + 36); k = J.p.tinta(-224); k.la.glow(xc + 74, Y0 + 30, 16, 11, (1, .88, .60), ch=lu.ve(.58), zo=-224, gr=k.gr); k.la.tri((xc + 72, Y0 + 30), (xc + 190, Y0 + 46), (xc + 190, Y0 + 2), (1, .84, .56), ch=lu.ve(.20), zo=-225, gr=k.gr)
    o, c = doble(L, 133, 133.5, 0); J.orbe(o[0], Y0 + 15 + o[1]); J.cosa('h_botes', X(133) + 86, Y0, -240); J.mortal(X(133) + 58, X(133) + 114, Y0, Y0 + 28); asador(X(133) + 170); rosal(X(133) + 232); [J.cosa('h_pilar', x, Y0, -300) for x in (X(129) + 230, X(132) + 150)]; asador(P(135) - 20); rosal(P(135) + 26)
    xf = X(136) + 24; J.cosa('h_club', xf, Y0, -480, poco=.35); club_vivo(lu, J.p, xf, Y0, -450); k = J.p.tinta(-430); g = L.group(); q = k.sub(gr=[g]); q.la.glow(xf, Y0 + 210, 110, 80, (1, .16, .42), ch=lu.ve(.42), zo=-440, gr=q.gr); q.la.glow(xf, Y0 + 40, 70, 60, (1, .30, .44), ch=lu.ve(.42), zo=-440, gr=q.gr); ciclo(lu, BEAT, [(0, 1007, alf_(g, 1, .04)), (.10, 1007, alf_(g, .35, .34))])
    hojas(lu, Pl(.2, 5, 20), 20, 5, seed=4, cs=((.62, .34, .10), (.50, .26, .08), (.40, .36, .12)))
    return lu, J
