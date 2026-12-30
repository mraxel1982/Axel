"""s14.py [nombres]: campo inundado al atardecer (el agua queda en z=0 y el ojo casi a ras del agua) y lo que estorba en el juego. k_*: planos y cosas."""
from b3 import *; from util import *
que = sys.argv[1:]; D, U, HC = 30., 30, .25; S = Esc(141); r = S.rnd; S.mundo([(-1, (.20, .16, .10)), (0, (.98, .66, .40)), (.18, (.86, .68, .56)), (.5, (.44, .50, .60)), (1, (.26, .36, .52))], .62); S.sol((-.80, .16, -.40), (1, .62, .33), 5.6, .8)
M = S.mat
M('paja', (.62, .43, .16), .9, tex='ruido', esc=5., k=.7, bump=.6); M('paja2', (.80, .60, .27), .9); M('paja3', (.42, .27, .09), .95); M('hilo', (.20, .13, .06), .9); M('tabla', (.31, .20, .115), .75, tex='madera', esc=1.1, bump=.4, k=.6); M('tabla2', (.42, .295, .18), .75, tex='madera', esc=1.4, bump=.35, k=.5); M('vieja', (.27, .235, .20), .85, tex='madera', esc=1.6, bump=.5, k=.6)
M('rojo', (.40, .055, .032), .7, tex='madera', esc=.8, bump=.25, k=.45); M('blanco', (.66, .62, .55), .6); M('lamina', (.42, .40, .38), .38, .75, tex='metal', esc=1.2); M('oxido', (.34, .14, .055), .8, .2, tex='ruido', esc=3., k=.8, bump=.3); M('oscuro', (.022, .020, .020), .6); M('goma', (.022, .021, .021), .82)
M('verde_t', (.035, .15, .045), .28, .1, coat=.6); M('amar_t', (.72, .42, .03), .35, coat=.4); M('hoja', (.075, .135, .022), .75); M('hoja2', (.15, .21, .035), .75); M('hoja3', (.30, .25, .045), .8); M('hoja4', (.42, .24, .05), .8); M('tronco', (.13, .085, .055), .95, tex='corteza', esc=1.4, bump=1., k=.8); M('tallo', (.13, .20, .04), .7); M('petalo', (.92, .52, .03), .6); M('petalo2', (.98, .68, .10), .6); M('semilla', (.075, .040, .020), .95, tex='ruido', esc=9., k=.9, bump=1.)
M('trigo', (.70, .46, .15), .85); M('trigo2', (.86, .62, .26), .8); M('trigo3', (.46, .30, .10), .9); M('pasto', (.10, .15, .030), .95, tex='ruido', esc=2.5, k=.7, bump=.8); M('pasto2', (.20, .22, .045), .95, tex='ruido', esc=2., k=.7, bump=.8); M('tierra', (.15, .092, .055), .95, tex='ruido', esc=2.6, k=.8, bump=1.); M('tierra2', (.25, .165, .10), .95, tex='ruido', esc=3.4, k=.7, bump=1.); M('camisa', (.44, .070, .045), .85, tex='ruido', esc=3., k=.4); M('mezc', (.075, .12, .20), .85, tex='ruido', esc=3., k=.4); M('saco', (.52, .39, .23), .95, tex='ruido', esc=6., k=.5, bump=.6); M('cuervo', (.012, .012, .016), .35); M('laton', (.62, .36, .10), .28, .85); M('mimbre', (.36, .21, .085), .8, tex='madera', esc=2.5, bump=.6, k=.8); M('cuerda', (.46, .34, .19), .9)
M('tela1', (.60, .085, .045), .7); M('tela2', (.86, .56, .14), .7); M('tela3', (.80, .74, .62), .7); M('miel', (.52, .29, .075), .75, tex='ruido', esc=4., k=.7, bump=.6); S.emi('lumbre', (1, .46, .10), 9.); S.emi('brasa', (1, .22, .03), 5.); S.emi('vlz', (1, .62, .26), 1.5); S.suave = {'saco', 'cuervo', 'laton', 'miel', 'tela1', 'tela2', 'tela3', 'verde_t'}
C = {}
def pasto(m, x0, x1, y0, y1, z, n, h=.3, a=.35, w=.02):
    for i in range(n): x, y = r.uniform(x0, x1), r.uniform(y0, y1); q = h * r.uniform(.5, 1.3); t = r.uniform(-a, a) + .1; S.cuad(m if isinstance(m, str) else r.choice(m), (x - w, y, z), (x + w, y, z), (x + t * q + .003, y, z + q), (x + t * q - .003, y, z + q))
def espigas(x0, x1, y0, y1, z, n, h=.9):
    """trigo maduro: tallo delgado y espiga."""
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); q = h * r.uniform(.75, 1.15); t = r.uniform(.02, .26) * q; p = Vector((x + t, y, z + q)); S.viga('trigo3', (x, y, z), p, .011, 3); d = Vector((t * .7 + .02, 0, q * .16)); S.viga(r.choice(('trigo', 'trigo2')), p, p + d, .032, 5, .008)
def isla(x, w, h=.12, n=60):
    """montoncito de tierra y juncos donde se para cada cosa."""
    roca(S, 'tierra', (x, .15, -.10), w * .5, 1., .8, h * 2.2 / w + .10, .18, 1.6, 18, int(x)); pasto(('hoja', 'hoja2', 'hoja3'), x - w * .48, x + w * .48, -.45, .3, 0, n, .30)
def paca(x, z, R=.52, L_=1.25, y=-.55):
    """rollo de paja visto de frente, con su espiral."""
    S.viga('paja', (x, y, z), (x, y + L_, z), R, 30); [S.viga(r.choice(('paja3', 'paja', 'hilo')), (x + q * math.cos(a), y - .012, z + q * math.sin(a)), (x + (q + .012) * math.cos(a + .24), y - .012, z + (q + .012) * math.sin(a + .24)), .014, 4) for i in range(112) for a, q in ((i * .24, .05 + (R - .08) * i / 112),)]
    for i in range(170): a = r.uniform(0, 6.28); q = R * math.sqrt(r.random()) * 1.04; p = Vector((x + q * math.cos(a), y - .02, z + q * math.sin(a))); d = Vector((r.uniform(-1, 1), r.uniform(-.5, 0), r.uniform(-1, 1))).normalized() * r.uniform(.05, .13); S.viga(r.choice(('paja', 'paja2', 'paja2', 'paja3')), p, p + d, .007, 3)
def pacas(x):
    isla(x, 4.4, .10, 90)
    for i, n in enumerate((3, 2, 1)): [paca(x + (j - (n - 1) / 2) * 1.03, .50 + i * .885) for j in range(n)]
def molino(x):
    """papalote de rancho: torre de fierro (las aspas se pintan en el juego)."""
    isla(x, 1.5, .1, 40); H = 2.42; P = lambda sx, sy, z: (x + sx * (.42 - .34 * z / H), sy * (.42 - .34 * z / H), z); [S.viga('lamina', P(a, b, -.05), P(a, b, H), .030, 6) for a in (-1, 1) for b in (-1, 1)]; Z = [0, .55, 1.05, 1.5, 1.9, 2.25]
    for z0, z1 in zip(Z, Z[1:]):
        for b in (-1, 1): S.viga('oxido', P(-1, b, z1), P(1, b, z1), .017, 5); S.viga('lamina', P(-1, b, z0), P(1, b, z1), .013, 4); S.viga('lamina', P(1, b, z0), P(-1, b, z1), .013, 4)
        for a in (-1, 1): S.viga('oxido', P(a, -1, z1), P(a, 1, z1), .017, 5)
    S.caja('tabla2', x - .22, x + .22, -.22, .22, 2.27, 2.31); S.viga('oxido', (x, -.30, H + .08), (x, .22, H + .08), .075, 10); S.viga('lamina', (x, .15, H + .08), (x - .62, .30, H + .10), .018, 5); S.prisma('rojo', [(x - .92, H - .10), (x - .58, H + .0), (x - .58, H + .20), (x - .92, H + .32)], .29, .31)
def caseta(x):
    """bodega de madera roja con techo de lamina de dos aguas (45 grados)."""
    w, h = 1.35, 1.42; isla(x, 3.7, .08, 70); S.caja('rojo', x - w, x + w, -.55, .9, .08, h); S.prisma('rojo', [(x - w, h), (x + w, h), (x, h + w)], -.55, .9); [S.caja('oscuro', a - .007, a + .007, -.556, -.5, .1, h + w - abs(a - x) - .02) for a in np.arange(x - w + .18, x + w - .05, .18)]
    for sg in (-1, 1):
        S.malla('lamina', [(x + sg * (w + .16), -.78, h - .16), (x, -.78, h + w + .02), (x, 1.05, h + w + .02), (x + sg * (w + .16), 1.05, h - .16), (x + sg * (w + .16), -.78, h - .10), (x, -.78, h + w + .08), (x, 1.05, h + w + .08), (x + sg * (w + .16), 1.05, h - .10)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); S.viga('blanco', (x + sg * (w + .13), -.70, h - .20), (x, -.70, h + w - .05), .05, 4); S.caja('blanco', x + sg * w - .06, x + sg * w + .06, -.60, -.5, .08, h)
    S.caja('tabla', x - .62, x + .62, -.62, -.55, .10, 1.36); [S.caja('blanco', x + a - .05, x + a + .05, -.66, -.60, .10, 1.36) for a in (-.62, 0, .62)]; [S.caja('blanco', x - .66, x + .66, -.66, -.60, z - .05, z + .05) for z in (.14, 1.34)]; [S.viga('blanco', (x + a, -.65, .16), (x + b, -.65, 1.32), .035, 4) for a, b in ((-.58, -.04), (.58, .04))]; S.caja('vlz', x - .20, x + .20, -.58, -.55, 1.72, 2.06); [S.caja('blanco', x + a - .03, x + a + .03, -.62, -.56, 1.68, 2.10) for a in (-.22, 0, .22)]; S.caja('blanco', x - .25, x + .25, -.62, -.56, 1.66, 1.72); S.caja('blanco', x - .25, x + .25, -.62, -.56, 2.06, 2.12)
def espanta(x):
    """espantapajaros con un cuervo en el brazo."""
    isla(x, 1.6, .1, 40); S.viga('vieja', (x, .05, -.1), (x + .02, .05, 2.2), .045, 7); S.viga('vieja', (x - .92, .03, 1.72), (x + .92, .03, 1.78), .035, 7); S.prisma('camisa', [(x - .30, .98), (x + .30, 1.0), (x + .30, 1.78), (x + .12, 1.90), (x - .12, 1.90), (x - .30, 1.76)], -.12, .12); [S.viga('camisa', (x + sg * .24, .0, 1.74), (x + sg * .76, 0, 1.74), .115, 10, .13) for sg in (-1, 1)]; S.prisma('mezc', [(x - .27, .40), (x - .05, .38), (x, .90), (x + .06, .38), (x + .28, .42), (x + .30, 1.02), (x - .30, 1.0)], -.11, .11); [S.cuad('tela2', (x + a - .07, -.125, z - .07), (x + a + .07, -.125, z - .06), (x + a + .06, -.125, z + .07), (x + a - .06, -.125, z + .06)) for a, z in ((-.13, 1.25), (.15, .72))]
    S.bola('saco', (x, 0, 2.10), .20, 16, 10, sz=1.08); torno(S, 'paja3', x, 0, [(.40, 2.20), (.42, 2.23), (.20, 2.26), (.17, 2.50), (.05, 2.60)], 20); torno(S, 'camisa', x, 0, [(.205, 2.25), (.20, 2.32)], 20); [S.bola('oscuro', (x + a, -.185, 2.13), .030, 8, 6) for a in (-.075, .075)]; S.prisma('petalo', [(x - .03, 2.05), (x + .03, 2.05), (x, 2.11)], -.24, -.18); [S.viga('oscuro', (x - .09 + i * .036, -.19, 2.0 - .02 * math.sin(i)), (x - .06 + i * .036, -.19, 2.0 - .02 * math.sin(i + 1)), .008, 4) for i in range(5)]
    for c, n, d in (((x - .78, 0, 1.72), 34, -1), ((x + .78, 0, 1.76), 34, 1)): [S.viga(r.choice(('paja', 'paja2')), c, Vector(c) + Vector((d * r.uniform(.08, .24), r.uniform(-.08, .08), r.uniform(-.14, .10))), .010, 3) for _ in range(n)]
    [S.viga(r.choice(('paja', 'paja2')), (x + a, 0, .42), (x + a + r.uniform(-.08, .08), r.uniform(-.1, .1), .42 - r.uniform(.08, .22)), .010, 3) for a in (-.17, .17) for _ in range(26)]
    c = Vector((x + .52, -.02, 1.98)); S.bola('cuervo', c, .10, 12, 8, sx=1.5); S.bola('cuervo', c + Vector((.15, 0, .10)), .062, 10, 8); S.viga('oscuro', c + Vector((.20, 0, .10)), c + Vector((.31, 0, .07)), .022, 6, .003); S.prisma('cuervo', [(c.x - .12, c.z), (c.x - .36, c.z - .13), (c.x - .32, c.z - .17), (c.x - .06, c.z - .07)], -.05, .02); [S.viga('oscuro', c + Vector((a, 0, -.07)), c + Vector((a, 0, -.15)), .008, 4) for a in (-.02, .05)]
def rueda(x, y, z, R, w, rin='amar_t'):
    S.viga('goma', (x, y - w / 2, z), (x, y + w / 2, z), R, 34); S.viga(rin, (x, y - w / 2 - .012, z), (x, y, z), R * .58, 28); S.viga('oscuro', (x, y - w / 2 - .018, z), (x, y, z), R * .47, 26); S.viga(rin, (x, y - w / 2 - .035, z), (x, y, z), R * .26, 20); [S.viga(rin, (x, y - w / 2 - .028, z), (x + R * .55 * math.cos(a), y - w / 2 - .022, z + R * .55 * math.sin(a)), .035, 5) for a in (i * math.pi / 3 for i in range(6))]
    for i in range(22): a = 2 * math.pi * i / 22; c, s_ = math.cos(a), math.sin(a); S.viga('goma', (x + c * R, y - w / 2 - .01, z + s_ * R), (x + math.cos(a + .12) * R, y + w / 2, z + math.sin(a + .12) * R), .045, 4)
def tractor(x):
    """tractor viejo medio hundido, con su escape."""
    isla(x, 3.2, .08, 40); y = -.42; [rueda(x - .78, a, .74, .80, .34) for a in (y - .1, .45)]; [rueda(x + 1.05, a, .42, .44, .22) for a in (y, .40)]; S.prisma('verde_t', [(x - .10, .72), (x + 1.36, .72), (x + 1.42, .86), (x + 1.38, 1.36), (x + 1.26, 1.44), (x - .10, 1.50)], -.30, .30); S.prisma('oscuro', [(x + 1.37, .80), (x + 1.45, .82), (x + 1.42, 1.34), (x + 1.37, 1.36)], -.26, .26); [S.caja('oscuro', x + .10 + i * .11, x + .15 + i * .11, -.315, -.29, 1.0, 1.32) for i in range(8)]; S.caja('amar_t', x - .05, x + 1.30, -.312, -.29, .82, .88)
    S.caja('oxido', x - .9, x + .3, -.2, .2, .58, .84); S.prisma('verde_t', [(x - 1.52, 1.18), (x - 1.40, 1.50), (x - 1.0, 1.70), (x - .45, 1.62), (x - .16, 1.28), (x - .30, 1.22), (x - .55, 1.50), (x - 1.0, 1.58), (x - 1.32, 1.42), (x - 1.44, 1.16)], -.68, -.34); S.caja('oscuro', x - .95, x - .50, -.2, .2, 1.50, 1.60); S.prisma('oscuro', [(x - 1.02, 1.55), (x - .92, 1.55), (x - .98, 2.0), (x - 1.08, 2.0)], -.2, .2)
    S.viga('oxido', (x - .12, 0, 1.45), (x - .36, 0, 1.86), .022, 6); aro(S, 'oscuro', (x - .37, 0, 1.88), .19, .020, 22, 5, 'z'); S.viga('lamina', (x + .72, -.08, 1.42), (x + .72, -.08, 2.42), .055, 10); S.viga('oxido', (x + .72, -.08, 1.62), (x + .72, -.08, 2.05), .088, 12); S.viga('lamina', (x + .72, -.08, 2.42), (x + .64, -.08, 2.56), .058, 10); [S.bola('vlz', (x + 1.30, a, 1.52), .08, 12, 8) for a in (-.24, .24)]
def tocon(x):
    """tronco partido por un rayo: puntas filosas y brasas."""
    isla(x, 2.0, .1, 46); n = 18; V = []; Z = [-.1, .15, .5, 1.1, 1.7]; E = [.62, .46, .37, .31, .28]
    for z, e in zip(Z, E): V += [(x + e * (1 + .12 * math.sin(3 * a) + .05 * math.sin(7 * a)) * math.cos(a) + .05 * z, e * math.sin(a), z) for a in (2 * math.pi * i / n for i in range(n))]
    S.malla('tronco', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)])
    for a, h, l in ((-.20, 2.42, -.03), (-.06, 2.78, .05), (.10, 2.30, .05), (.22, 2.10, .08), (-.27, 2.0, -.08), (.02, 2.2, 0)): S.viga('tronco', (x + a + .08, r.uniform(-.1, .1), 1.45), (x + a + .08 + l, 0, h), .10, 6, .006); S.viga('tabla2', (x + a + .06, -.10, 1.6), (x + a + .07 + l * .9, -.03, h - .12), .045, 5, .004)
    for a, b, c, L_ in ((.30, 1.2, (.8, -.1, .5), .95), (-.24, 1.42, (-.8, 0, .55), .75), (.26, .8, (.9, 0, .2), .5)): H = []; rama(S, 'tronco', (x + a, 0, b), c, L_, .075, 1, H, r)
    [S.viga('brasa', (x - .08 + .03 * i, -.36 + .02 * i, .55 + .22 * i), (x - .06 + .03 * i, -.35 + .02 * i, .72 + .22 * i), .016, 4) for i in range(5)]
def girasol(x):
    """tres girasoles enormes."""
    isla(x, 1.9, .1, 60)
    for a, h, R, b, t in ((-.02, 2.34, .43, -.10, .06), (-.62, 1.60, .33, -.22, -.14), (.58, 1.36, .30, -.24, .14)):
        P = [Vector((x + a * (.35 + .65 * k) + .05 * math.sin(3 * k), b * .5, h * k)) for k in (0, .25, .5, .75, 1)]; S.tubo('tallo', P, .034, 7); c = Vector((x + a, b - .06, h)); 
        for m_, n, q0, q1, dy in (('petalo', 20, .40, 1.0, .02), ('petalo2', 18, .38, .88, -.02)):
            for i in range(n): f = 2 * math.pi * (i + r.uniform(-.2, .2)) / n; u = Vector((math.cos(f), 0, math.sin(f))); v = Vector((-u.z, 0, u.x)); y_ = Vector((0, dy, 0)); q = R * q1 * r.uniform(.9, 1.1); S.cuad(m_, c + u * R * q0 + y_, c + u * q * .68 + v * R * .13 + y_ + Vector((0, -.03, 0)), c + u * q + y_ + Vector((0, .03, 0)), c + u * q * .68 - v * R * .13 + y_)
        S.bola('semilla', c + Vector((0, .03, 0)), R * .50, 20, 12, sy=.30); aro(S, 'tallo', c + Vector((0, -.045, 0)), R * .20, R * .028, 20, 5)
        for k, sg in ((.32, 1), (.45, -1), (.60, 1), (.72, -1)): p = P[0].lerp(P[4], k); L_ = .42 * (1.15 - k) + .12; S.cuad(r.choice(('hoja', 'hoja2')), p, p + Vector((sg * L_ * .45, -.12, .16)), p + Vector((sg * L_, -.08, -.02)), p + Vector((sg * L_ * .45, .06, -.08)))
def cuelga_rama(x, sem=0, W=1.5, L_=4.9, ms=('hoja', 'hoja2', 'hoja3')):
    """copa de sauce que baja en punta: ramas y tiras de hojas. z=0 es la punta de abajo."""
    q = random.Random(sem); S.capa = S.capa
    for i in range(5): a = Vector((x + q.uniform(-.5, .5) * W, q.uniform(-.2, .3), L_)); b = Vector((x + q.uniform(-.22, .22) * W, q.uniform(-.2, .2), L_ * q.uniform(.45, .7))); S.tubo('tronco', [a, a.lerp(b, .4) + Vector((.1, 0, .1)), b], .05, 6)
    for i in range(46):
        u = q.uniform(-1, 1); x0 = x + u * W * .62; zf = L_ * (abs(u) ** 1.15 * .62 + q.uniform(0, .16)); z = L_ + .1; p = Vector((x0, q.uniform(-.5, .5), z)); xa = x0
        while p.z > zf:
            e = p + Vector(((x + u * W * .30 - xa) * .035 + q.uniform(-.03, .03), 0, -.15)); S.viga('tallo', p, e, .008, 3)
            for sg in (-1, 1): d = Vector((sg * q.uniform(.06, .12), q.uniform(-.05, .05), -q.uniform(.12, .20))); m = q.choice(ms); S.cuad(m, p, p + d * .5 + Vector((.028, -.01, .02)), p + d, p + d * .5 - Vector((.028, .01, .0)))
            p = e
def columpio(x):
    """llanta colgada de una rama gruesa."""
    R = .50; aro(S, 'goma', (x, 0, R), R - .17, .165, 30, 12); aro(S, 'goma', (x, -.12, R), R - .10, .05, 30, 6); [S.viga('goma', (x + (R - .01) * math.cos(a), -.13, R + (R - .01) * math.sin(a)), (x + (R - .01) * math.cos(a), .13, R + (R - .01) * math.sin(a)), .028, 4) for a in (i * 2 * math.pi / 30 for i in range(30))]
    S.tubo('cuerda', [(x, 0, 2 * R - .33), (x, 0, 2 * R + .1), (x + .01, 0, 3.0), (x, 0, 3.95)], .036, 8); aro(S, 'cuerda', (x, 0, 2 * R - .16), .18, .032, 16, 6); [S.bola('cuerda', (x, 0, z), .07, 10, 8) for z in (2 * R + .08, 3.9)]
    S.tubo('tronco', [(x - 1.5, .1, 4.5), (x - .6, .05, 4.15), (x + .25, 0, 3.98), (x + 1.0, 0, 4.25)], .17, 10); [follaje(S, 'hoja', (x + a, 0, z), .62, 170, .13, 1, .6, ['hoja2', 'hoja3']) for a, z in ((-1.2, 4.7), (-.4, 4.65), (.5, 4.6), (1.1, 4.6), (-.9, 4.15), (.95, 4.1))]
def canasta(x):
    """globo aerostatico: canasta de mimbre, quemador y la boca del globo."""
    cajab(S, 'mimbre', x - .52, x + .52, -.42, .42, .04, .92, .06); [S.caja('hilo', x - .53, x + .53, -.435, -.42, z - .018, z + .018) for z in np.arange(.14, .90, .13)]; [S.viga('mimbre', (x - .44 + i * .11, -.43, .06), (x - .44 + i * .11, -.43, .90), .02, 5) for i in range(9)]; S.viga('tabla', (x - .56, -.43, .93), (x + .56, -.43, .93), .055, 8); S.viga('tabla', (x - .56, .43, .93), (x + .56, .43, .93), .055, 8); [S.caja('oscuro', x + a - .06, x + a + .06, -.47, -.42, .30, .62) for a in (-.36, .36)]
    [S.viga('laton', (x + a * .48, b * .38, .92), (x + a * .30, b * .24, 1.95), .020, 6) for a in (-1, 1) for b in (-1, 1)]; S.caja('lamina', x - .34, x + .34, -.26, .26, 1.93, 1.98); [S.viga('laton', (x + a, 0, 1.98), (x + a, 0, 2.18), .085, 14, .11) for a in (-.15, .15)]
    # personas chiquitas asomadas: una silueta con gorra
    S.bola('saco', (x - .16, -.1, 1.24), .115, 12, 10); torno(S, 'camisa', x - .16, -.1, [(.125, 1.27), (.12, 1.35), (.04, 1.39)], 14); S.bola('mezc', (x - .16, -.05, .98), .20, 12, 8, sz=.8); S.viga('saco', (x - .02, -.2, 1.0), (x + .26, -.35, 1.28), .04, 6)
    n = 16; P = [(.48, 2.50), (.62, 2.72), (.98, 3.35), (1.42, 4.1), (1.82, 5.0)]
    for j in range(len(P) - 1):
        for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; (q0, z0), (q1, z1) = P[j], P[j + 1]; S.malla(('tela1', 'tela2', 'tela3', 'tela2')[i % 4], [(x + q0 * math.cos(a), q0 * math.sin(a), z0), (x + q0 * math.cos(b), q0 * math.sin(b), z0), (x + q1 * math.cos(b), q1 * math.sin(b), z1), (x + q1 * math.cos(a), q1 * math.sin(a), z1)], [(0, 1, 2, 3)])
    [S.viga('cuerda', (x + .30 * math.cos(a), .24 * math.sin(a), 1.96), (x + .48 * math.cos(a), .48 * math.sin(a), 2.52), .010, 4) for a in (i * math.pi / 5 for i in range(10))]
def gancho(x):
    """polea de granero con una paca de paja cuadrada colgando."""
    cajab(S, 'paja', x - .56, x + .56, -.40, .40, .10, .82, .05); [S.caja('hilo', x + a - .016, x + a + .016, -.415, .41, .09, .83) for a in (-.26, .26)]; [S.viga(r.choice(('paja2', 'paja3', 'paja')), p, Vector(p) + Vector((r.uniform(-.1, .1), r.uniform(-.08, 0), r.uniform(-.09, .09))), .007, 3) for p in [(x + r.uniform(-.56, .56), -.41, r.uniform(.1, .82)) for _ in range(300)]]; [S.viga(r.choice(('paja2', 'paja3')), (x + a, r.uniform(-.3, .3), .11), (x + a + r.uniform(-.05, .05), r.uniform(-.3, .3), .11 - r.uniform(.05, .15)), .008, 3) for a in [r.uniform(-.52, .52) for _ in range(60)]]
    [S.viga('cuerda', (x + a, 0, .83), (x, 0, 1.45), .028, 7) for a in (-.42, .42)]; S.viga('oxido', (x, -.03, 1.42), (x, -.03, 1.66), .045, 8); aro(S, 'oxido', (x, -.03, 1.74), .10, .032, 16, 6); S.viga('cuerda', (x, 0, 1.82), (x, 0, 3.45), .030, 7); S.viga('oxido', (x, -.09, 3.62), (x, .09, 3.62), .20, 20); S.viga('lamina', (x, -.12, 3.62), (x, .12, 3.62), .06, 12); S.viga('cuerda', (x + .19, 0, 3.6), (x + .24, 0, 2.6), .022, 6)
    S.viga('cuerda', (x, 0, 3.7), (x, 0, 7), .034, 7); S.viga('cuerda', (x + .19, 0, 3.6), (x + .10, 0, 7), .024, 6); S.caja('tabla', x - .13, x - .06, -.12, .12, 3.36, 3.9); S.caja('tabla', x + .06, x + .13, -.12, .12, 3.36, 3.9)
def panal(x):
    """panal colgado de una rama con hojas."""
    torno(S, 'miel', x, 0, [(.10, .02), (.26, .12), (.38, .34), (.43, .60), (.37, .86), (.24, 1.06), (.09, 1.18)], 26); [aro(S, 'miel', (x, 0, z), q, .040, 26, 6, 'z') for q, z in ((.26, .14), (.35, .28), (.41, .44), (.43, .60), (.40, .76), (.33, .92), (.22, 1.06))]; S.bola('oscuro', (x + .02, -.36, .34), .095, 12, 8, sy=.4); S.viga('tronco', (x, 0, 1.12), (x + .02, 0, 1.7), .05, 7)
    S.tubo('tronco', [(x - 1.1, .1, 2.6), (x - .4, .05, 1.95), (x + .10, 0, 1.68), (x + .8, 0, 1.9), (x + 1.3, 0, 2.5)], .10, 9); [follaje(S, 'hoja', (x + a, .05, z), q, int(330 * q), .12, 1, .7, ['hoja2', 'hoja3', 'hoja4']) for a, z, q in ((-.9, 2.5, .6), (-.35, 2.2, .42), (.55, 2.1, .42), (1.05, 2.6, .6), (0, 2.9, .8), (-.8, 3.3, .8), (.8, 3.4, .8), (0, 3.9, .95), (-.7, 4.4, .9), (.7, 4.5, .9))]
def orilla(x):
    """orilla de pasto donde cae el cubo: crater con tierra levantada, y a la derecha se acaba y empieza el agua. x: centro del golpe."""
    n = 90; X0, X1 = -13., 3.1
    def h(a, y): d = math.hypot(a, y * 1.1); c = -.62 * max(0, 1 - (d / 1.35) ** 2) + .52 * math.exp(-((d - 1.62) / .42) ** 2) * (.8 + .4 * noise.noise(Vector((a * 2.1, y * 2, 3)))); f = min(1, max(0, (X1 - a) / 1.3)) ** .6; return (.34 + .06 * noise.noise(Vector((a * .8, y * .8, 0))) + c) * f + .05 * noise.noise(Vector((a * 5, y * 5, 1))) - .10 * (1 - f) if False else max(.012, (.34 + .06 * noise.noise(Vector((a * .8, y * .8, 0))) + c) * f + .05 * noise.noise(Vector((a * 5, y * 5, 1))) * f - .02 * (1 - f))
    ny = 26; Y = [-1.7 + 4.6 * j / ny for j in range(ny + 1)]; V = [(x + X0 + (X1 - X0) * i / n, y, h(X0 + (X1 - X0) * i / n, y) * min(1, (y + 1.72) / .35) ** .5) for y in Y for i in range(n + 1)]; F = {'tierra': [], 'tierra2': [], 'pasto': [], 'pasto2': []}
    for j in range(ny):
        for i in range(n): a = X0 + (X1 - X0) * (i + .5) / n; d = math.hypot(a, Y[j]); k = j * (n + 1) + i; F[('tierra' if d < 1.5 else 'tierra2') if d < 2.25 or Y[j] < -1.45 else 'pasto' if noise.noise(Vector((a, Y[j], 5))) > 0 else 'pasto2'].append((k, k + 1, k + n + 2, k + n + 1))
    [S.malla(m, V, f) for m, f in F.items() if f]
    for i in range(1700): a, y = r.uniform(X0, X1 - .3), r.uniform(-1.5, 2.8); d = math.hypot(a, y); d > 2.0 + r.uniform(0, .5) and pasto(('hoja', 'hoja2', 'hoja3'), x + a, x + a + .01, y, y + .01, h(a, y) - .02, 1, .26)
    espigas(x + X0, x - 4.2, .4, 2.6, .3, 900, .85); [espigas(x + a, x + a + .5, .6, 1.6, .3, 40, .7) for a in (-3.9, -3.2, 2.3)]
    for i in range(46): a = r.uniform(0, 6.28); d = r.uniform(1.3, 2.3); p = (x + d * math.cos(a), d * .8 * math.sin(a), h(d * math.cos(a), d * .8 * math.sin(a)) + .02); roca(S, r.choice(('tierra', 'tierra2')), p, r.uniform(.06, .20), 1, 1, .8, .5, 1.6, 8, i)
    for a in (2.6, 1.9, 1.2, .5, -.2, 3.5, 4.3, 5.1, 5.8):                                   # grietas encendidas
        p = Vector((x + .9 * math.cos(a), .7 * math.sin(a), 0)); d = Vector((math.cos(a), .75 * math.sin(a), 0))
        for i in range(6): q = p + d * r.uniform(.16, .28) + Vector((r.uniform(-.08, .08), 0, 0)); z0, z1 = (h(e.x - x, e.y) + .012 for e in (p, q)); S.viga('brasa' if i > 1 else 'lumbre', (p.x, p.y, z0), (q.x, q.y, z1), .030 * (1 - i / 7), 4); p = q
def playa(y0, W, z0=0., trigo=True):
    S.caja('tierra', -W, W, y0, y0 + 60, -.3, z0 + .05); S.caja('pasto2', -W, W, y0 + .5, y0 + 60, -.2, z0 + .16)
def arboleda(x, y, h, seco=False): arbol(S, x, y, 0, h, 'tronco', 'hoja', h * .16, 230, 2, ['hoja2', 'hoja3'] + (['hoja4', 'hoja4'] if seco else []), h * .030)
def cerca3(x0, x1, y):
    for a in np.arange(x0, x1, 2.4): S.caja('vieja', a - .07, a + .07, y - .06, y + .06, 0, 1.3 + r.uniform(-.08, .08)); [S.viga('vieja', (a, y - .08, z + r.uniform(-.04, .04)), (a + 2.4, y - .08, z + r.uniform(-.04, .04)), .055, 5) for z in (.5, 1.0)]
def medio():
    """la otra orilla, a 30 m (q=.5): granero grande, silo, casa, arboles, pacas y cerca. Ancho 2 x 37 m."""
    Y = 30; playa(Y - 1.5, 60); w, h = 6.2, 5.2; x = -17.; S.caja('rojo', x - w, x + w, Y + 6, Y + 18, 0, h)                              # granero de techo quebrado
    P = [(x - w - .4, h - .25), (x - w * .62, h + 3.5), (x, h + 5.4), (x + w * .62, h + 3.5), (x + w + .4, h - .25)]; S.prisma('rojo', [(x - w, h)] + P[1:4] + [(x + w, h)], Y + 6.02, Y + 18); [S.viga('blanco', (a[0], Y + 5.8, a[1]), (b[0], Y + 5.8, b[1]), .20, 4) for a, b in zip(P, P[1:])]
    for a, b in zip(P, P[1:]): S.malla('lamina', [(a[0], Y + 5.5, a[1] + .16), (b[0], Y + 5.5, b[1] + .16), (b[0], Y + 18.5, b[1] + .16), (a[0], Y + 18.5, a[1] + .16)], [(0, 1, 2, 3)])
    [S.caja('oscuro', a - .025, a + .025, Y + 5.95, Y + 6, .1, min(h + 2.6, h - .2 + (w - abs(a - x)) * 1.5)) for a in np.arange(x - w + .5, x + w, .5)]; S.caja('tabla', x - 1.9, x + 1.9, Y + 5.86, Y + 6, 0, 3.7); [S.caja('blanco', x + a - .11, x + a + .11, Y + 5.78, Y + 5.9, 0, 3.7) for a in (-1.9, 0, 1.9)]; [S.caja('blanco', x - 1.9, x + 1.9, Y + 5.78, Y + 5.9, z - .11, z + .11) for z in (.1, 1.85, 3.7)]; [S.viga('blanco', (x + a, Y + 5.8, .1), (x + b, Y + 5.8, 1.8), .09, 4) for a, b in ((-1.9, 0), (1.9, 0))]; S.caja('blanco', x - .95, x + .95, Y + 5.8, Y + 5.95, 5.6, 7.5); S.caja('vlz', x - .75, x + .75, Y + 5.75, Y + 5.9, 5.8, 7.3); [S.caja('blanco', x + a - .06, x + a + .06, Y + 5.7, Y + 5.8, 5.7, 7.4) for a in (0,)]; [(S.caja('blanco', x + a - .75, x + a + .75, Y + 5.85, Y + 5.95, 1.5, 3.1), S.caja('vlz', x + a - .6, x + a + .6, Y + 5.8, Y + 5.9, 1.65, 2.95)) for a in (-4.1, 4.1)]
    torno(S, 'lamina', x + 9.2, Y + 11, [(2.1, 0), (2.1, 11), (1.9, 12), (1.2, 12.9), (.2, 13.4)], 28); [aro(S, 'oxido', (x + 9.2, Y + 11, z), 2.12, .05, 28, 4, 'z') for z in np.arange(1.2, 11, 1.4)]
    cx = 17.5; S.caja('blanco', cx - 4, cx + 4, Y + 9, Y + 16, 0, 5.2); S.prisma('blanco', [(cx - 4, 5.2), (cx + 4, 5.2), (cx, 8.4)], Y + 9, Y + 16); [S.malla('oxido', [(cx + s_ * 4.5, Y + 8.4, 4.9), (cx, Y + 8.4, 8.6), (cx, Y + 16.5, 8.6), (cx + s_ * 4.5, Y + 16.5, 4.9)], [(0, 1, 2, 3)]) for s_ in (-1, 1)]; [(S.caja('oscuro', cx + a - .62, cx + a + .62, Y + 8.9, Y + 9, z - .1, z + 1.6), S.caja('vlz', cx + a - .5, cx + a + .5, Y + 8.85, Y + 8.95, z, z + 1.5)) for a, z in ((-2.4, .9), (2.4, .9), (-2.4, 3.3), (0, 3.3), (2.4, 3.3), (0, 5.9))]; S.caja('rojo', cx - .55, cx + .55, Y + 8.85, Y + 9, .2, 2.4); S.caja('oxido', cx + 2.2, cx + 3., Y + 12, Y + 13, 6, 9.6); [S.caja('blanco', cx + a - .1, cx + a + .1, Y + 6.6, Y + 6.8, .2, 2.8) for a in (-4, -1.4, 1.4, 4)]; S.malla('oxido', [(cx - 4.4, Y + 6.3, 2.8), (cx + 4.4, Y + 6.3, 2.8), (cx + 4.4, Y + 9, 3.5), (cx - 4.4, Y + 9, 3.5)], [(0, 1, 2, 3)])
    [arboleda(a, Y + b, c, d) for a, b, c, d in ((-33, 8, 8.5, True), (-27.5, 12, 7.5, False), (-1.5, 10, 9.5, True), (4.5, 6, 7., False), (9.5, 14, 8.5, True), (25.5, 7, 9., False), (32.5, 11, 8., True))]; [paca(a, .95, .95, 1.6, Y + b) for a, b in ((-6.4, 1.6), (-4.1, 3.2), (.9, 1.9), (12.4, 2.2), (28.5, 1.8))]; cerca3(-37, 37, Y + 1.0)
    espigas(-37, 37, Y - .4, Y + .8, .1, 2600, 1.15); [follaje(S, 'hoja', (r.uniform(-37, 37), Y + r.uniform(1.4, 5), .5), r.uniform(.5, 1.0), 60, .16, 1, .7, ['hoja2', 'hoja3']) for _ in range(44)]
def lejos():
    """lomas con parcelas, hileras de arboles y un pueblito, de 260 a 900 m."""
    M('lom1', (.24, .22, .075), .95, tex='ruido', esc=.05, k=.5); M('lom2', (.36, .29, .10), .95, tex='ruido', esc=.04, k=.5); M('lom3', (.13, .15, .055), .95, tex='ruido', esc=.06, k=.6); M('lom4', (.45, .33, .13), .95, tex='ruido', esc=.05, k=.4); M('bosq2', (.12, .13, .04), .95); M('bosq', (.065, .085, .03), .95, tex='ruido', esc=.4, k=.8, bump=1.); W = 700
    def h(x, y): v = (y - 240) / 660; return v * 26 + (14 + 42 * v) * max(0, noise.fractal(Vector((x * .0042, y * .0045, 2.)), 1., 2., 3) + .30) * min(1, v * 4)
    NX, NY = 260, 90; V = [(-W + 2 * W * i / NX, 240 + 660 * (j / NY) ** 1.3, 0) for j in range(NY + 1) for i in range(NX + 1)]; V = [(x, y, h(x, y)) for x, y, _ in V]; F = {}
    for j in range(NY):
        for i in range(NX): a = j * (NX + 1) + i; x, y, _ = V[a]; c = noise.cell(Vector((x * .011 + .35 * noise.noise(Vector((x * .01, y * .01, 0))), y * .010, 3.))); F.setdefault(('lom1', 'lom2', 'lom3', 'lom4', 'lom2')[int(c * 4.99)], []).append((a, a + 1, a + NX + 2, a + NX + 1))
    [S.malla(m, V, f) for m, f in F.items()]
    for i in range(110):
        x, y, a = r.uniform(-W * .8, W * .8), 240 + 600 * r.random() ** 1.2, r.uniform(-.5, .5)
        for j in range(r.randrange(8, 26)): u, v = x + j * 6 * math.cos(a), y + j * 6 * math.sin(a); q = r.uniform(2.6, 5.4); follaje(S, 'bosq', (u + r.uniform(-1.5, 1.5), v, h(u, v) + q * .7), q, 34, q * .42, 1, r.uniform(.8, 1.5), ['bosq2'])
    for i in range(9): x = 150 + r.uniform(-36, 36); y = 300 + r.uniform(-12, 22); w = r.uniform(5, 8); S.caja('blanco', x - w, x + w, y, y + 9, h(x, y) - 2, h(x, y) + 7); S.prisma('oxido', [(x - w - 1, h(x, y) + 7), (x + w + 1, h(x, y) + 7), (x, h(x, y) + 12)], y - .5, y + 9)
    x, y = 152, 296; S.caja('blanco', x - 3.4, x + 3.4, y, y + 6, 0, h(x, y) + 21); S.viga('oxido', (x, y + 3, h(x, y) + 21), (x, y + 3, h(x, y) + 34), 4.6, 4, .1)
def mapa(det):
    """el campo visto desde arriba (como si fuera un muro: x a la derecha, z arriba, y hacia la camara negativo). det: el centro, con mas detalle."""
    M('agua_m', (.035, .075, .085), .06); K = [('c%d' % i, c) for i, c in enumerate(((.13, .26, .06), (.62, .45, .17), (.075, .17, .045), (.30, .19, .10), (.70, .56, .28), (.17, .30, .09), (.24, .145, .08), (.38, .40, .14)))]; [M(n, c, .95, tex='ruido', esc=.9, k=.5, bump=.3) for n, c in K]; M('camino', (.46, .35, .23), .95, tex='ruido', esc=2., k=.4)
    W, H = (17., 9.) if not det else (6.6, 6.6); q = random.Random(7)
    if not det:
        def parte(x0, x1, z0, z1, n, v):
            if n == 0 or min(x1 - x0, z1 - z0) < 1.9:
                m, c = q.choice(K); S.caja(m, x0 + .05, x1 - .05, 0, .5, z0 + .05, z1 - .05); g = q.random() < .6; paso = .20; [S.caja(m, *((a, a + paso * .5, -.05, 0, z0 + .1, z1 - .1) if g else (x0 + .1, x1 - .1, -.05, 0, a, a + paso * .5))) for a in np.arange((x0 if g else z0) + .1, (x1 if g else z1) - .2, paso)]
                if q.random() < .55: [follaje(S, 'hoja', (a if g else x0 + .02, -.12, z1 - .02 if g else a), .17, 26, .07, .8, 1, ['hoja2', 'hoja3']) for a in np.arange(x0 if g else z0, x1 if g else z1, .30)]
                return
            f = q.uniform(.36, .64)
            if v: a = x0 + (x1 - x0) * f; parte(x0, a, z0, z1, n - 1, not v); parte(a, x1, z0, z1, n - 1, not v)
            else: a = z0 + (z1 - z0) * f; parte(x0, x1, z0, a, n - 1, not v); parte(x0, x1, a, z1, n - 1, not v)
        S.caja('camino', -20, 20, .1, .6, -12, 12); parte(-W, W, -H, H, 5, True); [S.viga('camino', (-20, -.02, a), (20, -.02, b), .09, 5) for a, b in ((-3.6, -2.2),)]; P = [Vector((-18 + i * 1.2, .42, 3.9 + 1.5 * math.sin(i * .42) - i * .16)) for i in range(32)]; [S.viga('agua_m', a, b, .56, 14) for a, b in zip(P, P[1:])]; [follaje(S, 'hoja', p + Vector((q.uniform(-.2, .2), -.54, s_ * .46)), .24, 30, .08, .8, 1, ['hoja2']) for p in P for s_ in (-1, 1)]
        for _ in range(70): follaje(S, 'hoja', (q.uniform(-W, W), -.15, q.uniform(-H, H)), q.uniform(.15, .32), 40, .08, .8, 1, ['hoja2', 'hoja3', 'hoja4'])
    else:
        S.caja('pasto2', -8, 8, 0, .5, -8, 8); S.caja('c4', -8, -1.4, -.05, .1, 1.2, 8); [S.caja('c1', a, a + .16, -.12, 0, 1.2, 8) for a in np.arange(-8, -1.5, .32)]; S.caja('c0', 2.2, 8, -.05, .1, -8, -1.); [S.caja('c5', 2.2, 8, -.14, 0, a, a + .16) for a in np.arange(-8, -1.1, .34)]; S.caja('c3', -8, -2.6, -.05, .1, -8, -2.2); [S.caja('c1', -8, -2.6, -.13, 0, a, a + .15) for a in np.arange(-8, -2.3, .30)]
        S.malla('agua_m', [(3.4 + (2.5 + .5 * math.sin(3 * a) + .3 * math.sin(5 * a + 1)) * math.cos(a), -.03, 3.2 + (1.9 + .3 * math.sin(4 * a)) * math.sin(a)) for a in (2 * math.pi * i / 40 for i in range(40))], [tuple(range(40))]); [follaje(S, 'hoja', (3.4 + (2.9 + .5 * math.sin(3 * a)) * math.cos(a), -.15, 3.2 + 2.25 * math.sin(a)), q.uniform(.16, .34), 60, .07, .8, 1, ['hoja2', 'hoja3']) for a in (2 * math.pi * i / 26 for i in range(26))]
        [S.viga('camino', a, b, .20, 6) for a, b in (((-8, .05, -1.2), (-.8, .05, -.9)), ((-.8, .05, -.9), (1.2, .05, -8)), ((-.8, .05, -.9), (.4, .05, 8)))]
        def techo(x, z, w, l, m1, m2, h=.5): S.malla(m1, [(x - w, -.3, z - l), (x, -.3 - h, z - l), (x, -.3 - h, z + l), (x - w, -.3, z + l)], [(0, 1, 2, 3)]); S.malla(m2, [(x + w, -.3, z - l), (x, -.3 - h, z - l), (x, -.3 - h, z + l), (x + w, -.3, z + l)], [(0, 1, 2, 3)]); S.caja(m1, x - w * .92, x + w * .92, -.3, .1, z - l * .95, z + l * .95)
        techo(-2.3, -.2, .62, .95, 'rojo', 'rojo'); techo(-4.0, .1, .40, .55, 'oxido', 'oxido', .35); S.viga('lamina', (-1.35, .1, .5), (-1.35, -1.1, .5), .26, 20); [S.viga('paja', (a, -.12, z - .10), (a, -.12, z + .10), .13, 14) for a, z in ((-5.6, 2.6), (-3.7, 4.0), (-6.2, 5.2), (-2.8, 6.1), (-4.9, 6.4), (4.0, -3.2), (5.6, -4.8), (3.2, -6.0))]
        for _ in range(60): a, z = q.uniform(-6.6, 6.6), q.uniform(-6.6, 6.6); (math.hypot(a, z) > 1.7 and math.hypot(a - 3.4, z - 3.2) > 2.9 and not (-5 < a < -.6 and -1.7 < z < 1.2)) and follaje(S, 'hoja', (a, -.25, z), q.uniform(.22, .46), 110, .075, .9, 1, ['hoja2', 'hoja3', 'hoja4'])
        [S.viga('vieja', (a, -.12, -1.9), (a + .28, -.12, -1.9), .022, 4) for a in np.arange(-6.6, 1., .30)]
def cosa(n, x, w, up, dn, fn, px, n_=44, **k): C[n] = (x, w, up, dn, fn, px, n_, k)
cosa('k_pacas', 0, 140, 104, 8, pacas, 2.6); cosa('k_molino', 40, 90, 96, 8, molino, 2.8); cosa('k_caseta', 80, 124, 104, 8, caseta, 2.6); cosa('k_espanta', 120, 76, 96, 8, espanta, 3.); cosa('k_tractor', 160, 120, 92, 8, tractor, 2.8); cosa('k_tocon', 200, 90, 100, 8, tocon, 2.8); cosa('k_girasol', 240, 80, 96, 8, girasol, 3.)
def cercado(x):
    """pedazo de cerca rota: tablas en punta y alambre de puas."""
    isla(x, 2.0, .06, 50)
    for a, h, t in ((-.62, .86, -.06), (-.30, .98, .03), (.02, .92, -.02), (.33, 1.0, .05), (.63, .80, .08)): S.prisma('vieja' if h < .95 else 'tabla2', [(x + a - .075, -.1), (x + a + .075, -.1), (x + a + t + .07, h - .17), (x + a + t, h), (x + a + t - .07, h - .17)], -.05, .03)
    [S.viga('vieja', (x - .85, .05, z), (x + .85, .05, z + .05), .045, 5) for z in (.28, .62)]; P = [Vector((x - .95 + i * .095, -.09, .52 + .10 * math.sin(i * .9))) for i in range(21)]; S.tubo('oxido', P, .010, 4); [S.viga('lamina', p - Vector((.035, .0, .035)), p + Vector((.035, .0, .035)), .008, 3) for p in P[1::2]]; [S.viga('lamina', p - Vector((.035, .0, -.035)), p + Vector((.035, .0, -.035)), .008, 3) for p in P[1::2]]
cosa('k_cerca', 26, 66, 34, 8, cercado, 3.2)
cosa('k_sauce1', 280, 110, 146, 4, lambda x: cuelga_rama(x, 1), 2.4); cosa('k_sauce2', 320, 120, 146, 4, lambda x: cuelga_rama(x, 5, 1.8, 4.9, ('hoja2', 'hoja3', 'hoja4')), 2.4); cosa('k_columpio', 360, 110, 146, 4, columpio, 2.6); cosa('k_canasta', 400, 118, 146, 4, canasta, 2.6); cosa('k_gancho', 440, 126, 146, 4, gancho, 2.6); cosa('k_panal', 480, 104, 146, 4, panal, 2.6)
cosa('k_orilla', 540, 500, 62, 4, orilla, 2.2)
todo = not que
for n, (x, w, up, dn, fn, px, n_, k) in C.items():
    if todo or n in que: S.capa = n; fn(x); S.area((x - 5, -9, 5), (x, 0, 1.2), (1, .78, .56), 230 if w < 300 else 900, 4 if w < 300 else 14, 4); S.area((x + 5, -5, 3), (x, 0, 1.5), (.62, .70, .95), 120, 4, 4)
for n, (x, w, up, dn, fn, px, n_, k) in C.items():
    if todo or n in que: c = (up - dn) / 2; X = x - (150 / 30 if n == 'k_orilla' else 0); S.camara(X, HC, D, U, w, up + dn, yh=HC * U - c); S.rinde(n, [n], px=px, n=n_, luz=.35, recorte=(5, 200))
if todo or 'k_medio' in que: S.capa = 'k_medio'; medio(); S.area((0, 4, 16), (0, 38, 3), (1, .82, .66), 6500, 60, 10); S.camara(0, HC, D, U, 1080, 226, yh=HC * U - 109); S.rinde('k_medio', ['k_medio'], px=1.7, n=44, luz=.35, recorte=(20, 200))
if todo or 'k_lejos' in que: S.capa = 'k_lejos'; lejos(); S.camara(0, HC, D, U, 1020, 104, yh=HC * U - 48); S.rinde('k_lejos', ['k_lejos'], px=1.5, n=40, luz=.35, recorte=(100, 2000))
if 'k_mapa' in que or 'k_mapa2' in que:
    d = 'k_mapa2' in que; S.capa = 'k_m'; mapa(d); S.sol((-.75, .62, -.62), (1, .78, .52), 2.6, 1.); S.area((0, -30, 0), (0, 0, 0), (.8, .85, 1), 3200, 30, 30); S.camara(0, 0, D, U, 396 if d else 1000, 396 if d else 470); S.rinde('k_mapa2' if d else 'k_mapa', ['k_m'], px=2. if d else 1.5, n=40, luz=.2, recorte=(5, 200))
