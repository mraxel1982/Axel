"""vida15.py: todo lo que se mueve en la calle, cada cosa anclada a su lugar y a su distancia: faroles con palomillas, coches que frenan en el semaforo y arrancan, gente que cruza,
luces que recorren el puente, cuartos que se prenden, vapor, hojas, lluvia con sus anillos, la grua, las aves y las matas que pasan pegadas a la camara."""
from estacion15 import *
from lejos15 import za
import calle_vida, calle_bucles
O_ = (1, .62, .27)
D_ = lambda t: (t - T0) * VX                                                    # avance de la camara
PASO = 40.4                                                                     # unidades por segundo que camina una persona (a = 1): sus pies no patinan
def faroles15(s):
    """los faroles de la banqueta, con las palomillas que les dan vueltas."""
    r = random.Random(6)
    for W, X, m, h, z, n in ((VA, 469., 1, 372, -668, 1), (VA, 789., 1, 372, -562, 2), (VA, 1721., -1, 362, -562, 2), (VC, 1940., 1, 372, -562, 2)):
        f, q, e = farol(s, W, X, .76, h, m, 1, z, zona='calle'); y = W.y(h - 8, .76)
        for d, R in ((360, 15), (-360, 23))[:n]:
            g = s.L.group(); c = s.punto(f.k, *f.p(q, y), g); k = f.sub(gr=[g]); k.k.z += 1; [k.disc(q + R * r.uniform(.6, 1.1) * math.cos(b), y + R * .7 * math.sin(b), 1.25, (1, .90, .70), step=0) for b in (r.uniform(0, 6.28), r.uniform(0, 6.28))]; s.compas([(0, 1346, rot_(g, c, d / 2, BAR / 2, 0))], 2)
def viaje(s, K, aref, zl, z, W=VA):
    """algo que va o viene por la avenida: K = [(t, X, a)]. Se dibuja a tamano aref, con el suelo en (q, y); un grupo lo lleva y lo hace crecer. Devuelve tintero, q, y, grupo."""
    T = s.T; g = s.L.group(); f = Foto(Plano(s, KM, 0, -80, 1445, zl), zl, z, gr=[g]); at = lambda t, X, a: (W.q(X, a) - D_(t) * E_ * a, W.y(0, a)); q, y = at(*K[0]); o = s.punto(f.k, *f.p(q, y), g); e = K[0][2] / aref
    T.toggle(.05, g, False); T.scale(.06, g, o, e, e, 0); T.toggle(K[0][0], g, True); T.toggle(K[-1][0], g, False)
    for A, B in zip(K, K[1:]):
        (u0, v0), (u1, v1), d = at(*A), at(*B), round(B[0] - A[0], 3); T.move(A[0], g, (u1 - u0) / E_, -(v1 - v0) / E_, d); e = B[2] / A[2]
        if abs(e - 1) > .002: T.scale(A[0], g, o, e, e, d)
    return f, q, y, g
def coches15(s):
    """un taxi que viene por la avenida, frena en la raya, se clava de trompa y arranca con el verde; y un coche que se aleja."""
    T = s.T; Z = lambda u, z0, z1, p: z1 + (z0 - z1) * (1 - u) ** p; tv = tq(45, 4); t0, t1 = T0 - .02, 85.52
    K = [(t0 + (t1 - t0) * u, -66., 1 / Z(u, 7.4, 2.98, 1.8)) for u in (0, .14, .3, .48, .7, 1)] + [(tv + .05, -66., 1 / 2.98)] + [(tv + .05 + d, -66., 1 / (2.98 - 2.7 * d * d)) for d in (.18, .32, .46, .60)]; e = 24.
    f, q, y, g = viaje(s, K, .60, -1, zm(.36) + 40); P = lambda *p: [(q + a * e, y - b * e) for a, b in p]; b = s.L.group(); p = s.punto(f.k, *f.p(q, y), g, b); c = (.62, .41, .09)
    f.disc(q, y, 1.16 * e, (.006, .006, .009), ry=.12 * e, ch=s.ve(.76)); f.k.z += 1; f.glow(q, y + .75 * e, 2.0 * e, .85 * e, (1, .92, .74), .30, step=0); [f.sub(gr=[s.rizos[i % 3]]).glow(q + (a * .74 + d) * e, y + (.42 + .10 * i) * e, w * e, h * e, (1, .93, .78), .58 if i == 0 else .42, step=0) for a in (-1, 1) for i, (d, w, h) in enumerate(((0, .20, .52), (-.09, .07, .62), (.10, .06, .50)))]
    k = f.sub(gr=[b]); k.k.z += 2; [k.box(q + a * .78 * e - .17 * e, y - .28 * e, q + a * .78 * e + .17 * e, y, (.018, .018, .022), step=0) for a in (-1, 1)]; k.poly(P((-1, .10), (-1, .52), (-.88, .68), (.88, .68), (1, .52), (1, .10)), c); k.poly(P((-.76, .68), (-.56, 1.08), (.56, 1.08), (.76, .68)), sc(c, .55)); k.poly(P((-.65, .69), (-.48, 1.01), (.48, 1.01), (.65, .69)), (.090, .105, .130)); k.quad(*P((-.40, .69), (-.24, 1.01), (-.04, 1.01), (-.20, .69)), (.22, .25, .29), step=0)
    k.box(q - e, y - .55 * e, q + e, y - .50 * e, sc(c, 1.5)); k.box(q - .42 * e, y - .42 * e, q + .42 * e, y - .24 * e, (.022, .022, .027)); k.box(q - .97 * e, y - .23 * e, q + .97 * e, y - .10 * e, (.075, .070, .075)); k.box(q - .17 * e, y - .26 * e, q + .17 * e, y - .15 * e, (.46, .46, .42), step=1); k.box(q - .20 * e, y - 1.22 * e, q + .20 * e, y - 1.08 * e, (1, .90, .62), ch=s.lz.c)
    for a in (-1, 1): k.box(q + a * .74 * e - .20 * e, y - .47 * e, q + a * .74 * e + .20 * e, y - .30 * e, (1, .97, .88), ch=s.lz.c); k.glow(q + a * .74 * e, y - .38 * e, .95 * e, .70 * e, (1, .92, .74), .42, step=0)
    for t, v, d, m in ((t1 - .32, .90, .24, 3), (t1 - .08, 1.15, .20, 13), (t1 + .14, 1 / (.90 * 1.15), .26, 13), (tv + .05, 1.09, .20, 3), (tv + .28, 1 / 1.09, .26, 13)): T.scale(t, b, p, 1, v, d, m)      # suspension
    # el que se va
    K = [(T0 - .02 + .2 * i ** 1.35, 66., 1 / (1.78 + 1.62 * .2 * i ** 1.35 + .28 * (.2 * i ** 1.35) ** 2)) for i in range(9)]; e = 24.; f, q, y, g = viaje(s, K, .60, -1, zm(.36) + 30); c = (.085, .100, .145); r_ = (1, .15, .14)
    f.disc(q, y, 1.16 * e, (.006, .006, .009), ry=.12 * e, ch=s.ve(.76)); f.k.z += 1; f.glow(q, y + .5 * e, 1.7 * e, .6 * e, r_, .30, step=0); [f.sub(gr=[s.rizos[i % 3]]).glow(q + (a * .78 + d) * e, y + (.44 + .08 * i) * e, w * e, h * e, r_, .42, step=0) for a in (-1, 1) for i, (d, w, h) in enumerate(((0, .20, .48), (.08, .07, .58)))]
    k = f.sub(); k.k.z += 2; [k.box(q + a * .78 * e - .17 * e, y - .28 * e, q + a * .78 * e + .17 * e, y, (.018, .018, .022), step=0) for a in (-1, 1)]; k.poly(P((-1, .10), (-1, .56), (-.90, .72), (.90, .72), (1, .56), (1, .10)), c); k.poly(P((-.74, .72), (-.54, 1.10), (.54, 1.10), (.74, .72)), sc(c, .6)); k.poly(P((-.62, .73), (-.46, 1.03), (.46, 1.03), (.62, .73)), (.060, .070, .090)); k.box(q - .90 * e, y - .73 * e, q + .90 * e, y - .69 * e, sc(c, 1.9)); k.box(q - .97 * e, y - .25 * e, q + .97 * e, y - .10 * e, (.045, .045, .055)); k.box(q - .18 * e, y - .42 * e, q + .18 * e, y - .29 * e, (.42, .42, .40), step=1)
    for a in (-1, 1): k.box(q + a * .77 * e - .20 * e, y - .58 * e, q + a * .77 * e + .20 * e, y - .43 * e, r_, step=0); k.glow(q + a * .77 * e, y - .50 * e, .80 * e, .60 * e, r_, .42, step=0)
def coches_puente(s):
    """luces de los coches que cruzan el puente: blancas las que vienen, rojas las que se van."""
    W = VC; at = lambda t, a, lado: (W.q(XP(a, lado), a) - D_(t) * E_ * a, W.y(h_tab(a) + 13, a))
    for ta, a0, a1, d, c, lado in ((88.05, .10, .29, 3.4, (1, .95, .82), -76), (88.5, .27, .11, 2.95, (1, .16, .16), -60), (89.2, .12, .29, 2.25, (1, .95, .82), -76), (89.6, .285, .13, 1.85, (1, .16, .16), -60), (90.1, .15, .29, 1.35, (1, .95, .82), -76)):
        n = 5; tb = min(TF, ta + d); K = [(ta + (tb - ta) * i / n, 1 / (1 / a0 + (1 / a1 - 1 / a0) * i / n)) for i in range(n + 1)]; g = s.L.group(); f = Foto(Plano(s, KM, 0, -80, 1445, -3), -3, -938, gr=[g]); q, y = at(ta, K[0][1], lado); s.T.toggle(.05, g, False); s.T.toggle(ta, g, True); [f.disc(q + 4.2 * i, y - .3 * i, 1.7, c, step=0) for i in (0, 1)]; f.glow(q + 2, y, 10, 7, c, .42, step=0)
        for (t, a), (u, b) in zip(K, K[1:]): A, B = at(t, a, lado), at(u, b, lado); s.T.move(t, g, (B[0] - A[0]) / E_, -(B[1] - A[1]) / E_, round(u - t, 3))
def grua15(s):
    """la grua de una obra: su cable se mece y arriba parpadea el foco."""
    a = .09; f = Foto(hoja(s, 'calle', a, -5, velo(s, 0, 1700)), -5, za(a) - 2); c, l = (.058, .070, .096), (.105, .125, .160); m = 803; [f.line(m + d, 152, m + d, 330, 1.7, k, step=0) for d, k in ((-5, c), (5, l))]; [f.sub(hd=True if i % 2 else None).line(m - 5 * (-1) ** i, 160 + 13 * i, m + 5 * (-1) ** i, 173 + 13 * i, 1., c, step=0) for i in range(12)]
    f.box(m - 8, 150, m + 8, 163, l); f.box(m - 12, 155, m - 5, 166, (.30, .27, .17), step=0); f.line(m - 78, 150, m + 34, 150, 2.1, c); f.line(m - 72, 144, m + 4, 144, .9, c); f.line(m, 126, m, 150, 2., c); f.line(m, 127, m - 60, 149, .8, c); f.line(m, 127, m + 30, 149, .8, c); f.box(m + 20, 150, m + 34, 161, c); [f.sub(hd=True if i % 2 else None).line(m - 76 + 9 * i, 150 if i % 2 else 144, m - 67 + 9 * i, 144 if i % 2 else 150, .8, c, step=0) for i in range(8)]
    q = f.sub(gr=[s.focos[0]]); q.k.z += 1; q.disc(m, 125, 1.9, (1, .22, .22), step=0); q.glow(m, 125, 13, 13, (1, .16, .18), .42, step=0); g = s.L.group(); o = s.punto(f.k, *f.p(m - 58, 150), g); q = f.sub(gr=[g]); q.line(m - 58, 150, m - 58, 192, .9, c); q.box(m - 63, 192, m - 53, 199, l); s.T.rot(.06, g, o, -5, 0); s.compas([(0, 1346, rot_(g, o, 10, BAR / 2, 13)), (8, 1346, rot_(g, o, -10, BAR / 2, 13))])
def cuartos15(s):
    """cuartos que se prenden y se apagan: un vidrio oscuro encima de la ventana encendida, o la luz azul de una tele."""
    B2, B3 = s.casas['B2'], s.casas['B3']; O = (.052, .062, .082)
    for F, x, w, a, b, j in ((B2, 150, 47, 195, 268, 0), (B2, 343, 47, 316, 389, 1), (B2, 54, 47, 437, 510, 2), (B3, 396, 62, *PISOS3[0], 3), (B3, 172, 62, *PISOS3[1], 0)): F.r(x - w / 2 + 3, x + w / 2 - 3, a + 3, b - 3.5, O, -.01, 5, gr=[s.vent[j]])
    F, x, w, (a, b) = B2, 247, 47, (316, 389); F.r(x - w / 2 + 3, x + w / 2 - 3, a + 3, b - 3.5, (.20, .30, .46), -.01, 5, gr=[s.vent[4]]); F.brillo(x, (a + b) / 2, 34, 44, (.42, .62, 1), .30, -.01, 5, gr=[s.vent[4]])
def copas(s):
    """de los arboles se sueltan hojas."""
    s.copas = []
    for X, a, h, z in ((-452., .44, 205, 26), (652., .39, 232, 12), (790., .42, 250, 12)): d = 60 / (E_ * a); f = Foto(hoja(s, 'cruce', a, -1, velo(s, X - (ANCHO - VA.V) / (E_ * a) - d, X + VA.V / (E_ * a) + d)), -1, zm(a) + z + 30); s.copas.append((f.k, *f.p(VA.q(X, a), VA.y(h * .45, a)), 100 * a))
    calle_vida.caidas(s)
def gente(s):
    from esqueleto import persona
    for W, zona, a, X, sg, ta, tb, zl, z, kw in ((VA, 'cruce', .40, 120., -1, T0, tq(45, 6), -1, zm(.40) + 30, dict(abrigo=(.17, .13, .10), pant=(.07, .07, .085))), (VA, 'callejon', .66, 1280., -1, tq(45, 0), tq(46, 14) + .13, -1, zm(.66) + 20, dict(abrigo=(.075, .090, .125), pant=(.060, .054, .058), sombrilla=(.085, .100, .135), pelo=(.16, .09, .05))), (VC, 'calle', .74, 1831., 1, tq(46, 0), TF, 1, -552, dict(abrigo=(.135, .105, .070), sombrilla=(.36, .06, .09)))):
        h = hoja(s, zona, a, zl, velo(s, D_(ta), D_(tb))); f = Foto(h, zl, z); g = s.L.group(); k = f.k.sub(gr=[g]); k.Z, k.g, k.t = 2, h.g, (ta, tb); H = 78 * a / E_; x, y = f.p(W.q(X, a), W.y(0, a)); s.T.move(ta, g, sg * PASO * a * (tb - ta), 0, tb - ta); k.disc(x, y, H * .24, (.008, .008, .011), ry=H * .03, ch=s.ve(.58)); persona(s, k, x, y, H, ta, tb, dir=sg, per=BAR / 2, **kw)
def vapor15(s):
    """vapor de coladeras, chimeneas y del aire acondicionado: bocanadas que suben, crecen y se deshacen."""
    r = random.Random(9); G = [s.L.group() for _ in range(4)]; P = BAR * 14.4 / 16
    for W, zona, a, X, h, zl, z, e in ((VA, 'calle', .80, 330., 0, 1, -640, 1.), (VA, 'cruce', .41, -330., 336, -1, zm(.41) + 30, .6), (VA, 'cruce', .41, 420., 410, -1, zm(.41) + 30, .6), (VA, 'calle', .84, 1210., 0, 1, -545, .9), (VA, 'callejon', .60, 1140., 40, -1, zm(.60) + 14, .7), (VC, 'calle', .82, 1590., 0, 1, -545, .8)):
        d = 60 / (E_ * a); f = Foto(hoja(s, zona, a, zl, velo(s, X - (ANCHO - W.V) / (E_ * a) - d, X + W.V / (E_ * a) + d)), zl, z); q0, y0 = W.q(X, a), W.y(h, a)
        for i, g in enumerate(G): q = f.sub(gr=[g]); [q.glow(q0 + r.uniform(-5, 5) * e, y0 - (6 + 11 * j) * e, r.uniform(13, 18) * e, r.uniform(11, 15) * e, (.50, .53, .60), .30 if j else .20, step=0) for j in range(2)]
    for i, g in enumerate(G):
        s.T.alpha(.06, g, 0); s.compas([(4 * i + m, t, q) for m, t, q in ((0, 1007, alf_(g, 1, .40)), (0, 901, mov_(g, 13, 46, P, 3)), (0, 2067, esc_(g, None, 2.3, 2.3, P, 3)), (6, 1007, alf_(g, 0, .95)), (15, 2067, esc_(g, None, 2.3, 2.3, 0, 0, True)), (15, 901, mov_(g, -13, -46, 0, 0)))])
        if i: s.T.move(.06, g, 13, 46, 0); s.T.at(2067, .06, k51=g, k150=2.3, k151=2.3)
def claro15(s):
    """un charco en la banqueta de aca, con la luna adentro: el disco aplastado, su halo y el agua que lo mueve."""
    f = Foto(s.pl['luna'], 3, -970); G = s.rizos; f.glow(648, 657, 128, 26, (.46, .54, .64), .20, step=0); f.k.z += 1
    for x, y, a, b, c in ((640, 657, 74, 13.5, (.052, .060, .074)), (690, 662, 46, 8.5, (.052, .060, .074)), (598, 661, 34, 7, (.052, .060, .074)), (642, 656.4, 71, 12.2, (.110, .132, .162)), (690, 661.6, 43, 7.4, (.110, .132, .162)), (599, 660.6, 31, 6, (.110, .132, .162))): f.disc(x, y, a, c, ry=b, ch=s.ve(.76), step=0); f.k.z += c[0] > .06
    f.k.z += 1; f.glow(648, 656, 46, 15, (.62, .70, .80), .42, step=0); f.k.z += 1
    f.sub(gr=[G[0]]).disc(648, 656, 19.5, (.78, .84, .91), ry=6.4, ch=s.ve(.76), step=0)
    for i, (x, y, w, h, c) in enumerate(((3, 650.1, 9, 1.0, 1), (-3, 662.6, 12, 1.1, 1), (4, 665.0, 6, .8, 1), (-9, 653.8, 12, .75, 0), (9, 657.4, 11, .8, 0), (-4, 660.4, 9, .6, 0), (5, 655.2, 5, 1.7, 2))): u = f.sub(gr=[G[i % 3]]); u.k.z += c != 1; u.disc(648 + x, y, w, ((.110, .132, .162), (.74, .81, .88), (.62, .69, .78))[c], ry=h, ch=s.ve((.58, .58, .42)[c]), step=0)
    f.k.z += 1; [f.sub(gr=[G[(i + 1) % 3]], hd=True).glow(648 + x, 656 + y, w, 2.6, (.44, .52, .62), .42, step=0) for i, (x, y, w) in enumerate(((6, -2, 9), (-8, 2, 10), (40, 3, 14), (-46, 3, 12)))]
def hojas_viento(s):
    """hojas sueltas que cruzan la calle: caen, planean y dan vueltas segun el aire (trayectoria calculada con arrastre)."""
    r = random.Random(23)
    for i, (t0, y0, e) in enumerate(((84.2, 96, 1.), (85.0, 40, 1.5), (86.1, 120, .9), (86.9, 60, 1.7), (87.9, 110, 1.), (88.7, 30, 1.5), (89.6, 90, 1.1), (90.2, 50, 1.6))):
        v = -330 * (.75 + .35 * e); d = 900 / -v; k = s.movil(t0, t0 + d, 450, -450, 5 if e > 1.3 else 3, z=-90 if e > 1.3 else 860); g = s.L.group(); c = s.punto(k, 0, y0, g); q = k.sub(gr=g); C = r.choice(((.50, .30, .09), (.56, .38, .13), (.38, .17, .08))); a = 4.6 * e; q.poly([(-a, y0), (-a * .3, y0 + a * .42), (a * .5, y0 + a * .34), (a, y0), (a * .4, y0 - a * .40), (-a * .4, y0 - a * .36)], C); q.line(-a * 1.35, y0 - .1, a * .9, y0, .32 * e, sc(C, .5)); tb = min(t0 + d, TF); n = 5; f_ = r.uniform(0, 6.28)
        for j in range(n): u = (tb - t0) / n; s.T.move(t0 + j * u, k.gm, 0, 26 * e * math.sin(f_ + 2.1 * (j + 1)) - 26 * e * math.sin(f_ + 2.1 * j) - 7, u, 13); s.T.rot(t0 + j * u, g, c, (210 + 90 * math.sin(f_ + j)) * (1 if j % 3 else -.5), u, 13)
def lluvia14(s):
    calle_vida.lluvia(s); rnd = random.Random(15); G = [s.L.group() for _ in range(3)]; k = s.ink(INF, -421, 421, 3, z=-905, ky=0); cy = s.L.cam(T0)[2]
    for i in range(30):                                                        # anillos y gotas que rebotan, en la calle y en la banqueta
        y = rnd.uniform(690, 736) if i % 3 == 0 else rnd.uniform(746, 792); e = 1.25 if y < 740 else .55 + (795 - y) / 90; q = k.sub(gr=G[i % 3]); x = rnd.uniform(-420, 420); w = 6.6 * e * rnd.uniform(.7, 1.2); Y = y - 837; q._c(q.la.put(3636, x, Y, w / 25, w * .27 / 25, None, **q._kw(dict(ch=s.ve(.42)))), (.74, .80, .92)); [q.disc(x + a * e, Y + b * e, .42, (.86, .90, 1), ry=.9 * e, step=0, ch=s.ve(.58)) for a, b in ((0, 2.4), (-1.6, 1.4), (1.8, 1.7))]
    for i, g in enumerate(G):                                                  # una por semicorchea: el anillo se abre, se apaga y vuelve chico en otro lugar
        s.compas([(4 * j + i + m, t, q) for j in range(2) for m, t, q in ((0, 1007, alf_(g, 1, 0)), (0, 2067, esc_(g, None, 8, 8, .30, 3)), (1, 1007, alf_(g, 0, .20)), (3, 2067, esc_(g, None, 8, 8, 0, 0, True)), (3, 901, mov_(g, (57, -57)[j], (-3, 3)[j], 0, 0)))], 2); s.T.alpha(.06, g, 0)
        if i == 0: s.T.at(2067, .06, k51=g, k150=8, k151=8, k153=1, k154=1)
def frente14(s):
    """lo que pasa pegado a la camara: matas oscuras en la orilla de abajo y las esquinas mas oscuras. Nada tapa por donde va el cubo."""
    al = AL(-1.2)
    for i, Q in enumerate((-363, 1180, 2560, 3980, 5350, 6760, 8100)):         # Q: columna del corte, en pixeles de esta capa
        for n, q in (('mata_d', 1264), ('mata_i', -66)):                       # encimadas: canto con canto se abre una rendija
            pl = placa(s, n, -1.2, (Q - q) / al, 7, -60, ancho=0, gr=[s.vi[i % 3]], poco=.6, mg=60); s.capas.append((pl.g, 'fija')) if pl.ok else None
    k = s.ink(INF, -430, 430, 7, z=300, ky=1.); [k.glow(a * 430, b, 270, h, (.002, .003, .006), ch=s.ve(.42)) for a in (-1, 1) for b, h in ((215, 120), (-165, 110))]
def cielo14(s):
    calle_vida.aves(s); calle_bucles.lejos(s); calle_bucles.dirigible(s)
def todo(s): calle_vida.viento(s); calle_bucles.neones(s); calle_bucles.ventanas(s); [f(s) for f in (faroles15, coches15, coches_puente, grua15, cuartos15, copas, hojas_viento, gente, lluvia14, vapor15, claro15, frente14, cielo14)]
