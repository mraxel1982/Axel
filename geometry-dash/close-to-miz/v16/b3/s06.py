"""s06.py [fondo|sala|cosas ...]: el aeropuerto por dentro, de dia: ventanal, avion estacionado, sala de espera."""
from b3 import *; from util import *
que = sys.argv[1] if len(sys.argv) > 1 else 'sala'; D, U = 30., 30; HC = 130 / 30.
S = Esc(51); r = S.rnd; S.mundo([(-1, (.30, .29, .27)), (0, (.80, .82, .84)), (.4, (.70, .78, .88)), (1, (.50, .60, .74))], .85)
S.mat('piso_', (.46, .44, .41), .10, tex='concreto', esc=.5, k=.12, coat=.6); S.mat('muro_', (.66, .65, .62), .6, tex='concreto', esc=.3, k=.08); S.mat('acero', (.55, .56, .57), .28, .95, tex='metal', esc=.8, k=.15); S.mat('aceroo', (.16, .165, .17), .35, .9); S.mat('negro', (.022, .022, .024), .45); S.mat('goma', (.035, .035, .037), .8); S.mat('madera_', (.42, .25, .12), .4, tex='madera', esc=1.1); S.mat('blanco', (.78, .78, .76), .35); S.mat('amar', (.88, .52, .03), .45); S.mat('rojo', (.60, .05, .035), .4); S.mat('azulm', (.05, .12, .22), .5); S.mat('verdem', (.06, .20, .12), .5); S.mat('vid', (.75, .84, .86), .03, 0, trans=.96, ior=1.02, alpha=.25); S.emi('luzt', (1, .96, .88), 4.); S.emi('pant', (.10, .30, .55), 1.1); S.emi('pant2', (.95, .60, .10), 1.6); S.emi('verdel', (.10, 1, .30), 3.); S.emi('rojol', (1, .08, .05), 3.)
def avion(x, y, z, k=1., m='blanco', sg=1):
    """avion de pasajeros de lado (fuselaje de 30 m)."""
    P = lambda a: x + sg * a * k; n = 28; F = [(-15.6, .25, .9), (-15, .55, .75), (-12, 1.25, .35), (-8, 1.9, 0), (-5, 2., 0), (10, 2., 0), (12, 1.9, -.05), (13.6, 1.5, -.22), (14.8, .95, -.42), (15.5, .35, -.62), (15.65, .02, -.68)]
    V = [(P(a), y + R * k * math.cos(2 * math.pi * i / n), z + (R * math.sin(2 * math.pi * i / n) + c) * k) for a, R, c in F for i in range(n)]; S.malla(m, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(F) - 1) for i in range(n)])
    for i in range(34): a = -9.5 + i * .60; S.caja('negro', P(a) - .11 * k, P(a) + .11 * k, y - 2.02 * k, y - 1.86 * k, z + .32 * k, z + .66 * k)
    for a in (-10.4, 11.3): S.caja('aceroo', P(a) - .42 * k, P(a) + .42 * k, y - 1.95 * k, y - 1.60 * k, z - .5 * k, z + 1.2 * k)
    S.prisma('negro', [(P(13.3), z + .45 * k), (P(14.35), z + .18 * k), (P(13.9), z + .60 * k), (P(13.2), z + .92 * k)], y - 1.35 * k, y + 1.35 * k)
    S.prisma('rojo', [(P(-15.4), z + 1.1 * k), (P(-12.4), z + 1.5 * k), (P(-14.6), z + 6.0 * k), (P(-16.2), z + 6.0 * k)], y - .16 * k, y + .16 * k); S.prisma('blanco', [(P(-15.2), z + 2.0 * k), (P(-13.2), z + 2.3 * k), (P(-13.7), z + 3.3 * k), (P(-15.5), z + 3.1 * k)], y - .18 * k, y + .18 * k)
    for s2 in (-1, 1): S.malla('acero', [(P(3), y + s2 * 1.6 * k, z - 1.1 * k), (P(-2.4), y + s2 * 1.6 * k, z - 1.1 * k), (P(-6.4), y + s2 * 13 * k, z + .3 * k), (P(-4.8), y + s2 * 13 * k, z + .3 * k), (P(3), y + s2 * 1.6 * k, z - .7 * k), (P(-2.4), y + s2 * 1.6 * k, z - .9 * k), (P(-6.4), y + s2 * 13 * k, z + .38 * k), (P(-4.8), y + s2 * 13 * k, z + .38 * k)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7)]); torno_x(S, 'blanco', P(1.6), y + s2 * 4.6 * k, z - 1.75 * k, .82 * k, 2.9 * k, sg); S.malla('acero', [(P(-14), y + s2 * .4 * k, z + .9 * k), (P(-16), y + s2 * .4 * k, z + .9 * k), (P(-17), y + s2 * 4.6 * k, z + 1.1 * k), (P(-16), y + s2 * 4.6 * k, z + 1.1 * k)], [(0, 1, 2, 3)])
    for a in (-1.6, 11.8): S.viga('aceroo', (P(a), y - 1., z - 1.6 * k), (P(a), y - 1., z - 2.7 * k), .10 * k, 6); [S.viga('goma', (P(a + q), y - 1.4, z - 2.75 * k), (P(a + q), y - .7, z - 2.75 * k), .42 * k, 14) for q in ((-.5, .5) if a < 0 else (0,))]
def torno_x(S, m, x, y, z, R, l, sg):
    P = [(1.45, .82), (1.5, .95), (1.3, 1.), (.2, 1.), (-.8, .82), (-1.45, .55)]; n = 20; V = [(x + sg * a * l / 2.9, y + R * b * math.cos(2 * math.pi * i / n), z + R * b * math.sin(2 * math.pi * i / n)) for a, b in P for i in range(n)]; S.malla(m, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)]); S.viga('negro', (x + sg * 1.35 * l / 2.9, y, z), (x + sg * 1.40 * l / 2.9, y, z), R * .82, 18)
if que == 'fondo':
    # plataforma con aviones detras del ventanal: a 60 m (q = 1/3)
    S.sol((.5, .8, -.62), (1, .94, .84), 3.6, .8); S.capa = 'f'; S.mat('pista', (.26, .255, .25), .7, tex='concreto', esc=.12, k=.3); S.caja('pista', -160, 160, 34, 400, -.6, -.5); [S.caja('amar', -160, 160, a, a + .5, -.5, -.49) for a in (44, 90)]
    avion(-23, 60, 2.7, 1.05); avion(22, 60, 2.7, 1.05, sg=-1)       # enteros: nada cruza la orilla, que es donde se repite la imagen
    for x in (-2.5,): S.caja('blanco', x - 1, x + 6, 56, 59, .3, 2.4); S.caja('amar', x + 4, x + 6, 55.9, 59, .3, 1.4); [S.viga('goma', (x + a, 55.8, 0), (x + a, 56.2, 0), .5, 12) for a in (0, 5)]
    S.mat('torre', (.60, .59, .56), .6); S.caja('torre', 0, 5, 150, 155, 0, 21); S.prisma('torre', [(-2, 21), (7, 21), (9, 27), (-4, 27)], 148, 157); S.caja('negro', -3.6, 8.6, 147.8, 157.2, 23, 26)
    for i in range(16): a = -170 + i * 22 + r.uniform(-5, 5); S.caja('torre', a, a + r.uniform(12, 20), 260, 280, 0, r.uniform(6, 14))
    S.camara(0, HC, D, U, 900, 330, yh=-5); S.rinde('a_fondo', ['f'], px=1.8, n=40, luz=.1); sys.exit()
if que == 'sala':
    # ventanal, columnas, techo de madera, mostradores y sillas del fondo: a 9 m (q = 30/39 = .77). Se repite cada 24 m
    S.capa = 's'; S.sol((-.35, -.8, -.75), (1, .95, .86), 3.0, .8); Y = 9.; [S.area((x, 2, 9.2), (x, 6, 0), (1, .96, .90), 420, 8, 2) for x in range(-36, 37, 12)]
    S.caja('piso_', -60, 60, -2, Y + 2, -.4, -.3); S.caja('muro_', -60, 60, Y, Y + .4, -.3, .55); S.caja('blanco', -60, 60, Y - .1, Y + .5, .55, .68)
    for i in range(-12, 13):
        x = i * 3.; S.caja('blanco' if i % 4 else 'muro_', x - (.08 if i % 4 else .42), x + (.08 if i % 4 else .42), Y - .1 - (0 if i % 4 else .5), Y + .3, -.3, 8.6)
        S.caja('madera_', x - 1.42, x + 1.42, -2, Y + 1, 8.55, 8.75); S.caja('luzt', x - .9, x + .9, 5.4, 5.7, 8.50, 8.56) if i % 2 else None
    [S.caja('blanco', -60, 60, Y - .06, Y + .2, h - .06, h + .06) for h in (3.4, 6.0)]
    for i in range(-2, 3):
        x = i * 12. + 4.5
        for j in range(4): a = x + j * .72; S.caja('aceroo', a - .30, a + .30, Y - 2.2, Y - 1.6, .10, .17); S.prismax('aceroo', [(Y - 1.62, .17), (Y - 1.54, .17), (Y - 1.42, .85), (Y - 1.50, .85)], a - .30, a + .30)
        S.viga('acero', (x - .4, Y - 1.9, .04), (x + 2.6, Y - 1.9, .04), .05, 6); [S.viga('acero', (x + q, Y - 1.9, -.3), (x + q, Y - 1.9, .04), .04, 6) for q in (0, 2.2)]
        x = i * 12. - 3.4; torno(S, 'blanco', x, Y - 1.4, [(.42, -.3), (.55, .35), (.50, .35)]); [S.cuad('hojap', (x, Y - 1.4, .3), (x + .5 * math.cos(q) * .5 - .09, Y - 1.4 + .3 * math.sin(q), 1.1), (x + math.cos(q) * .95, Y - 1.4 + .6 * math.sin(q), 1.45 + .3 * math.sin(q * 3)), (x + .5 * math.cos(q) * .5 + .09, Y - 1.4 + .3 * math.sin(q), 1.0)) for q in [k * .52 for k in range(12)]] if S.mat('hojap', (.05, .13, .04), .5) else 0
        x = i * 12.; S.caja('negro', x - 1.7, x + 1.7, Y - 1.2, Y - 1.05, 5.0, 6.1); S.caja('pant', x - 1.6, x + 1.6, Y - 1.22, Y - 1.2, 5.08, 6.02); [S.caja('pant2' if k % 3 == 0 else 'blanco', x - 1.5, x - 1.5 + r.uniform(1.0, 1.6), Y - 1.24, Y - 1.22, 5.85 - k * .15, 5.91 - k * .15) for k in range(5)]; [S.caja('blanco', x + .75, x + .75 + r.uniform(.3, .7), Y - 1.24, Y - 1.22, 5.85 - k * .15, 5.91 - k * .15) for k in range(5)]; [S.viga('acero', (x + q, Y - 1.1, 6.1), (x + q, Y - 1.1, 8.6), .03, 5) for q in (-1.2, 1.2)]
    S.camara(0, HC, D, U, 36 * 30 * 30 / 39., 330, yh=-5); S.rinde('a_sala', ['s'], px=1.9, n=40, luz=.1); sys.exit()
C = {}
def cosa(n, x, w, up, dn, fn): S.capa = n; fn(); C[n] = (x, w, up, dn)
def piso(x, w=12.):
    S.mat('losaa', (.50, .48, .45), .08, tex='concreto', esc=.6, k=.14, coat=.8); S.caja('acero', x - 8, x + 8, -.10, .02, -.16, 0); S.caja('losaa', x - 8, x + 8, .02, 4, -.16, 0); [S.caja('aceroo', x - w / 2 + i * w / 8 - .01, x - w / 2 + i * w / 8 + .01, .02, 4, -.1, .003) for i in range(9)]; S.caja('muro_', x - 8, x + 8, 0, .4, -4, -.16)
    for i in range(6): a = x - w / 2 + (i + .5) * w / 6; S.caja('blanco', a - .94, a + .94, -.04, .1, -1.9, -.28); S.caja('acero', a - .94, a + .94, -.05, .1, -2.1, -1.95); S.caja('luzt', a - .7, a + .7, -.05, 0, -.24, -.20)
def sillas(x, n, alto=1.):
    """banca metalica de aeropuerto: asientos perforados que sirven de bloque."""
    w = n * .75
    for i in range(n):
        a = x - w / 2 + (i + .5) * .75; S.prismax('acero', [(-.42, .90), (-.36, .98), (.10, .93), (.16, .88), (.10, .84), (-.36, .88)], a - .34, a + .34); S.prismax('acero', [(.12, .92), (.20, .92), (.36, 1.62), (.28, 1.64)], a - .34, a + .34)
        [S.bola('negro', (a - .24 + (k % 6) * .096, -.39 + (k // 6) * .10, .982 - (k // 6) * .01), .018, 5, 4) for k in range(24)]; [S.bola('negro', (a - .24 + (k % 6) * .096, .135 + (k // 6) * .035, 1.02 + (k // 6) * .15), .022, 5, 4) for k in range(24)]
    for i in range(n + 1): a = x - w / 2 + i * .75; S.tubo('acero', [(a, -.34, .92), (a, -.34, 1.22), (a, .16, 1.22)], .022, 6); S.caja('negro', a - .035, a + .035, -.36, .14, 1.21, 1.25)
    S.caja('aceroo', x - w / 2 + .1, x + w / 2 - .1, -.16, -.02, .74, .84); [(S.prisma('acero', [(x + q - .05, .74), (x + q + .05, .74), (x + q + .05, .06), (x + q - .05, .06)], -.14, -.04), S.caja('acero', x + q - .05, x + q + .05, -.48, .30, 0, .07)) for q in (-w / 2 + .5, w / 2 - .5)]
def maleta(x, z=0., w=.7, h=1., m='rojo', y=0., rot=0):
    cajab(S, m, x - w / 2, x + w / 2, y - .18, y + .22, z + .08, z + h, .07); [S.caja('negro', x - w / 2 + .10 + i * (w - .2) / 4 - .012, x - w / 2 + .10 + i * (w - .2) / 4 + .012, y - .20, y - .17, z + .16, z + h - .10) for i in range(5)]; [S.viga('goma', (x + q, y - .1, z + .05), (x + q, y + .02, z + .05), .05, 10) for q in (-w / 2 + .1, w / 2 - .1)]; S.tubo('acero', [(x - .13, y + .05, z + h), (x - .13, y + .05, z + h + .22), (x + .13, y + .05, z + h + .22), (x + .13, y + .05, z + h)], .015, 5); S.caja('blanco', x + w * .12, x + w * .32, y - .205, y - .19, z + h * .55, z + h * .75)
def pila(x): maleta(x - .62, 0, .72, .98, 'azulm'); maleta(x + .10, 0, .66, .84, 'rojo', -.1); maleta(x + .78, 0, .62, .92, 'verdem')
def mojado(x):
    """letrero amarillo de piso mojado, picudo."""
    S.mat('raya', (.05, .04, .02), .5); [S.prisma('amar', [(x - .30, 0), (x + .30, 0), (x + .10, 1.0), (x - .10, 1.0)], -.16 + s_ * .02, -.12 + s_ * .02) for s_ in (0,)]; S.prisma('amar', [(x - .30, 0), (x + .30, 0), (x + .10, 1.0), (x - .10, 1.0)], .14, .18); S.prisma('raya', [(x - .13, .28), (x + .13, .28), (x, .62)], -.175, -.16); S.prisma('amar', [(x - .075, .33), (x + .075, .33), (x, .53)], -.18, -.175); S.caja('raya', x - .16, x + .16, -.17, -.16, .14, .20)
def banda(x, w=5.):
    """banda de equipaje."""
    S.caja('acero', x - w / 2, x + w / 2, -.25, .9, .12, .92); S.caja('goma', x - w / 2 + .02, x + w / 2 - .02, -.20, .86, .92, 1.0); S.caja('acero', x - w / 2, x + w / 2, -.30, -.24, .86, .99); [S.caja('aceroo', x - w / 2 + (i + .5) * w / 6 - .33, x - w / 2 + (i + .5) * w / 6 + .33, -.265, -.25, .22, .78) for i in range(6)]; [S.bola('rojol' if i in (0, 5) else 'aceroo', (x - w / 2 + .15 + i * (w - .3) / 5, -.31, .925), .03, 6, 5) for i in range(6)]
def carrito(x):
    """diablito volteado con fierros picudos."""
    S.tubo('acero', [(x - .8, 0, .15), (x + .7, 0, .15), (x + .95, 0, .95)], .035, 7); S.tubo('acero', [(x - .8, -.3, .15), (x + .7, -.3, .15), (x + .95, -.3, .95)], .035, 7); [S.viga('acero', (x - .7 + i * .28, -.3, .15), (x - .7 + i * .28, 0, .15), .02, 5) for i in range(6)]; [S.viga('goma', (x + q, -.34, .09), (x + q, -.24, .09), .10, 14) for q in (-.6, .55)]
def arco(x):
    """escaner de metales: arco con luces (rojas; las verdes se prenden en el juego)."""
    [(cajab(S, 'blanco', x + sg * 1.35 - .30, x + sg * 1.35 + .30, -.35, .45, 0, 3.6, .05), S.caja('aceroo', x + sg * 1.35 - .18, x + sg * 1.35 + .18, -.365, -.34, .3, 3.3), S.caja('goma', x + sg * 1.35 - .36, x + sg * 1.35 + .36, -.42, .5, 0, .12)) for sg in (-1, 1)]; cajab(S, 'blanco', x - 1.65, x + 1.65, -.38, .48, 3.5, 4.15, .05); S.caja('negro', x - .95, x + .95, -.40, -.37, 3.62, 4.02)
def poste(x): torno(S, 'aceroo', x, 0, [(.20, 0), (.20, .04), (.04, .08), (.035, .9), (.06, .92), (.06, 1.0)], 16)
cosa('a_piso', 0, 360, 10, 60, lambda: piso(0)); cosa('a_sillas4', 20, 100, 54, 5, lambda: sillas(20, 4)); cosa('a_sillas6', 30, 144, 54, 5, lambda: sillas(30, 6)); cosa('a_pila', 40, 70, 40, 5, lambda: pila(40)); cosa('a_maleta', 50, 32, 42, 5, lambda: maleta(50, 0, .74, 1.0, 'azulm')); cosa('a_mojado', 60, 26, 36, 5, lambda: mojado(60)); cosa('a_banda', 70, 160, 36, 5, lambda: banda(70)); cosa('a_carrito', 80, 64, 36, 5, lambda: carrito(80)); cosa('a_arco', 90, 112, 132, 5, lambda: arco(90)); cosa('a_poste', 100, 20, 36, 5, lambda: poste(100))
sel = sys.argv[2:]
for n, (x, w, up, dn) in C.items():
    S.area((x - 3, -5, 7), (x, 0, .5), (1, .96, .90), 700, 5, 3); S.area((x + 4, -4, 3), (x, 0, .5), (.80, .88, 1), 220, 3, 3)
for n, (x, w, up, dn) in C.items():
    if sel and n not in sel: continue
    c = (up - dn) / 2; S.camara(x, HC, D, U, w, up + dn, yh=HC * U - c); S.rinde('m_' + n, [n], px=2.6 if w < 170 else 2.0, n=40, luz=-.1, recorte=(5, 200))
