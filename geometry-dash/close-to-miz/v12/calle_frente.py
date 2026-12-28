"""Primer plano y mobiliario: matas y jardineras de piedra pegadas a la camara, el portico con sus tres pantallas, la entrada del metro y los semaforos."""
from calle import *
from calle_vida import viento, VER
from calle_casas import ZC, QG, A1, B0
def noria(s, Z, W, n, zl, z, dibuja, p0=-MED - 10, ky=None):
    """n trozos de ancho W que se turnan: cuando uno sale por la izquierda da un brinco y vuelve a entrar por la derecha. Con unos cuantos se cubre todo el camino."""
    for i in range(n):
        g = s.L.group(); a = p0 + i * W; k = s.ink(Z, p0, p0 + n * W, zl, z=z, gr=[g], a=T0 - .04, ky=ky); K = k.t; s.L.new[:] = [o for o in s.L.new if not (o['1'] == '1347' and o.get('51') == str(k.g))]; f_ = 1 - 1 / Z; s.T.follow(T0 - .04, k.g, round(f_, 4), round(f_ if ky is None else ky, 4), TF - T0 + .08); k.la.bx = s.cx0; dibuja(k, a, i); j = 0
        while True:
            t = s.cuando(Z, -MED - 26, a + W + j * n * W); j += 1
            if t > TF - .05: break
            s.T.move(t, g, n * W, 0, 0)
def folla(k, x, y, l, a, c, w=.42, **q):
    """hoja puntiaguda: un rombo alargado, inclinada a grados."""
    k.z += 0; return k._c(k.la.put(3624, x, y, l / 30, l * w / 30, None, rot=-a, **k._kw(q)), c)
O_, M_, C_ = (.022, .033, .027), (.052, .076, .052), (.118, .150, .094)
def mata(s, k, x, y, w, h, rnd, rojo=0, luna=1.0, n=1.0):
    """mata tupida: masa oscura, hojas que asoman por todo el borde y las de arriba con el filo iluminado. rojo: lado por el que le pega el neon."""
    viento(s); P = [(x + u * w, y + h * (.92 - .55 * abs(u) ** 1.7) * rnd.uniform(.90, 1.08)) for u in (-.94, -.70, -.45, -.22, .02, .25, .48, .72, .95)]; k.z += 1
    for i, (a, b) in enumerate(P): r = w * .20; k.sub(gr=s.vi[i % 3]).disc(a, b - r * .92, r, O_, ry=r * .95, step=0); k.box(a - r * .9, y - 40, a + r * .9, b - r * .8, O_, step=0)
    for capa, (m, d0, d1, l0, l1, c0, c1) in enumerate(((18, .92, 1.10, 15, 24, O_, (.032, .046, .035)), (17, .74, 1.02, 13, 20, (.030, .043, .033), M_), (15, .60, .98, 11, 17, M_, C_))):
        k.z += 1
        for i in range(int(m * n)):
            u = rnd.uniform(-1, 1); j = min(8, int((u + 1) * 4.5)); b = np.interp(x + u * w, [p[0] for p in P], [p[1] for p in P]) - y; v = rnd.uniform(d0, d1) ** (1 if capa < 2 else 1.6); X, Y = x + u * w * 1.04, y + b * v; a = 90 - u * 52 + rnd.gauss(0, 34); l = rnd.uniform(l0, l1); c = mix(c0, c1, rnd.random()); q = k.sub(gr=[s.vi[j % 3]] + ([s.hj[i % 3]] if i % 2 else [])); q.z = k.z; r = rojo and max(0, (u * rojo + .1)) * rnd.random() * (1.15 - v); folla(q, X, Y, l, a, mix(c, (.42, .055, .085), min(.85, r * 2.2)) if r else c, rnd.uniform(.36, .50))
            if capa == 2 and rnd.random() < .60 * luna: folla(q, X + .10 * l * math.cos(math.radians(a + 90)), Y + .10 * l * math.sin(math.radians(a + 90)), l * .84, a, mix(sc(c, 1.8), (.32, .40, .42), .50), .14, zo=k.z + 1)
    k.z += 3
def piedra(k, x0, x1, y0, y1, c=(.052, .049, .056)):
    """sillar de piedra con la tapa mojada."""
    k.box(x0, y0, x1, y1 - 5, c); k.box(x0 - 1.5, y1 - 5, x1 + 1.5, y1, sc(c, 1.7)); k.box(x0 - 1.5, y1 - .8, x1 + 1.5, y1, (.255, .245, .270)); k.box(x0 - 1.5, y1 - 5.6, x1 + 1.5, y1 - 5, sc(c, .45)); m = (x0 + x1) / 2; k.z += 1; [k.box(a - .4, y0, a + .4, b, sc(c, .45), step=0) for a, b in ((m, y1), (x0 + (x1 - x0) * .25, y1 - 18), (x0 + (x1 - x0) * .75, y1 - 18))]; k.box(x0, y1 - 18.6, x1, y1 - 17.8, sc(c, .45), step=0); k.box(x0 + 3, y1 - 17.6, x0 + (x1 - x0) * .25 - 2, y1 - 15.8, sc(c, 1.35), step=0)
def pasto(s, k, x, y, n, rnd, h=15):
    """macollo de pasto: hojas finas que se mecen."""
    viento(s); k.z += 1
    for i in range(n): u = (i - (n - 1) / 2) / n; l = h * rnd.uniform(.6, 1.1); a = u * 1.5 + rnd.uniform(-.15, .15); q = k.sub(gr=s.va[i % 3]); q.z = k.z; q.tri((x + u * n * 1.2 - .7, y), (x + u * n * 1.2 + l * math.sin(a), y + l * math.cos(a)), (x + u * n * 1.2 + .7, y), sc(C_, rnd.uniform(.5, 1.15)), step=0)
def matas(s):
    """primer plano (Z .5): tres tramos que se turnan. En cada uno, una mata grande, una jardinera y pasto; siempre queda alguna en las esquinas."""
    rnd = random.Random(61)
    def tramo(k, a, i):
        x = a + (70, 40, 100)[i]; piedra(k, a + (250, 300, 262)[i], a + (372, 420, 376)[i], -200, -121 - (0, 3, -2)[i]); mata(s, k, x + 60, -182, (118, 96, 126)[i], (104, 84, 110)[i], rnd, rojo=(1, -1, 1)[i]); mata(s, k, x - 50, -184, 70, (74, 84, 68)[i], rnd, rojo=(-1, 1, -1)[i], n=.6)
        [pasto(s, k, a + d, -172, 9, rnd, 22) for d in ((400, 440), (450, 262), (410, 470))[i]]; mata(s, k, a + (510, 520, 500)[i], -186, 60, 66, rnd, n=.55); s.luz(k, a + (240, 290, 250)[i], -112, 60, 9, NEO, .20)
    noria(s, .52, 560, 3, 7, -400, tramo)
# ---------------------------------------------------------------- portico, metro, semaforos
def portico(s):
    """marco de acero sobre la calle con tres pantallas: >>> que corre, el cubo que late y el corazon."""
    Z = 1.18; X = s.L.cam(85.55)[1] - s.cx0; X = X / Z; w = 172; y0, y1 = 152, 176; b = -H0 / Z; k = s.ink(Z, X - w - 20, X + w + 20, 1, z=-450); C, D, H = (.050, .052, .062), (.088, .092, .108), (.200, .208, .235); L, T = s.L, s.T
    for sg in (-1, 1):
        x = X + sg * (w - 7); [k.box(x + d - 1.5, b, x + d + 1.5, y1 + 6, C if d < 0 else sc(C, 1.25), step=0) for d in (-6, 6)]; k.z += 1; [k.box(x + d + .7, b, x + d + 1.5, y1 + 6, H, step=0) for d in (-6, 6)]; n = 15; [k.line(x - 6, b + (y1 - b) * i / n, x + 6, b + (y1 - b) * (i + 1) / n, 1.0, D, step=0) if i % 2 else k.line(x + 6, b + (y1 - b) * i / n, x - 6, b + (y1 - b) * (i + 1) / n, 1.0, D, step=0) for i in range(n)]; k.box(x - 12, b - 1, x + 12, b + 11, (.088, .084, .092)); k.box(x - 12, b + 9.6, x + 12, b + 11, (.25, .24, .26))
    k.z += 1; [k.box(X - w - 4, y - 1.6, X + w + 4, y + 1.6, C, step=0) for y in (y0, y1)]; k.z += 1; [k.box(X - w - 4, y + .8, X + w + 4, y + 1.6, H, step=0) for y in (y0, y1)]; n = 22; [k.line(X - w + 2 * w * i / n, y0, X - w + 2 * w * (i + 1) / n, y1, 1.0, D, step=0) if i % 2 else k.line(X - w + 2 * w * i / n, y1, X - w + 2 * w * (i + 1) / n, y0, 1.0, D, step=0) for i in range(n)]; [k.box(X - w + 2 * w * i / n - .6, y0, X - w + 2 * w * i / n + .6, y1, C, step=0) for i in range(0, n + 1, 2)]
    for d in (-120, 46, 122): k.box(X + d - 10, y1 + 1, X + d + 10, y1 + 4.6, (.10, .10, .115)); k.box(X + d - 8.6, y1 - .6, X + d + 8.6, y1 + 1.2, (1, .92, .74), ch=s.lz.c); s.luz(k, X + d, y1 - 10, 24, 22, FAR, .42); s.luz(k, X + d, y0 - 22, 20, 46, FAR, .12)
    Y = 147; A = (-88, 0, 88); W = (31, 29, 26); H_ = 17
    for d, u in zip(A, W): k.box(X + d - u - 1.6, Y - H_ - 1.6, X + d + u + 1.6, Y + H_ + 1.6, (.120, .122, .138)); k.box(X + d - u, Y - H_, X + d + u, Y + H_, (.022, .020, .026)); [k.box(X + d + e - 1, Y + H_, X + d + e + 1, y1 - 4, D, step=0) for e in (-u * .6, u * .6)]
    s.luz(k, X + A[0], Y, 46, 30, NEO, .30); s.luz(k, X + A[1], Y, 38, 28, (.86, .88, .95), .20); s.luz(k, X + A[2], Y, 40, 30, NEO, .42); k.z += 1; G = [L.group() for _ in range(3)]; gal = lambda q, x, y, h, c, ch: [q.quad((x - h * .42, y + e * h / 2), (x, y + e * h / 2), (x + h * .42, y), (x, y), c, ch=ch, step=0) for e in (-1, 1)]
    [gal(k, X + A[0] + d, Y, 17, (.24, .035, .06), s.lz.r) for d in (-15, 0, 15)]; k.z += 1
    for g, d in zip(G, (-15, 0, 15)): q = k.sub(gr=g); q.z = k.z; gal(q, X + A[0] + d, Y, 17, (1, .16, .27) if d else (.97, .95, .97), s.lz.r if d else s.lz.b); T.alpha(.06, g, 0)
    s.bucle(BEAT, [(.119 * i, 1007, alf_(g, 1, .03)) for i, g in enumerate(G)] + [(.119 * i + .16, 1007, alf_(g, 0, .18)) for i, g in enumerate(G)], k.t[0], k.t[1])
    k.z += 1; ga, gb = L.group(), L.group(); ca, cb = s.punto(k, X + A[1], Y, ga), s.punto(k, X + A[2], Y, gb); q = k.sub(gr=ga); q.z = k.z; q.box(X - 8, Y - 8, X + 8, Y + 8, (.96, .95, .97), ch=s.lz.b); q.box(X - 5, Y - 5, X + 5, Y + 5, (.022, .020, .026)); q = k.sub(gr=gb); q.z = k.z; q._c(q.la.put(3623, X + A[2], Y, 23 / 30, 23 / 30, None, **q._kw(dict(ch=s.lz.r, zo=q.z + 1))), (1, .16, .27)); k.z += 5
    T.rot(k.t[0], ga, ca, 0, .05); s.bucle(BEAT, [(0, 2067, esc_(gb, cb, 1.22, 1.22, .06, 3)), (.10, 2067, esc_(gb, cb, 1.22, 1.22, .20, 13, True))], k.t[0], k.t[1]); s.bucle(2 * BEAT, [(.0, 1346, rot_(ga, ca, 90, .30, 3))], k.t[0], k.t[1])
    k = s.ink(Z, X - w, X + w, 3, z=-920); from calle_suelo import espejo; [espejo(s, k, X + d, -49, 26, 22, c, .30, 5) for d, c in ((A[0], NEO), (A[1], (.8, .84, .92)), (A[2], NEO))]
def metro(s):
    """entrada del metro: marquesina de vidrio con luz adentro, escalera que baja y su letrero."""
    Z = 1.5; e = 1 / Z; b = -H0 / Z; X = -196; k = s.ink(Z, X - 90, X + 84, 1, z=-590); A, B, V = (.120, .126, .142), (.250, .260, .286), (.135, .160, .180); y = lambda v: b + v * e * 26; x = lambda u: X + u * e * 26
    k.box(x(-3.2), y(0), x(3.0), y(3.0), (.105, .115, .125)); k.lin((x(-3.2), y(0)), (x(3.0), y(0)), (x(-3.2), y(3.0)), (.52, .56, .56), ch=s.ve(.58)); s.luz(k, x(-.6), y(1.5), 64, 34, (.80, .88, .90), .30)
    k.box(x(.2), y(0), x(2.7), y(2.55), (.040, .042, .048)); k.lin((x(.2), y(0)), (x(2.7), y(0)), (x(.2), y(2.4)), (.60, .62, .58), ch=s.ve(.58)); k.z += 1
    for i in range(6): k.box(x(.35 + .1 * i), y(.02 + .20 * i), x(2.6), y(.10 + .20 * i), (.20 + .035 * i, .205 + .035 * i, .21 + .03 * i), step=0)          # escalones
    [k.line(x(.3), y(.35 + d), x(2.2), y(1.75 + d), 1.0, (.42, .44, .48), step=0) for d in (0, .28)]; k.box(x(-2.9), y(1.95), x(-.4), y(2.12), (1, .98, .90), ch=s.lz.b); s.luz(k, x(-1.6), y(1.95), 34, 14, (.92, .98, 1), .42)
    for i in range(5): u = -3.2 + .82 * i; k.box(x(u), y(0), x(u + .74), y(2.6 + .10 * i), (.150, .185, .205), ch=s.ve(.30), step=0)            # vidrios
    k.z += 1; [k.box(x(-3.24 + .82 * i), y(0), x(-3.12 + .82 * i), y(2.5 + .12 * i), A, step=0) for i in range(5)]; k.box(x(-3.3), y(1.15), x(.15), y(1.24), A, step=0); [k.quad((x(-3.1 + .82 * i), y(.2)), (x(-2.9 + .82 * i), y(.2)), (x(-2.5 + .82 * i), y(2.3)), (x(-2.7 + .82 * i), y(2.3)), (.60, .68, .72), ch=s.ve(.12), step=0) for i in range(4)]
    k.box(x(2.7), y(0), x(2.95), y(3.0), A); k.box(x(-3.3), y(0), x(3.0), y(.30), (.088, .086, .094)); k.quad((x(-3.6), y(2.45)), (x(3.9), y(3.20)), (x(3.9), y(3.42)), (x(-3.6), y(2.62)), A); k.quad((x(-3.6), y(2.62)), (x(3.9), y(3.42)), (x(3.9), y(3.50)), (x(-3.6), y(2.70)), B)
    k.box(x(.1), y(2.42), x(2.8), y(2.98), (.026, .024, .030)); (cx, cy) = x(.45), y(2.70); k.disc(cx, cy, 4.2, NEO, ch=s.lz.r); texto(k, 'M', cx, cy, 4.4, .95, (1, .94, .94)); texto(k, 'METRO', x(1.75), cy, 4.6, .82, (.95, .94, .96), ch=s.lz.b); s.luz(k, x(1.3), cy, 30, 12, NEO, .30)
    g = s.L.group(); q = k.sub(gr=g); q.z = k.z + 1; q.box(x(.12), y(2.40), x(2.78), y(3.0), (.026, .024, .030), ch=s.ve(.58)); s.T.toggle(.05, g, False)
    for t in (tq(44, 7), tq(44, 7) + .10, tq(45, 1)): s.T.toggle(t, g, True); s.T.toggle(t + .05, g, False)          # el letrero parpadea
def semaforos(s):
    """semaforos colgados de su brazo en las esquinas de la avenida: cambian con la cancion."""
    L, T = s.L, s.T; Z = 1.75; b = -H0 / Z; f_ = ZC / Z; k = s.ink(Z, A1 * f_ - 20, B0 * f_ + 20, 1, z=-700); C, H = (.052, .052, .060), (.155, .150, .165); R, V, M = L.group(), L.group(), L.group(); xa, xb = A1 * f_ + 6, B0 * f_ - 6
    for x, sg in ((xa, 1), (xb, -1)):
        k.quad((x - 1.3, b), (x + 1.3, b), (x + .8, 78), (x - .8, 78), C); k.box(x - 2.4, b, x + 2.4, b + 6, C); k.quad((x, 72), (x + sg * 58, 78), (x + sg * 58, 79.2), (x, 74.4), C); k.quad((x, 73.8), (x + sg * 58, 78.8), (x + sg * 58, 79.2), (x, 74.4), H); X = x + sg * 52
        for u, y in ((X, 68), (x - sg * 2.6, 40)):
            k.box(u - 3.4, y - 9, u + 3.4, y + 9, (.028, .027, .032)); k.box(u - 3.4, y + 8.4, u + 3.4, y + 9, H); k.z += 1; [k.disc(u, y + d, 2.1, c, step=0) for d, c in ((5.6, (.16, .03, .03)), (0, (.14, .09, .02)), (-5.6, (.02, .11, .05)))]
            for g, d, c in ((R, 5.6, (1, .17, .15)), (M, 0, (1, .66, .16)), (V, -5.6, (.20, 1, .48))): q = k.sub(gr=g); q.z = k.z + 1; q.disc(u, y + d, 2.2, c); q.disc(u - .5, y + d + .5, .8, mix(c, (1, 1, 1), .6)); s.luz(q, u, y + d, 13, 13, c, .58)
            k.z += 5
    T.toggle(.05, V, False); T.toggle(.05, M, False); t = tq(45, 0); T.toggle(t, R, False); T.toggle(t, V, True); t = tq(46, 8); T.toggle(t, V, False); T.toggle(t, M, True); t = tq(46, 12); T.toggle(t, M, False); T.toggle(t, R, True)
