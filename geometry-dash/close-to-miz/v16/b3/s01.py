"""inicio: rio de noche con puente colgante y ciudad. D = 30 m, u = 30, camara a 4.5 m del piso; el agua esta 2.2 m mas abajo."""
from b3 import *
S = Esc(5); r = S.rnd; D, U, HC = 30., 30, 4.5; AG = -2.2
que = sys.argv[1:] or ['todo']
S.mundo([(-1, (.004, .004, .006)), (-.03, (.060, .040, .028)), (.03, (.050, .036, .030)), (.12, (.022, .020, .026)), (.35, (.008, .010, .017)), (1, (.003, .004, .008))], 1.)
BU, ES = float(os.environ.get('BU', .42)), float(os.environ.get('ES', .55)); S.mat('agua', (.004, .007, .008), .06, tex='agua', bump=BU, esc=ES, ior=1.33)
for n, c in (('gris', (.060, .058, .064)), ('cafe', (.085, .058, .045)), ('claro', (.10, .092, .085)), ('oscuro', (.034, .034, .042))): S.mat(n, c, .75, tex='concreto', esc=.12)
S.mat('vidrio', (.012, .016, .022), .12, .2); S.mat('apagada', (.010, .012, .017), .15)
W = [S.emi('v%d' % i, c, f, False) for i, (c, f) in enumerate([((1, .50, .16), .55), ((1, .62, .28), .95), ((1, .76, .48), .8), ((.62, .80, 1), .5), ((1, .42, .10), .30)])]
VS = [(W[0], 4), (W[1], 5), (W[2], 3), (W[3], 1.2), (W[4], 3), ('apagada', 0)]
S.emi('rojo', (1, .06, .04), 14, False); S.emi('foco', (1, .66, .30), 9, False); S.emi('calle', (1, .58, .22), 3.5, False)
# ---------------- ciudad: tres filas
def fila(capa, y, alt, dens, p, ancho):
    S.capa = capa; x = -ancho
    while x < ancho:
        w, d = r.uniform(20, 36), r.uniform(18, 30); c = math.exp(-((x + 60) / 190) ** 2) + .8 * math.exp(-((x - 250) / 90) ** 2); h = r.uniform(*alt) * (.55 + .95 * c); tp = r.choices((0, 1, 2), (5, 3, 2))[0]; m = r.choice(('gris', 'cafe', 'claro', 'oscuro')) if tp < 2 else 'vidrio'
        X, Y = x + w / 2, y + r.uniform(0, 26); z = S.edificio(X, Y, w, d, h, m, VS, p * r.uniform(.5, 1.5), pv=r.uniform(2.9, 4), hv=r.uniform(3.3, 4), borde='gris', tipo=tp)
        if h > 62 and r.random() < .75:                                       # remates escalonados
            w2, d2, h2 = w * .66, d * .66, h * r.uniform(.10, .22); S.edificio(X, Y + d * .17, w2, d2, h2, m, VS, p, z0=z, borde='claro', tipo=tp, base=1.5)
            if r.random() < .6: S.viga('gris', (X, Y + d / 2, z + h2), (X, Y + d / 2, z + h2 + 16), 1.2, 6, .15); S.bola('rojo', (X, Y + d / 2, z + h2 + 16), .55, 6, 4)
            else: S.azotea(X, Y + d * .17, w2, d2, z + h2, 'gris', 'rojo')
        else: S.azotea(X, Y, w, d, z, 'gris', 'rojo')
        x += w + (r.uniform(0, 5) if r.random() < dens else r.uniform(8, 26))
fila('c3', 900, (45, 120), .8, .17, 760); fila('c2', 700, (34, 92), .75, .22, 620); fila('c1', 560, (14, 46), .6, .27, 480)
S.capa = 'c1'; S.caja('oscuro', -700, 700, 548, 990, AG - 1, .6)               # muelle de enfrente, con sus faroles
for i in range(56): x = -480 + i * 17.4; S.viga('gris', (x, 549, .6), (x, 549, 6.6), .12, 4); S.bola('calle', (x, 548.6, 6.8), .55, 6, 4); i % 2 or S.punto((x, 546, 6.6), (1, .62, .30), 420, .5)
for i in range(26): x = -470 + i * 37 + r.uniform(-9, 9); R = r.uniform(3, 5.4); S.mat('copa', (.020, .030, .014), .9, tex='ruido', esc=.6); [S.bola('copa', (x + r.uniform(-3, 3), 552 + r.uniform(-1, 2), 4 + r.uniform(0, 4)), R * r.uniform(.5, .8), 8, 6) for _ in range(4)]
# ---------------- puente
S.capa = 'p'; S.mat('acero', (.12, .085, .070), .5, .2, tex='metal', esc=.12); S.mat('piedra', (.13, .115, .10), .8, tex='ladrillo', esc=.25)
Y, A2 = 262., 10.; TX, HT, ZT = 98., 60., 15.
def ct(a, b, i, n):
    q = i / n
    if abs(a) == TX and abs(b) == TX: return HT - 1 - (HT - ZT - 5) * (1 - (2 * q - 1) ** 2)
    return (HT - 1) * (1 - q) ** 1.9 + (ZT + 1) * (1 - (1 - q) ** 1.9)
for X in (-TX, TX):
    for yy in (Y, Y + A2):
        for sg in (-1, 1): S.caja('acero', X + sg * 3 - .95, X + sg * 3 + .95, yy - .9, yy + .9, AG, HT)
        for z in (ZT + 9, ZT + 21, ZT + 33, HT - 2): S.caja('acero', X - 3.6, X + 3.6, yy - .8, yy + .8, z - .9, z + .9)
        for z in (ZT + 9, ZT + 21, ZT + 33): S.viga('acero', (X - 2.6, yy, z), (X + 2.6, yy, z + 11), .32, 4); S.viga('acero', (X + 2.6, yy, z), (X - 2.6, yy, z + 11), .32, 4)
    S.caja('piedra', X - 7, X + 7, Y - 3.5, Y + A2 + 3.5, AG - 1, 2.4); S.caja('acero', X - 4.3, X + 4.3, Y - 1.2, Y + A2 + 1.2, HT - .6, HT + 1.2); [S.bola('rojo', (X + q, Y, HT + 2), .5, 6, 4) for q in (-3, 3)]
    S.foco((X - 9, Y - 12, 3), (X, Y, 34), (1, .74, .46), 30000, 50); S.foco((X + 9, Y - 12, ZT + 4), (X, Y, HT), (1, .74, .46), 15000, 50)
for yy in (Y, Y + A2):
    for a, b in ((-TX, TX), (-TX, -TX - 170), (TX, TX + 170)):
        n = 30 if a * b < 0 and abs(b) == TX else 26; P = [(a + (b - a) * i / n, yy, ct(a, b, i, n)) for i in range(n + 1)]; S.tubo('acero', P, .34, 5)
        for i, p in enumerate(P):
            S.viga('acero', (p[0], yy, ZT), (p[0], yy, p[2]), .10, 4)
            if yy == Y and i % 2 == 0: S.bola('foco', (p[0], yy - .5, p[2] + .5), .30, 6, 4)
S.caja('acero', -280, 280, Y - .8, Y + A2 + .8, ZT - 1.1, ZT + .5); S.caja('acero', -280, 280, Y - 1.1, Y - .8, ZT - 3.9, ZT - 3.4)
for i in range(140): x = -280 + i * 4; S.viga('acero', (x, Y - 1, ZT - 3.6), (x + 2, Y - 1, ZT - .9), .17, 4); S.viga('acero', (x + 2, Y - 1, ZT - .9), (x + 4, Y - 1, ZT - 3.6), .17, 4)
for i in range(32): x = -272 + i * 17.5; S.viga('acero', (x, Y - .6, ZT), (x, Y - .6, ZT + 6), .12, 4); S.bola('calle', (x, Y - .8, ZT + 6.2), .34, 6, 4); S.punto((x, Y - 1.4, ZT + 5.6), (1, .66, .34), 520, .3)
S.capa = 'agua'; S.cuad('agua', (-1500, 20, AG), (1500, 20, AG), (1500, 2200, AG), (-1500, 2200, AG))
S.sol((.75, .62, -.35), (.88, .84, .88), 1.5, 2.); S.sol((-.8, .35, -.2), (1, .62, .36), .55, 6.)
cam = lambda w, x=0.: S.camara(x, HC, D, U, w, 432, yh=5.)
T = lambda n: 'todo' in que or n in que
if 'mira' in que: cam(1040); S.rinde(os.environ.get('NOM', 's01_mira'), None, px=1.2, n=16, trans=False, luz=1.3)
E = 1.3
if T('c3'): cam(1300); S.rinde('s01_c3', ['c3'], px=1.6, n=32, luz=E)
if T('c2'): cam(1330); S.rinde('s01_c2', ['c2'], px=1.6, n=32, luz=E)
if T('c1'): cam(1360); S.rinde('s01_c1', ['c1'], px=1.6, n=32, luz=E)
if T('p'): cam(1640); S.rinde('s01_p', ['p'], px=1.6, n=40, luz=E)
if T('ra'): cam(1360); S.rinde('s01_ra', ['agua'], px=1.6, n=40, luz=E, brillo=('c1', 'c2', 'c3'), trans=False)
if T('rp'):
    cam(1640); S.rinde('s01_rp', ['agua'], px=1.6, n=40, luz=E, brillo=('p',), mundo=(0, 0, 0), trans=False)
    S.rinde('s01_rm', ['agua'], px=1.6, n=24, luz=0, brillo=('p',), mundo=(1, 1, 1), negro=('p',), trans=False); S.rinde('s01_rw', ['agua'], px=1.6, n=16, luz=0, brillo=(), mundo=(1, 1, 1), trans=False)
