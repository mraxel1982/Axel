"""Escenario 2: la misma recta vista al reves, hacia los coches. Pantalla gigante con la corona y MIZ sobre la calle, tribunas a los dos lados, reflectores, ciudad y asfalto mojado.
Comparte la vida (viento, publico, flechas, lluvia, luces) con el escenario 1: los mismos bucles mueven los dos."""
from recta import *
def cielo2(P, t0, t1, W=560):
    """cielo sin luna: resplandor de la ciudad, estrellas, nubes con canto claro y dos reflectores que barren."""
    s, L, T = P.v, P.L, P.T; k = P.tinta(None, 0, orden=9000); rnd = random.Random(15); k.box(-W, -6, W, 360, (.044, .036, .058)); k.lin((-W, -8), (W, -8), (-W, 200), (.205, .172, .230), ch=s.ve(.76)); k.lin((W, 360), (-W, 360), (W, 130), (.013, .011, .020)); G = [L.group() for _ in range(2)]; ST = s.comp('estrellas', 2); k.z += 1
    for i in range(28): a, b = rnd.uniform(-430, 430), rnd.uniform(120, 300); q = k.sub(gr=ST[i % 2]) if i % 3 else k; q.disc(a, b, rnd.choice((.5, .6, .8, 1.0)), (.92, .88, .95), ch=s.ve(rnd.choice((.42, .58, .76))), step=0)
    C1, C2, C3 = (.300, .262, .335), (.142, .122, .168), (.066, .056, .084)
    for a, b, w, h, g, n, f_ in ((-250, 150, 300, 96, 0, 7, 1.0), (240, 158, 320, 104, 1, 7, 1.1), (30, 122, 230, 60, 0, 6, .85), (-420, 104, 200, 62, 1, 5, .8), (420, 110, 220, 66, 0, 5, .8)): nubarron(s, k, a, b, w, h, rnd, sc(C1, f_), sc(C2, .6 + .4 * f_), C3, G[g], (0, 60), n)
    k.z += 2; R_ = []
    for x, a0 in ((-236, -14), (262, 18)):                                     # reflectores
        g = L.group(); c = s.punto(k, x, -6, g); q = k.sub(gr=g); q.z = k.z; a = math.radians(90 - a0); u, w = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        for i in range(6): d = 420 * (i + 1.5) / 6.5; h = 5 + d * .075; q._tri((x + u[0] * d - w[0] * h, -6 + u[1] * d - w[1] * h), (x, -6), (x + u[0] * d + w[0] * h, -6 + u[1] * d + w[1] * h), (.86, .82, .92), q._kw(dict(ch=s.ve(.07))))
        s.luz(q, x, 0, 30, 24, (1, .96, .98), .42); k.z = q.z + 1; R_.append((g, c))
    if s.una('reflector'): s.bucle(BAR, [(d, 1346, rot_(g, c, a * (1, -1)[i], BAR / 2 - .02)) for i, (g, c) in enumerate(R_) for d, a in ((0, 24), (BAR / 2, -24))])
    [T.move(t0, g, dx * (t1 - t0) / 9.5, 0, t1 - t0) for g, dx in zip(G, (-30, 24))]; k.lin((-W, -8), (W, -8), (-W, 90), (.255, .217, .283), ch=s.ve(.42)); return G
def ciudad2(P):
    s = P.v; rnd = random.Random(18); k = P.tinta(300, 0, orden=5000); x = -470
    while x < 470: w = rnd.uniform(18, 42); h = rnd.choice((22, 30, 38, 48, 60)) * rnd.uniform(.8, 1.15); k.box(x, -8, x + w, h, sc((.150, .126, .172), rnd.uniform(.80, 1.05))); k.z += 1; [k.box(a, b, a + rnd.choice((1.8, 3.6, 5.2)), b + 1.7, sc((.86, .66, .44), rnd.uniform(.5, .9)), step=0, ch=s.lz.c) for a, b in ((x + rnd.uniform(2, w - 5), rnd.uniform(8, h - 3)) for _ in range(int(w * h / 260)))]; x += w + rnd.choice((-3, 0, 2, 7))
    k.lin((-480, -10), (480, -10), (-480, 84), (.240, .205, .266), ch=s.ve(.58)); k = P.tinta(110, 0, orden=4000)
    for a, b, t, l, to, lu, ne, an in sorted(((-262, -214, 168, 1, .92, .60, None, 18), (-196, -160, 112, 1, .74, .46, None, 0), (150, 188, 124, -1, .78, .46, None, 0), (206, 262, 196, -1, .96, .66, None, 26), (286, 330, 132, -1, .8, .5, None, 0)), key=lambda q: q[4]): cl.torre(s, k, a, b, t, rnd, l, to, lu, ne, an)
    k.lin((-490, -12), (490, -12), (-490, 66), (.220, .186, .242), ch=s.ve(.76))
def pantalla(P, z=21):
    """puente de luces con una pantalla LED: corona, MIZ y barras que suben y bajan con la musica."""
    s, L, T = P.v, P.L, P.T; e = P.u(z); k = P.tinta(z, 4, exacto=True); Y = lambda m: (m - P.H) * e; X = 7.6 * e; w = .055 * e
    for sg in (-1, 1): x = sg * X; k.box(x - .85 * e, Y(0) - 1, x + .85 * e, Y(.55), (.120, .106, .130)); k.box(x - .85 * e, Y(.47), x + .85 * e, Y(.58), (.300, .270, .315)); armazon(k, x, Y(.5), x, Y(10.4), .95 * e, 11, w=w * 1.5, cruz=True); k.box(x - .5 * e, Y(4.1), x + .5 * e, Y(4.4), ACE); k.box(x - .42 * e, Y(4.16), x + .42 * e, Y(4.34), ROV, ch=s.lz.r); s.luz(k, x, Y(4.25), 1.2 * e, .7 * e, ROV, .42)
    armazon(k, -X - .5 * e, Y(10.5), X + .5 * e, Y(10.5), .8 * e, 26, w=w * 1.4); armazon(k, -X, Y(5.45), X, Y(5.45), .42 * e, 30, w=w * 1.1); k.z += 1; a, y0, y1 = 5.7 * e, Y(6.12), Y(9.82); s.luz(k, 0, (y0 + y1) / 2, a * 1.35, (y1 - y0) * 1.1, (1, .14, .26), .30)
    [k.box(x * e - w, Y(5.45), x * e + w, Y(10.3), ACL) for x in (-4.6, -1.6, 1.6, 4.6)]; k.box(-a - 2, y0 - 2, a + 2, y1 + 2, ACH); k.box(-a - 1, y0 - 1, a + 1, y1 + 1, ACE); k.box(-a, y0, a, y1, (.040, .012, .022)); k.lin((-a, y0), (a, y0), (-a, y0 + (y1 - y0) * .8), (.30, .030, .070), ch=s.ve(.58)); k.z += 1
    B = [L.group() for _ in range(3)]; CE = [s.punto(k, 0, y0 + .4) for _ in (0,)]; n = 6; an = (a - 2.62 * e) / n; hh = y1 - y0                                 # barras del ecualizador: se esconden detras del marco de abajo
    for sg in (-1, 1):
        for i in range(n): x = sg * (2.75 * e + an * (i + .45)); h = hh * (.30, .56, .44, .70, .36, .52)[i]; q = k.sub(gr=B[(i * 2) % 3]); q.z = k.z; q.box(x - an * .36, y0 + .4, x + an * .36, y0 + h, (.92, .10, .20), ch=s.v1, step=0); q.box(x - an * .36, y0 + h + .6, x + an * .36, y0 + h + 1.5, (1, .72, .76), ch=s.v1, step=0)
    P.logo = L.group(); q = k.sub(gr=P.logo); q.z = k.z + 1; corona(q, 0, y0 + hh * .76, 1.45 * e, (1, .90, .92)); s.luz(q, 0, y0 + hh * .76, 2.0 * e, 1.2 * e, (1, .60, .66), .20); texto(q, 'MIZ', 0, y0 + hh * .30, hh * .38, .19 * e, (1, .92, .94), ch=s.lz.b, borde=((1, .16, .28), s.v1, .9)); k.z = q.z; [k.box(-a, y0 + hh * i / 9, a, y0 + hh * i / 9 + .35, (.020, .008, .014), step=0, ch=s.ve(.42)) for i in range(1, 9)]
    s.bucle(BEAT, [(round(d + .012 * i, 3), 2067, esc_(g, CE[0], 1, max(q, 1 / q), u, 3 if q > 1 else 2, q < 1)) for i, (g, A) in enumerate(zip(B, (((0, 1.42, .07), (.09, 1 / 1.90, .20), (.31, 1.90 / 1.42, .14)), ((.03, 1 / 1.45, .10), (.15, 1.95, .07), (.24, 1.45 / 1.95, .20)), ((.01, 1.25, .08), (.11, 1 / 1.70, .15), (.28, 1.70 / 1.25, .16))))) for d, q, u in A])
    lam = s.comp('lam', 3)
    for i in range(9): x = (-6.2 + 1.55 * i) * e; q = k.sub(gr=lam[i % 3]); k.box(x - .30 * e, Y(5.25), x + .30 * e, Y(5.51), (.13, .025, .040)); q.z = k.z + 1; q.box(x - .27 * e, Y(5.28), x + .27 * e, Y(5.48), ROV, ch=s.lz.r); q.box(x - .20 * e, Y(5.34), x + .20 * e, Y(5.42), (1, .62, .66), ch=s.lz.r); s.luz(q, x, Y(5.37), 1.0 * e, .7 * e, ROV, .42); k.z = q.z
def reflejos2(P):
    s = P.v; rnd = random.Random(13)
    for x, w, c in ((-4.4, .9, ROV), (-2.0, .8, (1, .50, .56)), (0, 1.0, (1, .80, .84)), (2.0, .8, (1, .50, .56)), (4.4, .9, ROV)): P.espejo(x, 21, 7.0, w, c, .42, 7)
    for sg in (-1, 1):
        for z, w in ((5.6, .34), (8.6, .32), (12.4, .30)): P.espejo(sg * 6.0, z, 1.5, w, ROV, .42, 5)
    for i in range(34): z = 1.9 * (22 / 1.9) ** rnd.random(); X = rnd.uniform(-6, 6); q = P.piso(z, 5500); a, b = P.P(X, 0, z); q.sub(gr=s.rizos[i % 3]).disc(a, b, rnd.uniform(.10, .30) * P.u(z), rnd.choice(((.50, .44, .54), (.62, .54, .62), (.60, .18, .24), (.70, .50, .34))), ry=max(.25, rnd.uniform(.008, .016) * P.u(z)), ch=s.ve(rnd.choice((.30, .42))), step=0)
    s.una('rizos') and s.bucle(BEAT * 1.5, [(BEAT * .5 * i + d, 901, mov_(g, dx, 0, u)) for i, g in enumerate(s.rizos) for d, dx, u in ((0, 2.6, .30), (.31, -4.4, .24), (.56, 1.8, .14))])
def base2(P, t0, t1, cuenta=False, partes=None):
    for nom, fn in ((nom, fn) for nom, fn in (('cielo', lambda: cielo2(P, t0, t1)), ('ciudad', lambda: ciudad2(P)), ('suelo', lambda: suelo(P, meta=(2.75, 3.05, 3.38), cajon=(3.9, 7.9), cebra=False)), ('pantalla', lambda: pantalla(P)), ('muros', lambda: [muro(P, x, 3.6, 15.0) for x in (-6.9, 6.9)]), ('bucles', lambda: bucles(P)), ('faroles', lambda: faroles(P, ((45, 7.6, 0), (30, 7.6, 0), (15.5, 7.7, 1), (9.4, 7.8, 0)))),
                    ('arboles', lambda: arboles(P, ((48, -10.5, 10, 2, .55, .78), (48, 10.6, 9.4, 2, .55, .78), (30, -11, 10.4, 1, .6, .88), (30, 11.4, 11, -1, .6, .88), (18, 11.8, 11.4, -1, 1.0, 1.05)), 17)), ('edificio', lambda: moderno(P, -9.7, 16)), ('publico', lambda: publico(P, ((22, (7.7, 8.5, 9.3, 10.2, 11.1), 0), (15, (7.6, 8.4, 9.2, 10.1, 11), 1), (10.5, (7.7, 8.5, 9.4, 10.4), 2), (7.2, (7.9, 8.8, 9.8), 2)), ((15, 8.6, ROV), (10.5, 9.2, (.86, .82, .84))), 33)),
                    ('reflejos', lambda: reflejos2(P)), ('vapor', lambda: vapor(P, ((19, -5.6), (19, 5.8), (11, 6.4), (11, -6.4)))), ('lluvia', lambda: lluvia(P)), ('vaiven', lambda: vaiven(P))) if partes is None or nom in partes):
        P.extra = [] if nom in LEJOS else [P.parte('recta')]; n, m = len(P.obs), len(P.L.new); fn()
        if cuenta: print(f'   {nom:12} piezas {len(P.obs) - n:5} triggers {len(P.L.new) - m - len(P.obs) + n:4}')
    P.extra = []
def prueba(sh):
    t0, t1 = tq(50), tq(51); P = Plato(sh, t0, runs=[(t0, t1)], H=.46); base2(P, t0, t1, True); P.cierra(); P.filma(t0, t1, [(t0, 0, .46, 1.5, 0, -40), (tq(50, 8), 0, .46, 1.0, 0, -50), (t1, .8, .9, 1.0, 0, -60)]); print('niveles', P.niveles, 'objetos', P.n)
