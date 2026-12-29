"""vida14.py: todo lo que se mueve en la calle: faroles con su halo, tren, puente con sus luces, semaforos, pantallas, arboles con viento, hojas que dan vueltas, gente, coches,
lluvia con sus anillos, vapor, aves y las plantas que pasan pegadas a la camara."""
from calle14 import *
import calle_vida, calle_bucles
O_, HB_ = (1, .62, .27), (.90, .94, 1.)
FE, FC = (.050, .050, .060), (.150, .145, .160)                                # fierro oscuro y su orilla con luz
def halos(s):
    """aire encendido alrededor de cada farol, la luz que cae y las palomillas que le dan vueltas."""
    r = random.Random(6)
    for n, q, y, e in (('cerca_a1', 325, 287, 1.), ('cerca_a2', 1158, 350, .8), ('cerca_a2', 1285, 205, 1.1), ('cerca_b1', 195, 203, 1.1), ('cerca_b2', 1283, 210, 1.1), ('cerca_c', 200, 197, 1.05), ('medio_a', 878, 347, .55), ('medio_c', 325, 286, .6), ('medio_c', 443, 333, .4), ('medio_c', 508, 357, .3), ('medio_c', 560, 376, .22), ('cerca_b1', 311, 335, .35)):
        pl = s.pl.get(n)
        if not pl or not pl.ok: continue
        zl = 1 if n[:5] == 'cerca' else -1; f = Foto(pl, zl, -560 if zl == 1 and n != 'cerca_c' else -690 if zl == 1 else -898, tramo=(q - 90 * e, q + 90 * e))
        if not f.vive: continue
        f.glow(q, y + 6, 92 * e, 74 * e, O_, .30, step=0); f.glow(q, y + 3, 40 * e, 26 * e, (1, .74, .42), .42, step=0); f.k.z += 1; (f.sub(hd=True).glow(q, y + 118 * e, 64 * e, 150 * e, (1, .66, .34), .12) if e > .5 else None)
        if e < .75 or zl != 1: continue
        for d, per, R in ((360, 1.7, 15), (-360, 2.5, 23)):
            g = s.L.group(); c = s.punto(f.k, *f.p(q, y + 8), g); k = f.sub(gr=[g]); [k.disc(q + R * r.uniform(.6, 1.1) * math.cos(a), y + 8 + R * .7 * math.sin(a), 1.25, (1, .90, .70), step=0) for a in (r.uniform(0, 6.28), r.uniform(0, 6.28))]; s.bucle(per, [(0, 1346, rot_(g, c, d, per, 0))])
def trenes(s):
    """el tren va por el viaducto; la luz de sus ventanas pasa parpadeando."""
    T = s.T; E = 1 / E_
    for g, x0, x1, m, ta, tb in ((s.gt[0], -150, 170, .271, T0, T0 + 1168 / 311.58 + .4), (s.gt[1], -120, 90, .395, T0 + 1900 / VX, TF)): T.move(.06, g, x0 * E, -x0 * m * E, 0); T.move(ta, g, (x1 - x0) * E, -(x1 - x0) * m * E, tb - ta)
CERCA = [(828, 276), (838, 297), (848, 304), (858, 309), (870, 313), (881, 316), (890, 318), (906, 317), (916, 314), (927, 311), (937, 307), (947, 303), (959, 297), (970, 291), (981, 284), (994, 276), (1006, 267), (1019, 257), (1033, 246), (1047, 234), (1061, 221), (1077, 206), (1092, 191), (1109, 174), (1119, 165)]
IZQ, DER = [(765, 283), (760, 291), (753, 300), (744, 313), (738, 322), (715, 339), (690, 355), (662, 382)], [(1202, 173), (1226, 180), (1251, 187), (1276, 193), (1302, 198), (1329, 204), (1344, 208), (1380, 219), (1420, 233)]
LEJOS_ = [(836, 309), (850, 313), (880, 318), (947, 318), (995, 295), (1021, 290), (1049, 278), (1064, 268), (1078, 259), (1092, 249), (1107, 237), (1119, 228)]
def puente_vivo(s):
    """cables, focos que titilan, luces de los coches que cruzan y el agua que brilla."""
    pl = s.pl['puente_c']; f = Foto(pl, -3, -932, tramo=(655, 1425)); G = [s.L.group() for _ in range(3)]; piso = lambda x: 366 - (x - 745) * .172; f.sub(hd=True).path(LEJOS_, 1.1, (.17, .175, .20)); [f.path(P, 1.7, (.235, .225, .235)) for P in (CERCA, IZQ, DER)]
    # las torres y los focos del puente tambien se ven en el agua: una mancha oscura que se rompe en rayas y luces que tiemblan
    w = Foto(pl, -3, -986, tramo=(655, 1425)); r = random.Random(41)
    for a, b, y in ((1137, 1247, 429), (777, 842, 420)):
        w.quad((a, y), (b, y), (b + 5, y + 44), (a - 5, y + 44), (.066, .070, .092), ch=s.ve(.58), step=0); w.quad((a + 6, y + 44), (b - 6, y + 44), (b - 10, y + 72), (a + 10, y + 72), (.066, .070, .092), ch=s.ve(.30), step=0)
        for j in range(9): u = r.random(); x = a + (b - a) * r.random(); e = r.uniform(7, 24); w.sub(gr=[s.rizos[j % 3]], z=w.k.z + 1).box(x - e, y + 4 + 60 * u, x + e, y + 5.4 + 60 * u, (.26, .30, .38) if j % 3 else (.05, .055, .075), ch=s.ve(.42), step=0)
    for i in range(20):
        x = 700 + 37 * i + r.uniform(-9, 9); y = 424 + r.uniform(0, 6); q = w.sub(gr=[s.rizos[i % 3]], z=w.k.z + 2, hd=i % 2 == 1); c = (1, .72, .38) if i % 5 else (1, .24, .22)
        for j in range(3): e = r.uniform(2.2, 5.5) * (1 + .3 * j); q.box(x - e, y + 9 * j, x + e, y + 9 * j + 1.7, c, ch=s.ve((.42, .30, .20)[j]), step=0)
    P = CERCA + DER
    for i in range(44):                                                        # tirantes
        x = 842 + 13.2 * i
        if x > 1412: break
        if 1118 < x < 1206: continue
        y = float(np.interp(x, [p[0] for p in P], [p[1] for p in P])); f.line(x, y, x, piso(x), .75, (.150, .148, .165), step=0) if piso(x) - y > 5 else None
    f.k.z += 1
    for i, (x, y) in enumerate(CERCA + IZQ + DER): q = f.sub(gr=[G[i % 3]]); q.disc(x, y, 1.7, (1, .93, .76), step=0); q.glow(x, y, 7, 7, (1, .74, .42), .42, step=0) if i % 2 == 0 else None
    s.bucle(1.35, [(.45 * i + d, 1007, alf_(g, a, .12)) for i, g in enumerate(G) for d, a in ((0, .42), (.14, 1))])
    for i, (ta, v, c, dy) in enumerate(((0, -150, (1, .95, .82), 0), (.5, 130, (1, .16, .16), 2), (1.1, -170, (1, .95, .82), 0), (1.7, 140, (1, .16, .16), 2), (2.2, -140, (1, .95, .82), 0))):
        g = s.L.group(); t0 = T0 + 1620 / VX + ta * .6; d = TF - t0; x0 = 1180 if v < 0 else 800; q = f.sub(gr=[g]); q.disc(x0, piso(x0) - 3 + dy, 1.5, c, step=0); q.disc(x0 + 4, piso(x0) - 3.4 + dy, 1.3, c, step=0); q.glow(x0, piso(x0) - 3 + dy, 8, 5, c, .30, step=0); s.T.move(t0, g, v * d / E_, v * d * .172 / E_, d)
    a = s.pl.get('agua_c'); h = Foto(a, -5, -862); r = random.Random(4)        # brillos en el rio
    for i in range(46): x, y = r.uniform(470, 1300), 418 + 74 * r.random() ** .7; u = (y - 418) / 74; w = r.uniform(3, 11) * (.5 + u); lu = math.exp(-((x - 640) / 95) ** 2); c = mix((.36, .42, .50), (.86, .92, .98), lu) if r.random() < .7 else (.86, .62, .34); h.sub(gr=[s.rizos[i % 3]], hd=i % 2).box(x - w, y - .5, x + w, y + .45, c, ch=s.ve(.58 if lu > .3 else .42), step=0)
def semaforo(s):
    """los dos semaforos del cruce: rojo, y verde cuando entra el golpe; su luz se ve en el piso."""
    pl = s.pl['medio_a']; f = Foto(pl, -1, -897); f2 = Foto(pl, 1, -960); T = s.T; GR, GV = s.L.group(), s.L.group(); t = tq(45, 4); T.toggle(.05, GV, False); T.toggle(t, GR, False); T.toggle(t, GV, True)
    for x0, x1, y in ((517, 588, 350), (822, 708, 355)):
        f.line(x0, y - 22, x0, 462, 3.4, FE); f.line(x0 - .9, y - 22, x0 - .9, 462, .8, (.22, .16, .10), step=0); f.path([(x0, y - 16), (x0 + (x1 - x0) * .5, y - 24), (x1, y - 22)], 2.4, FE); f.box(x1 - 7.5, y - 18, x1 + 7.5, y + 18, (.060, .052, .040)); f.box(x1 - 6, y - 16.5, x1 + 6, y + 16.5, (.155, .118, .046))
        for i, (c, g) in enumerate((((1, .16, .14), GR), ((1, .66, .16), None), ((.22, 1, .56), GV))):
            Y = y - 10.6 + 10.6 * i; f.disc(x1, Y, 4.1, sc(c, .16), step=0)
            if g: q = f.sub(gr=[g]); q.k.z += 1; q.disc(x1, Y, 4.0, c, step=0); q.disc(x1 - .8, Y - .8, 1.7, mix(c, (1, 1, 1), .6), step=1); q.glow(x1, Y, 26, 22, c, .42, step=0); w = f2.sub(gr=[g]); w.glow(x1, 486, 9, 26, c, .30, step=0); [w.box(x1 - a, 474 + 5 * j, x1 + a, 475.4 + 5 * j, c, ch=s.ve(.42), step=0) for j, a in enumerate((5, 3, 6, 4, 2.5))]
def grua14(s):
    """la grua de la ciudad: su cable se mece y arriba parpadea el foco rojo."""
    pl = s.pl['lejos_a']; f = Foto(pl, -5, -895); c = (.060, .072, .098); f.line(484, 118, 484, 262, 1.6, c); f.line(494, 118, 494, 262, 1.6, c); [f.line(484, 130 + 12 * i, 494, 142 + 12 * i, 1., c, step=0) for i in range(11)]; [f.line(494, 130 + 12 * i, 484, 142 + 12 * i, 1., c, step=0) for i in range(11)]; f.box(481, 118, 497, 130, sc(c, 1.3)); f.line(436, 119, 566, 119, 2., c); f.line(489, 96, 489, 119, 2., c); f.line(489, 97, 560, 118, .9, c); f.line(489, 97, 440, 118, .9, c); f.box(436, 119, 450, 128, sc(c, .8)); [f.line(500 + 12 * i, 119, 506 + 12 * i, 113, .9, c, step=0) for i in range(5)]; f.line(500, 113, 556, 113, .9, c)
    g = s.L.group(); o = s.punto(f.k, *f.p(544, 119), g); q = f.sub(gr=[g]); q.line(544, 119, 544, 158, .9, c); q.box(539, 158, 549, 164, sc(c, 1.5)); T = s.T; T.rot(.06, g, o, -5, 0); s.bucle(2 * BAR / 2, [(0, 1346, rot_(g, o, 10, BAR / 2, 13)), (BAR / 2, 1346, rot_(g, o, -10, BAR / 2, 13))])
def balizas(s):
    """focos rojos de las azoteas y las antenas, por turnos."""
    G = [s.L.group(), s.L.group()]; i = 0
    for n, zl, z, P in (('lejos_a', -5, -894, ((489, 95), (553, 150), (967, 158), (1080, 118), (1183, 88), (330, 84))), ('lejos_b', -5, -894, ((555, 163), (612, 262), (505, 214))), ('lejos_c', -5, -894, ((318, 82), (402, 222), (440, 168), (90, 82), (240, 142)))):
        f = Foto(s.pl[n], zl, z)
        for x, y in P: q = f.sub(gr=[G[i % 2]]); q.disc(x, y, 1.9, (1, .22, .22), step=0); q.glow(x, y, 13, 13, (1, .16, .18), .42, step=0); i += 1
    s.bucle(2 * BEAT, [(BEAT * i + d, 1007, alf_(g, a, u)) for i, g in enumerate(G) for d, a, u in ((0, 1, .05), (.16, .12, .30))])
def portico14(s):
    """la armazon sobre el callejon con sus dos pantallas y sus lamparas; debajo se ve caer la luz."""
    pl = s.pl['cerca_b1']; f = Foto(pl, 1, -765, tramo=(196, 780)); T = s.T
    [f.line(206, y, 770, y, 4.6, FE) for y in (131, 187)]; f.line(206, 128.4, 770, 128.4, 1.1, (.215, .205, .225)); f.line(206, 184.6, 770, 184.6, .9, (.150, .142, .158)); X = [206 + 28.2 * i for i in range(21)]
    for i in range(20): f.line(X[i], (131, 187)[i % 2], X[i + 1], (187, 131)[i % 2], 2.3, (.078, .076, .090), step=0)
    f.k.z += 1; [f.box(x - 1.8, 131, x + 1.8, 187, FE, step=0) for x in (262, 375, 558, 760)]
    for i, (a, b, c, d) in enumerate(((390, 148, 527, 224), (602, 148, 725, 216))):
        f.box(a - 2, b - 14, a + 6, b, FE); f.box(d and c - 20, b - 14, c - 14, b, FE); f.box(a, b, c, d, (.115, .110, .124)); f.box(a, b, c, b + 1.4, (.34, .32, .34)); f.box(a + 4.5, b + 4.5, c - 4.5, d - 4.5, (.016, .013, .019)); m, Y = (a + c) / 2, (b + d) / 2; f.glow(m, Y, 86, 54, NEO if i == 0 else (.80, .84, .95), .20)
        if i == 0:
            h = 37.
            for j in range(5):
                x = a + 26 + 21.4 * j; w = j == 0; col = (.96, .95, .97) if w else NEO; ch = s.lz.b if w else s.flechas[j - 1]
                for e in (-1, 1): P = [(x - h * .42, Y + e * h / 2), (x - h * .42 + 15, Y + e * h / 2), (x + 15, Y), (x, Y)]; f.quad(*P, (.20, .19, .21) if w else (.17, .032, .055), step=0); q = f.sub(); q.k.z += 1; q.quad(*P, col, ch=ch, step=0)
            f.k.z += 2
        else: [f.box(m - v, Y - v, m + v, Y + v, cc, **({} if cc[0] < .1 else dict(ch=s.lz.b))) for v, cc in ((13.5, (.95, .95, .97)), (8.8, (.016, .013, .019)))]
    for x in (375, 760): f.box(x - 17, 131, x + 17, 140, (.10, .098, .112)); f.box(x - 15, 138, x + 15, 142, (1, .97, .90), ch=s.lz.c); f.glow(x, 141, 46, 26, (1, .92, .80), .42); f.sub(hd=True).glow(x, 236, 52, 128, (.80, .86, .98), .12)
    # poste de madera del callejon con su transformador, su farol y los cables que se mecen
    f = Foto(pl, 1, -790, tramo=(396, 790)); f.quad((747, 213), (755, 213), (757, 494), (746, 494), (.066, .054, .052)); f.box(747.6, 213, 749.4, 494, (.165, .120, .090), step=0); f.line(722, 229, 778, 233, 4., (.072, .060, .058)); f.line(730, 244, 772, 247, 3., (.066, .055, .054)); [f.box(x - 1.6, 222, x + 1.6, 229, (.26, .27, .30), step=0) for x in (727, 739, 763, 774)]; f.box(757, 258, 771, 284, (.090, .092, .104)); f.box(757, 258, 760, 284, (.17, .165, .18), step=0); f.path([(748, 268), (732, 260), (716, 261)], 2.6, (.090, .076, .072)); f.quad((706, 260), (724, 260), (721, 265), (709, 265), (1, .86, .56), ch=s.lz.c); f.glow(715, 268, 44, 36, O_, .42)
    for i, (y0, y1, sag) in enumerate(((228, 224, 30), (240, 232, 36), (254, 246, 32))): q = f.sub(gr=[s.vi[i]]); q.path([(396 + 351 * u, y0 + (y1 - y0) * u + 4 * sag * u * (1 - u)) for u in (0, .12, .25, .38, .5, .62, .75, .88, 1)], 1.05, (.045, .043, .052))
def copas(s):
    """racimos de hojas encima de los arboles de la foto, para que se muevan con el viento; de ahi se sueltan hojas."""
    r = random.Random(17); s.copas = []
    for n, z, zl, tono, tr, P in (('cerca_b1', -768, 1, .62, (-100, 345), ((-52, 118, 30, 1), (-6, 104, 32, 1), (40, 132, 30, 1), (88, 112, 30, 1), (136, 140, 26, 1), (178, 116, 26, 1), (222, 132, 22, -1), (268, 118, 22, -1), (314, 128, 20, -1), (94, 232, 20, 1), (8, 180, 26, 1))), ('cerca_c', -693, 1, 1.0, (-40, 110), ((8, 262, 26, 1), (44, 282, 26, 1), (18, 316, 28, 2), (58, 330, 24, 2), (30, 372, 24, 2), (66, 366, 18, 2))), ('medio_a', -897, -1, .80, (190, 320), ((222, 344, 19, 1), (252, 334, 20, 1), (284, 346, 18, 1), (236, 374, 18, 1), (272, 378, 18, 1))), ('medio_a', -897, -1, .75, (1050, 1175), ((1088, 318, 22, -1), (1124, 330, 22, -1), (1104, 356, 22, -1), (1142, 362, 18, -1)))):
        pl = s.pl[n]; f = Foto(pl, zl, z, tramo=tr); [calle_vida.racimo(s, f.k, *f.p(x, y), R / E_, r, 6.6 if zl == 1 else 4.6, alto=R > 24, cal=c, den=.8, tono=tono, bola=.62) for x, y, R, c in P]; s.copas.append((f.k, *f.p(P[len(P) // 2][0], P[len(P) // 2][1] + 60), 92))
    calle_vida.caidas(s)
def hojas_viento(s):
    """hojas sueltas que cruzan la calle: caen, planean y dan vueltas segun el aire (trayectoria calculada con arrastre)."""
    r = random.Random(23)
    for i, (t0, y0, e) in enumerate(((84.2, 96, 1.), (85.0, 40, 1.5), (86.1, 120, .9), (86.9, 60, 1.7), (87.9, 110, 1.), (88.7, 30, 1.5), (89.6, 90, 1.1), (90.2, 50, 1.6))):
        v = -330 * (.75 + .35 * e); d = 900 / -v; k = s.movil(t0, t0 + d, 450, -450, 5 if e > 1.3 else 3, z=-90 if e > 1.3 else 860); g = s.L.group(); c = s.punto(k, 0, y0, g); q = k.sub(gr=g); C = r.choice(((.50, .30, .09), (.56, .38, .13), (.38, .17, .08))); a = 4.6 * e; q.poly([(-a, y0), (-a * .3, y0 + a * .42), (a * .5, y0 + a * .34), (a, y0), (a * .4, y0 - a * .40), (-a * .4, y0 - a * .36)], C); q.line(-a * 1.35, y0 - .1, a * .9, y0, .32 * e, sc(C, .5)); tb = min(t0 + d, TF); n = 5; f_ = r.uniform(0, 6.28)
        for j in range(n): u = (tb - t0) / n; s.T.move(t0 + j * u, k.gm, 0, 26 * e * math.sin(f_ + 2.1 * (j + 1)) - 26 * e * math.sin(f_ + 2.1 * j) - 7, u, 13); s.T.rot(t0 + j * u, g, c, (210 + 90 * math.sin(f_ + j)) * (1 if j % 3 else -.5), u, 13)
def gente(s):
    from esqueleto import persona
    for n, q0, v, D0, ta, tb, kw in (('cerca_a1', 214, 15, 0, T0, tq(45, 8), dict()), ('cerca_b1', 300, -14, DB, tq(45, 12), tq(47, 4), dict(abrigo=(.075, .090, .125), pant=(.060, .054, .058), sombrilla=(.085, .100, .135), pelo=(.16, .09, .05))), ('cerca_c', 118, 13, DC, tq(47, 0), TF, dict(abrigo=(.135, .105, .070), sombrilla=(.36, .06, .09)))):
        pl = s.pl[n]; f = Foto(pl, 1, -548, tramo=(q0 - 60, q0 + 60)); g = s.L.group(); k = f.k.sub(gr=[g]); k.Z, k.g, k.t = 2, pl.g, (ta, tb); x, y = f.p(q0, 499); s.T.move(ta, g, v * (tb - ta), 0, tb - ta); k.disc(x, y, 11, (.008, .008, .011), ry=1.5, ch=s.ve(.58)); persona(s, k, x, y, 47, ta, tb, dir=1 if v > 0 else -1, **kw)
def coches_lejos(s):
    """coches que vienen por la avenida: frenan, se clavan de trompa y se quedan esperando; sus faros se ven en el agua."""
    pl = s.pl['medio_a']; T = s.T; r = random.Random(3)
    for i, (x, y, ta, c, x0) in enumerate(((604, 474, T0 - .02, (.115, .040, .052), 640), (712, 470, tq(44, 9), (.062, .072, .098), 670))):
        g, b = s.L.group(), s.L.group(); f = Foto(pl, 1, -958 + 8 * i, gr=[g]); o = s.punto(f.k, *f.p(655, 432), g); p = s.punto(f.k, *f.p(x, y), g, b); f.disc(x, y + .5, 31, (.006, .006, .009), ry=3.4, ch=s.ve(.76)); f.glow(x, y + 13, 34, 17, (1, .94, .80), .30); [f.box(x + a * 19 - w, y + 5 + 4.6 * j, x + a * 19 + w, y + 6.3 + 4.6 * j, (1, .93, .78), ch=s.ve(.58 if j < 2 else .42), step=0) for a in (-1, 1) for j, w in enumerate((6, 4.4, 5.6, 3.4))]
        q = f.sub(gr=[b]); q.k.z += 1; [q.box(x + a * 23 - 4, y - 7, x + a * 23 + 4, y, (.018, .018, .022), step=0) for a in (-1, 1)]; q.poly([(x - 28, y - 3), (x - 28, y - 14), (x - 23, y - 18), (x + 23, y - 18), (x + 28, y - 14), (x + 28, y - 3)], c); q.poly([(x - 21, y - 18), (x - 15, y - 29), (x + 15, y - 29), (x + 21, y - 18)], sc(c, .62)); q.poly([(x - 17.6, y - 18.6), (x - 13.2, y - 27.2), (x + 13.2, y - 27.2), (x + 17.6, y - 18.6)], (.090, .105, .130)); q.quad((x - 10, y - 19), (x - 6, y - 27), (x - 1, y - 27), (x - 5, y - 19), (.20, .22, .26), step=0); q.box(x - 28, y - 14.6, x + 28, y - 13.4, sc(c, 1.9)); q.box(x - 11, y - 9.4, x + 11, y - 5.4, (.022, .022, .027)); q.box(x - 5, y - 8.6, x + 5, y - 5.8, (.40, .40, .38))
        for a in (-1, 1): q.box(x + a * 20 - 5.4, y - 12.4, x + a * 20 + 5.4, y - 7.4, (1, .97, .88), ch=s.lz.c); q.glow(x + a * 20, y - 10, 25, 18, (1, .92, .74), .42)
        d = 1.75; T.scale(.06, g, o, .16, .16, 0); T.toggle(.05, g, False); T.toggle(ta, g, True); T.scale(ta, g, o, 1 / .16, 1 / .16, d, 3, 1.9); T.scale(ta + d - .30, b, p, 1, .90, .22, 3); T.scale(ta + d - .06, b, p, 1, 1.16, .20, 13); T.scale(ta + d + .16, b, p, 1, 1 / (.90 * 1.16), .26, 13)
def lluvia14(s):
    calle_vida.lluvia(s); rnd = random.Random(15); G = [s.L.group() for _ in range(3)]; k = s.ink(INF, -421, 421, 3, z=-905, ky=0); cy = s.L.cam(T0)[2]
    for i in range(30):                                                        # anillos y gotas que rebotan, en la calle y en la banqueta
        y = rnd.uniform(690, 736) if i % 3 == 0 else rnd.uniform(746, 792); e = 1.25 if y < 740 else .55 + (795 - y) / 90; q = k.sub(gr=G[i % 3]); x = rnd.uniform(-420, 420); w = 6.6 * e * rnd.uniform(.7, 1.2); Y = y - 837; q._c(q.la.put(3636, x, Y, w / 25, w * .27 / 25, None, **q._kw(dict(ch=s.ve(.42)))), (.74, .80, .92)); [q.disc(x + a * e, Y + b * e, .42, (.86, .90, 1), ry=.9 * e, step=0, ch=s.ve(.58)) for a, b in ((0, 2.4), (-1.6, 1.4), (1.8, 1.7))]
    P = .48; acts = []
    for i, g in enumerate(G):
        for j in range(2): t = j * P + i * .15; acts += [(t, 1007, alf_(g, 1, 0)), (t, 2067, esc_(g, None, 8, 8, .30, 3)), (t + .12, 1007, alf_(g, 0, .20)), (t + .345, 2067, esc_(g, None, 8, 8, 0, 0, True)), (t + .345, 901, mov_(g, (57, -57)[j], (-3, 3)[j], 0, 0))]
        s.T.at(2067, .06, k51=g, k150=8, k151=8, k153=1, k154=1); s.T.alpha(.06, g, 0)
    s.bucle(2 * P, acts)
def vapor14(s):
    """vapor de coladeras, chimeneas y del aire acondicionado: bocanadas que suben, crecen y se deshacen."""
    r = random.Random(9); G = [s.L.group() for _ in range(4)]; P = 2.4
    for n, zl, z, q0, y0, e in (('cerca_b1', 1, -560, 640, 500, 1.), ('medio_a', -1, -896, 500, 236, .7), ('medio_b', -1, -896, 590, 462, .8), ('cerca_a2', 1, -545, 1190, 505, .9), ('cerca_b2', 1, -545, 935, 420, .5), ('medio_c', -1, -896, 402, 372, .5)):
        f = Foto(s.pl[n], zl, z, tramo=(q0 - 40, q0 + 50))
        if not f.vive: continue
        for i, g in enumerate(G): q = f.sub(gr=[g]); [q.glow(q0 + r.uniform(-5, 5) * e, y0 - (6 + 11 * j) * e, r.uniform(13, 18) * e, r.uniform(11, 15) * e, (.50, .53, .60), .30 if j else .20, step=0) for j in range(2)]
    for i, g in enumerate(G): s.T.alpha(.06, g, 0); s.bucle(P, [(0, 1007, alf_(g, 1, .45)), (0, 901, mov_(g, 13, 46, P - .06, 3)), (0, 2067, esc_(g, None, 2.3, 2.3, P - .06, 3)), (1.1, 1007, alf_(g, 0, 1.15)), (P - .04, 2067, esc_(g, None, 2.3, 2.3, 0, 0, True)), (P - .04, 901, mov_(g, -13, -46, 0, 0))], T0 + i * P / 4)
def frente14(s):
    """lo que pasa pegado a la camara: matas oscuras en la orilla de abajo y las esquinas mas oscuras. Nada tapa por donde va el cubo."""
    al = AL(-1.2)
    for i, Q in enumerate((-363, 1180, 2560, 3980, 5350, 6760, 8100)):         # Q: columna del corte, en pixeles de esta capa
        for n, q in (('mata_d', 1264), ('mata_i', -80)):
            pl = placa(s, n, -1.2, (Q - q) / al, 7, -60, ancho=0, gr=[s.vi[i % 3]], poco=.6); s.capas.append((pl.g, 'fija')) if pl.ok else None
    k = s.ink(INF, -430, 430, 7, z=300, ky=1.); [k.glow(a * 430, b, 270, h, (.002, .003, .006), ch=s.ve(.42)) for a in (-1, 1) for b, h in ((215, 120), (-165, 110))]
def cielo14(s):
    calle_vida.aves(s); calle_bucles.lejos(s); calle_bucles.dirigible(s)
def todo(s): calle_vida.viento(s); calle_bucles.neones(s); calle_bucles.ventanas(s); [f(s) for f in (halos, trenes, puente_vivo, semaforo, grua14, balizas, portico14, copas, hojas_viento, gente, coches_lejos, lluvia14, vapor14, frente14, cielo14)]
