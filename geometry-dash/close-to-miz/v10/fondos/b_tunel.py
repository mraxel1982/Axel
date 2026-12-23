"""Escena 5: tunel de carretera a toda velocidad; los arcos de luz van en cuatro juegos para que 'corran' hacia la camara."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *; from tex import *
def build(v=''):
    rnd = random.Random(4); sc = reset(); world((0, .0006, .003), 1.0, 'amb'); L = 330; R = 5.6; Z0 = 1.4; N = 40
    wall = mat('muro', (.030, .036, .052), .34, spec=.6); noise_rough(wall, scale=.6, lo=.22, hi=.55, bump=.06, bscale=5); road = noise_rough(mat('road', (.010, .012, .018), .3, spec=.6), scale=.35, lo=.04, hi=.34, bump=.08, bscale=7)
    a0 = -math.asin(Z0 / R); prof = [(R * math.cos(a), Z0 + R * math.sin(a)) for a in np.linspace(a0, math.pi - a0, N)]
    V = [(x, y, z) for y in (-3, L) for x, z in prof]; mesh('tubo', V, [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)], wall, smooth=True)
    mesh('road', [(-R, -3, 0), (R, -3, 0), (R, L, 0), (-R, L, 0)], [(0, 1, 2, 3)], road); pt = mat('paint', (.34, .38, .46), .3)
    for y in range(1, 160, 8): box(0, y, .003, .13, 3.2, .004, pt)
    for s in (-1, 1): box(s * 4.3, L / 2 - 2, 0, .9, L, .32, mat('acera', (.03, .035, .05), .4)); box(s * 3.75, L / 2 - 2, .003, .10, L, .004, pt)
    # arcos: costilla de hormigon + tira LED
    rib = mat('costilla', (.02, .024, .036), .4)
    for k in range(38):
        y = 5 + k * 8; g = f'arco{k % 4}'; c = IC if k % 4 == 0 else AZ if k % 2 else CY; r1, r2 = R - .02, R - .34; A = np.linspace(a0 + .05, math.pi - a0 - .05, 36); V = []; F = []
        for dy in (-.35, .35): V += [(r1 * math.cos(a), y + dy, Z0 + r1 * math.sin(a)) for a in A] + [(r2 * math.cos(a), y + dy, Z0 + r2 * math.sin(a)) for a in A]
        n = 36
        for i in range(n - 1): F += [(i, i + 1, n + i + 1, n + i), (2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
        mesh('cost', V, F, rib); r3 = r2 - .03; V = [(r3 * math.cos(a), y + dy, Z0 + r3 * math.sin(a)) for dy in (-.09, .09) for a in A]; mesh('led', V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], emi('l' + g, c, 13), g)
    # lineas de luz de los pasamanos y techo
    for s in (-1, 1):
        a = .16; box(s * (R * math.cos(a) - .10), L / 2, Z0 + R * math.sin(a), .05, L, .07, emi('barra', BL, 9), 'barra')
        for k in range(40): y = 2 + k * 8; box(s * 1.7, y, Z0 + R - .55, .34, 2.6, .06, emi('techo', IC, 16), 'techo')
    # coches delante: pilotos rosas y faros
    def car(x, y, away):
        bd = mat('car', (.008, .010, .016), .18, metal=.4, coat=1); Wd, Ln = 1.84, 4.3; d = 1 if away else -1; P = [(-.5, .30), (-.5, .74), (-.46, .90), (-.30, .97), (-.17, 1.40), (.12, 1.43), (.30, .98), (.47, .86), (.5, .62), (.5, .30)]; n = len(P); V = [(sx * Wd / 2 * (1 if z < 1.2 else .78), y - a * Ln * d + Ln / 2, z) for sx in (-1, 1) for a, z in P]; mesh('car', V, [(q, (q + 1) % n, n + (q + 1) % n, n + q) for q in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))[::-1]], bd)
        for sx in (-1, 1): box(x * 0 + sx * Wd * .36, y - .06, .68, .42, .06, .15, emi('tail' if away else 'head', PK if away else IC, 30 if away else 120), 'coche').location.x = x + sx * Wd * .36
        for o in bpy.context.scene.collection.objects:
            if o.name.startswith('car') and not o.get('ok'): o.location.x = x; o['ok'] = 1
        for sx in (-1, 1):
            if away: light('POINT', (x + sx * Wd * .36, y - .3, .7), PK, 20, 'coche', .1)
            else: light('SPOT', (x + sx * Wd * .36, y - .15, .7), IC, 700, 'coche', .1, (x + sx * Wd * .36, y - 26, 0), 40, .8)
    car(1.9, 26, True); car(2.0, 61, True); car(-2.0, 44, False); car(-1.9, 90, False)
    fog((-R + .2, 0, .02), (R - .2, L, R), .004, .55, (.6, .78, 1))
    if v == 'b': camera((-1.7, 0, .55), (.9, 34, 3.7), 17, fstop=.35, focus=9, roll=13)
    else: camera((.55, 0, 1.55), (.15, 60, 2.75), 21, fstop=.6, focus=14)
if __name__ == '__main__': main(build)
