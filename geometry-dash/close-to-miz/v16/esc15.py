"""esc15.py: despues del abrazo se oscurece y aparecen las manos de la cancion: suben despacio desde abajo con los dedos abiertos, se cierran hasta quedar como en la portada, brillan, salen los datos del nivel en las esquinas y todo se apaga. Las piezas de las manos (pz/z_*) salen de la imagen de quien pidio el nivel y no van en el repositorio."""
from esc14 import *
from calle import texto, ancho, LET
LET.update({'0': [(0, 0), (0, 4), (2, 4), (2, 0), (0, 0)], '1': [(.4, 3.2), (1.1, 4), (1.1, 0)], '2': [(0, 4), (2, 4), (2, 2.1), (0, 2.1), (0, 0), (2, 0)], '3': [(0, 4), (2, 4), (2, 0), (0, 0), None, (.4, 2.1), (2, 2.1)], '4': [(0, 4), (0, 1.7), (2, 1.7), None, (2, 4), (2, 0)], '5': [(2, 4), (0, 4), (0, 2.2), (2, 2.2), (2, 0), (0, 0)], '6': [(2, 4), (0, 4), (0, 0), (2, 0), (2, 2.1), (0, 2.1)], '7': [(0, 4), (2, 4), (.8, 0)], '8': [(0, 0), (0, 4), (2, 4), (2, 0), (0, 0), None, (0, 2.1), (2, 2.1)], '9': [(2, 1.9), (0, 1.9), (0, 4), (2, 4), (2, 0), (0, 0)], ' ': []})
ESC, T1M, TF = .415, 147.50, 152.04; CJ = lambda x, y: ((x / 1.6 + 40 - 525) * ESC, -(y / 1.6 + 180 - 545) * ESC)
# falange: (articulacion, parte de la que cuelga, giro extra con el dedo abierto (grados, + = contra el reloj), escalon)
FAL = {'L1p': ((540, 553), 'L0', -15, 0), 'L1d': ((330, 455), 'L1p', -14, 0), 'L4p': ((566, 638), 'L0', 7, 90), 'L4d': ((388, 690), 'L4p', -36, 90), 'L3p': ((562, 615), 'L0', -3, 120), 'L3d': ((345, 632), 'L3p', -34, 120), 'L2p': ((562, 580), 'L0', -11, 150), 'L2d': ((312, 592), 'L2p', -30, 150),
       'R1p': ((1010, 452), 'R0', 9, 0), 'R1d': ((990, 290), 'R1p', 8, 0), 'R2p': ((1035, 480), 'R0', 15, 0), 'R2d': ((1124, 366), 'R2p', 16, 0), 'R3p': ((1075, 508), 'R0', 19, 20), 'R3d': ((1205, 450), 'R3p', 18, 20), 'R4': ((1190, 548), 'R0', 34, 40), 'R5p': ((1194, 672), 'R0', 24, 60), 'R5d': ((1300, 612), 'R5p', 30, 60)}
Z0 = dict(L0=30, R0=100); ORD = ['L2', 'L3', 'L4', 'L1', 'R4', 'R3', 'R2', 'R1', 'R5']
def gira(p, c, a): a = math.radians(a); x, y = p[0] - c[0], p[1] - c[1]; return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))
def manos(sh, cam, M):
    L, T = sh.L, sh.T; t1 = 156.4; lu = Lugar(sh, cam, 'manos', T1M, t1); J = Juego(lu, M); r = random.Random(4); P = Plano(lu, 0, 5, 0, ky=1.); X0, Y0 = 15 * ESC, 5 * ESC; cam.z(T1M + .02, 1., 0); M.oculto.append((T1M - .1, 158.))
    k = P.tinta(-60); k.la.rect(0, 0, 2100, 900, (0, 0, 0), zo=-60, gr=k.gr); gt = L.group(); T.alpha(.06, gt, 0, 0); T.alpha(T1M + .10, gt, 1, 1.5); GM = {'L': L.group(), 'R': L.group()}; ts = T1M + .10; ds = 3.3
    dA = {'L': (-5, -4), 'R': (5, -1)}
    for m, g in GM.items(): ax, ay = dA[m]; T.move(.07, g, ax, -318 + ay, 0); T.move(ts, g, 0, 318, ds, 15); T.move(ts + 1.0, g, -ax, -ay, round(TF - .12 - ts - 1.0, 3), 13)
    for m, g in GM.items(): d = -1.6 if m == 'L' else 1.6; [T.move(TF + .06 + i * 1.42857, g, d * (-1) ** i, 2.2 * (-1) ** i, 1.40, 13) for i in range(3)]        # respira
    # cada falange gira una sola vez (suma de los giros) y su articulacion se corre con un Move: asi cuesta la mitad
    G, JO = {}, {}; ab = {}
    for n, (jo, pa, a, z) in FAL.items():
        ab[n] = a + ab.get(pa, 0); c = CJ(*jo); JO[n] = c; d = (0, 0)
        if pa in FAL: q = gira(c, JO[pa], ab[pa]); d = (q[0] - c[0], q[1] - c[1])
        g, gm = L.group(), L.group(); G[n] = [g] + ([gm] if pa in FAL else []); i = ORD.index(n[:2]); t0 = 148.55 + .17 * i + (.10 if n[-1] == 'd' else 0); D = round(TF - .30 + .035 * i - t0, 3); kk = P.tinta(-60, gr=[GM[n[0]]] + ([gm] if pa in FAL else [])); ce = lu.punto(kk, *c, g); T.rot(.07, g, ce, -ab[n], 0); T.rot(t0, g, ce, ab[n], D, 13)
        if pa in FAL: T.move(.07, gm, *d, 0); T.move(t0, gm, -d[0], -d[1], D, 13)
    # resplandor: detras de cada mano, crece con los golpes finales
    ga, gb = L.group(), L.group()
    for m, x, y, a, b, c, v in (('L', -60, -18, 150, 84, (.92, .22, .34), .20), ('L', -110, 0, 80, 60, (1, .34, .30), .20), ('L', 30, -96, 110, 60, (.90, .20, .34), .12), ('L', -146, 46, 60, 40, (.80, .55, .10), .12), ('R', 66, -10, 74, 120, (1, .30, .32), .20), ('R', 120, 40, 110, 80, (.90, .22, .34), .12), ('R', 52, 100, 46, 70, (.72, .50, .08), .12), ('R', 150, 78, 70, 44, (.72, .50, .08), .12)):
        for g, f in ((ga, 1.), (gb, .8)): q = P.tinta(-50, gr=[gt, GM[m], g]); q.la.glow(x, y, a * f, b * f, c, ch=lu.ve(v), zo=-50, gr=q.gr)
    T.alpha(.06, gb, 0, 0); ciclo(lu, 1.90476, [(.28, 1007, alf_(ga, .72, .85)), (1.20, 1007, alf_(ga, 1, .62))]); [(T.alpha(t, gb, v, .07), T.alpha(t + .08, gb, w, .62)) for t, v, w in ((148.575, .6, 0), (150.73, .5, 0), (151.20, .5, 0), (TF, 1, .55))]
    # brillo rosa a la izquierda de la muneca derecha: luz suave, sin borde
    for (xa, ya), (xb, yb), an, v in (((976, 470), (930, 800), 13, .58), ((966, 500), (914, 800), 27, .42), ((945, 560), (890, 780), 44, .30)): (ax, ay), (bx, by) = CJ(xa, ya), CJ(xb, yb); q = P.tinta(20, gr=[gt, GM['R']]); q.la.glow((ax + bx) / 2, (ay + by) / 2, an, math.dist((ax, ay), (bx, by)) * .72, (.96, .26, .38), rot=math.degrees(math.atan2(bx - ax, by - ay)), ch=lu.ve(v), zo=20, gr=q.gr)
    # las piezas
    for n in ['L0', 'R0'] + list(FAL): gr = [gt, GM[n[0]]] + G.get(n, []); z = Z0.get(n, FAL[n][3] - 48 if n in FAL else 0); z = z if n in Z0 else (z - 0); P.imagen('z_' + n, X0, Y0, z=z, ancho=0, poco=.42, e=ESC, gr=gr)
    # puntitos de luz que flotan
    H = [L.group() for _ in range(3)]
    for i in range(42): x, y, s = r.uniform(-340, 340), r.uniform(-170, 120), r.uniform(.4, 1.1); q = P.tinta(-55, gr=[gt, H[i % 3]]); c = r.choice(((1, .45, .45), (1, .80, .30), (.9, .3, .4))); q.la.disc(x, y, s, c, zo=-55, gr=q.gr); q.la.glow(x, y, 5 * s, 5 * s, c, ch=lu.ve(.30), zo=-55, gr=q.gr, hd=True)
    for i, g in enumerate(H): T.move(T1M, g, 4 - 4 * i, 46 + 12 * i, t1 - T1M); f = i * .63; ciclo(lu, 1.90476, [(f, 1007, alf_(g, .25, .7)), ((f + .9) % 1.90476, 1007, alf_(g, 1, .7))])
    # al quedar en su forma, una luz corre de las munecas a cada dedo
    for i, (ca, co) in enumerate((([(985, 840), (590, 590), (310, 585), (60, 760)], 0), ([(985, 840), (590, 610), (330, 622), (140, 835)], 0), ([(985, 840), (580, 630), (370, 712), (300, 820)], 0), ([(985, 840), (560, 560), (430, 490), (195, 380)], 1), ([(970, 840), (1000, 480), (985, 290), (980, 70)], 1), ([(970, 840), (1010, 480), (1130, 345), (1480, 205)], 0), ([(970, 840), (1020, 500), (1230, 405), (1550, 470)], 1), ([(970, 840), (1090, 560), (1300, 600), (1420, 705)], 1))):
        g = L.group(); Q = [CJ(*p) for p in ca]; q = P.tinta(260, gr=[g]); c = ((1, .94, .62), (1, .72, .62))[co]; q.la.glow(*Q[0], 13, 13, c, ch=lu.ve(.58), zo=260, gr=q.gr); q.la.glow(*Q[0], 4.5, 4.5, (1, .97, .85), ch=lu.ve(.58), zo=261, gr=q.gr); LT = [math.dist(a, b) for a, b in zip(Q, Q[1:])]; t = TF + .055 * i; T.alpha(.06, g, 0, 0); T.alpha(t, g, 1, .06)
        for a, b, l in zip(Q, Q[1:], LT): d = round(max(.05, .95 * l / sum(LT)), 3); T.move(t + .01, g, b[0] - a[0], b[1] - a[1], d); t += d + .005
        T.alpha(t - .10, g, 0, .45)
    # datos del nivel, chiquitos y en las esquinas de arriba
    D = json.load(open(HERE + '/datos.json')) if os.path.exists(HERE + '/datos.json') else {}; k0 = P.tinta(200); n0 = len(L.new); BL, AM = (.80, .76, .74), (1, .80, .22)
    for j, (sg, F) in enumerate(((-1, (('OBJETOS', 'objetos'), ('TRIGGERS', 'triggers'), ('GRUPOS', 'grupos'))), (1, (('ESCENAS', 'escenas'), ('COLORES', 'colores'), ('SEGUNDOS', 'segundos'))))):
        for i, (a, b) in enumerate(F):
            g = L.group(); v = f"{int(D.get(b, 0)):,}".replace(',', ' '); q = k0.sub(gr=[g]); y = 146 - i * 10.5; h = 5.4; wa, wb = ancho(a, h), ancho(v, h); x = -336 if sg < 0 else 336 - wa - 7 - wb; texto(q, a, x + wa / 2, y, h, .95, BL); texto(q, v, x + wa + 7 + wb / 2, y, h, 1.05, AM); T.alpha(.06, g, 0, 0); T.move(.06, g, sg * 9, 0, 0); t = 152.55 + .16 * i + .08 * j; T.alpha(t, g, 1, .35); T.move(t, g, -sg * 9, 0, .40, 15)
    [q.la.rect(-336 + 1.1 + 5 * i, 146 - 3 * 10.5 + 1.6, 2.2, 1.1, AM, zo=200, gr=q.gr) for i in range(int(D.get('marcas', 0)))] if (q := k0.sub(gr=[g])) else 0      # guiones bajo las cifras: los que hagan falta para que el numero escrito sea el de verdad (cifras17.py)
    for o in L.new[n0:]:
        if '20' in o and o['1'] in ('211', '693', '3621'): o['20'] = '5'                 # capa 5 del editor: letras y numeros que ningun paso puede aligerar
    # se apaga todo
    q = P.tinta(400, gr=[L.group()]); gn = q.gr[-1]; q.la.rect(0, 0, 2100, 900, (0, 0, 0), zo=400, gr=q.gr); T.alpha(.06, gn, 0, 0); T.alpha(155.0, gn, 1, 1.15)
    return lu, J
