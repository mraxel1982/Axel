"""s04.py: cosas de la cloaca."""
from b3 import *; from util import *
D, U, HC = 30., 30, 3.3; S = Esc(31); r = S.rnd; S.mundo([(-1, (.010, .013, .008)), (0, (.034, .040, .024)), (1, (.014, .016, .012))], 1.4); C = {}
def cosa(n, x, w, up, dn, fn): S.capa = n; fn(); C[n] = (x, w, up, dn)
S.mat('piedra', (.16, .15, .135), .5, tex='concreto', esc=.6, bump=.4); S.mat('ladri2', (.135, .080, .052), .60, tex='ladrillo', esc=.95, bump=.8); S.mat('tierra', (.105, .066, .040), .95, tex='concreto', esc=.5, bump=.9, k=.8); S.mat('musgo', (.035, .060, .015), .8, tex='ruido', esc=2); S.mat('negro_', (.004, .005, .004), 1.); S.mat('fierro2', (.13, .125, .12), .45, .8, tex='metal', esc=2., k=.7)
S.mat('acidos', (.05, .16, .01), .08, tex='agua', bump=.5, esc=1.6, e=(.30, 1, .05), ef=.13)
def piso(x, w=12.):
    S.caja('piedra', x - 9, x + 9, -.12, 3, -.28, 0); a = x - w / 2; n = 9
    for j in range(5):
        o = 0 if j % 2 else w / n / 2; E = [x - w / 2] + [x - w / 2 + o + i * w / n for i in range(1 if o == 0 else 0, n)] + [x + w / 2]
        for p, q in zip(E, E[1:]): q - p > .1 and cajab(S, 'piedra', p + .012, q - .012, r.uniform(-.06, 0), .4, -.30 - (j + 1) * .62 + .02, -.30 - j * .62, .04)
    S.caja('negro_', x - w / 2, x + w / 2, .05, .5, -3.6, -.28); musgo(S, 'musgo', x - w / 2 + .5, x + w / 2 - .5, -.03, -2.6, -.4, 14, .13)
def poza(x, w):
    """hueco en el andador, lleno de acido que brilla."""
    S.cuad('acidos', (x - w / 2 - .02, .1, -.42), (x + w / 2 + .02, .1, -.42), (x + w / 2 + .02, 4, -.42), (x - w / 2 - .02, 4, -.42)); S.prisma('acidos', [(x - w / 2, -3.4), (x + w / 2, -3.4), (x + w / 2, -.42), (x - w / 2, -.42)], .1, .2)
    for sg in (-1, 1): a = x + sg * w / 2; [cajab(S, 'piedra', min(a, a + sg * .5), max(a, a + sg * .5), -.14, 3, -.30 - (j + 1) * .62 + .02, (0 if j == 0 else -.30 - j * .62), .04) for j in range(5)]
def techo(x, w=15.2):
    S.caja('tierra', x - 9, x + 9, .3, 1, 5.7, 9.6); n = 42; [cajab(S, 'ladri2', x - w / 2 + i * w / n + .012, x - w / 2 + (i + 1) * w / n - .012, -.15, 3, 5.5, 5.5 + .5, .03) for i in range(n)]; [roca(S, 'piedra', (r.uniform(x - w / 2 + .3, x + w / 2 - .3), .28, r.uniform(6.2, 9.4)), r.uniform(.08, .3), 1, .5, .8, .35, 1.4, 9, i) for i in range(46)]
    for i in range(9): a = x + r.uniform(-w / 2 + 1, w / 2 - 1); P = [(a, .15, 9.6)]; [P.append((P[-1][0] + r.uniform(-.3, .3), .1, P[-1][2] - r.uniform(.3, .6))) for _ in range(r.randrange(3, 6))]; S.mat('raiz', (.07, .045, .03), .9); S.tubo('raiz', P, .03, 5)
cosa('c_piso', 0, 360, 24, 90, lambda: piso(0)); cosa('c_poza3', 30, 120, 6, 90, lambda: poza(30, 3.)); cosa('c_techo', 60, 456, 276, -160, lambda: techo(60))
cosa('c_tubo', 80, 160, 66, 4, lambda: tubazo(S, 77.5, 82.5, 0, 2)); cosa('c_tubo1', 90, 100, 36, 4, lambda: tubazo(S, 88.5, 91.5, 0, 1)); cosa('c_tambo', 100, 32, 38, 4, lambda: tambot(S, 100)); cosa('c_reja3', 110, 72, 34, 4, lambda: reja(S, 110, 3)); cosa('c_reja2', 120, 50, 34, 4, lambda: reja(S, 120, 2)); cosa('c_cuelga', 130, 72, 172, -132, lambda: colgantes(S, 130, 3, 5.5))
for n, (x, w, up, dn) in C.items():
    z = 5. if n in ('c_techo', 'c_cuelga') else 0
    if w >= 300: S.area((x, -4.5, 5. + z * .55), (x, 0, z - .5), (1, .74, .44), 520, 22, 1.5); S.area((x, -3.5, -2. + z * .9), (x, 0, z - .5), (.66, 1, .42), 90, 22, 1.); continue
    S.foco((x - 3, -3.5, 4.8 + z * .3), (x, .5, .4 + z), (1, .70, .40), 1300, 80, .7); S.foco((x + 4, -2, 3. + z * .5), (x, .5, .6 + z), (.72, 1, .50), 620, 80, .7); z or S.punto((x, -.6, -1.2), (.45, 1, .15), 25, .3)
    if 'reja' in n: S.foco((x, -4, .6), (x, 0, .5), (1, .86, .66), 700, 70, .7)
que = sys.argv[1:]
for n, (x, w, up, dn) in C.items():
    if que and n not in que: continue
    c = (up - dn) / 2; S.camara(x, HC, D, U, w, up + dn, yh=HC * U - c); S.rinde('m_' + n, [n], px=2.4 if w < 300 else 2.0, n=40, luz=1.2, recorte=(5, 200))
