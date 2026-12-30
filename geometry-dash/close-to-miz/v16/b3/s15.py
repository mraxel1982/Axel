"""s15.py [nombres]: el final. Bahia de noche: ciudad y cerro con casas del otro lado del agua, muelle de pesca de madera, bote y cosas del puerto. f_*: planos y piezas. El piso queda en z=0."""
from b3 import *; from util import *
que = sys.argv[1:]; D, U, HC = 30., 30, 3.2; S = Esc(151); r = S.rnd; M = S.mat; AG = -2.6
S.mundo([(-1, (.004, .004, .006)), (-.03, (.070, .046, .034)), (.03, (.062, .044, .038)), (.12, (.028, .024, .032)), (.35, (.010, .011, .018)), (1, (.004, .004, .009))], 1.)
S.sol((-.55, .60, -.42), (.90, .88, .92), 1.7, 1.6)
M('tabla', (.30, .195, .115), .52, tex='madera', esc=1.0, bump=.45, k=.6); M('tabla2', (.40, .275, .17), .55, tex='madera', esc=1.3, bump=.4, k=.5); M('vieja', (.235, .195, .16), .62, tex='madera', esc=1.6, bump=.55, k=.6); M('poste', (.17, .115, .075), .6, tex='corteza', esc=1.2, bump=.8, k=.7); M('musgo', (.045, .070, .028), .9, tex='ruido', esc=4., bump=.8)
M('forja', (.035, .037, .040), .4, .8, tex='metal', esc=2.); M('oxido', (.30, .115, .045), .8, .2, tex='ruido', esc=3., k=.8, bump=.4); M('acero', (.40, .39, .38), .32, .85, tex='metal', esc=1.4); M('cuerda', (.46, .35, .21), .9, tex='ruido', esc=9., bump=.8, k=.5); M('rojo', (.46, .045, .032), .45, coat=.3); M('blanco', (.66, .63, .58), .5); M('oscuro', (.022, .020, .020), .6); M('goma', (.020, .020, .021), .8); M('red', (.10, .16, .11), .9); M('latón', (.52, .34, .10), .35, .85)
M('erizo', (.050, .018, .040), .35, coat=.5); M('erizo2', (.13, .035, .085), .4); M('coral', (.52, .14, .085), .6, tex='ruido', esc=6., k=.6, bump=.6); M('percebe', (.50, .46, .40), .85, tex='ruido', esc=8., k=.5, bump=.8)
for n, c in (('gris', (.060, .058, .064)), ('cafe', (.085, .058, .045)), ('claro', (.105, .094, .086)), ('oscur', (.034, .034, .042)), ('teja', (.13, .050, .032))): M(n, c, .75, tex='concreto', esc=.12)
M('vidrio', (.012, .016, .022), .12, .2); M('apagada', (.010, .012, .017), .15); M('cerro', (.018, .022, .014), .95, tex='ruido', esc=.05, k=.8); M('copa', (.022, .032, .014), .9, tex='ruido', esc=.6)
W = [S.emi('v%d' % i, c, f, False) for i, (c, f) in enumerate([((1, .50, .16), .60), ((1, .62, .28), 1.0), ((1, .76, .48), .85), ((.62, .80, 1), .45), ((1, .42, .10), .35)])]; VS = [(W[0], 4), (W[1], 5), (W[2], 3), (W[3], 1.), (W[4], 3), ('apagada', 0)]
S.emi('piloto', (1, .06, .04), 14, False); S.emi('calle', (1, .58, .22), 3.8, False); S.emi('foco', (1, .70, .36), 7., False); S.emi('neonr', (1, .10, .16), 4., False); S.emi('neonv', (.16, 1, .50), 2.4, False); S.emi('neona', (1, .70, .10), 3.4, False); S.emi('bombilla', (1, .62, .28), 3.4); S.emi('vela', (1, .54, .18), 7.)
todo = not que; T = lambda n: todo or n in que
# ------------------------------------------------------------------ del otro lado del agua
def ciudad():
    S.capa = 'f_ciudad'; S.caja('oscur', -900, 900, 400, 900, AG - 1, 1.)
    def fila(y, alt, dens, p, x0, x1, pico):
        x = x0
        while x < x1:
            w, d = r.uniform(15, 30), r.uniform(14, 24); c = sum(a * math.exp(-((x - m) / s) ** 2) for m, s, a in pico); h = r.uniform(*alt) * (.45 + c); tp = r.choices((0, 1, 2), (5, 3, 2))[0]; m = r.choice(('gris', 'cafe', 'claro', 'oscur')) if tp < 2 else 'vidrio'; X, Y = x + w / 2, y + r.uniform(0, 26)
            z = S.edificio(X, Y, w, d, h, m, VS, p * r.uniform(.5, 1.5), pv=r.uniform(2.9, 4), hv=r.uniform(3.3, 4), borde='gris', tipo=tp)
            if h > 58 and r.random() < .8:
                w2, d2, h2 = w * .64, d * .64, h * r.uniform(.10, .24); S.edificio(X, Y + d * .17, w2, d2, h2, m, VS, p, z0=z, borde='claro', tipo=tp, base=1.5); S.viga('gris', (X, Y + d / 2, z + h2), (X, Y + d / 2, z + h2 + 14), 1., 6, .15); S.bola('piloto', (X, Y + d / 2, z + h2 + 14), .55, 6, 4)
            else: S.azotea(X, Y, w, d, z, 'gris', 'piloto')
            x += w + (r.uniform(0, 4) if r.random() < dens else r.uniform(6, 22))
    fila(620, (40, 96), .8, .18, -470, 520, [(-210, 90, .95), (120, 70, .55), (330, 80, .8)]); fila(500, (22, 60), .75, .24, -470, 520, [(-240, 80, .8), (60, 60, .5), (340, 90, .7)])
    # cerro con casas a la derecha y restaurantes a la orilla
    n = 40; cer = lambda x: 64 * math.exp(-((x - 175) / 95) ** 2) + 30 * math.exp(-((x - 60) / 60) ** 2); V = []; F = []
    for j in range(9):
        for i in range(n + 1): x = -60 + i * 10.5; V.append((x, 430 + j * 22, 1 + cer(x) * math.sin(min(1, j / 7) * math.pi / 2) + r.uniform(-.8, .8)))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(8) for i in range(n)]; S.malla('cerro', V, F)
    for _ in range(170):
        x, j = r.uniform(-40, 330), r.uniform(.3, 6.8); y = 430 + j * 22; z = 1 + cer(x) * math.sin(min(1, j / 7) * math.pi / 2)
        if z < 4: continue
        w, h = r.uniform(5, 9), r.uniform(3.4, 6.5); m = r.choice(('claro', 'cafe', 'gris')); S.caja(m, x, x + w, y - 6, y, z - 3, z + h); S.prisma('teja', [(x - .6, z + h), (x + w + .6, z + h), (x + w / 2, z + h + 2.2)], y - 6.6, y)
        [S.cuad(r.choices([v for v, _ in VS[:-1]], [q for _, q in VS[:-1]])[0] if r.random() < .58 else 'apagada', (x + a * w, y - 6.05, z + .8), (x + (a + .2) * w, y - 6.05, z + .8), (x + (a + .2) * w, y - 6.05, z + 2.4), (x + a * w, y - 6.05, z + 2.4)) for a in (.12, .42, .70)]
    for _ in range(70): x, j = r.uniform(-40, 330), r.uniform(0, 7.4); y = 430 + j * 22; z = 1 + cer(x) * math.sin(min(1, j / 7) * math.pi / 2); [S.bola('copa', (x + r.uniform(-2, 2), y, z + 1.6 + r.uniform(0, 2)), r.uniform(1.6, 3.2), 7, 5) for _ in range(3)]
    for i in range(60): x = -470 + i * 16.; S.viga('gris', (x, 401, 1), (x, 401, 7), .12, 4); S.bola('calle', (x, 400.6, 7.2), .52, 6, 4); i % 2 or S.punto((x, 398, 7), (1, .62, .30), 420, .5)
    for x, w, c in ((-330, 34, 'neona'), (-120, 40, 'neonr'), (-66, 26, 'neonv'), (30, 44, 'neona'), (112, 30, 'neonr'), (240, 40, 'neona')):      # malecon: locales encendidos
        S.caja('cafe', x, x + w, 408, 424, 1, 9); [S.cuad(r.choice(W[:3]), (x + 1 + i * 4.2, 407.9, 2), (x + 4 + i * 4.2, 407.9, 2), (x + 4 + i * 4.2, 407.9, 6), (x + 1 + i * 4.2, 407.9, 6)) for i in range(int(w / 4.2))]; S.caja(c, x + 2, x + w - 2, 407.6, 407.9, 7.4, 8.1); S.caja('teja', x - 1, x + w + 1, 404, 425, 9, 9.7)
    for i in range(30): x = -460 + i * 32 + r.uniform(-9, 9); S.viga('poste', (x, 405, 1), (x + 1.2, 405, 9), .28, 5); [S.cuad('copa', (x + 1.2, 405, 9), (x + 1.2 + 4.6 * math.cos(a), 405, 9 + 2.4 * math.sin(a) + 1.), (x + 1.2 + 6 * math.cos(a), 405, 8.0 + 2.6 * math.sin(a) - .6), (x + 1.2 + 3.4 * math.cos(a), 405, 8.6 + 1.6 * math.sin(a))) for a in np.arange(0, 6.28, .7)]
def faro(x=0.):
    S.capa = 'f_faro'; y = 300.
    roca(S, 'gris', (x, y, AG), 17, 1.5, 1, .34, .4, .3, 20, 4); torno(S, 'blanco', x, y, [(4.2, 1), (3.0, 22), (3.6, 22.4), (3.6, 23.2), (0.1, 23.2)], 24); [torno(S, 'rojo', x, y, [(4.24 - a * .0571 + .03, a), (4.24 - (a + 3.4) * .0571 + .03, a + 3.4)], 24) for a in (4.5, 11.5, 18.2)]; torno(S, 'foco', x, y, [(1.7, 23.2), (1.7, 26.2)], 16); torno(S, 'forja', x, y, [(3.6, 23.2), (3.6, 23.6)], 20); [S.viga('forja', (x + 3.5 * math.cos(a), y + 3.5 * math.sin(a), 23.4), (x + 3.5 * math.cos(a), y + 3.5 * math.sin(a), 25), .07, 4) for a in np.arange(0, 6.28, .4)]
    aro(S, 'forja', (x, y, 25), 3.5, .08, 24, 4, 'z'); torno(S, 'rojo', x, y, [(2.5, 26.2), (1.5, 28), (.2, 29), (.12, 31)], 18); S.caja('blanco', x + 6, x + 15, y - 4, y + 4, 0, 5); S.prisma('teja', [(x + 5, 5), (x + 16, 5), (x + 10.5, 8)], y - 5, y + 5); [S.cuad(W[1], (x + a, y - 4.05, 1.6), (x + a + 1.6, y - 4.05, 1.6), (x + a + 1.6, y - 4.05, 3.6), (x + a, y - 4.05, 3.6)) for a in (7.4, 11.4)]; S.punto((x - 12, y - 16, 12), (1, .74, .48), 9000, 1.)
# ------------------------------------------------------------------ muelle de pesca donde se estacionan (a 47 m)
YM = 17.
def muelle():
    S.capa = 'f_muelle'; y0, y1 = YM, YM + 7.5; Z = .0
    for i in range(236): x = -23.6 + i * .2; S.caja(r.choice(('tabla', 'tabla', 'tabla2', 'vieja')), x + .008, x + .192, y0 - r.uniform(0, .05), y1, Z - .09 + r.uniform(-.006, .006), Z + r.uniform(-.006, .010))
    S.caja('vieja', -23.8, 23.8, y0 + .02, y0 + .30, Z - .46, Z - .10); S.caja('vieja', -23.8, 23.8, y0 + 3, y0 + 3.3, Z - .46, Z - .10)
    for i in range(17):
        x = -23.2 + i * 2.9
        for y in (y0 + .15, y0 + 3.4, y1 - .2): S.viga('poste', (x + .05, y, AG - 1.5), (x, y, Z + (.05 if y != y0 + .15 else -.05)), .19, 10); S.viga('musgo', (x + .05, y, AG - .1), (x + .045, y, AG + .55 + r.uniform(0, .2)), .205, 10)
        S.viga('vieja', (x, y0 + .0, AG + .7), (x + 2.9, y0 + .0, Z - .5), .07, 5); S.viga('forja', (x, y0 - .06, Z - .28), (x, y0 + .1, Z - .28), .05, 6)
    for i in range(17):                                                       # barandal de atras, con tirantes de cuerda
        x = -23.2 + i * 2.9; S.caja('tabla2', x - .07, x + .07, y1 - .2, y1 - .06, Z, Z + 1.12); S.bola('latón', (x, y1 - .13, Z + 1.16), .07, 8, 6)
        for z, c in ((1.02, .10), (.62, .10)):
            P = [(x + j * .29, y1 - .13, Z + z - c * (1 - (2 * j / 10 - 1) ** 2)) for j in range(11)]; S.tubo('cuerda', P, .028, 6)
    for x in (-15.6, -5.2, 5.2, 15.6):                                         # farolas de madera y guirnaldas de focos
        S.viga('poste', (x, y1 - .35, Z), (x, y1 - .35, Z + 4.7), .085, 8); S.viga('poste', (x - .02, y1 - .35, Z + 4.25), (x + .95, y1 - .35, Z + 4.45), .05, 6); S.viga('forja', (x + .8, y1 - .35, Z + 4.4), (x + .8, y1 - .35, Z + 4.12), .015, 4); torno(S, 'forja', x + .8, y1 - .35, [(.05, Z + 4.14), (.24, Z + 3.98), (.25, Z + 3.94)], 14); torno(S, 'bombilla', x + .8, y1 - .35, [(.12, Z + 3.97), (.13, Z + 3.88), (.04, Z + 3.78)], 10); S.punto((x + .8, y1 - .7, Z + 3.7), (1, .68, .36), 330, .15)
    def guir(a, b, za, zb, c, n):
        P = [(a + (b - a) * i / n, y1 - .5, za + (zb - za) * i / n - c * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]; S.tubo('oscuro', P, .014, 4)
        for p in P[1:-1]: S.viga('forja', p, (p[0], p[1], p[2] - .09), .025, 5); S.bola('foco', (p[0], p[1], p[2] - .15), .062, 8, 6)
        for p in P[2:-1:4]: S.punto((p[0], p[1] - .3, p[2] - .3), (1, .66, .34), 60, .1)
    for a, b in ((-26, -15.6), (-15.6, -5.2), (-5.2, 5.2), (5.2, 15.6), (15.6, 26)): guir(a, b, Z + 4.6, Z + 4.6, 1.05, 17)
    # cosas de pesca
    x = 20.4; cajon(S, x, x + 1.0, Z, Z + .72, .8); cajon(S, x + .1, x + .85, Z + .72, Z + 1.3, .7)
    for o in S.lotes.values(): pass
    banca(S, 0, y1 - .7, Z, 2.2)
    for x in (-21.6, 21.6): aro(S, 'blanco', (x - .0, y1 - .32, Z + .86), .30, .075, 26, 8); [aro(S, 'rojo', (x, y1 - .325, Z + .86), .30, .079, 6, 8, 'y', a, a + .55) for a in (0, 1.57, 3.14, 4.71)]
    for x, t in ((-3.4, -.5), (-2.9, -.38), (3.2, .5)): S.viga('tabla2', (x, y1 - .3, Z + .4), (x + t * 2.4, y1 + 2.2, Z + 3.4), .022, 5, .008); S.viga('forja', (x + t * .25, y1 - .1, Z + .75), (x + t * .32, y1 - .1, Z + .84), .06, 8)
    for x in (-4.0, 3.9): torno(S, 'acero', x, y1 - .9, [(.15, Z), (.20, Z + .36), (.21, Z + .37), (.19, Z + .37), (.14, Z + .05)], 18)
    S.area((-6, YM - 12, 7), (0, YM + 3, 0), (1, .74, .50), 1500, 12, 4); S.area((0, YM - 9, -1.5), (0, YM, -1.2), (.70, .74, .92), 260, 40, 2)
# ------------------------------------------------------------------ primer plano: tablas del camino
def piso(x, w=6.4):
    """modulo de 6.4 m del muelle por donde va el cubo: tablas vistas de canto, viga, pilotes con musgo y cuerda."""
    n = 32
    for i in range(n): a = x - w / 2 + i * w / n; e = r.uniform(-.012, .012); S.caja(r.choice(('tabla', 'tabla', 'tabla2', 'vieja')), a + .008, a + w / n - .008, -.62 + r.uniform(-.05, .04), 1.6, -.13 + e, 0); S.bola('forja', (a + w / n / 2, -.60, -.065), .018, 6, 4)
    S.caja('vieja', x - w / 2, x + w / 2, -.44, -.22, -.52, -.14); S.caja('tabla', x - w / 2, x + w / 2, -.30, -.10, -.86, -.56)
    for a in (-1.6, 1.6):
        S.viga('poste', (x + a, -.30, -5), (x + a, -.30, -.12), .24, 14); S.viga('musgo', (x + a, -.30, -5), (x + a, -.30, -2.0), .255, 14); [S.bola('percebe', (x + a + .23 * math.sin(t), -.30 - .23 * math.cos(t), z), r.uniform(.022, .05), 6, 4) for t, z in ((r.uniform(-1.4, 1.4), r.uniform(-2.7, -1.6)) for _ in range(46))]
        [aro(S, 'cuerda', (x + a, -.30, -.98 - j * .052), .262, .030, 18, 6, 'z') for j in range(4)]; S.viga('vieja', (x + a, -.36, -2.5), (x + a + 1.5, -.36, -.75), .07, 6); S.viga('vieja', (x + a, -.36, -2.5), (x + a - 1.5, -.36, -.75), .07, 6)
        S.bola('acero', (x + a, -.47, -.34), .05, 8, 6); S.bola('acero', (x + a, -.47, -.72), .045, 8, 6)
    for j in range(2): a = x - w / 2 + j * w / 2; P = [(a + i * w / 24, -.52, -.62 - .34 * (1 - (2 * i / 12 - 1) ** 2)) for i in range(13)]; S.tubo('cuerda', P, .032, 6)
def bita(x):
    """bolardo de hierro con la cuerda enrollada."""
    torno(S, 'forja', x, 0, [(.34, 0), (.34, .07), (.20, .12), (.17, .22), (.17, .60), (.27, .72), (.30, .82), (.24, .93), (.02, .96)], 24); [aro(S, 'cuerda', (x, 0, .20 + j * .068), .205, .036, 22, 6, 'z') for j in range(5)]; S.tubo('cuerda', [(x + .2, -.06, .22), (x + .5, -.1, .08), (x + .8, -.12, .04), (x + 1.1, -.1, .04)], .036, 6)
def astillas(x):
    """tablas rotas con clavos parados: lo que mata."""
    for a, h, t, m in ((-.62, .55, -.18, 'vieja'), (-.40, .86, -.08, 'tabla2'), (-.16, .66, .05, 'tabla'), (.10, .98, -.02, 'tabla2'), (.34, .70, .10, 'vieja'), (.58, .84, .16, 'tabla')): S.prisma(m, [(x + a - .10, -.05), (x + a + .10, -.05), (x + a + t + .085, h * .62), (x + a + t + .03, h * .80), (x + a + t + .015, h), (x + a + t - .03, h * .74), (x + a + t - .085, h * .56)], -.06 + r.uniform(-.1, .1), .02)
    for a, t in ((-.5, -.10), (-.05, .06), (.24, -.05), (.48, .12)): S.viga('acero', (x + a, -.16, 0), (x + a + t, -.18, .42), .020, 5, .004)
def erizos(x, n=5):
    for i in range(n):
        a, R = x - .62 + i * 1.24 / (n - 1), r.uniform(.15, .21); c = Vector((a, -.05 + r.uniform(-.1, .1), R * .8)); S.bola('erizo', c, R * .72, 12, 8)
        for _ in range(110): u = Vector((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(.4, .8)))).normalized(); S.viga(r.choice(('erizo', 'erizo2')), c + u * R * .6, c + u * R * r.uniform(1.7, 2.5), .014, 4, .002)
def trampa(x, w=1.0, h=.62, z=0.):
    """nasa de langosta: arcos de madera y red."""
    for a in (-1, 0, 1): P = [(x + a * w * .46, -.5 + .5 * math.cos(t) * .9, z + h * math.sin(t)) for t in np.linspace(0, math.pi, 12)]; S.tubo('tabla2', P, .026, 6)
    for t in np.linspace(.12, math.pi - .12, 11): S.caja('tabla', x - w / 2, x + w / 2, -.5 + .45 * math.cos(t) - .02, -.5 + .45 * math.cos(t) + .02, z + h * math.sin(t) - .02, z + h * math.sin(t) + .02)
    for i in range(12): a = x - w * .46 + i * w * .92 / 11; S.tubo('red', [(a, -.5 + .43 * math.cos(t), z + h * .96 * math.sin(t)) for t in np.linspace(0, math.pi, 9)], .007, 3)
    S.caja('tabla2', x - w / 2, x + w / 2, -.98, -.02, z, z + .05); S.bola('neona', (x + .1, -.5, z + .16), .001, 4, 3)
def nasas(x): trampa(x, 1.96, .98)
def caja_p(x): cajon(S, x - 1.0, x + 1.0, 0, 1.0, 1.0); S.tubo('cuerda', [(x - 1.0, -.14, .72), (x - .5, -.16, .60), (x, -.16, .57), (x + .5, -.16, .60), (x + 1.0, -.14, .72)], .03, 6); [S.viga('acero', (x + a, -.20, 1.0), (x + a, -.20, 1.03), .03, 6) for a in (-.8, .8)]
def cajas2(x): cajon(S, x - 1.0, x, 0, 1.0, 1.0); cajon(S, x, x + 1.0, 0, 1.0, 1.0, 'tabla2'); cajon(S, x - 1.0, x, 1.0, 2.0, 1.0, 'tabla2'); cajon(S, x, x + 1.0, 1.0, 2.0, 1.0)
def barril(x):
    for z0 in (0,): torno(S, 'tabla', x, 0, [(.36, 0), (.42, .22), (.45, .5), (.42, .78), (.36, 1.0), (.33, 1.0), (.33, .95), (.02, .95)], 22); [torno(S, 'forja', x, 0, [(R + .012, z), (R + .014, z + .07)], 22) for R, z in ((.385, .08), (.438, .34), (.438, .60), (.385, .86))]
def gancho(x):
    """gancho de grua colgado de una cadena: baja del techo."""
    [aro(S, 'acero', (x, 0, 4.6 - j * .17), .075, .020, 12, 5, 'y' if j % 2 else 'x') for j in range(20)]; S.bola('oxido', (x, 0, 1.16), .16, 12, 8, 1, .7, 1.2); P = [(x, 0, 1.02), (x + .05, 0, .86), (x + .24, 0, .70), (x + .27, 0, .46), (x + .12, 0, .26), (x - .10, 0, .24), (x - .24, 0, .38), (x - .25, 0, .52)]
    [S.viga('acero', a, b, w, 8, w2) for (a, b), w, w2 in zip(zip(P, P[1:]), (.05, .06, .075, .08, .075, .06, .045), (.06, .075, .08, .075, .06, .045, .006))]
def bote(x):
    """botecito de madera con linterna, donde se queda el cubo viendo a los dos."""
    L_, n = 2.1, 22; co = lambda t: (t * L_ + .10 * t ** 3, .16 * t ** 2 + .22 * abs(t) ** 6)
    for j in range(6):
        P0 = [(x + co(t)[0] * (1 - .035 * (5 - j)), -.55 * (1 - t ** 4) * (1 - .10 * (5 - j)), -.62 + j * .13 + co(t)[1]) for t in np.linspace(-1, 1, n)]; P1 = [(x + co(t)[0] * (1 - .035 * (4.4 - j)), -.55 * (1 - t ** 4) * (1 - .10 * (4.2 - j)) - .02, -.62 + (j + 1) * .13 + .012 + co(t)[1]) for t in np.linspace(-1, 1, n)]
        S.malla(('rojo', 'rojo', 'blanco', 'tabla2', 'tabla2', 'tabla')[j], P0 + P1, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
    S.tubo('tabla2', [(x + co(t)[0] * 1.01, -.57 * (1 - t ** 4), .175 + co(t)[1]) for t in np.linspace(-1, 1, n)], .035, 6); S.tubo('vieja', [(x + co(t)[0] * .98, .5 * (1 - t ** 4), .175 + co(t)[1]) for t in np.linspace(-1, 1, n)], .035, 6); S.caja('tabla', x - 1.9, x + 1.9, -.45, .45, -.05, -.0)
    S.viga('tabla2', (x + 1.75, .1, .1), (x + 1.75, .1, 1.35), .035, 7); S.viga('forja', (x + 1.75, .1, 1.32), (x + 1.45, .0, 1.36), .016, 5); torno(S, 'forja', x + 1.45, 0, [(.015, 1.34), (.10, 1.24), (.11, 1.22)], 12); torno(S, 'vela', x + 1.45, 0, [(.075, 1.22), (.085, 1.10), (.075, .98)], 12); torno(S, 'forja', x + 1.45, 0, [(.10, .98), (.10, .94), (.02, .93)], 12); [S.viga('forja', (x + 1.45 + a, -.05, .96), (x + 1.45 + a, -.05, 1.23), .010, 4) for a in (-.09, .0, .09)]; S.punto((x + 1.42, -.35, 1.05), (1, .62, .28), 46, .06)
    S.viga('tabla2', (x - .4, -.62, .20), (x - 2.5, -.9, -.58), .024, 6); S.cuad('tabla2', (x - 2.45, -.9, -.50), (x - 2.95, -.94, -.72), (x - 3.0, -.94, -.84), (x - 2.42, -.9, -.64))
def velero(x):
    """velero amarrado, con luces."""
    y = 60.; P = [(-5, 1.1), (5.6, 1.5), (4.4, -.6), (-4.2, -.6)]; S.prisma('blanco', [(x + a, AG + 1.0 + b) for a, b in P], y - 1.3, y + 1.3); S.prisma('rojo', [(x - 4.86, AG + 1.0 + .62), (x + 5.2, AG + 1.0 + .92), (x + 5.08, AG + 1.0 + .70), (x - 4.80, AG + 1.0 + .42)], y - 1.34, y - 1.3); S.prisma('claro', [(x - 2.6, AG + 2.1), (x + 1.8, AG + 2.3), (x + 1.2, AG + 3.2), (x - 2.2, AG + 3.2)], y - .9, y + .9); [S.cuad(W[1], (x + a, y - .93, AG + 2.45), (x + a + .7, y - .93, AG + 2.45), (x + a + .7, y - .93, AG + 2.95), (x + a, y - .93, AG + 2.95)) for a in (-1.9, -.9, .1)]
    S.viga('acero', (x + .6, y, AG + 2.6), (x + .6, y, AG + 13.6), .09, 6); S.viga('acero', (x + .6, y, AG + 3.9), (x - 4.4, y, AG + 3.7), .07, 6); S.viga('blanco', (x + .5, y, AG + 4.1), (x - 4.2, y, AG + 3.9), .20, 8); [S.viga('forja', (x + .6, y, AG + 13.5), (x + a, y, AG + 2.2), .018, 3) for a in (-4.9, 5.5)]; S.bola('foco', (x + .6, y, AG + 13.7), .14, 6, 4)
C = {}
def cosa(n, x, w, up, dn, fn, px, n_=44, **k): C[n] = (x, w, up, dn, fn, px, n_, k)
cosa('f_piso', 0, 192, 6, 120, piso, 2.4); cosa('f_bita', 40, 78, 34, 4, bita, 3.); cosa('f_astillas', 80, 56, 34, 4, astillas, 3.2); cosa('f_erizos', 120, 62, 24, 3, erizos, 3.2); cosa('f_nasas', 160, 68, 34, 3, nasas, 3.); cosa('f_caja', 200, 66, 36, 3, caja_p, 3.); cosa('f_cajas2', 240, 66, 64, 3, cajas2, 2.8); cosa('f_barril', 280, 32, 34, 3, barril, 3.); cosa('f_gancho', 320, 28, 140, -4, gancho, 3.); cosa('f_bote', 360, 200, 52, 30, bote, 2.6)
for n, (x, w, up, dn, fn, px, n_, k) in C.items():
    if T(n): S.capa = n; fn(x); g = w > 100; S.area((x - 5, -9, 5), (x, 0, .4), (1, .74, .48), 420 if g else 300, 6 if g else 4, 4); S.area((x + 6, -5, 4), (x, 0, .6), (.66, .70, .90), 170 if g else 130, 4, 4); S.area((x, -6, -4), (x, 0, -2), (.70, .72, .84), 60 if g else 10, 6, 3)
for n, (x, w, up, dn, fn, px, n_, k) in C.items():
    if T(n): c = (up - dn) / 2; S.camara(x, HC, D, U, w, up + dn, yh=HC * U - c); S.rinde(n, [n], px=px, n=n_, luz=.35, recorte=(5, 200))
if T('f_muelle'): muelle(); f = 47 / 30.; S.camara(0, HC + .0, D, U * f, 960, 330, yh=0); S.rinde('f_muelle', ['f_muelle'], px=2.1, n=44, luz=.55, recorte=(20, 300))
if T('f_velero'): S.capa = 'f_velero'; velero(700); S.camara(700, HC, D, U * 3, 420, 560, yh=-150); S.rinde('f_velero', ['f_velero'], px=1.0, n=36, luz=1.2, recorte=(20, 300))
if T('f_faro'): faro(1500); S.camara(1500, HC, D, U * 4, 420, 440, yh=-170); S.rinde('f_faro', ['f_faro'], px=1.4, n=36, luz=1.1, recorte=(100, 1000))
if T('f_ciudad'): ciudad(); S.camara(0, HC, D, U, 1240, 320, yh=-120); S.rinde('f_ciudad', ['f_ciudad'], px=1.6, n=32, luz=1.3, recorte=(100, 3000))
