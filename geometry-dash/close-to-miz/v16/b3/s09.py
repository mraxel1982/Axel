"""s09.py: sierra con roca, nieve y bosque (mapa de alturas con ruido de cordillera)."""
from b3 import *; from mathutils import noise
S = Esc(91); S.mundo([(-1, (.40, .34, .34)), (0, (.95, .72, .56)), (.4, (.52, .56, .70)), (1, (.30, .40, .62))], .55); S.sol((.75, .55, -.32), (1, .70, .44), 4.6, .6)
S.mat('roca', (.30, .235, .20), .9, tex='ruido', esc=.05, k=.6, bump=.5); S.mat('nieve', (.86, .84, .86), .6); S.mat('bosque', (.045, .085, .035), .95, tex='ruido', esc=.35, k=.7, bump=1.); S.mat('bosque2', (.085, .13, .045), .95, tex='ruido', esc=.35, k=.7, bump=1.)
NX, NY = 620, 130; W, Y0, Y1 = 1640., 260., 760.
def h(x, y):
    v = (y - Y0) / (Y1 - Y0); p = noise.ridged_multi_fractal((x * .0052, y * .0062, 3.1), 1.05, 2.1, 6, 1., 2.); q = noise.fractal((x * .02, y * .02, 7.7), 1., 2., 5); e = max(0, v - .12) / .88; m = .75 + .75 * noise.fractal((x * .0045 + 9.3, 2.2, 5.1), 1., 2., 3); return -30 + 26 * v + e ** 1.35 * (p ** 1.25 * 78 * m + 6) + q * (5 + 6 * v)
V = [(-W / 2 + W * i / NX, Y0 + (Y1 - Y0) * j / NY, 0) for j in range(NY + 1) for i in range(NX + 1)]; V = [(x, y, h(x, y)) for x, y, _ in V]; F = {'roca': [], 'nieve': [], 'bosque': [], 'bosque2': []}
for j in range(NY):
    for i in range(NX):
        a = j * (NX + 1) + i; q = (a, a + 1, a + NX + 2, a + NX + 1); z = sum(V[k][2] for k in q) / 4; n = (Vector(V[q[1]]) - Vector(V[q[0]])).cross(Vector(V[q[3]]) - Vector(V[q[0]])).normalized(); t = noise.fractal((V[a][0] * .03, V[a][1] * .03, 1.), 1., 2., 3)
        F['nieve' if z > 78 + 16 * t and abs(n.z) > .42 else 'roca' if z > 26 + 14 * t or abs(n.z) < .45 else 'bosque' if t > 0 else 'bosque2'].append(q)
S.capa = 's'; [S.malla(m, V, f) for m, f in F.items()]
for i in range(9000):
    x, y = S.rnd.uniform(-400, 400), S.rnd.uniform(Y0 + 2, Y0 + 190); z = h(x, y)
    if z < 26: r = S.rnd.uniform(1.0, 1.9); S.viga(S.rnd.choice(('bosque', 'bosque2')), (x, y, z - .5), (x, y, z + r * 4.2), r, 6, .02)
S.camara(0, 30, 420., 3.0, 1140, 330, yh=-20); S.rinde('g_sierra', ['s'], px=1.3, n=40)
