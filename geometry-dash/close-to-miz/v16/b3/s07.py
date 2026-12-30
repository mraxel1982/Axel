"""s07.py [avion|cosas ...|globos ...|monte]: avion partido por la mitad para ver al cubo adentro, cabina, globos, paracaidas y la sierra."""
from b3 import *; from util import *
que = sys.argv[1] if len(sys.argv) > 1 else 'avion'; D, U = 30., 30; HC = 130 / 30.
S = Esc(71); r = S.rnd; S.mundo([(-1, (.62, .52, .46)), (0, (.95, .80, .64)), (.4, (.62, .68, .80)), (1, (.36, .48, .70))], .8)
S.mat('blanco', (.80, .79, .77), .32, .1, tex='metal', esc=.25, k=.05); S.mat('acero', (.55, .56, .57), .28, .95, tex='metal', esc=.8, k=.15); S.mat('aceroo', (.16, .165, .17), .35, .9); S.mat('negro', (.022, .022, .024), .4); S.mat('goma', (.035, .035, .037), .8); S.mat('rojo', (.62, .055, .035), .35); S.mat('rojoo', (.34, .025, .02), .4); S.mat('azulm', (.05, .13, .24), .5); S.mat('forro', (.46, .30, .10), .8, tex='ruido', esc=2., k=.3); S.mat('piel', (.30, .20, .13), .55); S.mat('gris', (.34, .34, .34), .5); S.mat('alfom', (.13, .15, .20), .9, tex='ruido', esc=3., k=.2); S.mat('ama', (.88, .52, .03), .45); S.mat('verdem', (.06, .20, .12), .5); S.emi('luzt', (1, .94, .82), 4.); S.emi('salida', (.10, 1, .35), 3.)
if que == 'avion':
    # x de proa a popa: nariz a la derecha. Hueco de -9.6 a 11.4 m y de z -1.3 a 2.6
    S.sol((.5, .75, -.55), (1, .86, .66), 3.6, .8); S.capa = 'a'; R = 3.2; n = 44; zc = .55
    F = [(-24.2, .35, 1.5), (-23.4, .75, 1.35), (-20, 1.55, .85), (-16, 2.45, .35), (-12.5, 3.05, .05), (-9.6, R, 0), (11.4, R, 0), (14, 3.1, -.03), (16.6, 2.75, -.20), (18.8, 2.15, -.48), (20.4, 1.45, -.80), (21.4, .75, -1.05), (21.8, .08, -1.15)]
    P = lambda j, i: (F[j][0], F[j][1] * math.sin(2 * math.pi * i / n), zc + F[j][2] + F[j][1] * math.cos(2 * math.pi * i / n)); V = [P(j, i) for j in range(len(F)) for i in range(n)]; Q = lambda j, i: (j * n + i % n, (j + 1) * n + i % n, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n)
    S.malla('blanco', V, [Q(j, i) for j in range(len(F) - 1) if j != 5 for i in range(n)]); y_ = lambda z: math.sqrt(max(0, R * R - (z - zc) ** 2))
    for z0, z1 in ((zc - R, -1.42), (2.72, zc + R)):                                                          # panza y techo
        m = 9; Z = [z0 + (z1 - z0) * i / m for i in range(m + 1)]; [S.cuad('blanco', (-9.6, -y_(a), a), (11.4, -y_(a), a), (11.4, -y_(b), b), (-9.6, -y_(b), b)) for a, b in zip(Z, Z[1:])]
    S.caja('blanco', -9.6, 11.4, -3.05, 3, -1.42, -1.30); S.caja('forro', -9.6, 11.4, -2.98, 2, 2.62, 2.74)
    for i in range(29): x = -9.6 + i * .75; S.caja('aceroo', x - .05, x + .05, -2.96, -2.5, 2.5, 2.74); S.caja('aceroo', x - .05, x + .05, -3.08, -3.0, -1.42, -1.30)
    for x, s_ in ((-9.6, 1), (11.4, -1)): aro(S, 'ama', (x, -.0, zc), .01, .01); [S.viga('aceroo', (x, -R * math.cos(a), zc + R * math.sin(a)), (x, -R * math.cos(b), zc + R * math.sin(b)), .09, 6) for a, b in [(q * .1, (q + 1) * .1) for q in range(-7, 7)]]
    for a, b in ((-22.6, -9.7), (11.5, 19.8)):                                                                 # franja roja, ventanas y remaches
        for j in range(int((b - a) / .4)):
            x = a + j * .4; f = lambda q: np_i(q, [v[0] for v in F], [v[1] for v in F]); 
    def np_i(q, X, Y):
        for u, v, c, d in zip(X, X[1:], Y, Y[1:]):
            if u <= q <= v: return c + (d - c) * (q - u) / (v - u)
        return Y[0] if q < X[0] else Y[-1]
    rr = lambda x: np_i(x, [v[0] for v in F], [v[1] for v in F]); cc = lambda x: zc + np_i(x, [v[0] for v in F], [v[2] for v in F])
    def piel(m, x0, x1, u0, u1, e=.02, k=None):
        """parche pegado al fuselaje; u: altura relativa al radio."""
        k = k or max(1, int((x1 - x0) / .5))
        for j in range(k): a, b = x0 + (x1 - x0) * j / k, x0 + (x1 - x0) * (j + 1) / k; g = lambda x, u: (x, -(rr(x) + e) * math.sqrt(max(0, 1 - u * u)), cc(x) + (rr(x) + e) * u); S.cuad(m, g(a, u0), g(b, u0), g(b, u1), g(a, u1))
    piel('rojo', -22.8, -9.7, -.16, -.04); piel('rojo', 11.5, 21., -.16, -.04); piel('rojoo', -22.8, -9.7, -.22, -.175); piel('rojoo', 11.5, 20.6, -.22, -.175)
    for i in range(16): x = -21 + i * .74; piel('acero', x - .20, x + .20, .10, .34, .015, 1); piel('negro', x - .15, x + .15, .13, .31, .03, 1)
    for i in range(4): x = 12.4 + i * .74; piel('acero', x - .20, x + .20, .10, .34, .015, 1); piel('negro', x - .15, x + .15, .13, .31, .03, 1)
    piel('gris', 15.6, 16.7, -.42, .46, .02, 2); piel('blanco', 15.68, 16.62, -.38, .42, .04, 2); piel('negro', 16.0, 16.3, .12, .3, .06, 1)
    for u0, u1, x0, x1 in ((.30, .66, 18.2, 19.0), (.30, .70, 19.08, 19.75), (.28, .70, 19.82, 20.4)): piel('acero', x0 - .06, x1 + .06, u0 - .05, u1 + .05, .02, 2); piel('negro', x0, x1, u0, u1, .04, 2)
    S.prisma('rojo', [(-23.6, 2.0), (-17.4, 3.2), (-21.6, 9.0), (-24.4, 9.0)], -.22, .22); S.prisma('blanco', [(-23.7, 4.2), (-19.2, 4.4), (-20.0, 5.6), (-23.9, 5.4)], -.24, .24); S.prisma('rojoo', [(-23.6, 2.0), (-22.6, 2.2), (-23.7, 9.0), (-24.4, 9.0)], -.25, .25)
    for y in (-1, 1): S.malla('acero', [(-20.2, y * .5, 2.2), (-23.6, y * .5, 2.2), (-25.4, y * 6.6, 2.7), (-23.8, y * 6.6, 2.7), (-20.2, y * .5, 2.45), (-23.6, y * .5, 2.32), (-25.4, y * 6.6, 2.78), (-23.8, y * 6.6, 2.78)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7)])
    # ala cercana y su turbina
    S.malla('acero', [(5.2, -2.6, -2.1), (-3.4, -2.6, -2.1), (-10.2, -13.2, -1.2), (-7.6, -13.2, -1.2), (5.2, -2.6, -1.55), (-3.4, -2.6, -1.85), (-10.2, -13.2, -1.12), (-7.6, -13.2, -1.05)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7)]); [S.viga('aceroo', (4.4 - 1.6 * i, -3.2, -1.62), (-8.2 - .4 * i, -12.8, -1.06), .012, 4) for i in range(5)]
    x, y, z, Rm = 2.6, -6.4, -3.2, 1.35; PR = [(2.6, 1.02), (2.75, 1.12), (2.4, 1.24), (.6, 1.32), (-1.2, 1.18), (-2.4, .86)]; k = 30; V = [(x + a, y + Rm / 1.3 * b * math.cos(2 * math.pi * i / k), z + Rm / 1.3 * b * math.sin(2 * math.pi * i / k)) for a, b in PR for i in range(k)]; S.malla('blanco', V, [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(PR) - 1) for i in range(k)]); V = [(x + a, y + b * 1.04 * math.cos(2 * math.pi * i / k), z + b * 1.04 * math.sin(2 * math.pi * i / k)) for a, b in ((-2.35, .74), (-3.3, .42)) for i in range(k)]; S.malla('aceroo', V, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)])
    V = [(x + a, y + b * 1.045 * math.cos(2 * math.pi * i / k), z + b * 1.045 * math.sin(2 * math.pi * i / k)) for a, b in ((1.6, 1.285), (1.2, 1.31)) for i in range(k)]; S.malla('rojo', V, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]); S.prisma('blanco', [(1.2, -2.0), (4.6, -2.0), (3.6, -1.6), (.2, -1.7)], -6.5, -6.3)
    S.camara(0, HC, D, U, 1560, 540, yh=HC * U - 40, y=-46); S.f = 0; c = S.sc.camera.data; c.lens = 36 * 46 * U / 1560; S.rinde('p_avion', ['a'], px=1.3, n=44, luz=.05); sys.exit()
C = {}
def cosa(n, x, w, up, dn, fn): S.capa = n; fn(); C[n] = (x, w, up, dn)
def cabina(x):
    """180 u de pared con dos ventanas (hueco de verdad), compartimentos y respaldos."""
    S.mat('pared', (.62, .60, .56), .6); Y = 1.6
    for i in range(-2, 4):
        a = x - 3 + i * 1.5
        for z0, z1, x0, x1 in ((0, 1.05, 0, 1.5), (1.95, 2.45, 0, 1.5), (1.05, 1.95, 0, .42), (1.05, 1.95, 1.08, 1.5)): S.caja('pared', a + x0, a + x1, Y, Y + .1, z0, z1)
        S.prisma('gris', [(a + .36, 1.0), (a + 1.14, 1.0), (a + 1.14, 1.05), (a + .36, 1.05)], Y - .05, Y + .05); [S.caja('gris', a + q, a + q + .06, Y - .05, Y + .05, 1.0, 2.0) for q in (.36, 1.08)]; S.caja('gris', a + .36, a + 1.14, Y - .05, Y + .05, 1.95, 2.0); S.caja('pared', a + .42, a + 1.08, Y + .04, Y + .08, 1.80, 1.95)
        S.prismax('blanco', [(Y + .1, 2.45), (Y - .75, 2.62), (Y - .85, 3.1), (Y - .6, 3.4), (Y + .1, 3.4)], a + .02, a + 1.48); S.caja('aceroo', a + .62, a + .88, Y - .84, Y - .80, 2.72, 2.78); S.caja('luzt', a + .1, a + 1.4, Y - .55, Y - .45, 2.50, 2.54)
        b = a + .5; S.prisma('azulm', [(b, .45), (b + .24, .45), (b + .02, 1.62), (b - .16, 1.62)], .9, 1.45); S.prisma('azulm', [(b + .1, .40), (b + .78, .40), (b + .78, .58), (b + .1, .58)], .9, 1.45); S.prisma('piel', [(b - .17, 1.40), (b + .06, 1.40), (b + .0, 1.68), (b - .18, 1.68)], .88, 1.47); S.caja('gris', b + .1, b + .74, .84, .90, .72, .80); S.caja('aceroo', b + .3, b + .42, 1., 1.3, 0, .4)
def piso(x, w=9.): S.caja('alfom', x - 8, x + 8, -.02, 1.8, -.12, 0); S.caja('acero', x - 8, x + 8, -.08, .0, -.14, .02); [S.caja('luzt', x - w / 2 + (i + .5) * w / 12 - .09, x - w / 2 + (i + .5) * w / 12 + .09, -.09, -.06, -.09, -.04) for i in range(12)]
def carro(x):
    """carrito de comida de la cabina."""
    cajab(S, 'acero', x - .62, x + .62, -.35, .4, .10, .96, .04); S.caja('aceroo', x - .66, x + .66, -.40, .45, .95, 1.0); [S.caja('aceroo', x - .56, x + .56, -.37, -.35, .16 + i * .26, .17 + i * .26) for i in range(4)]; [S.caja('negro', x - .08, x + .08, -.38, -.35, .26 + i * .26, .30 + i * .26) for i in range(3)]; [S.viga('goma', (x + q, -.3, .06), (x + q, -.2, .06), .07, 12) for q in (-.5, .5)]; S.caja('rojo', x - .62, x + .62, -.36, -.34, .86, .93)
    [torno(S, 'blanco', x + a, -.1, [(.05, 1.0), (.065, 1.14)], 12) for a in (-.45, -.28)]; torno(S, 'rojo', x + .1, -.1, [(.06, 1.0), (.06, 1.2), (.03, 1.26), (.03, 1.32)], 12); torno(S, 'verdem', x + .34, -.05, [(.05, 1.0), (.05, 1.18), (.02, 1.26), (.02, 1.34)], 12)
def fila(x, n=2):
    """asientos de lado que sirven de bloque: 30 u de alto en el descansabrazos."""
    for i in range(n): a = x - n * .55 + i * 1.1; S.prisma('azulm', [(a + .05, .38), (a + .95, .42), (a + .95, .60), (a + .05, .56)], -.3, .3); S.prisma('azulm', [(a + .02, .50), (a + .26, .50), (a + .06, 1.70), (a - .16, 1.70)], -.28, .3); S.prisma('piel', [(a - .15, 1.42), (a + .10, 1.42), (a + .05, 1.76), (a - .18, 1.76)], -.30, .3); S.prisma('gris', [(a + .10, .90), (a + .98, .92), (a + .98, 1.0), (a + .10, 1.0)], -.38, -.28); S.prisma('aceroo', [(a + .55, .56), (a + .64, .56), (a + .64, .92), (a + .55, .92)], -.36, -.30); S.caja('aceroo', a + .3, a + .42, -.2, .2, 0, .4); S.caja('rojo', a + .3, a + .75, -.31, -.2, .56, .62)
def globo(x, m1, m2, m3):
    """globo aerostatico con gajos, cuerdas y canasta (la canasta en z 0)."""
    R, cz, n = 3.1, 6.4, 24; P = [(math.cos(t) * R * (1 if t > -.35 else 1 - .42 * ((-.35 - t) / 1.1) ** 1.1), cz + math.sin(t) * R * (1.02 if t > 0 else 1.32)) for t in [-1.38 + 2.95 * j / 15 for j in range(16)]]
    for i in range(n):
        m = (m1, m2, m1, m3)[i // 2 % 4]; V = [(x + a * math.cos(2 * math.pi * (i + q) / n) * k, a * math.sin(2 * math.pi * (i + q) / n) * k, z) for a, z in P for q, k in ((0, 1.), (.5, 1.025), (1, 1.))]; S.malla(m, V, [(j * 3 + q, j * 3 + q + 1, j * 3 + q + 4, j * 3 + q + 3) for j in range(15) for q in (0, 1)])
    S.mat('mimbre', (.36, .21, .09), .8, tex='madera', esc=3., bump=.4); cajab(S, 'mimbre', x - .62, x + .62, -.6, .6, 0, 1.0, .08); S.caja('piel', x - .68, x + .68, -.68, .68, .96, 1.08); [S.viga('mimbre', (x - .6, -.62, .2 + i * .2), (x + .6, -.62, .2 + i * .2), .03, 5) for i in range(4)]; [S.viga('negro', (x + a, b, 1.0), (x + a * 1.5, b * 1.5, 2.45), .022, 5) for a in (-.6, 0, .6) for b in (-.6, .6)]; S.caja('aceroo', x - .22, x + .22, -.2, .2, 1.95, 2.15)
def para(x):
    """paracaidas de gajos (el cubo cuelga en z 0)."""
    n = 12; W, H = 2.25, 1.15
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; am = (a0 + a1) / 2; m = 'rojo' if i % 2 else 'blanco'; T_ = [0, .25, .5, .75, 1.]; g = lambda a, t, y: (x + W * math.cos(a) * math.sin(t * math.pi / 2), y * math.sin(t * math.pi / 2), 2.7 + H * math.cos(t * math.pi / 2) * (1 if t < 1 else 1))
        for y0, y1 in ((-1.3, 0), (0, 1.3)): [S.cuad(m, g(a0, t, y0 * math.sin(a0)), g(a1, t, y0 * math.sin(a1)), g(a1, u, y0 * math.sin(a1)), g(a0, u, y0 * math.sin(a0))) for t, u in zip(T_, T_[1:])] if y0 < 0 else None
        S.viga('blanco', (x + W * math.cos(a0), -1.3 * math.sin(a0), 2.7), (x + .4 * math.cos(a0), 0, .45), .014, 4)
    S.viga('blanco', (x - W, 0, 2.7), (x - .4, 0, .45), .014, 4)
if que == 'cosas':
    cosa('p_cabina', 0, 180, 108, 0, lambda: cabina(0)); cosa('p_piso', 14, 270, 4, 5, lambda: piso(14)); cosa('p_carro', 30, 44, 44, 5, lambda: carro(30)); cosa('p_fila2', 40, 78, 56, 5, lambda: fila(40, 2)); cosa('p_fila3', 50, 112, 56, 5, lambda: fila(50, 3)); S.sol((.3, .8, -.6), (1, .92, .8), 2.2, 1.)
if que == 'globos': S.mat('nar', (.86, .28, .04), .6); S.mat('ama2', (.90, .60, .08), .6); S.mat('mor', (.30, .08, .22), .6); S.mat('verd', (.05, .30, .26), .6); S.mat('cre', (.86, .78, .62), .6); cosa('g_globo1', 0, 200, 290, 6, lambda: globo(0, 'nar', 'ama2', 'rojo')); cosa('g_globo2', 14, 200, 290, 6, lambda: globo(14, 'verd', 'cre', 'mor')); cosa('g_para', 30, 150, 124, 12, lambda: para(30)); S.sol((.65, .6, -.45), (1, .78, .52), 4.4, .8)
sel = sys.argv[2:]
for n, (x, w, up, dn) in C.items():
    if que == 'cosas': S.area((x - 3, -5, 7), (x, 0, .5), (1, .94, .84), 620, 5, 3); S.area((x + 4, -4, 3), (x, 0, .5), (.80, .88, 1), 200, 3, 3)
for n, (x, w, up, dn) in C.items():
    if sel and n not in sel: continue
    c = (up - dn) / 2; S.camara(x, HC if que == 'cosas' else 3.4, D, U, w, up + dn, yh=(HC if que == 'cosas' else 3.4) * U - c); S.rinde(n if que == 'globos' else 'm_' + n, [n], px=1.8 if que == 'globos' and n != 'g_para' else 2.4, n=40, luz=-.05, recorte=(5, 200))
