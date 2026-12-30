"""Escena 2: avenida mojada de noche vista desde el coche."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *
import numpy as np, time
rnd = random.Random(7); nr = np.random.default_rng(7)
def windows_img(nx, ny, p, cols, seed):
    r = np.random.default_rng(seed); cw, ch = 10, 14; A = np.zeros((ny * ch, nx * cw, 3), np.float32)
    for j in range(ny):
        fl = r.random() < .12
        for i in range(nx):
            if r.random() < (p if not fl else .9): c = np.array(cols[r.integers(len(cols))]) * r.uniform(.25, 1.0); A[j * ch + 3:j * ch + 11, i * cw + 2:i * cw + 8] = c
    return A
BL, AZ, IC, PK = (.02, .10, 1), (.05, .28, 1), (.52, .78, 1), (1, .08, .36)
def build(v=''):
    cam_b = v == 'b'
    sc = reset(); world((.004, .010, .040), 1.0, 'amb')
    road = noise_rough(mat('road', (.010, .012, .018), .3, spec=.6), scale=.35, lo=.03, hi=.42, bump=.10, bscale=7)
    mesh('road', [(-30, -5, 0), (30, -5, 0), (30, 400, 0), (-30, 400, 0)], [(0, 1, 2, 3)], road)
    side = noise_rough(mat('side', (.02, .022, .03), .4), scale=.8, lo=.12, hi=.6, bump=.05, bscale=12)
    for s in (-1, 1): box(s * 11.5, 180, 0, 7, 380, .16, side)
    # rayas del carril
    paint = mat('paint', (.32, .36, .42), .35)
    for y in range(2, 200, 9): box(-2.2, y, .004, .14, 3.4, .004, paint); box(2.6, y, .004, .14, 3.4, .004, paint)
    # edificios
    im = [image(f'w{i}', windows_img(12, 26, .17 + .05 * i, [IC, AZ, AZ, BL, BL, (.7, .82, 1)], 40 + i)) for i in range(4)]
    wm = [texmat(f'wm{i}', im[i], 1.15, (.008, .011, .020), .35) for i in range(4)]
    for s in (-1, 1):
        y = 4
        while y < 330:
            w = rnd.uniform(14, 26); h = rnd.choice([18, 24, 32, 45, 60]) + rnd.uniform(-3, 4); d = rnd.uniform(10, 16); x = s * (15 + d / 2 + rnd.uniform(0, 1.5)); a, b = d / 2, w / 2
            V = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)]; F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
            u = lambda L: L / 3.2 / 12; v = h / 3.3 / 26; ox, oy = rnd.random(), rnd.random(); uv = []
            for L in (d, w, d, w): uv += [(ox, oy), (ox + u(L), oy), (ox + u(L), oy + v), (ox, oy + v)]
            uv += [(0, 0)] * 4; o = mesh('b', V, F, rnd.choice(wm), 'win', uv=uv); o.location = (x, y + w / 2, 0); y += w + rnd.choice([.5, .8, 1.5, 7])
    # torres al fondo de la calle
    for x, h, w in ((-34, 120, 22), (-9, 95, 16), (12, 150, 20), (38, 105, 26), (62, 135, 24), (-64, 90, 26)):
        a = w / 2; V = [(-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0), (-a, -a, h), (a, -a, h), (a, a, h), (-a, a, h)]; F = [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7)]; k = w / 3.2 / 12; v = h / 3.3 / 26; uv = [(0, 0), (k, 0), (k, v), (0, v)] * 3 + [(0, 0)] * 4
        o = mesh('t', V, F, wm[int(h) % 4], 'win', uv=uv); o.location = (x, 390, 0)
    # farolas
    pole = mat('pole', (.03, .035, .05), .35, metal=.8); lm = {g: emi('lamp' + g, IC if g == 'lampA' else (.22, .50, 1), 200) for g in ('lampA', 'lampB')}
    for i in range(16):
        y = 7 + i * 16
        for s in (-1, 1):
            g = 'lampA' if (i + (s > 0)) % 2 else 'lampB'; x = s * 8.6; cyl((x, y, 0), (x, y, 7.2), .10, pole, n=8); cyl((x, y, 7.2), (x - s * 2.3, y, 7.7), .06, pole, n=8); o = box(x - s * 2.6, y, 7.55, 1.1, .5, .10, lm[g], g)
            light('SPOT', (x - s * 2.6, y, 7.5), IC if g == 'lampA' else (.20, .46, 1), 1500, g, .25, (x - s * 2.6, y, 0), 130, .7)
    # semaforos, rotulos, coches
    for y, s in ((38, 1), (38, -1), (104, 1)):
        x = s * 8.2; cyl((x, y, 0), (x, y, 5.4), .11, pole, n=8); cyl((x, y, 5.4), (x - s * 3.6, y, 5.6), .08, pole, n=8); box(x - s * 3.6, y, 4.5, .42, .3, 1.15, pole); sph((x - s * 3.6, y - .2, 5.35), .15, emi('sem', PK, 60), 'cars', 12, 8)
    for i in range(18):
        s = rnd.choice([-1, 1]); y = 12 + i * 11 + rnd.uniform(-3, 3); z = rnd.uniform(4.2, 11); c = rnd.choice([AZ, BL, AZ, CY, BL, PK]); h = rnd.uniform(1.6, 4.6); box(s * 14.2, y, z, .9, .25, h, emi('neon', c, rnd.uniform(10, 26)), 'neon')
        box(s * 14.7, y + rnd.uniform(4, 7), 1.0, .2, rnd.uniform(3, 6), 2.0, emi('shop', rnd.choice([IC, AZ, AZ, (.8, .8, 1)]), rnd.uniform(3, 8)), 'neon')
    def car(x, y, away, col=(.01, .013, .02), sc=1):
        bd = mat('car', col, .16, metal=.4, coat=1); gl = mat('glass', (.004, .005, .008), .04, spec=1); L, Wd = 4.4 * sc, 1.82 * sc; d = 1 if away else -1
        P = [(-.5, .30), (-.5, .72), (-.47, .88), (-.30, .96), (-.16, 1.40), (.12, 1.43), (.30, .98), (.47, .86), (.5, .62), (.5, .30)]; V = []; n = len(P)
        for sx, k in ((-1, .94), (-1, 1), (1, 1), (1, .94)):
            for q, (a, z) in enumerate(P): V.append((sx * Wd / 2 * (k if z < 1.2 else .78 * k) * (.985 if sx * k == 1 else 1), -a * L * d, z * sc))
        F = [];
        for k in range(3):
            for q in range(n): j = (q + 1) % n; F.append((k * n + q, k * n + j, (k + 1) * n + j, (k + 1) * n + q))
        F += [tuple(range(n)), tuple(range(3 * n, 4 * n))[::-1]]; o = mesh('car', V, F, bd, smooth=False); o.location = (x, y, 0)
        for sx in (-1, 1):
            for a in (-.32, .30): cyl((x + sx * Wd * .42, y - a * L * d, .32 * sc), (x + sx * Wd * .52, y - a * L * d, .32 * sc), .33 * sc, mat('tire', (.006, .006, .008), .6), n=20)
        yy = y - L / 2 - .02
        for sx in (-1, 1): box(x + sx * Wd * .36, yy, .66 * sc, .40 * sc, .06, .16 * sc, emi('tail' if away else 'head', PK if away else IC, 34 if away else 150), 'cars')
        if not away:
            for sx in (-1, 1): light('SPOT', (x + sx * Wd * .36, yy - .1, .72), IC, 900, 'cars', .1, (x + sx * Wd * .36, y - 26, 0), 40, .8)
        else:
            for sx in (-1, 1): light('POINT', (x + sx * Wd * .36, yy - .25, .7), PK, 26, 'cars', .1)
    car(4.6, 15, True); car(.3, 30, True); car(4.9, 46, True); car(.1, 66, True); car(4.7, 92, True); car(-4.7, 24, False); car(-4.9, 58, False); car(-4.5, 96, False); car(-4.8, 140, False)
    if cam_b: camera((3.55, 7.6, .62), (3.0, 40, 3.9), 34, fstop=.16, focus=5.6)
    else: camera((1.2, -1.0, 1.35), (1.9, 40, 3.6), 30, fstop=.42, focus=9)
    return sc
if __name__ == '__main__': main(build)
