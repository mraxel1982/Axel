"""Escena 3: el concierto visto desde el publico. uso: b_concierto.py salida ancho alto muestras"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *; from tex import *
rnd = random.Random(5)
BL, AZ, IC, PK = (.02, .09, 1), (.05, .26, 1), (.50, .76, 1), (1, .10, .40)
def build(v=''):
    cam_b = v == 'b'
    sc = reset(); world((.0005, .0015, .006), 1.0, 'amb'); st = mat('truss', (.035, .045, .07), .35, metal=.8); dk = mat('dk', (.006, .008, .014), .5); fl = mat('piso', (.012, .016, .028), .16, spec=.8)
    mesh('suelo', [(-40, -4, 0), (40, -4, 0), (40, 60, 0), (-40, 60, 0)], [(0, 1, 2, 3)], mat('s', (.01, .012, .02), .45)); box(0, 22.5, 0, 27, 13, 1.55, fl); box(0, 31.5, 0, 60, .5, 18, mat('fondo', (.004, .006, .014), .8))
    # borde del escenario con luz
    box(0, 15.95, 1.42, 26.6, .08, .07, emi('borde', AZ, 5), 'borde')
    # pantalla LED: ecualizador de puntos en tres alturas
    nx, ny = 44, 17; cx = 10; r = np.random.default_rng(4); hh = .30 + .62 * np.abs(np.sin(np.arange(22) * .73) * np.cos(np.arange(22) * .31 + .6)) * r.uniform(.75, 1.1, 22); hh = np.maximum(hh, .2)
    yy, xx = np.mgrid[0:cx, 0:cx]; dot = (np.hypot(xx - 4.5, yy - 4.5) < 3.7).astype(np.float32)
    for g, (a, b), c in (('led1', (0, .34), AZ), ('led2', (.34, .66), (.10, .42, 1)), ('led3', (.66, 1.01), IC)):
        A = np.zeros((ny * cx, nx * cx, 3), np.float32)
        for i in range(nx):
            for j in range(ny):
                v = (j + .5) / ny
                if a <= v < b and v < hh[i // 2]: A[(ny - 1 - j) * cx:(ny - j) * cx, i * cx:(i + 1) * cx] = dot[..., None] * np.array(c) * (.65 + .35 * ((j + i) % 2))
        z0, z1 = 2.3 + a * 10.5, 2.3 + min(1, b) * 10.5; W = 27; j0, j1 = int(round((1 - min(1, b)) * ny)) * cx, int(round((1 - a) * ny)) * cx; m = texmat(g, image(g, A[j0:j1]), 5.5, (.004, .005, .01), .35); mesh(g, [(-W / 2, 30.6, z0), (W / 2, 30.6, z0), (W / 2, 30.6, z1), (-W / 2, 30.6, z1)], [(0, 1, 2, 3)], m, g, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    box(0, 30.75, 2.0, 27.8, .2, 11.1, dk)
    # estructura
    def truss(p, q, w=.42):
        p, q = Vector(p), Vector(q); d = (q - p); n = max(2, int(d.length / .8)); u = d.normalized(); s = u.orthogonal().normalized(); t = u.cross(s); C = [(s + t) * w / 2, (s - t) * w / 2, (-s - t) * w / 2, (-s + t) * w / 2]
        for c in C: cyl(p + c, q + c, .045, st, n=6)
        for i in range(n):
            a, b = p + d * (i / n), p + d * ((i + 1) / n)
            for k in range(4): cyl(a + C[k], b + C[(k + 1) % 4], .025, st, n=4, caps=False)
    for y, z in ((15.2, 12.6), (22, 13.2), (28.5, 12.9)): truss((-14, y, z), (14, y, z))
    for x in (-13.6, 13.6): truss((x, 15.2, 0), (x, 15.2, 12.6)); truss((x, 15.2, 12.6), (x, 28.5, 12.9)); truss((x, 28.5, 0), (x, 28.5, 12.9))
    # line array
    for s in (-1, 1):
        for i in range(8): o = box(s * 11.4, 15.0 + .06 * i * i * .35, 10.8 - i * .56, 1.9, .9, .50, dk); o.rotation_euler = (-.03 * i * i * .35, 0, 0); g = box(s * 11.4, 14.53 + .06 * i * i * .35, 10.84 - i * .56, 1.7, .03, .40, mat('rej', (.03, .035, .05), .4, metal=.6)); g.rotation_euler = (-.03 * i * i * .35, 0, 0)
    # focos del techo (dos juegos), del piso y cegadoras
    for k, (y, z, n) in enumerate(((15.2, 12.2, 9), (22, 12.8, 8), (28.4, 12.4, 9))):
        for i in range(n):
            x = -11.2 + 22.4 * (i + .5) / n; g = 'barA' if (i + k) % 2 == 0 else 'barB'; c = AZ if g == 'barA' else (IC if k == 0 else BL); tx, ty = x * .45 + (3.5 if i % 2 else -3.5), y - (5 if k == 0 else 7); d = (Vector((tx, ty, 1.5)) - Vector((x, y, z))).normalized(); p = Vector((x, y, z)); cyl(p - d * .45, p + d * .05, .20, dk, r2=.23, n=14); cyl(p + d * .055, p + d * .07, .19, emi('l' + g + str(k), c, 70), g, n=14); light('SPOT', p + d * .1, c, 9000 if k == 0 else 14000, g, .10, p + d * 5, 11, .25)
    for i in range(8):
        x = -11 + 22 * (i + .5) / 8; p = Vector((x, 27.6, 1.7)); d = Vector((x * .055, -.42, 1)).normalized(); cyl(p, p + d * .3, .2, dk, n=12); cyl(p + d * .305, p + d * .32, .19, emi('lp', IC, 60), 'suelo', n=12); light('SPOT', p + d * .4, (.12, .42, 1), 26000, 'suelo', .08, p + d * 5, 9, .25)
    for s in (-1, 1):
        for i in range(4):
            for j in range(2): cyl((s * (6.2 + i * .62), 15.0, 11.0 + j * .62), (s * (6.2 + i * .62), 14.9, 11.0 + j * .62), .24, emi('ceg', IC, 150), 'ceg', n=14)
        light('AREA', (s * 7.1, 14.7, 11.3), IC, 900, 'ceg', 2.2, (s * 2.5, 0, 1.4))
    # contraluz azul del fondo para recortar al publico
    light('AREA', (0, 29, 7), (.03, .18, 1), 1500, 'contra', 16, (0, 0, 3))
    # publico
    ps = [mat(f'pp{i}', (.010 + .004 * i, .012 + .004 * i, .02), .75) for i in range(3)]
    for y, n, W, z in ((2.3, 5, 4.4, -.10), (3.3, 9, 7.0, 0), (4.6, 13, 10, .04), (6.2, 18, 14, .06), (8.2, 24, 19, .06), (10.6, 32, 25, .08), (13.0, 38, 29, .1)):
        for i in range(n):
            x = -W / 2 + W * (i + .5 + rnd.uniform(-.28, .28)) / n; person(rnd, x, y + rnd.uniform(-.4, .4), rnd.choice(ps), 1.70 + z + rnd.uniform(-.13, .10), rnd.choices([0, 1, 2], (.36, .30, .34))[0], rnd.uniform(-1, 1))
    fog((-18, 1, 0), (18, 31, 14.5), .016, .55, (.7, .8, 1)); sc.cycles.volume_step_rate = 4 if hasattr(sc.cycles, 'volume_step_rate') else 1
    if cam_b: camera((-8.4, 9.4, 2.02), (2.2, 24, 6.9), 24, fstop=.30, focus=13)
    else: camera((0, 0, 1.86), (0, 20, 5.9), 28, fstop=.42, focus=13)
    return sc
if __name__ == '__main__': main(build)
