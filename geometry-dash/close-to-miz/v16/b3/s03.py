"""s03.py: corte de la calle con zanja y alcantarilla abierta, y la cloaca. u = 30 por metro."""
from b3 import *; from util import *
D, U = 30., 30; S = Esc(21); r = S.rnd; que = sys.argv[1:]; T = lambda n: not que or n in que
S.mundo([(-1, (.010, .012, .008)), (0, (.030, .034, .024)), (1, (.012, .013, .012))], .9)
S.mat('losa', (.215, .195, .175), .55, tex='concreto', esc=.8, bump=.3); S.mat('asfalto', (.045, .044, .046), .55, tex='concreto', esc=1.1, bump=.3); S.mat('tierra', (.105, .066, .040), .95, tex='concreto', esc=.5, bump=.9, k=.8); S.mat('tierra2', (.062, .042, .030), .95, tex='concreto', esc=.7, bump=.9, k=.8); S.mat('ladri', (.20, .085, .050), .78, tex='ladrillo', esc=1.15, bump=.8); S.mat('ladri2', (.135, .080, .052), .60, tex='ladrillo', esc=.95, bump=.8); S.mat('fierro2', (.13, .125, .12), .45, .8, tex='metal', esc=2., k=.7); S.mat('oxido', (.30, .115, .045), .7, .5, tex='metal', esc=1.5, k=.8); S.mat('tabla', (.30, .185, .095), .72, tex='madera', esc=1.1, bump=.25); S.mat('piedra', (.16, .15, .135), .5, tex='concreto', esc=.6, bump=.4); S.mat('negro_', (.004, .005, .004), 1.); S.mat('musgo', (.035, .060, .015), .8, tex='ruido', esc=2); S.mat('agua', (.030, .075, .012), .06, tex='agua', bump=.5, esc=1.2, ior=1.33, e=(.10, .34, .03), ef=.10); S.emi('foco', (1, .60, .22), 3.6); S.mat('concreto', (.36, .345, .32), .82, tex='concreto', esc=.9, bump=.35)
def piedras(x0, x1, z0, z1, y, n):
    for i in range(n): roca(S, 'piedra', (r.uniform(x0, x1), y, r.uniform(z0, z1)), r.uniform(.06, .22), 1, .5, .8, .35, 1.4, 9, i)
def losa_(a, b, d=3.2): S.caja('losa', a, b, -.10, .45, -.22, 0); S.caja('asfalto', a, b, .46, d, -.2, -.012)
if T('corte'):
    S.capa = 'corte'; H = 3.5; Z0, Z1, H0, H1 = .5, 11.0, 12.24, 15.58
    losa_(-3, Z0); losa_(Z1, H0); losa_(H1, 22)
    S.caja('tierra', -3, Z0, .02, 3, -H, -.22); S.caja('tierra', Z1, H0 - .34, .02, 3, -H, -.22); S.caja('tierra', H1 + .34, 22, .02, 3, -H, -.22); S.caja('tierra2', Z0, Z1, 2.6, 3, -H, 0.2); S.caja('tierra', Z0 - .1, Z1 + .1, .02, 2.8, -H, -3.0)
    piedras(-1, .3, -3.3, -.5, .03, 14); piedras(Z1 + .1, H0 - .5, -3.3, -.5, .03, 10); piedras(H1 + .6, 19, -3.3, -.5, .03, 40); piedras(Z0, Z1, -2.9, -.3, 2.6, 50)
    for i in range(7): x = Z0 + .5 + i * 1.6; S.caja('tabla', x, x + .28, 2.35, 2.55, -3.0, .25)
    for z in (-.6, -1.9): S.caja('tabla', Z0, Z1, 2.2, 2.35, z, z + .26)
    S.viga('oxido', (Z0 - .2, 1.7, -2.35), (Z1 + .2, 1.7, -2.35), .42, 20); [S.viga('oxido', (x, 1.7, -2.35), (x + .16, 1.7, -2.35), .52, 20) for x in (2.2, 5.6, 9.)]
    for a, b in ((H0 - .34, H0), (H1, H1 + .34)): S.caja('ladri', a, b, -.02, 3, -H, -.22)
    S.caja('ladri', H0, H1, 2.3, 2.6, -H, -.05); [S.tubo('fierro2', [(13.5, 2.25, z), (13.5, 2.0, z), (14.1, 2.0, z), (14.1, 2.25, z)], .035, 6) for z in (-.5, -1.1, -1.7, -2.3, -2.9)]
    S.caja('fierro2', H0 - .16, H0 + .05, -.14, 2.6, -.10, .05); S.caja('fierro2', H1 - .05, H1 + .16, -.14, 2.6, -.10, .05)
    S.foco((3, -4, 6), (4, 1, -1), (1, .72, .42), 2600, 80, .7); S.foco((15, -4, 6), (14, 1, -1), (1, .72, .42), 2600, 80, .7); S.punto((13.9, .8, -3.9), (.75, .95, .45), 90, .3); S.punto((9, .5, 1.8), (1, .60, .28), 160, .2)
    S.camara(9.25, 4.5, D, U, 556, 24 + 110, yh=135 - (24 - 110) / 2); S.rinde('m_corte', ['corte'], px=2.2, n=40, luz=1.3, recorte=(5, 200)); S.obs.clear()
    for o in list(S.sc.objects): bpy.data.objects.remove(o)
    S.luces = []
# ---------------- cloaca. piso z = 0; techo 5.5 m; pared del fondo a 5 m con arcos cada 7.6 m
P, YF, HT = 15.2, 5.0, 5.5; HC = 3.3
def arco(m, x, y, R, zc, d, w=.34, n=18):
    """dovelas del arco."""
    for i in range(n): a, b = math.pi * i / n + .012, math.pi * (i + 1) / n - .012; Q = [(x + q * math.cos(t), zc + q * math.sin(t)) for q, t in ((R, a), (R + w, a), (R + w, b), (R, b))]; S.prisma(m, Q[::-1], y - .10, y + d)
S.capa = 'pared'
for k in range(-1, 2):
    for j in range(2):
        x = k * P + (j - .5) * P / 2; R = 1.75; zc = 1.7; n = 16; hx = P / 4
        A = [(x + R * math.cos(math.pi * i / n), zc + R * math.sin(math.pi * i / n)) for i in range(n + 1)]
        V = [(a, YF, b) for a, b in A]; W = [(a, YF + .8, b) for a, b in A]; S.malla('ladri2', V + W, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)])
        for i in range(n): S.cuad('ladri2', (A[i][0], YF, A[i][1]), (A[i][0], YF, 6.5), (A[i + 1][0], YF, 6.5), (A[i + 1][0], YF, A[i + 1][1]))
        S.caja('ladri2', x - hx, x - R, YF, YF + .8, -1, 6.5); S.caja('ladri2', x + R, x + hx, YF, YF + .8, -1, 6.5); arco('piedra', x, YF, R, zc, .5); [S.caja('piedra', x + s * (R + .17) - .17, x + s * (R + .17) + .17, YF - .1, YF + .4, z, z + .50) for s in (-1, 1) for z in (0, .54, 1.08)]
        S.caja('piedra', x + hx - .45, x + hx + .45, YF - .5, YF + .2, -.2, 6.5); S.caja('piedra', x + hx - .6, x + hx + .6, YF - .65, YF + .2, 3.55, 3.85)
        musgo(S, 'musgo', x - 3, x + 3, YF - .04, 0, 1.2, 7, .16); musgo(S, 'musgo', x - 3, x + 3, YF - .04, 3.6, 5.4, 3, .13)
    for z, g, m in ((4.35, .20, 'oxido'), (4.85, .13, 'fierro2'), (.55, .26, 'fierro2')): S.viga(m, (k * P - P / 2, YF - .55, z), (k * P + P / 2, YF - .55, z), g, 14); [S.viga(m, (k * P + q, YF - .55, z), (k * P + q + .14, YF - .55, z), g * 1.35, 14) for q in (-6.1, -1.4, 3.2, 6.6)]
    for q in (-P / 4 + 3.8, P / 4 + 3.8 - 7.6): pass
    for q in (0., 7.6 if k < 1 else 0.):
        lx = k * P + q; S.viga('fierro2', (lx, YF - .5, 4.05), (lx, YF - 1.1, 4.05), .04, 6); S.bola('foco', (lx, YF - 1.1, 3.80), .15, 14, 10, 1, 1, 1.25); [aro(S, 'fierro2', (lx, YF - 1.1, z), .2, .016, 14, 4, 'z') for z in (3.6, 3.8, 4.0)]; S.viga('fierro2', (lx, YF - 1.1, 4.02), (lx, YF - 1.1, 4.12), .20, 12); S.punto((lx, YF - 1.35, 3.7), (1, .64, .30), 330, .12)
S.capa = 'piso'; S.caja('piedra', -24, 24, -.12, 3.0, -.30, 0); S.capa = 'canal'; S.cuad('agua', (-30, 3.0, -.35), (30, 3.0, -.35), (30, YF, -.35), (-30, YF, -.35))
S.capa = 'hondo'                                                               # tuneles que se van para adentro, con una luz al final
for k in range(-2, 3):
    for j in range(2):
        x = k * P + (j - .5) * P / 2; R = 1.75; zc = 1.7
        for i in range(9):
            a, b = YF + .8 + i * 1.6, YF + .8 + i * 1.6 + 1.6; n = 14; A = [(x + 1.75 * math.cos(math.pi * q / n), zc + 1.75 * math.sin(math.pi * q / n)) for q in range(n + 1)]; S.malla('ladri', [(p, a, z) for p, z in A] + [(p, b, z) for p, z in A], [(q, q + 1, n + 2 + q, n + 1 + q) for q in range(n)]); S.caja('ladri', x - 1.85, x - 1.75, a, b, -.6, zc); S.caja('ladri', x + 1.75, x + 1.85, a, b, -.6, zc)
        S.cuad('agua', (x - 1.75, YF + .8, -.35), (x + 1.75, YF + .8, -.35), (x + 1.75, YF + 15.2, -.35), (x - 1.75, YF + 15.2, -.35)); S.cuad('negro_', (x - 2, YF + 15.2, -1), (x + 2, YF + 15.2, -1), (x + 2, YF + 15.2, 4), (x - 2, YF + 15.2, 4)); S.punto((x, YF + 9.5, 2.6), ((1, .62, .28), (.55, .95, .35))[(j + k) % 2], 210, .2)
if T('pared') or T('hondo') or T('mira') or T('canal'):
    S.area((0, -2.5, 5.2), (0, 3, 0), (.62, .85, .42), 420, 40, 1.2)
if T('mira'): S.camara(0, HC, D, U, 600, 300, yh=HC * U - 100); S.rinde('m_cloaca', None, px=1.6, n=24, luz=1.2, recorte=(24, 200))
if T('pared'): S.camara(0, HC, D, U, P * U * 30 / 35 + 0., 24 + 190, yh=HC * U - (190 - 24) / 2); S.rinde('m_clo_pared', ['pared'], px=2., n=48, luz=1.2, recorte=(24, 200))
if T('hondo'): S.camara(0, HC, D, U, P * U * 30 / 42, 24 + 190, yh=HC * U - (190 - 24) / 2); S.rinde('m_clo_hondo', ['hondo'], px=2., n=48, luz=1.4, recorte=(24, 200))
if T('canal'): S.camara(0, HC, D, U, 420, 24 + 190, yh=HC * U - (190 - 24) / 2); S.rinde('m_clo_canal', ['canal'], px=2., n=48, luz=1.2, recorte=(24, 200))
