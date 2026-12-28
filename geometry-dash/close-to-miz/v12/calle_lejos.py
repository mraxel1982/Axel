"""Lo que esta lejos: cielo con luna y nubes que caminan, torres con ventanas, el tren elevado, la segunda fila de casas, el mar y el puente."""
from calle import *
LX, LY, LR = -19, 158, 34                                                      # la luna
def nube(s, k, x, y, w, h, rnd, claro, medio, oscuro, gr=None, n=9, capas=3, filo=.8, luna=(LX, LY)):
    """cumulo: por capas, primero todos los cantos iluminados y encima todos los cuerpos, asi solo se ve el borde de la silueta (nada de circulos por dentro)."""
    q = k.sub(gr=gr) if gr else k; q.z = k.z + 1; per = lambda u: max(0, 1 - u * u) ** .6 * (.70 + .30 * math.sin(4.2 * u + rf)); rf = rnd.uniform(0, 6)
    for j in range(capas):
        t = j / max(1, capas - 1); B = []
        for i in range(n + 2 * j): u = (-1 + 2 * (i + .5) / (n + 2 * j) + rnd.uniform(-.05, .05)) * (1 - .06 * (capas - 1 - j)); r = h * (.25 - .04 * t) * (.52 + .62 * per(u)) * rnd.uniform(.78, 1.25); B.append((x + u * w * .5, y + h * per(u) * (.74 - .52 * t) - r * .3, r))
        a = math.atan2(luna[1] - y + h, luna[0] - x); f = 1 - .42 * t; co, me = mix(medio, claro, f), mix(oscuro, medio, 1 - .45 * t); q.z += 1
        for X, Y, r in B: q.disc(X, Y, r, co, ry=r * .90, step=0)
        q.z += 1
        for X, Y, r in B: q.disc(X - math.cos(a) * filo * .6, Y - filo * (.55 + r * .035), r - .15, me, ry=r * .90, step=0)
        q.z += 1
        for X, Y, r in B[::1 if n < 8 else 2]: q.glow(X + math.cos(a) * r * .10, Y + r * .30, r * .86, r * .62, mix(me, co, .62), ch=s.ve(.42), step=0)
        q.z += 1
        for X, Y, r in B[::2]: q.glow(X, Y - r * .55, r * 1.8, r * 1.0, mix(oscuro, me, .30), ch=s.ve(.58), step=0)
    for i in range(6): u = -.83 + .333 * i; q.glow(x + u * w * .5, y - h * .02, w * .19, h * .24, oscuro, ch=s.ve(.76))
    k.z = max(k.z, q.z)
def cielo(s):
    L, T, rnd = s.L, s.T, random.Random(5); k = s.ink(INF, -421, 421, -5, z=-1000)
    k.box(-450, -30, 450, 250, (.064, .078, .104)); k.lin((-450, -30), (450, -30), (-450, 150), (.150, .180, .228)); k.lin((450, 250), (-450, 250), (450, 60), (.018, .024, .037))
    s.luz(k, LX, LY - 14, 250, 190, (.34, .40, .49), .42)
    G = [L.group() for _ in range(3)]; Q = lambda *a: [tuple(q) for q in a]
    # nubes de atras: velos largos
    for i in range(10): x, y = rnd.uniform(-430, 430), rnd.uniform(40, 215); w = rnd.uniform(70, 150); k.sub(gr=G[i % 2]).glow(x, y, w, w * rnd.uniform(.13, .22), rnd.choice(((.030, .039, .056), (.036, .046, .066), (.125, .150, .190))), ch=s.ve(rnd.choice((.42, .58))), zo=k.z + 1)
    nube(s, k, 372, 96, 200, 50, rnd, (.178, .212, .264), (.094, .114, .146), (.056, .069, .091), G[0], 7, 2); nube(s, k, 212, 100, 230, 84, rnd, (.270, .315, .385), (.112, .136, .174), (.060, .074, .098), G[0], 8, 2); nube(s, k, -300, 106, 280, 62, rnd, (.215, .255, .315), (.098, .119, .152), (.055, .068, .090), G[1], 9, 2)
    # la luna: disco, mares y crateres
    s.luz(k, LX, LY, 118, 118, (.62, .70, .82), .42); s.luz(k, LX, LY, 58, 58, (.86, .92, 1), .58); k.disc(LX, LY, LR + .5, (.80, .84, .90)); k.disc(LX - .3, LY + .3, LR - .5, (.925, .940, .955)); D = lambda x, y, r, c, v, ry=None: s.luz(k, LX + x * LR, LY + y * LR, r * LR * 1.35, (ry or r) * LR * 1.35, c, v); M = (.56, .60, .67)
    for x, y, r, ry in ((-.30, .40, .34, .30), (.12, .36, .22, .22), (.34, .14, .28, .24), (.63, .30, .13, .16), (.54, -.10, .20, .22), (.36, -.18, .13, .13), (-.60, .12, .30, .44), (-.46, -.30, .17, .17), (-.18, -.30, .26, .22), (-.04, .73, .44, .09), (-.20, .06, .24, .16)): D(x, y, r, M, .58, ry)
    for x, y, r in ((-.34, .44, .16), (.10, .36, .11), (.36, .16, .14), (.64, .30, .08), (-.62, .20, .14), (-.60, -.02, .10), (-.46, -.30, .09), (-.16, -.34, .11), (.52, -.12, .10), (-.08, .04, .06)): k.disc(LX + x * LR, LY + y * LR, r * LR, (.715, .745, .795), ry=r * LR * .86)
    for x, y, r in ((-.08, -.70, .055), (-.27, .12, .045), (-.50, .10, .035), (.30, -.44, .05), (.44, -.50, .04), (.10, -.52, .045), (.20, -.66, .04), (.02, -.14, .03), (.70, -.30, .04), (-.30, -.60, .045), (.36, .58, .035), (.58, .56, .03)): k.disc(LX + x * LR, LY + y * LR, r * LR, (.86, .88, .91)); k.disc(LX + x * LR - .25, LY + y * LR + .25, r * LR * .74, (.955, .965, .98))
    k.z += 1; [k.line(LX - .08 * LR, LY - .70 * LR, LX + (-.08 + .5 * math.cos(a)) * LR, LY + (-.70 + .5 * math.sin(a)) * LR, .5, (.99, .99, 1), step=0, ch=s.ve(.58)) for a in (.5, 1.1, 1.75, 2.4, 2.9)]
    D(.62, -.56, .62, (.60, .66, .76), .30)
    # nubes por delante de la luna
    nube(s, k, -82, 146, 84, 36, rnd, (.66, .72, .82), (.180, .212, .262), (.050, .062, .084), G[2], 7, 2, .7)
    for x, y, w, h, c, v in ((-44, 150, 46, 6.5, (.055, .068, .090), .76), (-30, 138, 30, 4.5, (.070, .085, .110), .58), (12, 133, 40, 5.5, (.050, .062, .083), .76), (44, 140, 34, 4, (.090, .108, .138), .58), (70, 128, 60, 7, (.050, .062, .083), .58)): k.sub(gr=G[2]).glow(x, y, w, h, c, ch=s.ve(v), zo=k.z + 1)
    k.z += 2
    for g, dx in zip(G, (-26, 17, -40)): T.move(T0, g, dx, 0, TF - T0)
    # bruma pegada al horizonte
    k.lin((-450, -30), (450, -30), (-450, 74), (.205, .240, .292), ch=s.ve(.76))
# ---------------------------------------------------------------- torres
def torre(s, k, x0, x1, top, rnd, lado, tono=1.0, luz=.55, neon=None, antena=0, piso=8.7, hueco=5.0, caj=True):
    """torre de oficinas: frente y costado, pisos, parteluces y ventanas encendidas por tramos (una tira de luz detras de los parteluces hace varias ventanas). lado: 1 costado a la derecha, -1 a la izquierda."""
    w = x1 - x0; W = w * .27; a, b = (x0, x1 - W) if lado > 0 else (x0 + W, x1); e, f_ = (b, x1) if lado > 0 else (x0, a); F, C_ = sc((.074, .092, .120), tono), sc((.040, .050, .067), tono); y0 = -14
    k.box(a, y0, b, top, F); k.poly([(e, y0), (f_, y0), (f_, top - w * .035), (e, top)] if lado > 0 else [(e, y0), (f_, y0), (f_, top), (e, top - w * .035)], C_); k.lin((a, y0), (b, y0), (a, top * .55), sc((.128, .152, .190), tono), ch=s.ve(.76)); k.lin((e, y0), (f_, y0), (e, top * .55), sc((.092, .112, .142), tono), ch=s.ve(.76))
    n = int((top - 5) / piso); k.z += 1; li, pa = sc((.128, .156, .198), tono), sc((.100, .123, .158), tono); vi = sc((.047, .060, .081), tono); Y = [top - 3 - i * piso - piso * .60 for i in range(n)]
    for y in Y: (k.box(a + .4, y - hueco / 2, b - .4, y + hueco / 2, vi, step=0) if y > 22 else None)                      # abajo se los come la bruma
    k.quad((a, top * .52), (b, top * .78), (b, top * .94), (a, top * .68), sc((.150, .182, .230), tono), ch=s.ve(.20)); k.z += 1; m = max(3, int((b - a) / 4.6)); me = max(2, int(W / 5)); cel = (b - a) / m; P_ = ((.94, .75, .46), (.88, .69, .41), (.74, .59, .38), (.99, .88, .66), (.66, .72, .74))
    for y in Y:
        if y < 16: continue
        r = rnd.random(); T_ = [(rnd.randrange(2), m - 1 - rnd.randrange(2))] if r < luz * .18 else [(j, rnd.choice((1, 1, 2, 2, 3))) for j in rnd.sample(range(m), min(m, 1 + (rnd.random() < .55)))] if r < luz else [(rnd.randrange(m), 1)] if r < luz + .16 else []
        for j, u in T_: u = min(u, m - j); k.box(a + cel * j + .3, y - hueco / 2, a + cel * (j + u) - .3, y + hueco / 2, sc(rnd.choice(P_), rnd.uniform(.50, .95) * tono), step=0, ch=s.lz.c, **({'gr': s.vent[rnd.randrange(5)]} if rnd.random() < .26 else {}))
        if rnd.random() < luz * .34: j = rnd.randrange(me); k.box(e + W * j / me + .45, y - hueco / 2 - .3, e + W * (j + 1) / me - .45, y + hueco / 2 - .3, sc((.70, .55, .34), rnd.uniform(.5, .9) * tono), step=0, ch=s.lz.c)
    k.z += 1; [k.box(a + cel * j - .42, y0, a + cel * j + .42, top, pa, step=0) for j in range(1, m)]; [k.box(e + W * j / me - .3, y0, e + W * j / me + .3, top - w * .03, sc(pa, .70), step=0) for j in range(1, me)]
    k.z += 1; k.box(a, top - .5, b, top + .5, sc((.185, .220, .275), tono))
    if caj: u = rnd.uniform(.18, .34); k.box(a + (b - a) * u, top, a + (b - a) * (u + .44), top + 5, sc(C_, .9)); k.box(a + (b - a) * u, top + 4.4, a + (b - a) * (u + .44), top + 5.1, li)
    if neon: k.box(a, top - 5.4, b, top - 2.6, neon, ch=s.v1); s.luz(k, (a + b) / 2, top - 4, w * .8, 13, neon, .42)
    if antena: X = a + (b - a) * .5; k.box(X - .7, top, X + .7, top + antena, (.080, .094, .120)); [k.line(X - 1.8, top + 5 + j * antena / 5, X + 1.8, top + 8 + j * antena / 5, .4, (.10, .12, .15), step=0) for j in range(3)]; baliza(s, k, X, top + antena)
def baliza(s, k, x, y, r=1.25):
    """foco rojo de azotea: late despacio."""
    k.disc(x, y, r, (1, .16, .20), ch=s.v2); s.luz(k, x, y, r * 8, r * 8, (1, .10, .16), .42, gr=s.bal)
def ciudad(s):
    """dos planos de torres: siluetas en la bruma (Z 16) y torres con todas sus ventanas (Z 9)."""
    rnd = random.Random(8); k = s.ink(16, -421, 575, -5, z=-700); x = -425
    while x < 575:
        w = rnd.uniform(15, 36); h = rnd.choice((22, 30, 38, 46, 58, 70)) * rnd.uniform(.8, 1.15); c = sc((.098, .119, .152), rnd.uniform(.86, 1.12)); k.box(x, -8, x + w, h, c)
        if rnd.random() < .45: k.box(x + w * .2, h, x + w * .62, h + rnd.uniform(3, 9), c)
        k.z += 1
        for _ in range(int(w * h / 260)): a, b = x + rnd.uniform(2, w - 5), rnd.uniform(6, h - 3); k.box(a, b, a + rnd.choice((1.8, 3.6, 5.2)), b + 1.7, sc((.62, .52, .36), rnd.uniform(.6, 1)), step=0, ch=s.lz.c)
        x += w + rnd.choice((-3, 0, 2, 7))
    k.lin((-430, -10), (585, -10), (-430, 74), (.180, .212, .262), ch=s.ve(.58))
    k = s.ink(9, -421, 690, -5, z=-520); T_ = ((-402, -352, 128, -1, .9, .5, None, 0), (-170, -106, 194, 1, 1, .62, None, 8), (-74, -40, 116, 1, .84, .55, None, 22), (32, 62, 112, -1, .86, .42, None, 0), (70, 116, 183, -1, 1, .70, None, 22), (165, 204, 146, -1, .95, .50, None, 12), (208, 240, 100, -1, .8, .4, (1, .16, .24), 0), (250, 306, 190, -1, 1, .55, (1, .14, .22), 6), (352, 384, 118, -1, .86, .5, None, 0), (398, 446, 168, -1, .98, .58, None, 18), (520, 570, 150, -1, .96, .55, (1, .16, .24), 0), (596, 632, 122, -1, .88, .5, None, 14), (645, 690, 90, -1, .84, .45, None, 0))
    for a, b, t, l, to, lu, ne, an in sorted(T_, key=lambda q: q[4]): torre(s, k, a, b, t, rnd, l, to, lu, ne, an)
    grua(s, k, -92, 128); k.lin((-430, -12), (700, -12), (-430, 58), (.165, .195, .240), ch=s.ve(.76)); T = s.T
    n = int((TF - T0) / (2 * BEAT)); [T.pulse(tq(44, 8 * i), s.v2, red(1.8), 0, .08, .5) for i in range(n)]
def grua(s, k, x, y):
    """grua de obra: la pluma gira despacio."""
    c, d = (.070, .084, .108), (.10, .12, .152); k.z += 1; [k.box(x + a - .5, 0, x + a + .5, y, c, step=0) for a in (-2.6, 2.6)]
    for i in range(16): u = y * i / 16; k.line(x - 2.6, u, x + 2.6, u + y / 16, .5, c, step=0) if i % 2 else k.line(x + 2.6, u, x - 2.6, u + y / 16, .5, c, step=0)
    g = s.L.group(); ce = s.punto(k, x, y, g); q = k.sub(gr=g); q.z = k.z + 1; q.line(x - 17, y + 1, x + 44, y + 7, 1.0, d, step=0); q.line(x - 17, y + 5, x + 44, y + 9.4, .8, c, step=0); q.box(x - 19, y - 5, x - 13, y + 4, c); q.line(x, y, x, y + 15, 1.2, d); q.line(x, y + 15, x + 34, y + 8.6, .4, c); q.line(x, y + 15, x - 15, y + 5, .4, c); [q.line(x + 4 + 5 * j, y + 3 + .45 * j, x + 6.5 + 5 * j, y + 6.6 + .42 * j, .4, c, step=0) for j in range(8)]; q.line(x + 30, y + 6, x + 30, y - 26, .35, c); q.box(x + 28, y - 29, x + 32, y - 26, d); baliza(s, q, x + 44, y + 9.4, 1.0); k.z = q.z + 1; s.T.rot(T0, g, ce, 7, TF - T0, 13)

# ---------------------------------------------------------------- el tren elevado
VQ = 80                                                                        # altura de la via (plano Z 4.5)
def viaducto(s):
    """via elevada de acero que cruza la ciudad, y el tren que pasa con sus ventanas prendidas."""
    L, T, rnd = s.L, s.T, random.Random(3); Z = 4.5; C, D, H = (.050, .062, .082), (.084, .102, .132), (.150, .180, .228)
    for p0 in (-440, -240, -40, 160):
        k = s.ink(Z, p0, p0 + 200, -3, z=-900); k.box(p0, VQ - 13, p0 + 200.4, VQ - 2, C); k.box(p0, VQ - 13.8, p0 + 200.4, VQ - 12.4, D); k.box(p0, VQ - 2.6, p0 + 200.4, VQ - .4, D); k.box(p0, VQ - .6, p0 + 200.4, VQ, H); k.z += 1
        for i in range(14): a = p0 + i * 14.286; k.box(a - .6, VQ - 12.4, a + .6, VQ - 2.6, D, step=0); (k.line(a, VQ - 12, a + 14.286, VQ - 3, .75, D, step=0) if i % 2 else k.line(a, VQ - 3, a + 14.286, VQ - 12, .75, D, step=0))
        for i in range(10): a = p0 + i * 20; k.box(a - .32, VQ, a + .32, VQ + 5.4, D, step=0)                       # barandal
        k.box(p0, VQ + 5.2, p0 + 200.4, VQ + 5.8, D); k.box(p0, VQ + 2.7, p0 + 200.4, VQ + 3.0, D)
        for a in (p0 + 40, p0 + 140):                                         # pilares en T
            k.poly([(a - 15, VQ - 13.6), (a + 15, VQ - 13.6), (a + 5.6, VQ - 25), (a - 5.6, VQ - 25)], sc(C, .92)); k.box(a - 5, -10, a + 5, VQ - 24, sc(C, .86)); k.box(a - 5, -10, a - 3.6, VQ - 24, D); k.lin((a - 5, -10), (a + 5, -10), (a - 5, 48), (.120, .144, .182), ch=s.ve(.58))
            k.box(a + 48, VQ + 5, a + 48.8, VQ + 24, C); k.box(a + 40, VQ + 23, a + 48.8, VQ + 23.8, C)           # catenaria
def vagon(s, k, x, y, cabeza=0):
    """un vagon de metro: 54 x 17 unidades."""
    A, B, O = (.205, .222, .250), (.120, .132, .154), (.030, .034, .042); u, v = x - 26, x + 26; k.box(u, y + 3, v, y + 17, A); k.poly([(u + 1.5, y + 17), (v - 1.5, y + 17), (v - 4, y + 19.4), (u + 4, y + 19.4)], B); k.box(u, y + 16.4, v, y + 17, (.42, .46, .52)); k.box(u, y + 3, v, y + 5.4, B); k.box(u, y + 6.6, v, y + 7.4, (.62, .10, .15), ch=s.lz.r); k.box(u + 2, y + 1.2, v - 2, y + 3.2, O)
    for a in (-17, -9.5, 9.5, 17): k.disc(x + a, y + 1.6, 1.9, (.10, .11, .13), step=0)
    k.box(u + 1.6, y + 8.6, v - 1.6, y + 14.8, O); k.z += 1; W = (1, .87, .60)
    for i in range(7):
        a = u + 3.2 + i * 6.75; puerta_ = i in (1, 5); k.box(a, y + (4.6 if puerta_ else 9.2), a + 5.2, y + 14.2, sc(W, .92 if puerta_ else 1), step=0, ch=s.lz.c)
        if puerta_: k.box(a + 2.4, y + 4.6, a + 2.8, y + 14.2, O, step=0, zo=k.z + 1)
        elif random.Random(int(x * 7) + i).random() < .62: k.disc(a + 2.4, y + 11.6, 1.15, (.12, .09, .08), step=0, zo=k.z + 1); k.box(a + .9, y + 9.2, a + 3.9, y + 10.6, (.12, .09, .08), step=0, zo=k.z + 1)       # pasajeros
    k.z += 2
    if cabeza: X = x + cabeza * 26.2; k.box(X - .8, y + 4, X + .8, y + 16, (.30, .33, .38)); k.disc(X, y + 6, 1.3, (1, .97, .86), ch=s.lz.b); s.luz(k, X + cabeza * 5, y + 6, 24, 9, (1, .92, .72), .58)
def tren(s):
    """seis vagones de derecha a izquierda; en el segundo golpe fuerte del compas chispea el tercer riel."""
    L, T = s.L, s.T
    for t0, t1, n, x0, x1, sg in ((83.9, 87.25, 6, 330, -470, -1), (88.35, 91.4, 7, -132, 890, 1)):
        g = L.group(); T.toggle(.05, g, False); T.toggle(t0, g, True); T.toggle(t1 - .01, g, False); k = s.ink(4.5, -421, 1000, -3, z=-700, gr=[g], a=t0 - .02, b=t1); d0 = s.L.cam(k.t[0])[1] - s.cx0
        for i in range(n): vagon(s, k, x0 - sg * i * 54.6, VQ, sg if i == 0 else 0)
        w = n * 54.6; X = x0 - sg * (w / 2 - 27); s.luz(k, X, VQ + 10, w * .62, 30, (1, .74, .40), .20); T.move(t0, g, x1 - x0, 0, t1 - t0)
        c = L.group(); q = k.sub(gr=c); q.z = k.z + 1
        for i in (1, 4): u = x0 - sg * (i * 54.6 + 12); s.luz(q, u, VQ + 1, 26, 16, (.70, .84, 1), .76); q.disc(u, VQ + 1, 1.8, (1, 1, 1)); [q.line(u, VQ + 1, u - sg * 11 * math.cos(b), VQ + 1 + 9 * math.sin(b), .6, (.86, .94, 1), step=0) for b in (.2, .8, 1.5, 2.2)]
        T.toggle(.05, c, False)
        for b, e in ((44, 5), (45, 3), (45, 11), (46, 14), (47, 5), (47, 12)):
            t = tq(b, e)
            if t0 + .1 < t < t1 - .1: T.toggle(t, c, True); T.toggle(t + .05, c, False); T.toggle(t + .09, c, True); T.toggle(t + .13, c, False)

def puente(s):
    """puente colgante con sus foquitos: sigue la via del tren sobre el agua (mismo plano, Z 4.5)."""
    L, T, rnd = s.L, s.T, random.Random(6); P0, P1 = 359, 990; C, D, H = (.070, .068, .078), (.110, .106, .118), (.190, .180, .188); W = -42 / 4.5; k = s.ink(4.5, P0, P1, -3, z=-900); TT = (536, 826); yt = 176
    for x in TT:                                                            # torres de piedra con dos arcos en punta
        for a, b in ((-19, -12), (-3.4, 3.4), (12, 19)): k.box(x + a, W - 3, x + b, yt - 14, C); k.box(x + a, W - 3, x + a + 1.1, yt - 14, D); k.lin((x + a, W - 3), (x + b, W - 3), (x + a, 60), (.130, .140, .165), ch=s.ve(.58))
        for m in (-7.7, 7.7):                                               # enjutas del arco
            for sg in (-1, 1): e = m + sg * 4.35; k.poly([(x + e, yt - 40), (x + e, yt - 13), (x + m, yt - 13), (x + m, yt - 20), (x + m + sg * 2.6, yt - 27)], C)
        k.box(x - 20, yt - 14, x + 20, yt - 5, C); k.box(x - 21.5, yt - 5, x + 21.5, yt - 1.5, D); k.box(x - 21.5, yt - 1.5, x + 21.5, yt, H); k.box(x - 20.5, VQ - 20, x + 20.5, VQ - 13, D); k.z += 1; [k.box(x + a, y, x + a + 7, y + .5, sc(C, .6), step=0) for a in (-19, 12) for y in range(6, int(yt) - 18, 13)]; baliza(s, k, x, yt + 2)
    k.box(P0 - 2, VQ - 13, P1, VQ - 3, (.055, .056, .068)); k.box(P0 - 2, VQ - 3.6, P1, VQ - .4, D); k.box(P0 - 2, VQ - .6, P1, VQ, H); k.z += 1; [k.line(P0 + 13.6 * i, VQ - 12.4 if i % 2 else VQ - 3.4, P0 + 13.6 * (i + 1), VQ - 3.4 if i % 2 else VQ - 12.4, .7, D, step=0) for i in range(int((P1 - P0) / 13.6))]
    ca = lambda x: (VQ + 8 + (yt - VQ - 10) * ((x - (TT[0] + TT[1]) / 2) / ((TT[1] - TT[0]) / 2)) ** 2) if TT[0] <= x <= TT[1] else yt - 2 - (yt - VQ - 4) * (1 - max(0, 1 - (TT[0] - x) / 177) ** 1.5 if x < TT[0] else 1 - max(0, 1 - (x - TT[1]) / 164) ** 1.5)
    X = [P0 + (P1 - P0) * i / 46 for i in range(47)]; k.z += 1; [k.line(a, ca(a), b, ca(b), .9, D, step=0) for a, b in zip(X, X[1:])]; k.z += 1; [k.box(a - .22, VQ, a + .22, ca(a), (.092, .092, .106), step=0) for a in X if ca(a) > VQ + 5]
    for t in TT: [k.line(t + sg * 3, yt - 6, t + sg * 14 * j, VQ, .22, (.080, .082, .096), step=0) for sg in (-1, 1) for j in range(2, 8)]
    k.z += 1; G = [L.group() for _ in range(3)]
    for i, a in enumerate([P0 + 5 + 12.4 * j for j in range(int((P1 - P0 - 8) / 12.4))]): q = k.sub(gr=G[i % 3]); q.z = k.z; q.disc(a, ca(a) + .5, 1.45, (1, .90, .66), step=0, ch=s.lz.c); s.luz(q, a, ca(a) + .5, 9.5, 9.5, (1, .74, .38), .42, step=0)
    k.z += 1; [(k.disc(a, VQ - 1.6, .8, (1, .78, .44), step=0, ch=s.lz.c), k.disc(a, VQ - 14.5, .7, (1, .5, .3), step=0)) for a in range(P0 + 10, P1, 34)]; s.foquitos = G
