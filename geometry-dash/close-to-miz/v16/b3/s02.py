"""s02.py: cosas del malecon (inicio). Cada una se rinde sola, de frente, con la luz de los faroles y la luna."""
from b3 import *; from util import *
D, U, HC = 30., 30, 4.5
S = Esc(11); S.mundo([(-1, (.010, .008, .007)), (0, (.050, .038, .030)), (.3, (.016, .017, .024)), (1, (.006, .008, .014))], 1.6)
C = {}                                                                         # nombre: (x centro, ancho u, arriba u, abajo u)
def cosa(n, x, w, up, dn, fn): S.capa = n; fn(); C[n] = (x, w, up, dn)
S.mat('losa', (.215, .195, .175), .55, tex='concreto', esc=.8, bump=.3); S.mat('sillar', (.125, .112, .100), .8, tex='concreto', esc=.55, bump=.5); S.mat('junta', (.022, .020, .019), .9); S.mat('piso', (.150, .120, .092), .42, tex='madera', esc=.55, bump=.2, k=.6); S.mat('musgo', (.030, .048, .018), .9, tex='ruido', esc=2)
def muro(x, w=10., alto=4.):
    r = S.rnd; S.caja('junta', x - w / 2, x + w / 2, .05, 3.4, -alto, -.12); S.caja('losa', x - 8, x + 8, -.10, .50, -.22, 0)
    for i in range(5): S.caja('piso', x - 8, x + 8, .52 + i * .56, 1.05 + i * .56, -.10, -.012 + r.uniform(-.006, .006))
    z = -.24; j = 0
    while z > -alto:
        h = r.uniform(.50, .62); a = x - w / 2; n = 9 if j % 2 else 8; o = 0. if j % 2 else w / 16; E = [x - w / 2] + [x - w / 2 + o + i * w / n + r.uniform(-.12, .12) * (0 < i < n) for i in range(1 if o == 0 else 0, n)] + [x + w / 2]
        for a, b in zip(E, E[1:]):
            if b - a > .1: cajab(S, 'sillar', a + .015, b - .015, r.uniform(-.05, .0), .3, z - h + .03, z, .035)
        if j == 0: [S.caja('losa', q, q + .012, -.105, .5, -.225, .002) for q in ()]
        z -= h; j += 1
    musgo(S, 'musgo', x - w / 2 + .3, x + w / 2 - .3, -.02, -alto, -.7, 11)
cosa('muro', 0, 300, 24, 126, lambda: muro(0)); cosa('baranda', 20, 300, 48, 8, lambda: baranda(S, 15, 25, 2.9)); cosa('farol', 40, 110, 168, 10, lambda: farol(S, 40, 2.2, 0, 5.2, 900)); cosa('banca', 60, 80, 44, 8, lambda: banca(S, 60, 1.8)); cosa('maceta', 80, 70, 52, 8, lambda: maceta(S, 80, 1.2))
S.mat('tronco', (.075, .055, .040), .85, tex='ruido', esc=3, bump=.4); S.mat('hoja', (.055, .095, .028), .55); S.mat('hoja2', (.095, .13, .035), .55); S.mat('hoja3', (.13, .13, .04), .55)
cosa('arbol', 100, 190, 205, 8, lambda: (arbol(S, 100, 2.3, 0, 5.6, copa=.95, n=330, hs=['hoja2', 'hoja3']), S.caja('losa', 99.3, 100.7, 1.6, 3.0, 0, .06)))
cosa('cono', 120, 30, 32, 5, lambda: cono(S, 120)); cosa('valla', 130, 60, 44, 6, lambda: valla(S, 130, 0, 1.6)); cosa('varilla3', 140, 72, 36, 6, lambda: varillas(S, 140, 3)); cosa('varilla2', 150, 50, 36, 6, lambda: varillas(S, 150, 2)); cosa('tambo', 160, 34, 32, 5, lambda: tambo(S, 160))
cosa('cajon1', 170, 38, 34, 5, lambda: cajon(S, 169.5, 170.5, 0, 1)); cosa('cajon2', 180, 68, 64, 5, lambda: cajon(S, 179, 181, 0, 2)); cosa('jersey', 190, 128, 36, 5, lambda: jersey(S, 188, 192)); cosa('tubos', 200, 158, 66, 5, lambda: tarima(S, 197.5, 202.5, 0, 2))
def hoyo(x):
    S.mat('fierro2', (.13, .125, .12), .45, .8, tex='metal', esc=2., k=.7); S.mat('negro_', (.004, .004, .005), 1.); S.caja('losa', x - 3.0, x - 1.6, -.10, 3.2, -.22, 0); S.caja('losa', x + 1.6, x + 3.0, -.10, 3.2, -.22, 0); aro(S, 'fierro2', (x, 1.6, .03), 1.45, .10, 40, 8, 'z'); aro(S, 'fierro2', (x, 1.6, -.03), 1.62, .10, 40, 8, 'z')
def tapa(x):
    """tapa de alcantarilla recargada: de fierro, con relieve."""
    S.mat('fierro2', (.13, .125, .12), .45, .8, tex='metal', esc=2., k=.7); R = 1.0; S.viga('fierro2', (x, .0, R), (x, .10, R), R, 44); aro(S, 'fierro2', (x, -.01, R), R * .95, .045, 44, 6); aro(S, 'fierro2', (x, -.01, R), R * .62, .03, 36, 6); aro(S, 'fierro2', (x, -.01, R), R * .30, .03, 24, 6)
    for i in range(12): a = 2 * math.pi * i / 12; S.viga('fierro2', (x + .33 * math.cos(a), -.01, R + .33 * math.sin(a)), (x + .59 * math.cos(a), -.01, R + .59 * math.sin(a)), .025, 5)
    for i in range(24): a = 2 * math.pi * (i + .5) / 24; S.caja('fierro2', x + .78 * math.cos(a) - .04, x + .78 * math.cos(a) + .04, -.03, .02, R + .78 * math.sin(a) - .04, R + .78 * math.sin(a) + .04)
cosa('tapa', 230, 72, 66, 6, lambda: tapa(230))
# ---- luz: farol calido de arriba a la izquierda, luna fria de atras a la derecha
for n, (x, w, up, dn) in C.items():
    if n in ('farol',): continue
    S.foco((x - 3.2, -3.2, 6.5), (x, .5, .6), (1, .72, .42), 1500, 75, .7); S.foco((x + 5, -1.5, 7.5), (x, .5, 1.), (1, .80, .58), 520, 70, .7)
S.sol((-.5, .35, -.75), (.72, .80, 1), .55, 2.)
que = sys.argv[1:]
for n, (x, w, up, dn) in C.items():
    if que and n not in que: continue
    c = (up - dn) / 2; S.camara(x, HC, D, U, w, up + dn, yh=HC * U - c); S.rinde('m_' + n, [n], px=2.4, n=40, luz=1.3, recorte=(5, 200))
