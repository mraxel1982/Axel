"""Escena 4: la discoteca, bola de espejos y piso de luz."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *; from tex import *
def build(v=''):
    rnd = random.Random(8); sc = reset(); world((.0004, .001, .004), 1.0, 'amb'); dk = mat('dk', (.006, .008, .014), .45); st = mat('metal', (.05, .06, .08), .3, metal=.9)
    W, D, H = 26, 40, 8.6
    # piso de cristal con baldosas de luz en tres juegos
    gl = mat('cristal', (.004, .005, .009), .10, spec=.9); mesh('piso', [(-W / 2, -2, 0), (W / 2, -2, 0), (W / 2, D, 0), (-W / 2, D, 0)], [(0, 1, 2, 3)], gl)
    Q = {0: [], 1: [], 2: []}; n = 13
    for i in range(n):
        for j in range(19):
            g = (i * 2 + j * 3 + rnd.randrange(2)) % 4
            if g < 3: Q[g].append((-W / 2 + (i + .5) * W / n, 1 + j * 2.0 + 1))
    for g, c, k in ((0, AZ, 1.1), (1, BL, 1.5), (2, IC, .5)):
        V = []; F = []; a = .86
        for x, y in Q[g]: q = len(V); V += [(x - a, y - a, .004), (x + a, y - a, .004), (x + a, y + a, .004), (x - a, y + a, .004)]; F.append((q, q + 1, q + 2, q + 3))
        yy, xx = np.mgrid[-1:1:32j, -1:1:32j]; A = (np.clip(1.15 - .75 * np.maximum(abs(xx), abs(yy)) ** 2, 0, 1)[..., None] * np.array(c)).astype(np.float32); m = texmat(f'bal{g}', image(f'bal{g}', A), k, (.004, .005, .009), .10); mesh('bal', V, F, m, f'piso{g}', uv=[(0, 0), (1, 0), (1, 1), (0, 1)] * len(F))
    # paredes, techo
    wl = mat('pared', (.018, .022, .034), .5)
    box(0, D, 0, W, .4, H, wl); box(-W / 2 - .2, D / 2, 0, .4, D + 4, H, wl); box(W / 2 + .2, D / 2, 0, .4, D + 4, H, wl); box(0, D / 2, H, W, D + 4, .3, mat('techo', (.010, .012, .02), .7))
    for i in range(22):
        x = -W / 2 + (i + .5) * W / 22; h = 1.4 + 4.6 * abs(math.sin(i * .9) * math.cos(i * .37 + .5)); g = 'muroA' if i % 2 else 'muroB'; box(x, D - .35, .7, .42, .1, h, emi('m' + g, AZ if i % 2 else IC, 5 if i % 2 else 3.2), g)
    for s in (-1, 1):
        for k in range(9): y = 5 + k * 4; box(s * (W / 2 - .12), y, 1.0, .06, .14, H - 2.0, emi('col', BL if k % 2 else AZ, 14), 'lineaA' if k % 2 else 'lineaB')
    # bola de espejos
    bx, by, bz, R = 1.1, 13.5, 5.15, 1.62; V = []; F = []; rr = random.Random(2); nl = 22
    for i in range(nl):
        t0, t1 = math.pi * i / nl, math.pi * (i + 1) / nl; tm_ = (t0 + t1) / 2; m = max(4, int(2 * nl * math.sin(tm_)))
        for j in range(m):
            p0, p1 = 2 * math.pi * j / m, 2 * math.pi * (j + 1) / m; e = .045; a, b = t0 + e * (t1 - t0), t1 - e * (t1 - t0); c, d = p0 + e * (p1 - p0), p1 - e * (p1 - p0); P = [Vector((math.sin(u) * math.cos(w), math.sin(u) * math.sin(w), math.cos(u))) for u, w in ((a, c), (b, c), (b, d), (a, d))]; C = sum(P, Vector()) / 4; ax = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized(); q = Matrix.Rotation(rr.gauss(0, .035), 3, ax); P = [(q @ (p - C) + C) * R for p in P]; k = len(V); V += P; F.append((k, k + 1, k + 2, k + 3))
    mi = mat('espejo', (.80, .87, 1), .035, metal=1); o = mesh('bola', V, F, mi); o.location = (bx, by, bz); sph((bx, by, bz), R * .965, mat('nucleo', (.004, .005, .008), .6), None, 48, 24); cyl((bx, by, bz + R), (bx, by, H), .035, st, n=8); cyl((bx, by, bz + R), (bx, by, bz + R + .22), .16, st, n=14)
    # tarjetas de luz detras de la camara: solo existen en los reflejos de la bola
    for x, y, z, w, h, c, k, g in ((-7, -1.5, 7, 3.4, 1.0, IC, 16, 'bolaA'), (8, -1.2, 6.5, 2.4, 1.4, AZ, 26, 'bolaB'), (0, -1.8, 3.2, 1.2, 2.6, IC, 13, 'bolaA'), (-11, 6, 5.5, .8, 3.6, BL, 34, 'bolaB'), (12, 5, 5.0, .8, 3.8, CY, 18, 'bolaA'), (4, 1, 8.3, 3, 1.2, AZ, 20, 'bolaB'), (-3, 5, 8.3, 2, 1, PK, 5, 'bolaB'), (-1, 6, 8.4, 5, 1.6, AZ, 16, 'bolaA'), (6, 9, 8.4, 2.2, 2.2, IC, 12, 'bolaB'), (-6, 11, 8.4, 2, 2, BL, 30, 'bolaA')):
        q = (Vector((bx, by, bz)) - Vector((x, y, z))).to_track_quat('Z', 'Y').to_matrix(); o = mesh('tarjeta', [Vector((x, y, z)) + q @ Vector((a * w / 2, b * h / 2, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], emi('t', c, k), g); o.visible_diffuse = False; o.visible_volume_scatter = False; o.visible_camera = False
    # cuatro focos que pegan en la bola
    for x, y, z, c, g in ((-10.5, 9, 8.1, IC, 'hazA'), (11.5, 10, 8.1, AZ, 'hazB'), (-8.5, 24, 8.1, AZ, 'hazB'), (10, 25, 8.1, IC, 'hazA')):
        p = Vector((x, y, z)); d = (Vector((bx, by, bz)) - p).normalized(); cyl(p - d * .5, p, .18, dk, r2=.21, n=14); cyl(p + d * .01, p + d * .03, .17, emi('f' + g, c, 60), g, n=14); light('SPOT', p + d * .1, c, 9000, g, .07, (bx, by, bz), 15, .2)
    # focos cenitales suaves que dibujan conos
    for i in range(6): x = -9.5 + i * 3.8; light('SPOT', (x, 27, 8.2), BL if i % 2 else AZ, 5200, 'cenital', .08, (x * .8, 25, 0), 20, .3); cyl((x, 27, 8.25), (x, 27, 8.5), .16, emi('ce', AZ, 40), 'cenital', n=12)
    ps = [mat(f'pp{i}', (.008 + .003 * i, .010 + .003 * i, .016), .75) for i in range(3)]
    for y, m, w in ((17.5, 9, 19), (20.5, 14, 22), (24, 20, 24), (28, 24, 25), (32, 26, 25)):
        for i in range(m): x = -w / 2 + w * (i + .5 + rnd.uniform(-.35, .35)) / m; person(rnd, x, y + rnd.uniform(-1, 1), rnd.choice(ps), 1.70 + rnd.uniform(-.12, .12), rnd.choices([0, 1, 2], (.45, .3, .25))[0], rnd.uniform(-1, 1))
    fog((-W / 2 + .1, -1, .02), (W / 2 - .1, D - .4, H - .02), .009, .5, (.7, .82, 1))
    if v == 'b': camera((-2.3, 6.4, 1.5), (.75, 13.5, 4.75), 31, fstop=.30, focus=8.0, roll=-7)
    else: camera((0, 0, 1.28), (0, 20, 4.1), 25, fstop=.55, focus=14)
if __name__ == '__main__': main(build)
