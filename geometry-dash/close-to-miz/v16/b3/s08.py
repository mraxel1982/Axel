"""s08.py [lejos|medio|cerca|cosas ...]: bosque humedo de arboles enormes, con musgo, rocas, hongos, zarzas y troncos."""
from b3 import *; from util import *
que = sys.argv[1] if len(sys.argv) > 1 else 'medio'; D, U = 30., 30; HC = 130 / 30.
S = Esc(dict(lejos=81, medio=82, cerca=83).get(que, 84)); r = S.rnd; S.mundo([(-1, (.10, .12, .07)), (0, (.46, .54, .38)), (.4, (.62, .72, .56)), (1, (.72, .80, .62))], .75)
tc_ = 'corteza' if que in ('lejos', 'medio') else 'madera'; S.mat('corteza', (.17, .115, .075), .9, tex=tc_, esc=.8 if tc_ == 'corteza' else .55, bump=1., k=.8); S.mat('corteza2', (.23, .165, .11), .9, tex=tc_, esc=1. if tc_ == 'corteza' else .7, bump=1., k=.8); S.mat('musgo', (.13, .22, .035), .95, tex='ruido', esc=3., k=.6, bump=.6); S.mat('musgo2', (.20, .30, .05), .95); S.mat('hoja', (.085, .19, .04), .7); S.mat('hoja2', (.16, .30, .06), .7); S.mat('hoja3', (.30, .40, .09), .7); S.mat('helecho', (.10, .25, .05), .7); S.mat('helecho2', (.19, .36, .08), .7); S.mat('tierra', (.095, .062, .040), .95, tex='ruido', esc=1.4, k=.6, bump=.8); S.mat('piedra', (.24, .235, .215), .85, tex='concreto', esc=.8, bump=.8, k=.5); S.mat('corte', (.52, .36, .20), .7, tex='madera', esc=1.4); S.mat('hongor', (.62, .05, .03), .35, coat=.4); S.mat('hongob', (.82, .76, .64), .6); S.mat('zarza', (.15, .075, .055), .8); S.mat('espina', (.46, .30, .18), .6); S.mat('fierro', (.17, .15, .14), .45, .8, tex='metal', esc=2., k=.4, bump=.3); S.mat('oxido', (.32, .12, .05), .8, .2, tex='ruido', esc=3., k=.5)
def pasto(m, x0, x1, y0, y1, z, n, h=.3):
    for i in range(n): x, y = r.uniform(x0, x1), r.uniform(y0, y1); a = r.uniform(-.35, .35); q = h * r.uniform(.5, 1.3); S.tri(m, (x - .025, y, z), (x + .025, y, z), (x + a * q, y, z + q)) if hasattr(S, 'tri') else S.cuad(m, (x - .025, y, z), (x + .025, y, z), (x + a * q + .004, y, z + q), (x + a * q - .004, y, z + q))
def frond(m, c, a, L, up=.8):
    """hoja de helecho en arco con foliolos."""
    p = Vector(c); k = 9; d = Vector((math.cos(a), math.sin(a) * .7, 0)); Q = [p + d * (L * i / k) + Vector((0, 0, L * up * (i / k) * (1 - .82 * i / k))) for i in range(k + 1)]; s = Vector((-d.y, d.x, 0)).normalized()
    for i in range(1, k + 1):
        w = L * .24 * math.sin(math.pi * min(1, .18 + .84 * i / k)) + .02; u = (Q[i] - Q[i - 1]) * .55
        for sg in (-1, 1): S.cuad(m, Q[i - 1], Q[i - 1] + u * .9 + s * sg * w * .5 + Vector((0, 0, .02)), Q[i - 1] + u * 1.6 + s * sg * w - Vector((0, 0, w * .25)), Q[i - 1] + u * 1.0 + s * sg * w * .25)
def helecho(x, y, z, L=1., n=11, m=None):
    for i in range(n): frond(m or r.choice(('helecho', 'helecho2')), (x, y, z), 2 * math.pi * (i + r.uniform(-.3, .3)) / n, L * r.uniform(.75, 1.15), r.uniform(.6, 1.15))
def gigante(x, y, R, h=16., m='corteza', mus=True):
    """tronco enorme con raices, estrias y musgo."""
    n = 26; fr = [r.uniform(0, 6.3) for _ in range(4)]; V = []; Z = [-.6, 0, .35, .9, 1.8, 3.2, 5.5, 9, h]; E = [2.1, 1.72, 1.42, 1.18, 1.06, 1., .95, .88, .78]
    for z, e in zip(Z, E):
        for i in range(n): a = 2 * math.pi * i / n; k = 1 + (.05 + .22 * max(0, e - 1)) * math.sin(5 * a + fr[0]) + .035 * math.sin(11 * a + fr[1] + z); V.append((x + R * e * k * math.cos(a) + .04 * z * math.sin(fr[2]), y + R * e * k * math.sin(a), z))
    S.malla(m, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(Z) - 1) for i in range(n)])
    if mus:
        for i in range(int(70 * R)): a = r.uniform(math.pi, 2 * math.pi); z = abs(r.gauss(0, 1.5)); e = 1.72 - .62 * min(1, z / 1.6); follaje(S, r.choice(('musgo', 'musgo2')), (x + R * e * math.cos(a), y + R * e * math.sin(a), z), .16, 7, .07)
def liana(x, y, z0, z1, m='corteza2'): S.tubo(m, [(x + .12 * math.sin(i * 1.3 + x), y, z0 + (z1 - z0) * i / 7) for i in range(8)], .025, 5); [follaje(S, 'hoja2', (x + .12 * math.sin(i * .65 + x), y, z0 + (z1 - z0) * i / 14), .12, 5, .09) for i in range(14)]
if que in ('lejos', 'medio', 'cerca'):
    S.capa = 'f'; S.sol((-.45, -.35, -.75), (1, .92, .70), 3.4, 1.5)
    if que == 'lejos':
        Y0, Y1, W, n = 45, 95, 1000, 40; S.caja('musgo', -90, 90, 30, 120, -2.6, -2.5)
        for i in range(n): x = -58 + 116 * (i + r.uniform(-.3, .3)) / n; y = r.uniform(45, 92); gigante(x, y, r.uniform(.5, 1.25), 30, r.choice(('corteza', 'corteza2')), False)
        for i in range(70): follaje(S, r.choice(('hoja', 'hoja2')), (r.uniform(-55, 55), r.uniform(42, 80), r.uniform(-2, .4)), r.uniform(1., 2.4), 90, .34, 1, .7)
        for i in range(60): follaje(S, r.choice(('hoja', 'hoja2', 'hoja3')), (r.uniform(-58, 58), r.uniform(50, 90), r.uniform(13, 24)), r.uniform(1.6, 3.4), 120, .42, 1, .6)
        S.camara(0, HC, D, U, W, 420, yh=-5); S.rinde('f_lejos', ['f'], px=1.5, n=36)
    if que == 'medio':
        # a 24 m: q = 30/54 = .556; se repite cada 45 m
        Y = 24; P_ = 46.8; T = [(-19, 1.5, 1.35), (-9.5, -1.5, .8), (-3, 2.5, 1.7), (7.5, 0, 1.1), (14, 3, .7), (20.5, -.5, 1.5)]
        S.caja('tierra', -60, 60, Y - 6, Y + 9, -2.4, -.8)
        for i in range(140): x = r.uniform(-30, 30); S.bola(r.choice(('musgo', 'musgo', 'tierra')), (x, Y + r.uniform(-5, 7), -.9), r.uniform(.5, 1.3), 10, 6)
        for x, dy, R in T: gigante(x, Y + dy, R, 26, 'corteza' if R > 1 else 'corteza2')
        for i in range(44): helecho(r.uniform(-27, 27), Y + r.uniform(-6, 2), -.1, r.uniform(1.6, 2.8), 12)
        for i in range(16): roca(S, 'piedra', (r.uniform(-26, 26), Y + r.uniform(-5, 1), -.5), r.uniform(.5, 1.2), 1.3, 1, .8, .35, 1.4, 14, i)
        for x, dy, R in T[::2]: S.viga('corteza', (x, Y + dy, 6.8), (x + 5, Y + dy - 2, 9.4), .22, 8, .09); [follaje(S, r.choice(('hoja', 'hoja2', 'hoja3')), (x + 2 + k * .8, Y + dy - 1, 8 + k * .35 + r.uniform(-.4, .6)), 1.2, 150, .2, 1, .55) for k in range(5)]; [liana(x + 2.2 + k * 1.3, Y + dy - 1.2, 8.4, r.uniform(2.6, 5)) for k in range(2)]
        S.camara(0, HC, D, U, P_ * 30 * 30 / 54, 400, yh=-5); S.rinde('f_medio', ['f'], px=1.7, n=40)
    if que == 'cerca':
        # matorral a 5 m: q = .857
        Y = 5; P_ = 30.; S.caja('tierra', -30, 30, Y - 3, Y + 4, -2, -.5)
        for i in range(60): S.bola(r.choice(('musgo', 'musgo', 'tierra')), (r.uniform(-18, 18), Y + r.uniform(-1, 2), -.6), r.uniform(.3, .75), 10, 6)
        for i in range(34): helecho(r.uniform(-17, 17), Y + r.uniform(-2, 1.), .1, r.uniform(1., 1.9), 13)
        for i in range(9): roca(S, 'piedra', (r.uniform(-16, 16), Y + r.uniform(-1, 1.5), -.1), r.uniform(.35, .8), 1.4, 1, .8, .35, 1.4, 14, i + 20)
        for x in (-11, 3.5): S.viga('corteza2', (x - 1.8, Y + 1, .2), (x + 2.4, Y + .4, 1.3), .34, 12, .26); [follaje(S, 'musgo2', (x - 1.8 + 4.2 * k / 14, Y + .7, .45 + 1.1 * k / 14), .24, 26, .07) for k in range(15)]
        pasto('helecho2', -17, 17, Y - 2, Y + 1, -.1, 900, .45); S.camara(0, HC, D, U, P_ * 30 * 30 / 35, 230, yh=60); S.rinde('f_cerca', ['f'], px=1.9, n=40, recorte=(5, 200))
    sys.exit()
C = {}
def cosa(n, x, w, up, dn, fn): S.capa = n; fn(); C[n] = (x, w, up, dn)
def suelo(x, w=12., dn=3.8, a0=-8, a1=8, sem=0):
    """corte del suelo: pasto y musgo arriba, tierra con raices y piedras abajo."""
    S.caja('tierra', x + a0, x + a1, 0, 3, -5, -.12); S.caja('musgo', x + a0, x + a1, -.05, 3, -.16, 0)
    for i in range(int((a1 - a0) * 9)): q = x + a0 + (i + .5) / 9; S.bola(r.choice(('musgo', 'musgo2')), (q, -.02, -.10 - r.uniform(0, .10)), r.uniform(.07, .16), 8, 5)
    for i in range(int((a1 - a0) * 1.3)): roca(S, 'piedra', (x + r.uniform(a0, a1), .05, -.6 - r.random() ** .7 * 3.), r.uniform(.12, .42), 1.3, .5, .85, .3, 1.4, 12, i + sem)
    for i in range(int((a1 - a0) * .8)): q = x + r.uniform(a0, a1); S.tubo('corteza2', [(q + .12 * math.sin(j * 1.7 + i) + j * r.uniform(-.09, .09), -.03, -.12 - j * .32) for j in range(6)], .045 * r.uniform(.5, 1.3), 5)
    pasto('helecho2', x + a0, x + a1, -.05, .9, -.02, int((a1 - a0) * 55), .20)
def tronco(x, w=6., R=.5):
    """tronco caido que sirve de puente: arriba queda en z 0."""
    S.viga('corteza', (x - w / 2, .2, -R), (x + w / 2, .2, -R), R, 20); [(S.viga('corte', (x + sg * w / 2, .2, -R), (x + sg * (w / 2 + .02), .2, -R), R * .93, 20)) for sg in (-1, 1)]; [follaje(S, r.choice(('musgo', 'musgo2')), (x + r.uniform(-w / 2, w / 2), .1 + r.uniform(-.2, .1), -.06), .17, 16, .06) for _ in range(int(w * 6))]; [S.viga('corteza2', (x + a, .1, -R * .6), (x + a + .2, -.35, -R * .2), .07, 7, .05) for a in (-w * .3, w * .22)]
def piedra(x, h, w, sem):
    """roca con la cara de arriba plana en z = h."""
    for i, (a, b, c) in enumerate(((0, 1., 1.), (-.30, .62, .86), (.32, .58, .80))): roca(S, 'piedra', (x + a * w, .35 + (i > 0) * .1, h * .38 * c), 1., w * .5 * b, .7, h * .66 * c, .16, 1.6, 22, sem + i)
    S.caja('piedra', x - w * .46, x + w * .46, -.3, .9, h - .22, h - .03); [follaje(S, r.choice(('musgo', 'musgo2')), (x + r.uniform(-.46, .46) * w, r.uniform(-.3, .2), h - .04), .16, 16, .06) for _ in range(int(w * 9))]
def hongo(x, h=.95, R=.8, m='hongor'):
    torno(S, 'hongob', x, 0, [(.20, 0), (.15, .2), (.13, h * .75)], 16); torno(S, 'hongob', x, 0, [(R * .94, h * .70), (.13, h * .60)], 24); torno(S, m, x, 0, [(R * .95, h * .68), (R, h * .76), (R * .92, h * .95), (R * .66, h * 1.13), (R * .3, h * 1.24), (.02, h * 1.27)], 28)
    for i in range(16): a, b = r.uniform(math.pi, 2 * math.pi), r.uniform(.15, .85); q = R * b; z = h * (1.27 - .32 * b ** 2.4); S.bola('hongob', (x + q * math.cos(a), q * math.sin(a), z - .02), r.uniform(.05, .11), 10, 6)
    helecho(x - .5, .3, 0, .45, 7); pasto('helecho2', x - .8, x + .8, -.2, .3, 0, 26, .22)
def zarzas(x, w=1.5):
    for k in range(5):
        a = x - w / 2 + w * k / 5; L = w * r.uniform(.45, .7); h = r.uniform(.6, 1.0); P = [(a + L * t, -.1 + .1 * math.sin(k), h * math.sin(math.pi * min(1, t * 1.05)) + .02) for t in [i / 9 for i in range(10)]]; S.tubo('zarza', P, .045, 6)
        for p in P[1:-1]: [S.viga('espina', p, (p[0] + .13 * math.cos(b), p[1] - .04, p[2] + .13 * math.sin(b)), .022, 5, .002) for b in (r.uniform(.4, 1.4), r.uniform(1.7, 2.9))]
    [follaje(S, 'hoja', (x + r.uniform(-w / 2, w / 2), .1, r.uniform(.1, .5)), .16, 6, .09) for _ in range(7)]
def trampa(x):
    """trampa de oso oxidada, abierta."""
    S.caja('fierro', x - .62, x + .62, -.1, .2, 0, .07)
    for sg in (-1, 1):
        S.tubo('oxido', [(x + sg * .06, 0, .06), (x + sg * .30, 0, .13), (x + sg * .52, 0, .34), (x + sg * .60, 0, .58)], .05, 7)
        for i in range(5): t = .25 + .75 * i / 4; p = (x + sg * (.16 + .44 * t), -.03, .08 + .5 * t ** 1.7); S.viga('fierro', p, (p[0] - sg * .17, p[1], p[2] + .17), .045, 6, .003)
    S.viga('fierro', (x, -.1, .10), (x, .15, .10), .13, 12); [aro(S, 'oxido', (x + .72 + i * .13, -.05, .06), .06, .018, 10, 5) for i in range(4)]
def ramita(x):
    """rama con hojas que cuelga del borde de arriba (para el frente)."""
    S.viga('corteza', (x - 4, 0, 0), (x + 1.5, 0, -.9), .16, 8, .06); [follaje(S, r.choice(('hoja', 'hoja2', 'hoja3')), (x - 3.6 + k * .62, r.uniform(-.3, .3), -.15 - k * .12 + r.uniform(-.5, .3)), .72, 60, .20, 1, .7) for k in range(9)]; [liana(x - 2.6 + k * 1.5, 0, -.4, -r.uniform(1.7, 3.0)) for k in range(3)]
cosa('f_suelo', 0, 360, 12, 114, lambda: suelo(0)); cosa('f_suelo2', 22, 180, 12, 114, lambda: suelo(22, a0=-3, a1=3, sem=40)); cosa('f_tronco', 34, 200, 12, 36, lambda: tronco(34)); cosa('f_piedra1', 44, 100, 42, 6, lambda: piedra(44, 1., 2.8, 5)); cosa('f_piedra2', 54, 120, 72, 6, lambda: piedra(54, 2., 3.4, 9)); cosa('f_hongo', 64, 66, 44, 6, lambda: hongo(64)); cosa('f_hongo2', 70, 44, 32, 6, lambda: hongo(70, .62, .5)); cosa('f_zarza', 80, 66, 42, 5, lambda: zarzas(80)); cosa('f_zarza2', 88, 44, 38, 5, lambda: zarzas(88, .95)); cosa('f_trampa', 96, 62, 32, 5, lambda: trampa(96)); cosa('f_rama', 110, 230, 24, 110, lambda: ramita(110)); cosa('f_helecho', 125, 80, 50, 5, lambda: helecho(125, 0, 0, 1.3, 13))
S.sol((-.45, .55, -.70), (1, .92, .72), 3.2, 1.); sel = sys.argv[2:]
for n, (x, w, up, dn) in C.items():
    if sel and n not in sel: continue
    c = (up - dn) / 2; S.camara(x, HC, D, U, w, up + dn, yh=HC * U - c); S.rinde('m_' + n, [n], px=2.4 if w < 170 else 1.9, n=40, luz=.15, recorte=(5, 200))
