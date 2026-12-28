"""Lo que se juega en la calle: bloques de piedra con neon, pinchos de filo blanco, pads con su columna de luz, orbes y salpicaduras. Los golpes de verdad son piezas ocultas
colocadas exactamente debajo del dibujo (ruta.py: comprobado con la fisica del juego)."""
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
def ladrillos(k, x0, x1, y0, y1, rnd, c=PIE, h=10, w=27):
    """hiladas de sillares: cada uno con su tono y a veces el canto mojado."""
    n = max(1, round((y1 - y0) / h)); h = (y1 - y0) / n; k.box(x0, y0, x1, y1, sc(c, .34)); k.z += 1; claros = []
    for j in range(n):
        a = x0 + (0 if j % 2 else -w / 2)
        while a < x1 - 1:
            u, v = max(a, x0) + .45, min(a + w, x1) - .45
            if v - u > 2.2: t = rnd.choice((.62, .72, .80, .80, .90, 1.0, 1.14)) * (.80 + .30 * j / n); k.box(u, y0 + j * h + .45, v, y0 + (j + 1) * h - .45, sc(c, t), step=0); (claros.append((u, v, y0 + (j + 1) * h - .45, t)) if rnd.random() < .42 else None)
            a += w
    k.z += 1; [k.box(u + .5, y - .8, v - .5, y, sc(c, 1.9 * t), step=0) for u, v, y, t in claros]
def bloque(s, k, x0, x1, R, yt, rnd, tipo='', rojo=.4, izq=True, der=True):
    """muro bajo de piedra con losa y filo de neon blanco y rojo."""
    w = x1 - x0; k.z += 1; s.luz(k, (x0 + x1) / 2, R - 1, w * .56, 7, (.006, .006, .009), .58); ladrillos(k, x0 + 1.5, x1 - 1.5, R, yt - 5, rnd); k.lin((x0 + 1.5, R), (x1 - 1.5, R), (x0 + 1.5, R + (yt - R) * .55), (.016, .016, .021), ch=s.ve(.76)); k.box(x0 + 1.5, yt - 7.4, x1 - 1.5, yt - 4.8, (.022, .021, .026), ch=s.ve(.76))
    n = max(1, round(w / 46)); k.box(x0 - .8, yt - 5.2, x1 + .8, yt - .6, sc(PIE, 1.35)); k.z += 1; [k.box(x0 - .8 + (w + 1.6) * i / n - .4, yt - 5.2, x0 - .8 + (w + 1.6) * i / n + .4, yt - 1.4, sc(PIE, .40), step=0) for i in range(1, n)]; k.box(x0 - .8, yt - 5.2, x1 + .8, yt - 4.6, sc(PIE, .7))
    a = x0 - .8; F = [(rojo, NEO, s.lz.r), (1 - rojo, NEB, s.lz.b)]; F = F if rnd.random() < .5 else F[::-1]; s.luz(k, (x0 + x1) / 2, yt, w * .54, 12, (.80, .20, .27), .20)
    for u, c, ch in F: b = a + (w + 1.6) * u; k.box(a, yt - 1.7, b, yt + .15, c, ch=ch); (k.box(a + .5, yt - 1.15, b - .5, yt - .45, (1, .66, .70), ch=ch) if c is NEO else None); (s.luz(k, (a + b) / 2, yt - .8, (b - a) * .56, 9, NEO, .42) if c is NEO else None); a = b
    # rayas rojas metidas en el muro y su reflejo en la calle
    m = max(1, int(w / 105)); alto = yt - R; X = [x0 + w * (i + rnd.uniform(.28, .72)) / m for i in range(m)]
    for i, x in enumerate(X):
        if tipo == 'signo' and abs(x - (x0 + x1) / 2) < 56: continue
        y = R + alto * rnd.choice((.36, .58) if alto > 40 else (.52,)); l = rnd.uniform(9, 15); k.box(x - l, y - 1.1, x + l, y + 1.1, NEO, ch=s.lz.r); k.box(x - l + .5, y - .35, x + l - .5, y + .35, (1, .62, .66), ch=s.lz.r); s.luz(k, x, y, l * 1.5, 8, NEO, .42); refleja(s, k, x, l, R, NEO, .42)
    if tipo == 'signo':                                                      # pantalla negra con flechas que corren
        X_, y0, y1 = (x0 + x1) / 2, R + 3, yt - 6.5; h = (y1 - y0) * .62; Y = (y0 + y1) / 2; k.box(X_ - 45, y0 - .8, X_ + 45, y1 + .8, (.150, .146, .160)); k.box(X_ - 44, y0, X_ + 44, y1, (.018, .017, .021)); s.luz(k, X_, Y, 50, 17, NEO, .30); k.z += 1
        for i in range(4):
            for e in (-1, 1): x = X_ - 27 + 18 * i; k.quad((x - h * .45, Y + e * h / 2), (x + h * .05, Y + e * h / 2), (x + h * .50, Y), (x, Y), NEO, ch=s.flechas[i], step=0)
        refleja(s, k, X_, 34, R, NEO, .42, 7)
    refleja(s, k, x0 + w * .5, w * .40, R, (.62, .60, .66), .12, 3)
def refleja(s, k, x, w, R, c, v=.42, n=5):
    """luz alargada en lo mojado, con rizos que tiemblan."""
    rnd = random.Random(int(x) % 997); s.luz(k, x, R - 17, w * 1.15, 17, c, v * .7); k.z += 1
    for i in range(n): u = (i + .5) / n; k.sub(gr=s.rizos[i % 3]).disc(x + rnd.uniform(-.2, .2) * w, R - 4 - 27 * u, w * rnd.uniform(.35, .75) * (1 - .3 * u), mix(c, (1, 1, 1), .25), ry=rnd.uniform(.4, .7), ch=s.ve(v * (1.1 - .5 * u)), step=0)
def pinchos(s, k, P, R):
    """pinchos juntos: filo blanco, centro oscuro, brillo suave y su reflejo en zigzag."""
    for y in sorted({q[1] for q in P}):
        xs = sorted(q[0] for q in P if q[1] == y); G = [[xs[0]]]; [G[-1].append(x) if x - G[-1][-1] < 30 else G.append([x]) for x in xs[1:]]
        for g in G:
            m = (g[0] + g[-1]) / 2; s.luz(k, m, y + 8, (g[-1] - g[0]) / 2 + 20, 17, (.90, .88, .95), .20); k.z += 1; [k.tri((x - 10, y - .2), (x, y + 21.6), (x + 10, y - .2), NEB, ch=s.lz.b, step=0) for x in g]; k.z += 1; [k.tri((x - 7.1, y + 1.5), (x, y + 17.0), (x + 7.1, y + 1.5), (.026, .024, .032), step=0) for x in g]; k.z += 1; [k.tri((x - 7.1, y + 1.5), (x - 4.4, y + 7.4), (x + 7.1, y + 1.5), (.090, .040, .056) if i % 2 else (.070, .068, .082), step=0) for i, x in enumerate(g)]
            y0 = R; [(k.sub(gr=s.rizos[i % 3]).line(x - 10, y0 - 1, x, y0 - 19, 1.1, (.86, .86, .92), ch=s.ve(.12), step=0), k.sub(gr=s.rizos[i % 3]).line(x, y0 - 19, x + 10, y0 - 1, 1.1, (.86, .86, .92), ch=s.ve(.12), step=0)) for i, x in enumerate(g if y < R + 1 else [])]
def pad(s, k, x, R, t, i):
    """placa redonda en el suelo con columna de luz y chispas que suben. Al pisarla la columna se dispara."""
    L, T = s.L, s.T; g = L.group(); k.disc(x, R + .4, 18, (.030, .028, .034), ry=3.4); k.disc(x, R + .7, 16.6, (.185, .178, .195), ry=2.8); k.disc(x, R + .7, 14.6, (.036, .030, .038), ry=2.2); s.luz(k, x, R + 1, 26, 8, NEO, .58); k.disc(x, R + .8, 12.4, NEO, ry=1.7, ch=s.lz.r); k.disc(x, R + .9, 9.4, (1, .74, .76), ry=1.0, ch=s.lz.r)
    c = s.punto(k, x, R + 1, g); q = k.sub(gr=g); q.z = k.z + 1; q.lin((x - 12.4, R + 1), (x + 12.4, R + 1), (x - 12.4, R + 47), (1, .20, .30), ch=s.ve(.42)); q.lin((x - 7, R + 1), (x + 7, R + 1), (x - 7, R + 34), (1, .46, .52), ch=s.ve(.42)); s.luz(q, x, R + 14, 20, 22, NEO, .30); k.z = q.z + 1
    rnd = random.Random(i + 40); [k.sub(gr=s.chis[j % 3]).box(x + a - e, R + 3 + b - e, x + a + e, R + 3 + b + e, (1, .60, .64), step=0) for j in range(9) for a, b, e in ((rnd.uniform(-10, 10), rnd.uniform(0, 12), rnd.uniform(.55, 1.15)),)]
    refleja(s, k, x, 13, R, NEO, .58, 6); T.scale(t, g, c, 1.5, 2.6, .07, 3); T.scale(t + .08, g, c, 1.5, 2.6, .34, 3, div=True); onda(s, x, R + 2, t, 1.0, .20, NEO)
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
def juego(s):
    """todo lo que se juega entre los dos aros."""
    from fisica import corre; from ruta import mundo; import previa
    L, T, sh = s.L, s.T, s.sh; r = ruta(L); R = r['R']; rnd = random.Random(12); golpes(L, r); s.lz.n = s.ch; s.flechas = [L.channel(red(.30)) for _ in range(4)]; s.chis = [L.group() for _ in range(3)]; k = Mesa(s, 3, -300).k; P = r['plat']
    for (a, b, y), t, ro in zip(P, ('', '', '', 'signo', 'signo', ''), (.45, .3, .35, .5, .4, .5)): bloque(s, k, a, b, R, y, rnd, t, ro)
    pinchos(s, k, r['pin'], R); X0 = r['X']; tu = lambda u: tq(44, u)
    for i, ((x, y, _), u) in enumerate(zip(r['pads'], (8, 32, 56))): pad(s, k, x, R, tu(u), i)
    for i, ((x, y, _), u) in enumerate(zip(r['orb'], (12, 36, 40, 60))): orbe(s, k, x, y, tu(u), i)
    v, ev, tr = corre(mundo(r), 31940., 840., r['clics'], X0(63.76), suelo=True); assert v, ev; salpica(s, k, [(L.t(e[1]), e[1], e[2] - 15) for e in ev if e[0] == 'cae'])
    P_ = .72; acts = []                                                        # chispas de los pads
    for i, g in enumerate(s.chis): t = i * P_ / 3; acts += [(t, 1007, alf_(g, 1, .08)), (t, 901, mov_(g, (3, -3, 2)[i], 38, P_ - .04, 0)), (t + .36, 1007, alf_(g, 0, .30)), (t + P_ - .03, 901, mov_(g, (-3, 3, -2)[i], -38, 0, 0))]; T.alpha(.06, g, 0)
    s.bucle(P_, acts); s.bucle(BEAT, [(.0595 * i, 1006, dict(k51=c, k45=.02, k46=.05, k47=.20, k7=int(red(1.5)[0] * 255), k8=0, k9=0)) for i, c in enumerate(s.flechas)])
    for t, y, bl in ((T0, 877, False), (TF, r['aro'] and 890, True)): previa.anillo(sh, L.x(t), y, t, s.lz, rnd, 82.0 if t == T0 else 86.0, blanco=bl)
