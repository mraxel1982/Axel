"""Lo que se juega en la calle, sin el dibujo (que esta en juego14.py): quita lo que habia en la v9 en este tramo y pone los golpes de verdad como piezas ocultas,
exactamente debajo del dibujo (ruta.py: comprobado con la fisica del juego). Tambien los orbes, las ondas y las salpicaduras."""
from calle import *
from ruta import ruta
from vec import *
PIE = (.138, .133, .146)                                                       # piedra de los bloques
VIEJO = (31850, 34423)                                                         # lo que se jugaba aqui en la v9
def quita_viejo(L):
    """fuera plataformas, pinchos, sierras, orbes de arrastre, frenos y piso de pinchos de la v9 en este tramo (quedan el portal de cubo, el de velocidad y el piso escondido de la cinematica)."""
    def viejo(o):
        x, i = f(o, 2), o['1']
        if not VIEJO[0] < x < VIEJO[1]: return False
        if i in ('1704', '36', '1829'): return True
        if i == '8' and o.get('135') == '1' and f(o, 3) > 700: return True
        return i == '1' and o.get('135') == '1' and abs(f(o, 3) - 810) < 1
    n = len(L.objs); L.objs[:] = [o for o in L.objs if not viejo(o)]; print('  juego viejo fuera:', n - len(L.objs)); return n - len(L.objs)
def solido(L, i, x, y, sx=1., sy=1., **kv):
    """pieza que se toca pero no se ve."""
    o = {'1': str(i), '2': num(x), '3': num(y), '128': num(round(sx, 3)), '129': num(round(sy, 3)), '135': '1', '20': '1', '24': '-5'}; o.update({k.lstrip('k'): num(v) for k, v in kv.items()}); L.new.append(o); return o
def golpes(L, r):
    """bloques, pinchos, pads y orbes reales. Los bloques largos se parten en tramos de 150."""
    for a, b, y in r['plat'] + [(31850., 34345., r['R'])]:
        h = 30 if y > r['R'] else 90; n = max(1, round((b - a) / 150)); w = (b - a) / n; H = y - r['R'] if y > r['R'] else h
        for i in range(n): solido(L, 1, a + (i + .5) * w, y - H / 2, w / 30, H / 30)
    for x, y in r['pin']: solido(L, 8, x, y + 10.8, .72, .72)
    for x, y, i in r['pads']: solido(L, i, x, y)
    for x, y, i in r['orb']: solido(L, i, x, y)
class Mesa:
    """tintero del plano de juego (coordenadas del nivel)."""
    def __init__(s, c, zl=3, z=-300, gr=()): s.k = Tinta(Lay(c.L, (0, 0), [c.m] + list(gr), zl=zl, ch=c.ch), z); s.k.Z, s.k.g, s.k.t = 1, c.m, (T0, TF)
def onda(s, x, y, t, ex, ey, c, r=16, n=2):
    """anillo que se abre desde un punto en el golpe."""
    L, T = s.L, s.T; g = L.group(); k = Mesa(s, 3, 700, [g]).k; ce = s.punto(k, x, y); T.toggle(.05, g, False); T.toggle(t, g, True); T.toggle(t + .36, g, False)
    for i in range(n): k._c(k.la.put(3636, x, y, r / 25 * ex * (1 - .25 * i), r / 25 * ey * (1 - .25 * i), None, **k._kw(dict(ch=s.lz.r if c is NEO else s.lz.b))), mix(c, (1, 1, 1), .35 * i)); k.z += 1
    T.scale(t, g, ce, 3.4, 3.4, .34, 3, 2.2); T.alpha(t + .03, g, 0, .31)
def orbe(s, k, x, y, t, i):
    """disco rojo con aros y pixeles alrededor. Late con la cancion y estalla cuando lo tocas."""
    L, T = s.L, s.T; g, a, b = L.group(), L.group(), L.group(); c = s.punto(k, x, y, g, a, b); q = k.sub(gr=g); q.z = k.z + 1; s.luz(q, x, y, 40, 40, NEO, .42); q.disc(x, y, 15.6, (.050, .020, .028)); q.disc(x, y, 14.4, (1, .80, .82), ch=s.lz.r); q.disc(x, y, 12.2, (.060, .018, .028)); q.disc(x, y, 10.2, (.96, .17, .26), ch=s.lz.r); q.disc(x - 1.6, y + 2, 6.4, (1, .40, .44), ch=s.lz.r); q.disc(x - 3.4, y + 4, 2.0, (1, .84, .85), ch=s.lz.r)
    o = k.sub(gr=[g, a]); o.z = q.z + 1; [o.rect(x + 18.4 * math.cos(u), y + 18.4 * math.sin(u), 5.4, 1.7, (1, .34, .42), rot=90 - math.degrees(u), ch=s.lz.r, step=0) for u in [2 * math.pi * j / 10 for j in range(10)]]; p = k.sub(gr=[g, b]); p.z = o.z + 1; rnd = random.Random(i + 7)
    for j in range(9): u = 2 * math.pi * (j + rnd.uniform(-.3, .3)) / 9; r = rnd.uniform(22, 28); e = rnd.uniform(1.1, 2.3); p.box(x + r * math.cos(u) - e, y + r * math.sin(u) - e, x + r * math.cos(u) + e, y + r * math.sin(u) + e, (1, .30, .38), ch=s.lz.r, step=0)
    k.z = p.z + 1; t0 = max(T0, t - 1.5); T.rot(t0, a, c, 260 * (t + .4 - t0), t + .4 - t0); T.rot(t0, b, c, -80 * (t + .4 - t0), t + .4 - t0)
    for n in range(2): u = t - (n + 1) * BEAT; (T.scale(u, g, c, 1.13, 1.13, .05, 3), T.scale(u + .06, g, c, 1.13, 1.13, .24, 13, div=True)) if u > T0 else None
    T.scale(t, g, c, 2.1, 2.1, .30, 3, 2.2); T.alpha(t + .05, g, 0, .24); T.toggle(t + .5, g, False); onda(s, x, y, t, 1.1, 1.1, NEB, 15)
def salpica(s, k, E):
    """al caer: gotas y polvo de agua. Un solo dibujo que brinca al sitio de cada golpe. E: [(t, x, y)]."""
    L, T = s.L, s.T; g = L.group(); x0, y0 = E[0][1], E[0][2]; ce = s.punto(k, x0, y0, g); q = k.sub(gr=g); q.z = 800; rnd = random.Random(3)
    for i in range(10): u = math.pi * (.08 + .84 * i / 9); r = rnd.uniform(11, 21); X, Y = x0 + r * math.cos(u) * 1.35, y0 + 1 + r * math.sin(u) * .62; q.rect(X, Y, rnd.uniform(3, 6), .95, (.80, .85, .95), rot=-math.degrees(math.atan2(math.sin(u) * .62, math.cos(u) * 1.35)), step=0)
    for d in (-1, 1): s.luz(q, x0 + d * 16, y0 + 3, 15, 6, (.62, .66, .74), .42); [q.box(x0 + d * v - e, y0 + b - e, x0 + d * v + e, y0 + b + e, NEB, step=0) for v, b, e in ((9, 6, 1.2), (20, 10, .9), (27, 5, .7))]
    T.scale(.06, g, ce, .3, .3, 0); T.toggle(.05, g, False); X, Y = x0, y0
    for i, (t, x, y) in enumerate(E):
        if i: T.move(t - .012, g, x - X, y - Y, 0); X, Y = x, y
        T.alpha(t - .006, g, 1, 0); T.toggle(t, g, True); T.scale(t, g, ce, 3.6, 3.6, .22, 3, 2.2); T.alpha(t + .10, g, 0, .14); T.toggle(t + .25, g, False); T.scale(t + .26, g, ce, 3.6, 3.6, 0, div=True)
