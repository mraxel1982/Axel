"""Escena 8: corazon de cristal facetado con luz rosa dentro, en un estudio negro con softboxes azules."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *; from tex import *
def heart(n=26, m=44):
    """superficie implicita clasica del corazon, resuelta por radios; z arriba, y profundidad"""
    f = lambda x, y, z: (x * x + 2.25 * y * y + z * z - 1) ** 3 - x * x * z ** 3 - .1125 * y * y * z ** 3
    V = []; F = []
    def rad(d):
        a, b = .0, 1.9
        for r in np.linspace(1.75, .1, 200):
            if f(*(d * r)) < 0: a, b = r, r + .0085; break
        for _ in range(18):
            c = (a + b) / 2
            if f(*(d * c)) < 0: a = c
            else: b = c
        return a
    for j in range(n + 1):
        th = math.pi * j / n
        for i in range(m): ph = 2 * math.pi * (i + (.5 if j % 2 else 0)) / m; d = np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)]); V.append(tuple(d * rad(d)))
    for j in range(n):
        for i in range(m):
            a, b, c, d = j * m + i, j * m + (i + 1) % m, (j + 1) * m + i, (j + 1) * m + (i + 1) % m
            F += [(a, c, b), (b, c, d)] if j % 2 else [(a, c, d), (a, d, b)]
    return V, F
def build(v=''):
    rnd = random.Random(12); sc = reset(); world((.0004, .001, .004), 1.0, 'amb'); sc.cycles.max_bounces = 10; sc.cycles.transmission_bounces = 10
    gl = mat('cristal', (.98, .16, .36), .05, spec=.9, trans=.62, ior=1.5, coat=1); V, F = heart(10, 14); o = mesh('corazon', V, F, gl); o.scale = (.86, .74, .82); o.location = (0, 6.5, -.06); o.rotation_euler = (math.radians(-4), 0, math.radians(20))
    # latido: luz rosa dentro de la gema y otra detras que dibuja el borde
    li = light('POINT', (-.12, 6.35, -.05), (1, .05, .22), 11, 'latido', .30); li.visible_transmission = False; li.visible_glossy = False; li.visible_camera = False; light('POINT', (.1, 7.9, .1), (1, .04, .24), 20, 'latido', .7); light('POINT', (-.3, 4.6, .5), (1, .10, .30), 2.2, 'latido', .5)
    # cristales rotos flotando
    sh = [mat('trozo', (.70, .84, 1), .02, spec=.8, trans=.92, ior=1.45), mat('trozo2', (.05, .10, .24), .05, metal=.7)]
    for i in range(170):
        a, r = rnd.uniform(0, 6.283), rnd.uniform(1.9, 6.5) ** 1.0; y = 6.5 + rnd.uniform(-3.4, 7); k = y / 6.5; p = Vector((math.cos(a) * r * 1.35 * k, y, math.sin(a) * r * .72 * k)); s = rnd.choice([.06, .09, .13, .20, .34]) * rnd.uniform(.7, 1.3); q = Matrix.Rotation(rnd.uniform(0, 6.28), 3, Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()); t = [Vector((-s, -s * .3, 0)), Vector((s * .9, -s * .5, 0)), Vector((s * rnd.uniform(-.4, .6), s * 1.2, 0))]; th = Vector((0, 0, s * .16)); W = [p + q @ (e + th) for e in t] + [p + q @ (e - th) for e in t]; mesh('trozo', W, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], sh[0] if rnd.random() < .7 else sh[1])
    # softboxes (se ven en los reflejos) y luz de borde
    def soft(p, w, h, c, k, g, tgt=(0, 6.5, 0)):
        p = Vector(p); q = (Vector(tgt) - p).to_track_quat('Z', 'Y').to_matrix(); o = mesh('soft', [p + q @ Vector((a * w / 2, b * h / 2, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], emi('soft', c, k), g); o.visible_camera = False
    soft((-6.5, 4.5, 2.5), 1.1, 6.5, AZ, 16, 'azulI'); soft((6.8, 5.2, 1.5), 1.0, 6.5, BL, 30, 'azulD'); soft((0, 7.5, 6.2), 5, 1.0, IC, 8, 'techo'); soft((-3.5, 13, -2.5), 2.6, 1.0, CY, 9, 'azulI'); soft((4.0, 13, 3.0), 3.0, .8, IC, 7, 'azulD'); soft((1.5, 1.5, -4.5), 4, .8, BL, 14, 'techo')
    # fondo: haces en abanico con humo
    for i in range(9): a = math.radians(-78 + i * 19.5); light('SPOT', (0, 21, -1.5), AZ if i % 2 else BL, 7000, 'fondoA' if i % 2 else 'fondoB', .1, (math.sin(a) * 9, 15, math.cos(a) * 9 - 1.5), 9, .4)
    fog((-16, 9.5, -9), (16, 24, 9), .016, .3, (.6, .78, 1)); mesh('muro', [(-30, 26, -16), (30, 26, -16), (30, 26, 16), (-30, 26, 16)], [(0, 1, 2, 3)], mat('muro', (.02, .028, .05), .8))
    camera((-.95, -1.9, 0), (-.95, 6.5, 0), 36, fstop=.5, focus=7.8)
if __name__ == '__main__': main(build)
