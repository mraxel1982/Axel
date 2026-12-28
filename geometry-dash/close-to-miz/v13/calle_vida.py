"""Lo que esta vivo en la calle: el viento en los arboles y en las matas, hojas que caen, faroles con palomillas, lluvia, vapor, pajaros, el gato, el semaforo y las ventanas.
El viento son tres grupos (la rafaga pasa de uno a otro) que comparten TODOS los arboles: un solo bucle de triggers mueve cientos de hojas."""
from calle import *
from calle_suelo import lampara, espejo
from calle_casas import Fuga, QG, ZC, A0, A1, B0, B1, C0, C1
TR, TH = (.050, .038, .034), (.150, .104, .074)                                # tronco y su canto de luz
VER = dict(o=(.026, .037, .030), m=(.066, .088, .058), c=(.140, .168, .098), cal=(.52, .38, .14), lun=(.20, .26, .25))
def viento(s):
    """una rafaga por compas: los racimos altos se mueven mas, y cada hoja tiembla sobre si misma."""
    if hasattr(s, 'vi'): return
    L = s.L; s.vi, s.va, s.hj = [[L.group() for _ in range(3)] for _ in range(3)]; B = BAR
    s.bucle(B, [(.10 * p + d, 901, mov_(s.vi[p], x, y, u, 13)) for p in range(3) for d, x, y, u in ((0, 3.4, -.7, .52), (.54, -4.6, .9, .74), (1.30, 1.2, -.2, .50))])
    s.bucle(B, [(.08 * p + d, 901, mov_(s.va[p], x, y, u, 13)) for p in range(3) for d, x, y, u in ((.04, 2.6, -.6, .40), (.46, -1.9, .4, .44), (.92, 1.5, -.4, .34), (1.28, -2.2, .6, .52))])
    s.bucle(BEAT, [(.05 * p + d, 901, mov_(s.hj[p], a * (1, -1, 1)[p], b, u, 13)) for p in range(3) for d, a, b, u in ((0, .8, .45, .20), (.21, -.8, -.45, .22))])
def hoja(k, x, y, l, a, c, w=.40, **q):
    """una hoja: elipse alargada girada a grados."""
    return k.disc(x, y, l / 2, c, ry=l * w / 2, rot=-a, step=0, **q)
def racimo(s, k, x, y, r, rnd, l, alto=0, cal=0, lun=0, den=1.0, tono=1.0, n0=0, bola=.80):
    """bola de hojas: fondo oscuro, hojas que asoman por el borde, hojas medias y las que agarran luz (cal: -1 izquierda, 1 derecha, 2 abajo; lun: luz de luna arriba)."""
    p = rnd.randrange(3); q = k.sub(gr=[s.vi[p]] + ([s.va[p]] if alto else [])); q.z = k.z + 1; C = {n: sc(c, tono) for n, c in VER.items()}
    for dx, dy, f in ((0, 0, bola), (rnd.uniform(-.4, .4), rnd.uniform(-.3, .3), bola * .78)): q.disc(x + dx * r, y + dy * r, r * f, C['o'], ry=r * f * .86, step=0)
    if bola < .7:                                                              # copa con bultos: la silueta no es un circulo
        for j in range(5): b = 6.2832 * j / 5 + rnd.uniform(-.4, .4); f = rnd.uniform(.26, .42); q.disc(x + r * (.92 - f) * math.cos(b), y + r * (.80 - f * .8) * math.sin(b), r * f, C['o'], ry=r * f * .8, step=0)
    q.z += 1; n = max(5, int(8 * den)); l *= 1.22
    for i in range(n): a = 6.2832 * (i + rnd.uniform(-.3, .3)) / n; d = r * rnd.uniform(.74, 1.0); hoja(q, x + d * math.cos(a), y + d * .86 * math.sin(a), l * rnd.uniform(.8, 1.3), math.degrees(a) + rnd.uniform(-50, 50), mix(C['o'], C['m'], rnd.random() * .8), **(dict(gr=s.hj[i % 3]) if i % 2 else {}))
    q.z += 1
    for i in range(max(4, int(6 * den))): a, d = rnd.uniform(0, 6.28), r * .72 * math.sqrt(rnd.random()); hoja(q, x + d * math.cos(a), y + d * .86 * math.sin(a), l * rnd.uniform(.8, 1.25), rnd.uniform(-70, 70), mix(C['m'], C['c'], rnd.random() * .7), **(dict(gr=s.hj[i % 3]) if i % 2 else {}))
    q.z += 1
    if cal:
        b = {-1: 3.5, 1: -.35, 2: -1.57}[cal]
        for i in range(max(3, int(5 * den))): a, d = b + rnd.gauss(0, .55), r * rnd.uniform(.45, .92); hoja(q, x + d * math.cos(a), y + d * .86 * math.sin(a), l * rnd.uniform(.7, 1.1), rnd.uniform(-60, 60), mix(C['c'], C['cal'], rnd.uniform(.35, 1)), gr=s.hj[i % 3])
    if lun:
        for i in range(max(2, int(4 * den))): a, d = 1.57 + rnd.gauss(0, .6), r * rnd.uniform(.5, .95); hoja(q, x + d * math.cos(a), y + d * .86 * math.sin(a), l * rnd.uniform(.7, 1.1), rnd.uniform(-50, 50), mix(C['c'], C['lun'], rnd.uniform(.4, 1)), gr=s.hj[i % 3])
    k.z = max(k.z, q.z)
RAMAS = ((0, 60, 17, 0), (-23, 58, 15, 0), (22, 60, 16, 0), (-33, 73, 13, 0), (32, 76, 14, 1), (-15, 78, 17, 1), (14, 82, 17, 1), (0, 95, 14, 1), (-26, 88, 11, 1))
def arbol(s, k, x, y, h, rnd, cal=1, tono=1.0, den=1.0, tierra=True, bola=.80):
    """arbol de banqueta: tronco quieto, ramas y racimos que se mecen."""
    viento(s); e = h / 110; u = lambda a, b: (x + a * e, y + b * e); w = e
    if tierra: k.disc(x, y + .3, 9 * e, (.030, .026, .026), ry=1.3 * e)
    k.poly([u(-4.2, 0), u(-2.6, 7), u(-2.1, 40), u(-1.0, 50), u(2.2, 50), u(2.4, 40), u(2.9, 7), u(4.8, 0)], TR); k.z += 1
    for a, b, r, al in RAMAS: k.line(*u(.4 * (a > 0) - .2, 38 + abs(a) * .1), *u(a * .86, b - r * .2), (2.0 - abs(a) * .020) * w, TR, step=0)
    k.line(*u(1.7 * (1 if cal != -1 else -1), 4), *u(1.3 * (1 if cal != -1 else -1), 40), .8 * w, TH, step=0); l = max(3.4 * e, 2.2)
    for a, b, r, al in sorted(RAMAS if den > .8 else [(a, b, r * 1.34, al) for a, b, r, al in (RAMAS[1], RAMAS[2], RAMAS[5], RAMAS[6])], key=lambda q: -q[1]): racimo(s, k, *u(a + rnd.uniform(-3, 3), b + rnd.uniform(-2, 2)), r * e * rnd.uniform(.92, 1.12), rnd, l, al, cal if (a * cal > -6 and b < 86) or b < 66 else 0, 1 if b > 80 else 0, den, tono, bola=bola)
    s.copas.append((k, x, y, h))
def caidas(s):
    """hojas que se sueltan: bajan flotando de lado a lado y dando vueltas. Cuatro grupos para todos los arboles."""
    G = [s.L.group() for _ in range(4)]; P = 2.7; rnd = random.Random(3)
    for k, x, y, h in s.copas:
        for i, g in enumerate(G): q = k.sub(gr=g); q.z = k.z + 5; a = rnd.uniform(-.34, .34) * h; o = hoja(q, x + a, y + h * .62, rnd.uniform(3.0, 4.2) * max(.8, h / 110), rnd.uniform(0, 180), rnd.choice(((.42, .27, .09), (.50, .34, .12), (.24, .22, .10))), w=.46); k.z = q.z
    for i, g in enumerate(G):
        D = 66 + 5 * i; A = 9 + 2 * i; sg = 1 if i % 2 else -1; acts = [(0, 1007, alf_(g, 1, .12)), (0, 901, mov_(g, 0, -D, P - .5, 0)), (P - .5, 1007, alf_(g, 0, .25))]; n = 4; [acts.append((j * (P - .5) / n, 901, mov_(g, sg * A * (1 if j % 2 else -1) * (.5 if j == 0 else 1) - 3, 0, (P - .5) / n, 13))) for j in range(n)]; [acts.append((j * (P - .5) / n, 1346, rot_(g, None, sg * (150 if j % 2 else -70), (P - .5) / n, 13))) for j in range(n)]
        dx = sum(a[2]['k28'] for a in acts if a[1] == 901 and a[2]['k29'] == 0); acts.append((P - .10, 901, mov_(g, -dx, D, 0, 0))); s.bucle(P, acts, T0 + i * P / 4 - (P if i == 9 else 0)); s.T.alpha(.06, g, 0)
# ---------------------------------------------------------------- arboles, faroles y sus reflejos
def arboles(s):
    s.copas = []; rnd = random.Random(31)
    for Z, x, h, cal, t in ((1.75, -372, 100, 1, .92), (1.62, -212, 112, 1, 1), (1.7, 335, 104, -1, .95), (1.62, 672, 112, 1, 1), (1.62, 1236, 116, -1, 1), (1.62, 1540, 112, 1, 1), (3.2, 128, 128, 2, .8), (3.2, 214, 118, 2, .8), (3.9, 172, 118, 2, .75)):
        e = 1 / Z; k = s.ink(Z, x - 60, x + 60, -1 if Z > 1.9 else 1, z=-880 - int(Z * 10) if Z < 1.9 else -780 - int(Z * 10)); arbol(s, k, x, -H0 / Z, h * 1.62 * e if Z < 1.9 else h * 1.9 * e, rnd, cal, t, 1 if Z < 1.9 else .55, tierra=Z < 1.9)
    caidas(s)
FAROL = [(-75.7 - 25 + 311.58 * (tq(44, 4 + 8 * n) - T0) / 1.3) for n in range(-2, 9)]   # la cabeza del farol pasa sobre el cubo en los tiempos 2 y 4 de cada compas
def faroles(s):
    rnd = random.Random(8); T = s.T; s.pal = []
    for i, p in enumerate(FAROL):
        k = s.ink(1.3, p - 60, p + 90, 1, z=-399)
        if k.t[1] - k.t[0] < .15: continue
        y = -H0 / 1.3; lampara(s, k, p, y, 1 / 1.3); X, Y = p + 26, y + 164 / 1.3 - 4; g = s.L.group(); c = s.punto(k, X, Y, g); q = k.sub(gr=g); q.z = k.z + 1        # palomillas
        for j in range(4): a, d = rnd.uniform(0, 6.28), rnd.uniform(6, 17); q.disc(X + d * math.cos(a), Y + .6 * d * math.sin(a), rnd.uniform(.5, .8), (1, .93, .74), step=0)
        T.rot(k.t[0], g, c, 560 * (1 if i % 2 else -1) * (k.t[1] - k.t[0]) / 2, k.t[1] - k.t[0]); k = s.ink(1.3, p - 60, p + 90, 3, z=-925); espejo(s, k, p + 26, -48, 15, 30, FAR, .42, 8)
# ---------------------------------------------------------------- gente, perro y coches
def trafico(s):
    """cada coche a su propia velocidad: los que vienen de frente cruzan rapido, los que van para el mismo lado se quedan atras poco a poco."""
    import autos; Y = lambda Z: -H0 / Z
    def pasa(fn, ta, x0, v, Z, dir, **q): W = 540; d = (W + x0) / -v if v < 0 else (W - x0) / v; k = s.movil(ta, ta + d, x0, x0 + v * min(d, TF - ta), 1, z=-560 if Z > 1.5 else -517 if Z > 1.42 else -479 if Z > 1.36 else -437); fn(s, k, 0, Y(Z), 26 / Z, dir, **q)
    pasa(autos.sedan, T0, 236, -92, 1.40, 1); pasa(autos.sedan, tq(44, 6), 500, -330, 1.55, -1, c=(.115, .150, .190), taxi=False); pasa(autos.camioneta, tq(45, 9), 505, -318, 1.55, -1); pasa(autos.autobus, tq(46, 6), 590, -300, 1.56, -1); pasa(autos.sedan, tq(45, 14), 500, -128, 1.40, 1, c=(.30, .055, .065), taxi=False)
    pasa(autos.carreras, tq(47, 3), -500, 520, 1.34, 1); pasa(autos.carreras, tq(47, 6), -500, 480, 1.48, 1, c=(.075, .080, .100), n=(.30, .80, 1))
def mascota(s):
    """el perro del collar rojo: alcanza al cubo, corre un rato con el y al final se cansa."""
    from esqueleto import perro; Z = .66; y, h = -H0 / Z, 20.5; t0, t1 = tq(44, 9), tq(47, 10); k = s.movil(t0, t1, -470, 62, 5, z=-300); T = s.T; g = k.gm; [s.L.new.remove(o) for o in s.L.new[-12:] if o['1'] == '901' and o.get('51') == str(g)]; a, b = tq(45, 14), tq(46, 12); T.move(t0, g, 532, 0, a - t0, 3, 1.7); T.move(a, g, -30, 0, b - a, 13); T.move(b, g, -510, 0, t1 - b, 2, 1.8)
    k.disc(-.40 * h, y, .95 * h, (.006, .006, .009), ry=.075 * h, ch=s.ve(.58)); perro(s, k, 0, y, h, t0, t1, per=.357); s.luz(k, .2 * h, y - .5 * h, .5 * h, .34 * h, NEO, .30); [k.sub(gr=s.rizos[i % 3]).disc(.2 * h + (-2, 1, 0)[i], y - 5 - 3.4 * i, 5 - i, (1, .45, .52), ry=.5, ch=s.ve(.42), step=0) for i in range(3)]
def peatones(s):
    from esqueleto import persona
    for p0, v, t0, t1, kw in ((330, -22, tq(44, 6), tq(46, 2), {}), (1130, 24, tq(46, 6), TF, dict(abrigo=(.075, .090, .125), pant=(.060, .054, .058), sombrilla=(.085, .100, .135), pelo=(.16, .09, .05)))):
        Z = 1.66; k = s.ink(Z, p0 - 60, p0 + 60, 1, z=-640, gr=[s.L.group()], a=t0, b=t1); a, b = k.t; g = int(k.la.gr[2]); s.T.move(a, g, v * (b - a), 0, b - a); y = -H0 / Z; k.disc(p0, y, 9, (.010, .010, .013), ry=1.1, ch=s.ve(.58)); persona(s, k, p0, y, 1.74 * 26 / Z, a, b, dir=1 if v > 0 else -1, **kw)
# ---------------------------------------------------------------- clima
def lluvia(s):
    """tres cortinas de lluvia (lejos, en medio y pegada a la camara). Cada una son las mismas rayas que bajan y vuelven a empezar sin que se note."""
    rnd = random.Random(77)
    for zl, z, n, H, D, l, w, c, v, W in ((-3, -480, 26, 190, .40, 11, .34, (.62, .68, .78), .20, 470), (1, 300, 22, 190, .29, 21, .46, (.72, .78, .88), .30, 470), (7, 900, 9, 230, .215, 44, .80, (.80, .86, .95), .20, 480)):
        dx = H * .20; g = s.L.group(); k = s.ink(INF, -421, 421, zl, z=z, gr=[g], ky=1.); a = 78.7
        for _ in range(n):
            x, y = rnd.uniform(-W, W), rnd.uniform(-170, -170 + H); e = rnd.uniform(.7, 1.25)
            for j in range(3 if H < 200 else 3): k.rect(x + j * dx, y + j * H, l * e, w, c, rot=-a, step=0, ch=s.ve(v))
        s.bucle(D + .004, [(0, 901, mov_(g, dx, H, 0, 0)), (.0, 901, mov_(g, -dx, -H, D, 0))])
def gotas(s):
    """anillos donde pegan las gotas en la calle y en la banqueta, y chispitas de agua que saltan."""
    rnd = random.Random(15); G = [s.L.group() for _ in range(3)]; k = s.ink(INF, -421, 421, 3, z=-905, ky=0)
    for i in range(33): y = rnd.uniform(-146, -98) if i % 3 == 0 else rnd.uniform(-80, -46); e = (42 - y) / 100 + .1; q = k.sub(gr=G[i % 3]); x = rnd.uniform(-430, 430); w = 5.6 * e * rnd.uniform(.7, 1.2); q._c(q.la.put(3636, x, y, w / 25, w * .26 / 25, None, **q._kw(dict(ch=s.ve(.42)))), (.74, .80, .92)); q.disc(x, y + 1.6 * e, .42, (.86, .90, 1), ry=1.5 * e, step=0, ch=s.ve(.42))
    P = .48; acts = []
    for i, g in enumerate(G):
        for j in range(2): t = j * P + i * .15; acts += [(t, 1007, alf_(g, 1, 0)), (t, 2067, esc_(g, None, 8, 8, .30, 3)), (t + .12, 1007, alf_(g, 0, .20)), (t + .345, 2067, esc_(g, None, 8, 8, 0, 0, True)), (t + .345, 901, mov_(g, (57, -57)[j], (-3, 3)[j], 0, 0))]
        s.T.at(2067, .06, k51=g, k150=8, k151=8, k153=1, k154=1); s.T.alpha(.06, g, 0)
    s.bucle(2 * P, acts)
def vapor(s):
    """vapor de coladeras y chimeneas: cuatro bocanadas que suben, crecen y se deshacen; las mismas para todas las fuentes."""
    rnd = random.Random(9); G = [s.L.group() for _ in range(4)]; P = 2.4
    for Z, x, q0, e, zl, z in ((1.5, -40, -28, .95, 1, -521), (1.5, 640, -28, 1.0, 1, -521), (1.5, 1330, -28, 1.0, 1, -521), (ZC, -131, 209, .85, -1, -905), (ZC, 416, 131, .7, -1, -905), (3.2, 175, -13, .9, -1, -782), (9, 90, 189, .55, -5, -300), (9, -140, 200, .5, -5, -300)):
        k = s.ink(Z, x - 30, x + 40, zl, z=z)
        if zl == 1: k.disc(x, q0 + .2, 8, (.030, .030, .036), ry=1.1); k.disc(x, q0 + .4, 6.4, (.100, .098, .108), ry=.75)
        for i, g in enumerate(G): q = k.sub(gr=g); q.z = k.z + 1; [q.glow(x + rnd.uniform(-3, 3) * e, q0 + (4 + 6 * j) * e, rnd.uniform(7, 10) * e, rnd.uniform(6, 9) * e, (.50, .53, .60), ch=s.ve(.30 if j else .20), step=0) for j in range(2)]
    for i, g in enumerate(G): s.T.alpha(.06, g, 0); s.bucle(P, [(0, 1007, alf_(g, 1, .45)), (0, 901, mov_(g, 13, 46, P - .06, 3)), (0, 2067, esc_(g, None, 2.3, 2.3, P - .06, 3)), (1.1, 1007, alf_(g, 0, 1.15)), (P - .04, 2067, esc_(g, None, 2.3, 2.3, 0, 0, True)), (P - .04, 901, mov_(g, -13, -46, 0, 0))], T0 + i * P / 4)
def aves(s):
    """parvada que cruza frente a la luna batiendo las alas."""
    A, B = s.L.group(), s.L.group(); rnd = random.Random(4); k = s.movil(tq(44, 10), tq(47, 0), 330, -330, -3, z=-1000, ky=1.); O = (.030, .037, .050)
    for x, y, e in ((0, 196, 1), (19, 203, .9), (22, 186, .95), (40, 207, .85), (44, 181, .85), (62, 172, .8)): k.disc(x, y, 3.4 * e, O, ry=.95 * e); k.tri((x - 3.0 * e, y + .3 * e), (x - 5.0 * e, y), (x - 3.0 * e, y - .4 * e), O); k.sub(gr=A).disc(x + 1.0 * e, y + 1.9 * e, 4.4 * e, O, ry=.85 * e, rot=66); k.sub(gr=B).disc(x + 1.8 * e, y + 1.8 * e, 4.0 * e, sc(O, 1.5), ry=.75 * e, rot=48)
    s.bucle(.34, [(0, 1346, rot_(A, None, -92, .19, 13)), (.19, 1346, rot_(A, None, 92, .14, 13)), (.02, 1346, rot_(B, None, -84, .19, 13)), (.21, 1346, rot_(B, None, 84, .12, 13))], tq(44, 10), tq(47, 0)); s.T.move(tq(44, 10), k.gm, 0, 16, 1.6, 13); s.T.move(tq(44, 10) + 1.6, k.gm, 0, -10, 2.0, 13)
def papel(s):
    """periodico que el viento arrastra dando volteretas."""
    k = s.movil(tq(46, 0), tq(47, 4), 450, -470, 5, z=-420); g = s.L.group(); c = s.punto(k, 0, -50, g); q = k.sub(gr=g); q.quad((-6, -53), (5, -55), (7, -46), (-5, -45), (.52, .50, .46)); q.quad((-5, -49), (6, -50.5), (7, -46), (-5, -45), (.68, .66, .61)); [q.line(-4 + i * .1, -51.8 + 1.8 * i, 4.6 + i * .3, -53.2 + 1.8 * i, .45, (.22, .21, .20), step=0) for i in range(3)]; t0, d = tq(46, 0), tq(47, 4) - tq(46, 0); s.T.rot(t0, g, c, -820, d); y = 0
    for i, (dy, u) in enumerate(((22, .20), (-26, .18), (13, .14), (-15, .14), (30, .18), (-24, .16))): s.T.move(t0 + d * sum((.20, .18, .14, .14, .18, .16)[:i]), k.gm, 0, dy, d * u, 3 if dy > 0 else 2, 1.8)
