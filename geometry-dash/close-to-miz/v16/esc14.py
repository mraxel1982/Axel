"""esc14.py: el final (137.16 s ->). Bahia de noche: el cubo avanza por el muelle, dos carros (los de la cinematica) llegan suave y se estacionan en el muelle de pesca, bajan los dos y se abrazan; el cubo los ve desde un botecito."""
from esc13 import *
from actor17 import Actor
from noche import malla_
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
V_ = 311.58; F0 = 579.; T0 = Bt(288); TP, DS = 143.05, 2.0; FB = 549.; XC, YC = 45., -49.7; NEG = (.012, .010, .012); DP = 2 / math.pi; RF = 2.6
class Muelle:
    """recorrido: igual que Curso, pero con las alturas y cosas del puerto."""
    def __init__(s, L, h0):
        X = lambda b, d=0.: L.x(Bt(b) + d); s.L, s.X, s.P, s.orbes, s.pads, s.pin, s.gan = L, X, [], [], [], [], []; SUB, BAJ, ANT = .13, .20, .09; h = h0; ini = X(288) - 470
        s.pin += [(X(289.5, .216), h, 'f_erizos')]; fin = X(291, SUB); s.P.append((ini, fin, h)); ini = llega(L, 291, 30) - (X(291, ANT) - X(291)); s.sube = [(ini, X(292, SUB), h + 30)]; h += 30
        (ox, oh), xl = doble(L, 292, 293, -30); s.orbes.append((ox, h + 15 + oh)); s.P.append((ini, X(292, SUB), h)); h -= 30; ini = xl - (X(293, ANT) - X(293))
        s.pin += [(X(295, .216), h, 'f_astillas')]; fin = X(296, SUB); s.P.append((ini, fin, h)); i2 = llega(L, 296, 30) - (X(296, ANT) - X(296)); s.sube.append((i2, X(297, .13), h + 30)); s.P.append((i2, X(297, .13), h + 30)); ini = X(297, .30); s.pads.append((X(298.25), h)); s.fin = X(298.25) + 34; s.P.append((ini, s.fin, h)); s.base = [(s.P[0][0], X(292, SUB), h), (s.P[2][0], s.fin, h)]
        t = .75 * BEAT; v = 864.; y = v * t - 1397 * t * t; s.orbes.append((X(299), h + 15 + y)); g = h + y - FB; tc = (603.7 + math.sqrt(603.7 ** 2 + 4 * 1397 * g)) / 2794; s.cae = L.x(Bt(299) + tc); s.tcae = Bt(299) + tc; s.h = h; s.gan = [(X(290.66), 645), (X(294.6), 645)]
def lejos(lu, q, zl, z, ta=None):
    """plano que se mueve como si estuviera a la distancia q y que se detiene suave cuando el bote frena."""
    ta = ta or lu.t0; g = lu.L.group(); D = V_ * q * (TP - ta + DS * DP); lu.T.move(.07, g, D, 0, 0); lu.T.move(ta + .01, g, -V_ * q * (TP - ta), 0, round(TP - ta, 3)); lu.T.move(TP + .015, g, -V_ * q * DS * DP, 0, DS, 15); p = Plano(lu, 0, zl, z, ky=1., gr=[g]); p.disp = lambda t: V_ * q * (max(0, TP - t) + DS * DP * (1 if t < TP else 1 - math.sin(math.pi / 2 * min(1, (t - TP) / DS)))); return p
def para(p, n, x, y, z, e=1., poco=.35, **k): M = piezas(n)[2]; return p.imagen(n, x, y + M['h'] / M['px'] * e / 2, z=z, ancho=0, poco=poco, e=e, **k)
PM = lambda x, y, z: (XC + x * 1762.5 / (30 + y), 62 + (z - 3.2) * 1762.5 / (30 + y))                       # punto del muelle de pesca (metros) -> pantalla
# ------------------------------------------------------------------ carros
def rampa(v, R): v = max(0, min(.999, v)) * (len(R) - 1); i = int(v); return tuple(a + (b - a) * (v - i) for a, b in zip(R[i], R[i + 1]))
ROJO = [(.012, .006, .008), (.16, .012, .020), (.42, .028, .040), (.70, .070, .080), (.95, .30, .28), (1, .74, .68)]; MORA = [(.010, .008, .012), (.075, .050, .085), (.165, .115, .180), (.31, .225, .33), (.56, .45, .58), (.90, .82, .90)]
def carro(lu, p, ox, oy, e, sg, R, z, ta, tb, de, ro):
    """el carro de la primera toma de la cinematica. sg: 1 mira a la derecha, -1 a la izquierda. Llega de `de` y frena suave; las llantas giran segun lo que avanza y la carroceria se asienta al parar."""
    L, T = lu.L, lu.T; g, gb, gl = L.group(), L.group(), L.group(); k = p.tinta(z, gr=[g]); b = k.sub(gr=[gb]); t, c, l = malla_('frente')['coche']; P = np.stack([t[..., 0] * e * sg + ox, t[..., 1] * e + oy], -1); xy = lambda x, y: (ox + x * e * sg, oy + y * e); T.move(.07, g, 2 * de, 0, 0); T.move(2 * ta - tb, g, -2 * de, 0, round(2 * (tb - ta), 3), 1, RF); n = 0        # la primera mitad (acelera) pasa fuera de la pantalla: solo se ve el frenado, cada vez mas lento
    k.la.disc(*xy(62, -140), 205 * e, (.012, .010, .011), ry=7.5 * e * 1.4, ch=lu.ve(.76), zo=z - 2, gr=k.gr); k.la.disc(*xy(60, -138), 178 * e, (.006, .005, .006), ry=5 * e * 1.4, zo=z - 1, gr=k.gr)
    LL = ((18.9, -97.5, 28.8, 41.), (-122.6, -87.5, 11., 28.5)); C = P.mean(1)
    for i in range(len(P)):
        A = [tuple(map(float, q)) for q in P[i]]; ar = abs((A[1][0] - A[0][0]) * (A[2][1] - A[0][1]) - (A[1][1] - A[0][1]) * (A[2][0] - A[0][0])) / 2; m = t[i].mean(0); li = int(l[i])
        if li in (4, 5): continue
        if li == 6 and any(((m[0] - a) / (r1 * 1.02)) ** 2 + ((m[1] - b_) / (r2 * 1.02)) ** 2 < 1 for a, b_, r1, r2 in LL): continue        # los rines se dibujan aparte: giran
        if ar < (.30 if li != 7 else .15): continue
        v = float(max(c[i])); co = tuple(map(float, c[i])) if v < .035 or li == 7 else rampa(min(1, (v * 1.9) ** .80), R) if li != 1 else (1, .06, .10); w = max(range(3), key=lambda j: math.dist(A[(j + 1) % 3], A[(j + 2) % 3])); b.la.tri(A[(w + 1) % 3], A[(w + 2) % 3], A[w], co, zo=z + 1 + i * 30 // len(P), gr=b.gr, hd=ar < 1.1); n += 1
    # faros: la luz nace dentro del vidrio del faro y no se sale del carro
    for i in range(len(P)):
        if int(l[i]) in (4, 5): A = [tuple(map(float, q)) for q in P[i]]; w = max(range(3), key=lambda j: math.dist(A[(j + 1) % 3], A[(j + 2) % 3])); b.la.tri(A[(w + 1) % 3], A[(w + 2) % 3], A[w], (.80, .78, .76) if int(l[i]) == 4 else (1, 1, .97), zo=z + 34, gr=b.gr)
    f = b.sub(gr=[gl]); x, y = xy(104, -50); [f.la.glow(x + d * e * sg, y - d * .162 * e, r1 * e, r2 * e, (1, .95, .84), ch=lu.ve(v), rot=9.2 * sg, zo=z + 35, gr=f.gr) for d, r1, r2, v in ((0, 62, 9, .58), (0, 92, 24, .12), (46, 20, 11, .42))]; x2, y2 = xy(258, -58); f.la.glow(x2, y2, 8 * e, 11 * e, (1, .95, .84), ch=lu.ve(.58), zo=z + 35, gr=f.gr)
    q = p.tinta(-522, gr=[g, gl]); x, y = xy(262, -60); gy = oy - 138 * e                       # haz muy suave que se abre hacia adelante, y su mancha en la madera
    for d, r1, r2, v in ((70, 84, 12, .12), (150, 120, 22, .07)): q.la.glow(x + d * e * sg, y - d * .20 * e, r1 * e, r2 * e, (1, .88, .70), ch=lu.ve(v), rot=9 * sg, zo=-522, gr=q.gr)
    for d, r1, v in ((60, 90, .42), (150, 150, .30)): q.la.glow(x + d * e * sg, gy + 6 * e, r1 * e, 12 * e, (1, .86, .64), ch=lu.ve(v), zo=-521, gr=q.gr)
    # llantas: dibujo borroso a velocidad; al frenar, tres posiciones de rayos que se turnan segun la distancia
    G = [L.group() for _ in range(4)]; vis = lambda i: [T.toggle(.05, G[j], j == i) for j in range(4)]; vis(3)
    for a, b_, r1, r2 in LL:
        X_, Y_ = xy(a, b_); k.la.disc(X_, Y_, r1 * e * 1.05, (.010, .010, .011), ry=r2 * e * 1.04, zo=z + 31, gr=k.gr); k.la.disc(X_, Y_, r1 * e * .90, (.42, .38, .42), ry=r2 * e * .90, zo=z + 31, gr=k.gr); k.la.disc(X_ + 1.0 * e * sg, Y_, r1 * e * .80, (.030, .026, .030), ry=r2 * e * .82, zo=z + 32, gr=k.gr)
        q = k.sub(gr=[G[3]]); q.la.disc(X_, Y_, r1 * e * .74, (.20, .18, .20), ry=r2 * e * .76, zo=z + 33, gr=q.gr); q.la.disc(X_, Y_, r1 * e * .50, (.11, .095, .11), ry=r2 * e * .50, zo=z + 33, gr=q.gr)
        for i in range(3):
            q = k.sub(gr=[G[i]])
            for s_ in range(7): u = 2 * math.pi * (s_ + i / 3 * sg * -1) / 7; q.la.line(X_ + .10 * r1 * e * math.cos(u), Y_ + .10 * r2 * e * math.sin(u), X_ + .82 * r1 * e * math.cos(u), Y_ + .82 * r2 * e * math.sin(u), max(.6, 4.6 * e * (r1 / 28.8) ** .5), (.44, .40, .44) if math.sin(u) > -.2 else (.25, .22, .26), zo=z + 33, gr=q.gr)
        k.la.disc(X_, Y_, r1 * e * .17, (.34, .30, .34), ry=r2 * e * .17, zo=z + 34, gr=k.gr)
    paso = 2 * math.pi * 41 * e / 21; D = abs(de); TT = tb - ta; s_t = lambda s: ta + TT * (1 - max(0, 1 - s / D) ** (1 / RF)); u = min(1, (paso / .034 * TT / (D * RF)) ** (1 / (RF - 1))); tc = tb - TT * u; s0 = D * (1 - u ** RF); j = 0; T.toggle(tc, G[3], False)
    while s0 < D: tt = s_t(s0); T.toggle(tt + (.0 if j else .0), G[j % 3], True); j and T.toggle(tt, G[(j - 1) % 3], False); s0 += paso; j += 1
    # al parar: la trompa baja y regresa
    T.move(tb - .55, gb, 0, -1.5, .50, 1, 2); T.move(tb - .02, gb, 0, 2.0, .34, 1, 2); T.move(tb + .34, gb, 0, -.5, .30, 1, 2)
    return n, g, gl

# ------------------------------------------------------------------ cielo, ciudad, agua y muelle
def bahia(lu, t1):
    L, T = lu.L, lu.T; t0 = lu.t0; r = random.Random(14); s0 = Plano(lu, 0, -5, -990, ky=1.); s0.imagen('f_cielo', 0, -4 - 2 + (214 - 598 / 1.4 / 2), z=-990, ancho=0, poco=.3)
    s0.imagen('f_luna', 45, 98, z=-957, ancho=0, poco=.3); k = s0.tinta(-955)
    for i, (x, y, rx, ry, dx, v) in enumerate(((-60, 112, 92, 8, 96, .42), (-210, 78, 120, 9, 80, .30), (240, 128, 110, 8, 60, .30), (30, 74, 60, 4, 44, .42))):       # jirones que pasan por delante de la luna
        g = L.group(); q = k.sub(gr=[g]); [q.la.glow(x + a * rx, y + b * ry, rx * c, ry * d, (.30, .27, .26), ch=lu.ve(v), zo=-955, gr=q.gr, hd=j == 2) for j, (a, b, c, d) in enumerate(((0, 0, 1, 1), (.6, .7, .7, .8), (-.7, -.5, .6, .7)))]; T.move(t0 + .03, g, dx, 0, round(t1 - t0, 2))
    g = L.group(); q = k.sub(gr=[g]); [q.la.glow(45, 98, a, a, c, ch=lu.ve(v), zo=-956, gr=q.gr) for a, c, v in ((58, (.80, .74, .64), .30), (104, (.55, .50, .44), .20))]; ciclo(lu, 3.80952, [(0, 1007, alf_(g, .7, 1.9)), (1.9, 1007, alf_(g, 1, 1.9))])
    for i, (x, y, a) in enumerate(((-300, 150, 1.), (-120, 158, .9), (160, 160, 1.), (-420, 132, .8), (330, 150, 1.), (250, 92, .7), (-30, 150, .7))): g = L.group(); q = k.sub(gr=[g]); q.la.disc(x, y, .9 * a, (1, .97, .90), zo=-954, gr=q.gr); q.la.glow(x, y, 5 * a, 5 * a, (.60, .58, .60), ch=lu.ve(.42), zo=-954, gr=q.gr); f = (i * .43) % 1.9; ciclo(lu, 1.90476, [(f, 1007, alf_(g, .2, .25)), ((f + .5) % 1.9, 1007, alf_(g, 1, .35))])
    ta = 140.3; g = L.group(); q = k.sub(gr=[g]); [q.la.line(-300 - 26 * a, 168 + 8 * a, -300 - 26 * a - 20, 168 + 8 * a + 6.2, 1.1 - .3 * a, (1, .97, .90), ch=lu.ve((.76, .42, .20)[a]), zo=-953, gr=q.gr) for a in range(3)]; T.alpha(.06, g, 0, 0); T.alpha(ta, g, 1, .06); T.move(ta, g, 190, -58, .62); T.alpha(ta + .36, g, 0, .28)      # estrella fugaz
    # ciudad y su reflejo
    c = lejos(lu, .02, -5, -948); xc, yh = -20, -8; W = [L.group() for _ in range(4)]; rv = random.Random(5); M = piezas('f_ciudad')[2]; HC_ = M['h'] / M['px'] / 2
    c.imagen('f_ciudad', xc, yh, z=-948, ancho=0, poco=.40, vivo=lambda co, q, X, Y: ('g', [W[rv.randrange(4)]]) if q[0] == 0 and co[0] > .45 and co[0] > co[2] * 1.15 and 2 < q[12] < 14 and rv.random() < .22 else None); M = piezas('f_ciudad_r')[2]; c.imagen('f_ciudad_r', xc, yh - M['h'] / M['px'] / 2 - 1.5, z=-946, ancho=0, poco=.4)
    k = c.tinta(-856); g1, g2 = L.group(), L.group()
    for i, (x, y) in enumerate(json.load(open(HERE + '/pz/f_ciudad.json'))): q = k.sub(gr=[g1 if i % 2 else g2]); q.la.disc(xc + x, yh + y, 1., (1, .16, .10), zo=-856, gr=q.gr); q.la.glow(xc + x, yh + y, 6.5, 6.5, (.9, .10, .06), ch=lu.ve(.42), zo=-856, gr=q.gr)
    ciclo(lu, 1.90476, [(0, 1007, alf_(g1, 1, .1)), (.7, 1007, alf_(g1, .08, .4)), (.95, 1007, alf_(g2, 1, .1)), (1.65, 1007, alf_(g2, .08, .4))])
    for i, a in enumerate(W): f = i * .9; ciclo(lu, 3.80952, [(f, 1007, alf_(a, .10, .08)), ((f + 1.2 + i * .2) % 3.80952, 1007, alf_(a, 1, .08))])
    for x, y, a, b, co, v in ((-210, 10, 190, 34, (1, .62, .32), .20), (270, 10, 190, 32, (1, .62, .32), .20), (30, 6, 150, 20, (1, .66, .38), .20), (-392, 11, 44, 13, (1, .70, .36), .42), (-300, 11, 36, 12, (1, .70, .36), .42), (-150, 11, 50, 14, (1, .70, .36), .42), (-62, 11, 34, 12, (1, .70, .36), .42), (52, 11, 48, 13, (1, .70, .36), .42), (158, 11, 40, 13, (1, .70, .36), .42), (262, 11, 46, 13, (1, .70, .36), .42), (352, 11, 36, 12, (1, .70, .36), .42)): k.la.glow(x, yh + y, a, b, co, ch=lu.ve(v), zo=-855, gr=k.gr)
    A_ = [L.group() for _ in range(3)]
    for i in range(48): x, a = r.uniform(-440, 400), r.random(); q = k.sub(gr=[A_[i % 3]]); co = r.choice(((1, .66, .32), (1, .78, .48), (1, .52, .20), (1, .70, .40))); q.la.disc(x, yh - 5 - 60 * a, r.uniform(3, 7) * (1 + a), co, ry=.5 + .7 * a, ch=lu.ve(.42), zo=-854, gr=q.gr, hd=i % 2 == 0)
    for i, a in enumerate(A_): f = i * .47; ciclo(lu, 1.42857, [(f, 1007, alf_(a, .25, .4)), ((f + .7) % 1.42857, 1007, alf_(a, 1, .4))])
    # camino de la luna: escamas de luz que cambian
    G = [L.group() for _ in range(3)]; k0 = s0.tinta(-850)
    for i in range(54): p_ = (i + .5) / 54; q = k0.sub(gr=[G[i % 3]]); w = (5 + 30 * p_) * r.uniform(.4, 1.1); q.la.disc(45 + r.gauss(0, .55) * (5 + 20 * p_), yh - 3 - 146 * p_, w / 2, (.92, .85, .72), ry=.45 + 1.0 * p_, ch=lu.ve(.58), zo=-850, gr=q.gr, hd=i % 3 == 2)
    for i, a in enumerate(G): f = i * .3175; ciclo(lu, .95238, [(f, 1007, alf_(a, .25, .3)), ((f + .42) % .95238, 1007, alf_(a, 1, .3))]); mece(lu, a, 5, 0, 1.90476, fase=f)
    ORO, ROS_, BLA = (1, .74, .34), (1, .42, .36), (.96, .90, .82)                              # el extra: fuegos artificiales sobre la bahia mientras se abrazan, en los golpes de la cancion
    for i, (t, x, y, R, co) in enumerate(((144.06, -128, 118, 30, ORO), (144.775, 158, 112, 34, ORO), (145.01, -56, 88, 22, BLA), (145.72, 214, 134, 30, ROS_), (146.20, -150, 128, 34, ORO), (146.68, 132, 92, 26, BLA))): cohete(lu, s0, t, x, y, R, co, i)
    # faro: su luz barre la bahia
    p = lejos(lu, .03, -5, -840); xf = -322; para(p, 'f_faro', xf, yh - 12, -840, .30, poco=.3); xl, yl = xf + (294 / 588 - .5) * 0 - 1, yh - 12 + 116; k = p.tinta(-820); g, gi, gd = L.group(), L.group(), L.group(); q = k.sub(gr=[g]); q.la.glow(xl, yl, 30, 30, (1, .92, .76), ch=lu.ve(.76), zo=-820, gr=q.gr); q.la.glow(xl, yl, 62, 52, (.9, .74, .5), ch=lu.ve(.30), zo=-820, gr=q.gr)
    for gg, sg in ((gi, -1), (gd, 1)): q = k.sub(gr=[gg]); [q.la.glow(xl + sg * d, yl - d * .02, a, b, (1, .93, .80), ch=lu.ve(v), zo=-821, gr=q.gr) for d, a, b, v in ((60, 74, 9, .42), (130, 120, 15, .30), (215, 160, 22, .20))]
    ce = lu.punto(k, xl, yl, g); per = 3.80952; [(T.scale(.08, a, ce, .12, 1, 0), T.alpha(.08, a, 0, 0)) for a in (gi, gd)]; T.alpha(.08, g, .45, 0)
    ciclo(lu, per, [(0, 2067, esc_(gd, ce, 8.333, 1, .62, 15)), (.62, 2067, esc_(gd, ce, .12, 1, .62, 14)), (1.9, 2067, esc_(gi, ce, 8.333, 1, .62, 15)), (2.52, 2067, esc_(gi, ce, .12, 1, .62, 14)), (.52, 1007, alf_(g, 1, .12)), (.68, 1007, alf_(g, .45, .35)), (2.42, 1007, alf_(g, 1, .12)), (2.58, 1007, alf_(g, .45, .35)), (.03, 1007, alf_(gd, 1, .30)), (.90, 1007, alf_(gd, 0, .30)), (1.93, 1007, alf_(gi, 1, .30)), (2.80, 1007, alf_(gi, 0, .30))])
    # veleros amarrados y un barco que cruza
    for x, y, e_, q_, z, es in ((300, -20, .32, .05, -800, False), (-196, -15, .20, .04, -812, True)):
        g = L.group(); p = lejos(lu, q_, -5, z); para(p, 'f_velero', x, y - 1.5, z, e_, poco=.3, gr=[g], espejo=es); mece(lu, g, .9, 1.3, 2.85714, fase=.4 if es else 0); k = p.tinta(z - 2, gr=[]); [k.la.disc(x + r.gauss(0, 3), y - 3 - j * 4.5, (24 - j * 2.2) * e_ / .32, (.16, .13, .12), ry=1.2 + j * .1, ch=lu.ve(.58), zo=z - 2, gr=k.gr, hd=j % 2 == 1) for j in range(7)]; k.la.disc(x + .6 * 30 * e_ * .0, y - 40, 3, (1, .8, .5), ry=1., ch=lu.ve(.42), zo=z - 2, gr=k.gr)
    p = lejos(lu, .04, -5, -830); g = L.group(); k = p.tinta(-830, gr=[g]); y = yh - 5; x = 380; k.la.rect(x, y + 3, 62, 6, (.10, .085, .085), zo=-830, gr=k.gr); k.la.tri((x - 31, y + 6), (x - 31, y), (x - 40, y + 6), (.10, .085, .085), zo=-830, gr=k.gr); k.la.rect(x + 3, y + 9, 46, 6, (.17, .145, .135), zo=-829, gr=k.gr); k.la.rect(x + 6, y + 14.5, 32, 5, (.13, .11, .11), zo=-829, gr=k.gr); [k.la.rect(x - 16 + i * 5.4, y + 9, 3, 2.6, (1, .80, .48), zo=-828, gr=k.gr) for i in range(8)]; [k.la.rect(x - 6 + i * 5.4, y + 14.5, 3, 2.2, (1, .86, .60), zo=-828, gr=k.gr) for i in range(5)]
    k.la.disc(x - 38, y + 9, 1.1, (.4, 1, .5), zo=-828, gr=k.gr); [k.la.disc(x - 14 + i * 7, y - 4 - i % 3 * 4, 4.5, (1, .72, .40), ry=.7, ch=lu.ve(.42), zo=-831, gr=k.gr) for i in range(6)]; T.move(t0 + .03, g, -230, 0, round(t1 - t0, 2))
    aves(lu, s0, [(-250, 60, .9), (-228, 68, .75), (-276, 73, .8), (-300, 64, .7), (-200, 76, .65)], -720, 360, 66, (.040, .036, .038), s=.9)
    return s0
def cohete(lu, p, t, x, y, R, co, sem, z=-951):
    """fuego artificial lejano: sube, se abre con el golpe, cae despacio, se apaga y se refleja en la bahia."""
    L, T = lu.L, lu.T; r = random.Random(sem); k = p.tinta(z); g, gc, gs = L.group(), L.group(), L.group(); q = k.sub(gr=[gs]); q.la.disc(x, y - 60, .9, (1, .85, .6), ry=3., zo=z, gr=q.gr); T.alpha(.06, gs, 0, 0); T.alpha(t - .62, gs, .9, .05); T.move(t - .62, gs, 0, 60, .60, 15); T.alpha(t - .06, gs, 0, .05)
    q = k.sub(gr=[g, gc]); cl = mez(co, (1, 1, .92), .6)
    for n, ra, w in ((14, 1., 1.), (9, .58, .85)):
        for i in range(n): a = 2 * math.pi * (i + r.uniform(-.25, .25)) / n; d = ra * r.uniform(.86, 1.08) * R; u, v = math.cos(a), math.sin(a); q.la.line(x + u * d * .52, y + v * d * .52, x + u * d, y + v * d, w * .8, co, zo=z, gr=q.gr, hd=ra < 1); q.la.disc(x + u * d, y + v * d, w, cl, zo=z + 1, gr=q.gr)
    q.la.glow(x, y, R * 1.25, R * 1.25, co, ch=lu.ve(.30), zo=z - 1, gr=q.gr); ce = lu.punto(k, x, y, g); T.scale(.07, gc, ce, .08, .08, 0); T.alpha(.07, gc, 0, 0); T.alpha(t, gc, 1, .03); T.scale(t, gc, ce, 12.5, 12.5, .85, 17); T.move(t + .30, g, 0, -9, 1.3, 14); T.alpha(t + .55, gc, 0, .95)
    ga = L.group(); q = k.sub(gr=[ga]); [q.la.disc(x + r.gauss(0, 7), -14 - 5.5 * i, R * r.uniform(.25, .55), co, ry=.7 + .1 * i, ch=lu.ve(.30), zo=-853, gr=q.gr, hd=i % 2 == 1) for i in range(8)]; T.alpha(.07, ga, 0, 0); T.alpha(t, ga, 1, .08); T.alpha(t + .30, ga, 0, 1.1)
def pesca(lu, t1):
    """muelle de pesca con sus focos, y el agua de abajo."""
    L, T = lu.L, lu.T; p = lejos(lu, .10, -3, -600); p.imagen('f_muelle', XC, 62, z=-600, ancho=0, poco=.35, e=1.25, tono=lambda c, q: tuple(max(v, w * (.8 + .4 * ((int(q[1]) * 7) % 10) / 10)) for v, w in zip(c, (.092, .070, .058))) if q[2] > 551 and max(c) < .05 else c); k = p.tinta(-560); G = [L.group() for _ in range(3)]; j = 0
    for a, b in ((-26, -15.6), (-15.6, -5.2), (-5.2, 5.2), (5.2, 15.6), (15.6, 26)):
        for i in range(1, 17):
            x, y = PM(a + (b - a) * i / 17, 24., 4.45 - 1.05 * (1 - (2 * i / 17 - 1) ** 2)); q = k.sub(gr=[G[j % 3]]); j += 1; q.la.disc(x, y, 1.7, (1, .93, .76), zo=-559, gr=q.gr); q.la.glow(x, y, 11, 11, (1, .66, .30), ch=lu.ve(.42), zo=-560, gr=q.gr, hd=i % 2 == 0)
    for i, g in enumerate(G): f = i * .635; ciclo(lu, 1.90476, [(f, 1007, alf_(g, .55, .3)), ((f + .5) % 1.90476, 1007, alf_(g, 1, .4))])
    for x in (-15.6, -5.2, 5.2, 15.6):                                                        # farolas: resplandor, cono y su charco de luz en las tablas
        u, v = PM(x + .8, 24.1, 3.9); w, h = PM(x + .8, 21.5, 0); k.la.glow(u, v, 26, 24, (1, .72, .38), ch=lu.ve(.58), zo=-558, gr=k.gr); [k.la.tri((u, v), (w - a, h), (w + a, h), (1, .70, .38), ch=lu.ve(.07), zo=-561, gr=k.gr) for a in (34, 52, 72)]; k.la.glow(w, h + 1, 78, 9, (1, .74, .42), ch=lu.ve(.58), zo=-557, gr=k.gr)
    k = p.tinta(-616); r = random.Random(8); A = [L.group() for _ in range(3)]              # el agua entre los pilotes: ondas y la luz de cada farola partida en rayas
    for i in range(-3, 4): [k.la.rect(XC + i * 170, yy, 171, hh, co, zo=-616, gr=k.gr) for yy, hh, co in ((-88, 17, (.026, .021, .021)), (-104, 16, (.036, .029, .028)), (-128, 33, (.046, .037, .034)))]
    for i in range(54): u = r.random(); q = k.sub(gr=[A[i % 3]]); q.la.disc(XC + r.uniform(-560, 620), -84 - 60 * u, r.uniform(9, 26) * (.6 + .6 * u), r.choice(((.27, .20, .15), (.20, .165, .15), (.40, .27, .17))), ry=.5 + .8 * u, ch=lu.ve(.58), zo=-614, gr=q.gr, hd=i % 2 == 0)
    for x in (-15.6, -5.2, 5.2, 15.6):
        u, _ = PM(x + .8, 24.1, 3.9)
        for i in range(15): v = (i + r.random()) / 15; q = k.sub(gr=[A[i % 3]]); q.la.disc(u + r.gauss(0, 3 + 5 * v), -80 - 64 * v, r.uniform(4, 10) * (.7 + .7 * v), (1, .66, .34), ry=.7 + .9 * v, ch=lu.ve(.58), zo=-613, gr=q.gr, hd=i % 3 == 0)
    f_ = Plano(lu, 0, -3, -612, ky=1.); k = f_.tinta(-612)
    for i in range(26): v = (i + .5) / 26; q = k.sub(gr=[A[i % 3]]); q.la.disc(45 + r.gauss(0, 7 + 6 * v), -82 - 62 * v, r.uniform(5, 15), (.86, .79, .67), ry=.6 + .5 * v, ch=lu.ve(.58), zo=-612, gr=q.gr, hd=i % 3 == 0)
    for i, g in enumerate(A): f = i * .3175; ciclo(lu, .95238, [(f, 1007, alf_(g, .35, .3)), ((f + .42) % .95238, 1007, alf_(g, 1, .3))]); mece(lu, g, 5, 0, 1.90476, fase=f)
    return p
def cerca_agua(lu, t1):
    """el agua de adelante: tapa los pies de los pilotes; sus brillos corren y se detienen junto con el bote."""
    L, T = lu.L, lu.T; r = random.Random(9); a = Plano(lu, 0, 3, -200, ky=1.); k = a.tinta(-200); [k.la.rect(x, yy, 281, hh, co, zo=-200, gr=k.gr) for x in (-280, 0, 280) for yy, hh, co in ((-146, 8, (.056, .045, .041)), (-154.5, 9.4, (.050, .041, .038)), (-178, 38, (.040, .033, .032)))]; [k.la.rect(x, -143, 281, 3, (.030, .026, .028), ch=lu.ve(.58), zo=-199, gr=k.gr) for x in (-280, 0, 280)]
    G = [L.group() for _ in range(3)]; k = a.tinta(-196)
    for i in range(48): x, u = r.uniform(-410, 410), r.random(); q = k.sub(gr=[G[i % 3]]); q.la.disc(x, -146 - 30 * u, r.uniform(8, 26), r.choice(((.36, .29, .25), (.52, .38, .25), (.28, .24, .23))), ry=.5 + .6 * u, ch=lu.ve(.58), zo=-196, gr=q.gr, hd=i % 2 == 0)
    for i in range(12): u = i / 12; q = k.sub(gr=[G[i % 3]]); q.la.disc(45 + r.gauss(0, 14), -146 - 30 * u, r.uniform(8, 20), (.85, .76, .62), ry=.7, ch=lu.ve(.42), zo=-195, gr=q.gr)
    for i, g in enumerate(G): f = i * .3175; ciclo(lu, .95238, [(f, 1007, alf_(g, .3, .3)), ((f + .42) % .95238, 1007, alf_(g, 1, .3))]); mece(lu, g, 7, 0, 1.90476, fase=f)
    p = lejos(lu, .10, 3, -194); k = p.tinta(-194)                                             # las farolas tambien brillan en el agua de adelante
    for x in (-15.6, -5.2, 5.2, 15.6):
        u_, _ = PM(x + .8, 24.1, 3.9)
        for i in range(11): v = (i + r.random()) / 11; q = k.sub(gr=[G[i % 3]]); q.la.disc(u_ + r.gauss(0, 9), -146 - 32 * v, r.uniform(9, 20), (1, .64, .32), ry=.8 + .6 * v, ch=lu.ve(.42), zo=-194, gr=q.gr, hd=i % 3 == 0)
    p = lejos(lu, 1., 3, -190, ta=141.4); k = p.tinta(-190)                                      # espuma y rayas que pasan mientras el bote avanza
    for i in range(46): x, u = r.uniform(-420, 860), r.random(); k.la.disc(x, -147 - 28 * u, r.uniform(10, 34), r.choice(((.55, .50, .46), (.38, .33, .30), (.70, .60, .46))), ry=.4 + .5 * u, ch=lu.ve(.42), zo=-190, gr=k.gr, hd=i % 2 == 0)

def bote(lu, Q):
    """entra planeando por la derecha, recibe al cubo, avanza un poco y se queda quieto meciendose."""
    L, T = lu.L, lu.T; g, gm = L.group(), L.group(); p = Plano(lu, 0, 5, -400, ky=1.); y = FB - 674; tc = Q.tcae; p.imagen('f_bote', -76, y + 11, z=-400, ancho=0, poco=.3, gr=[g, gm]); k = p.tinta(-399, gr=[g, gm]); xl, yl = -76 + 43.5, y + 33; gl = L.group(); q = k.sub(gr=[gl]); [q.la.glow(xl, yl, a, b, (1, .66, .30), ch=lu.ve(v), zo=-399, gr=q.gr) for a, b, v in ((13, 13, .76), (34, 32, .42), (76, 60, .20))]; ciclo(lu, .95238, [(0, 1007, alf_(gl, .78, .2)), (.31, 1007, alf_(gl, 1, .16)), (.55, 1007, alf_(gl, .86, .12)), (.74, 1007, alf_(gl, 1, .2))])
    T.move(.07, g, 520, 0, 0); T.move(141.0, g, -520, 0, 2.0, 15); T.move(tc, g, 0, -4.5, .12, 15); T.move(tc + .13, g, 0, 6.5, .36, 13); T.move(tc + .50, g, 0, -2, .40, 13); mece(lu, gm, 0, 1.4, 2.85714, t0=tc + .95)
    a = Plano(lu, 0, 3, -180, ky=1.); k = a.tinta(-180, gr=[g]); r = random.Random(3)
    for i in range(16): u = i / 16; k.la.disc(-76 + r.gauss(0, 5), y - 20 - 30 * u, (58 - 18 * u) * r.uniform(.7, 1.1), ((.34, .09, .06) if i < 5 else (.20, .15, .12)), ry=1.3 + .6 * u, ch=lu.ve(.58), zo=-180, gr=k.gr)
    [k.la.disc(xl + r.gauss(0, 2), y - 20 - 4.4 * i, 11 - .5 * i, (1, .68, .34), ry=1., ch=lu.ve(.58), zo=-179, gr=k.gr) for i in range(7)]
    f = L.group(); q = a.tinta(-178, gr=[g, f]); T.alpha(TP + .1, f, .0, 1.7)                  # estela
    for i in range(18): u = i / 18; sg = 1 if i % 2 else -1; q.la.disc(-160 - 250 * u, y - 19 + sg * (1.5 + 8 * u), r.uniform(12, 26) * (1 + .5 * u), (.86, .82, .76), ry=.7 + .6 * u, ch=lu.ve((.58, .42, .30)[min(2, int(u * 3))]), zo=-178, gr=q.gr, hd=i % 3 == 2)
    salpica(lu, a, tc + .01, -76, y - 17, .8, z=-176)
def los_dos(lu, p, xi, xd):
    """bajan de los carros, caminan uno hacia el otro y se abrazan."""
    L, T = lu.L, lu.T; HB, HG = 63, 58; Z = -500; EL = dict(mujer=False, seed=5, ropa=(.20, .30, .44), pant=(.10, .10, .14), piel=(.80, .56, .42), pelo=(.10, .06, .045), falda=False); LA = dict(mujer=True, seed=9, ropa=(.82, .16, .22), piel=(.86, .63, .50), pelo=(.20, .09, .05), falda=True); LU = dict(rim=(1, .78, .52), rim2=(1, .86, .66))
    def turno(a, b=None): g = L.group(); T.toggle(.05, g, False); T.toggle(a, g, True); b and T.toggle(b, g, False); return g
    xb, xg, tj = XC - 8.5, XC + 8.5, 145.50; Y = YC
    for nom, D, h, d, x0, xf, ts, tw, per, z in (('el', EL, HB, 1, xi, xb - 5, 142.35, 143.05, .95238, Z), ('ella', LA, HG, -1, xd, xg + 5, 142.85, 143.50, .85714, Z + 60)):
        g = turno(ts, tw); T.move(.07, g, 0, -11, 0); T.alpha(.07, g, 0, 0); T.alpha(ts + .01, g, 1, .22); T.move(ts, g, 0, 11, round(tw - ts - .04, 3), 13); Actor(lu, p.tinta(z), x0, Y, h, 'mira', dir=d, gr=[g], t0=ts, t1=tw, **D, **LU)
        g = turno(tw, tj - .30); Actor(lu, p.tinta(z), x0, Y, h, 'camina', dir=d, per=per, gr=[g], t0=tw, t1=tj - .30, **D, **LU); T.move(tw, g, xf - d * 6 - x0, 0, round(tj - .30 - tw, 3))
        g = turno(tj - .30, tj); A = [(18, 50), (62, 84)] if d > 0 else [(24, 66), (86, 108)]; Actor(lu, p.tinta(z), xf - d * 6, Y, h, 'mira', dir=d, per=.62, gr=[g], t0=tj - .30, t1=tj, brazos=([(v * .8, w * .9) for v, w in A], A), **D, **LU); T.move(tj - .30, g, d * 7, 0, .30)
        g = turno(tj); A = ([(44, 82), (45, 83)], [(56, 92), (57, 93)]) if d > 0 else ([(70, 112), (71, 113)], [(84, 122), (85, 123)]); Actor(lu, p.tinta(z), xb if d > 0 else xg, Y, h, 'mira', dir=d, per=2.85714, gr=[g], t0=tj, brazos=A, **D, **LU); ce = lu.punto(p.tinta(z), xb if d > 0 else xg, Y, g); T.rot(tj + .02, g, ce, d * 3.2, .5, 13)
    k = p.tinta(Z - 4); g = L.group(); q = k.sub(gr=[g]); q.la.glow(XC, Y, 70, 9, (1, .84, .62), ch=lu.ve(.58), zo=Z - 4, gr=q.gr); q.la.glow(XC, Y + 30, 74, 58, (1, .80, .56), ch=lu.ve(.20), zo=Z - 5, gr=q.gr); T.alpha(.06, g, 0, 0); T.alpha(142.3, g, 1, 1.2)
def grua(J, x, y):
    """gancho de carga colgado de su cadena."""
    pie(J, 'f_gancho', x, y - 4, -210, e=1., poco=.2); k = J.p.tinta(-211)
    for i in range(16): v = y + 133 + i * 5.1; k.la.rect(x, v, 1.6 if i % 2 else 4.6, 6.4, (.30, .27, .25) if i % 2 else (.42, .38, .35), zo=-211, gr=k.gr); i % 2 or k.la.rect(x, v, 2., 3.2, (.05, .04, .04), zo=-210, gr=k.gr)
def cajas_(J, x0, x1, y):
    W = x1 - x0; n = max(1, round(W / 62)); [pie(J, 'f_caja', x0 + 33 + (i * (W - 66) / (n - 1) if n > 1 else (W - 66) / 2), y - 2, -250 + i * 24, poco=.3) for i in range(n)]
def final(sh, cam, M):
    L, T = sh.L, sh.T; t1 = 147.55; lu = Lugar(sh, cam, 'final', T0, t1); J = Juego(lu, M); Q = Muelle(L, getattr(getattr(M, 'curso', None), 'h', F0)); X = Q.X; r = lu.rnd
    for a, b, y in Q.P: J.solido(max(a, X(288) + 20), b, y - 34, y); a > X(289) and J.mortal(a - 3, a + 8, y - 80, y - 14)
    J.solido(X(299.45), L.x(158.), FB - 30, FB); ab = sorted(Q.P + [(X(299.45), L.x(158.), FB)])
    for (a, b, _), (c, d, _) in zip(ab, ab[1:]): c - b > 6 and J.mortal(b, c, 492, 530)
    for x, y, n in Q.pin: [J.mortal(x - w, x + w, y + u, y + v) for w, u, v in (((23, 2, 14), (15, 14, 19)) if n == 'f_erizos' else ((21, 2, 13), (14, 13, 22)))]; pie(J, n, x, y - 3, -205, e=1.08, poco=.2)
    for x, y in Q.gan: J.mortal(x - 10, x + 10, y + 3, 850); grua(J, x, y)
    for x, y in Q.orbes: J.orbe(x, y); orbe_v(lu, J, x, y, (1, .80, .24))
    for x, y in Q.pads: J.pad(x, y, '35'); resorte_v(lu, J, x, y, (1, .82, .28))
    for a, b, y in Q.base:
        W = b - a; n = math.ceil(W / 189); k = J.p.tinta(-300)
        for i in range(n): x = a + 96 + i * (W - 192) / max(1, n - 1); J.p.imagen('f_piso', x, y + 6 - 63, z=-300 + i % 2 * 24, ancho=0, poco=.4)
    [cajas_(J, a, b, y - 30) for a, b, y in Q.sube]; [pie(J, 'f_bita', x, F0 - 3, -215, poco=.2) for x in (X(288) - 150, Q.fin - 30)]
    [pie(J, n, x, F0 - 3, -320, e=.96, poco=.3) for n, x in (('f_barril', X(294.62) + 60), ('f_nasas', X(294.62) - 30))] if 0 else None
    bahia(lu, t1); p = pesca(lu, t1); e = .34; xi, xd = XC - 169, XC + 169; carro(lu, p, xi, -5.5, e, 1, MORA, -470, 138.25, 142.0, -540, 21); carro(lu, p, xd, -4.5, e, -1, ROJO, -430, 138.75, 142.5, 400, 21); los_dos(lu, p, xi + 6, xd - 8); cerca_agua(lu, t1); bote(lu, Q)
    for x, a, b in ((xi, 1, 0), (xd, -1, 1)): g = L.group(); q = p.tinta(-436 if b else -476, gr=[g]); x0, y0 = x + a * -8, -5.5; q.la.glow(x0 + a * 14, y0 - 1.5, 17, 5, (1, .78, .48), ch=lu.ve(.42), zo=q.z + 45, gr=q.gr); T.alpha(.06, g, 0, 0); T.alpha(142.1 + b * .5, g, 1, .2)                       # luz de adentro al abrir la puerta
    sh.velo(T0, .0, .55, NEG, 1.); sh.velo(t1, 1.0, .02, (0, 0, 0), 1.); cam.z(143.1, 1.14, 3.4, 13)
    return lu, J
