"""Escena 9: ADN de cristal en macro, con poca profundidad de campo."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *; from tex import *
def build(v=''):
    rnd = random.Random(9); sc = reset(); world((.0004, .0012, .005), 1.0, 'amb'); A = mat('hebraA', (.06, .30, .95), .12, spec=.8, trans=.55, ior=1.4, coat=1); B = mat('hebraB', (.55, .75, 1), .10, spec=.8, trans=.6, ior=1.4, coat=1); P = mat('puente', (.12, .22, .50), .22, spec=.8, trans=.3, coat=1)
    def helix(o, ax, up, L, R, tw, n, r, ph=0, m=(A, B, P), glow=True):
        """o: centro; ax: direccion; tw: vueltas en total"""
        o, ax = Vector(o), Vector(ax).normalized(); u = ax.cross(Vector(up)).normalized(); w = ax.cross(u); pt = lambda t, s: o + ax * (t - .5) * L + (u * math.cos(2 * math.pi * tw * t + ph + s) + w * math.sin(2 * math.pi * tw * t + ph + s)) * R
        for i in range(n):
            t = i / n; a, b = pt(t, 0), pt(t, math.pi * .82)
            for k, (q, mt) in enumerate(((a, m[0]), (b, m[1]))): sph(q, r * (1.0 + .12 * math.sin(i * 2.4)), mt, None, 20, 12); nx = pt((i + 1) / n, 0 if k == 0 else math.pi * .82); cyl(q, nx, r * .62, mt, n=12)
            if i % 2 == 0: c = (a + b) / 2; g = 'nucleoA' if (i // 2) % 2 else 'nucleoB'; cyl(a, a + (c - a) * .94, r * .36, m[2], n=12); cyl(b, b + (c - b) * .94, r * .36, m[2], n=12); sph(c, r * .46, emi('nuc', PK if (i // 2) % 7 == 3 else IC if g == 'nucleoA' else AZ, 14), g, 14, 8)
    helix((0, 9, .1), (1, .16, .10), (0, 0, 1), 26, 1.75, 2.6, 78, .27)
    helix((2, 24, 4.2), (1, -.25, -.35), (0, 0, 1), 44, 2.3, 3.0, 84, .40, 1.0); helix((-4, 30, -7), (1, .1, .30), (0, 0, 1), 54, 2.6, 3.2, 84, .46, 2.2)
    # celulas y burbujas flotando
    ce = mat('celula', (.20, .45, 1), .08, spec=.9, trans=.85, ior=1.18)
    for i in range(70): y = rnd.uniform(3.2, 26); k = y / 9; sph((rnd.uniform(-5.5, 5.5) * k, y, rnd.uniform(-3.0, 3.0) * k), rnd.choice([.05, .08, .13, .22]) * rnd.uniform(.8, 1.3), ce, None, 20, 12)
    for i in range(60): y = rnd.uniform(13, 40); k = y / 9; sph((rnd.uniform(-5.5, 5.5) * k, y, rnd.uniform(-3.2, 3.2) * k), rnd.uniform(.05, .12), emi('polvo', AZ if i % 3 else IC, 26), 'polvoA' if i % 2 else 'polvoB', 10, 6)
    light('AREA', (-7, 14, 7), AZ, 1500, 'azulI', 4, (0, 9, 0)); light('AREA', (8, 13, -5), BL, 2600, 'azulD', 4, (0, 9, 0)); light('AREA', (0, 2, 5), IC, 240, 'llave', 2, (0, 9, 0)); light('AREA', (3, 45, 2), (.03, .20, 1), 5200, 'fondo', 12, (0, 20, 0)); fog((-30, 12, -18), (30, 48, 18), .012, .55, (.6, .78, 1))
    camera((0, 0, 0), (0, 9, 0), 36, fstop=.18, focus=7.6)
if __name__ == '__main__': main(build)
