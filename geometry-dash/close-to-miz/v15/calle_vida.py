"""Lo vivo que comparten la calle y la cinematica: el viento en los arboles, hojas que caen, lluvia y pajaros.
El viento son tres grupos (la rafaga pasa de uno a otro) que comparten TODOS los arboles: un solo bucle de triggers mueve cientos de hojas."""
from calle import *
from calle_suelo import lampara, espejo
from calle_casas import Fuga, QG, ZC, A0, A1, B0, B1, C0, C1
TR, TH = (.050, .038, .034), (.150, .104, .074)                                # tronco y su canto de luz
VER = dict(o=(.026, .037, .030), m=(.066, .088, .058), c=(.140, .168, .098), cal=(.52, .38, .14), lun=(.20, .26, .25))
def viento(s):
    """una rafaga por compas: los racimos altos se mueven mas, y cada hoja tiembla sobre si misma."""
    if hasattr(s, 'vi'): return
    L = s.L; s.vi, s.va, s.hj = [[L.group() for _ in range(3)] for _ in range(3)]; B = BAR
    if hasattr(s, 'compas'):                                                   # en la calle todo va en la misma vuelta (calle.py)
        s.compas([(p + d, 901, mov_(s.vi[p], x, y, u, 13)) for p in range(3) for d, x, y, u in ((0, 3.4, -.7, .52), (5, -4.6, .9, .74), (11, 1.2, -.2, .50))])
        s.compas([(p + d, 901, mov_(s.va[p], x, y, u, 13)) for p in range(3) for d, x, y, u in ((0, 2.6, -.6, .40), (4, -1.9, .4, .44), (8, 1.5, -.4, .34), (11, -2.2, .6, .52))])
        s.compas([(p + d, 901, mov_(s.hj[p], a * (1, -1, 1)[p], b, u, 13)) for p in range(3) for d, a, b, u in ((0, .8, .45, .20), (2, -.8, -.45, .22))], 4); return
    s.bucle(B, [(.10 * p + d, 901, mov_(s.vi[p], x, y, u, 13)) for p in range(3) for d, x, y, u in ((0, 3.4, -.7, .52), (.54, -4.6, .9, .74), (1.30, 1.2, -.2, .50))])
    s.bucle(B, [(.08 * p + d, 901, mov_(s.va[p], x, y, u, 13)) for p in range(3) for d, x, y, u in ((.04, 2.6, -.6, .40), (.46, -1.9, .4, .44), (.92, 1.5, -.4, .34), (1.28, -2.2, .6, .52))])
    s.bucle(BEAT, [(.05 * p + d, 901, mov_(s.hj[p], a * (1, -1, 1)[p], b, u, 13)) for p in range(3) for d, a, b, u in ((0, .8, .45, .20), (.21, -.8, -.45, .22))])
def hoja(k, x, y, l, a, c, w=.40, **q):
    """una hoja: elipse alargada girada a grados."""
    return k.disc(x, y, l / 2, c, ry=l * w / 2, rot=-a, step=0, **q)
def racimo(s, k, x, y, r, rnd, l, alto=0, cal=0, lun=0, den=1.0, tono=1.0, n0=0, bola=.80):
    """bola de hojas: fondo oscuro, hojas que asoman por el borde, hojas medias y las que agarran luz (cal: -1 izquierda, 1 derecha, 2 abajo; lun: luz de luna arriba)."""
    p = rnd.randrange(3); q = k.sub(gr=[s.vi[p]] + ([s.va[p]] if alto else [])); q.z = k.z + 1; C = {n: sc(c, tono) for n, c in VER.items()}
    for dx, dy, f in ((0, 0, bola), (rnd.uniform(-.4, .4), rnd.uniform(-.3, .3), bola * .78)): q.disc(x + dx * r, y + dy * r, r * f, C['o'], ry=r * f * .86, step=0)
    if bola < .7:                                                              # copa con bultos: la silueta no es un circulo
        for j in range(5): b = 6.2832 * j / 5 + rnd.uniform(-.4, .4); f = rnd.uniform(.26, .42); q.disc(x + r * (.92 - f) * math.cos(b), y + r * (.80 - f * .8) * math.sin(b), r * f, C['o'], ry=r * f * .8, step=0)
    q.z += 1; n = max(5, int(8 * den)); l *= 1.22
    for i in range(n): a = 6.2832 * (i + rnd.uniform(-.3, .3)) / n; d = r * rnd.uniform(.74, 1.0); hoja(q, x + d * math.cos(a), y + d * .86 * math.sin(a), l * rnd.uniform(.8, 1.3), math.degrees(a) + rnd.uniform(-50, 50), mix(C['o'], C['m'], rnd.random() * .8), **(dict(gr=s.hj[i % 3]) if i % 2 else {}))
    q.z += 1
    for i in range(max(4, int(6 * den))): a, d = rnd.uniform(0, 6.28), r * .72 * math.sqrt(rnd.random()); hoja(q, x + d * math.cos(a), y + d * .86 * math.sin(a), l * rnd.uniform(.8, 1.25), rnd.uniform(-70, 70), mix(C['m'], C['c'], rnd.random() * .7), **(dict(gr=s.hj[i % 3]) if i % 2 else {}))
    q.z += 1
    if cal:
        b = {-1: 3.5, 1: -.35, 2: -1.57}[cal]
        for i in range(max(3, int(5 * den))): a, d = b + rnd.gauss(0, .55), r * rnd.uniform(.45, .92); hoja(q, x + d * math.cos(a), y + d * .86 * math.sin(a), l * rnd.uniform(.7, 1.1), rnd.uniform(-60, 60), mix(C['c'], C['cal'], rnd.uniform(.35, 1)), gr=s.hj[i % 3])
    if lun:
        for i in range(max(2, int(4 * den))): a, d = 1.57 + rnd.gauss(0, .6), r * rnd.uniform(.5, .95); hoja(q, x + d * math.cos(a), y + d * .86 * math.sin(a), l * rnd.uniform(.7, 1.1), rnd.uniform(-50, 50), mix(C['c'], C['lun'], rnd.uniform(.4, 1)), gr=s.hj[i % 3])
    k.z = max(k.z, q.z)
RAMAS = ((0, 60, 17, 0), (-23, 58, 15, 0), (22, 60, 16, 0), (-33, 73, 13, 0), (32, 76, 14, 1), (-15, 78, 17, 1), (14, 82, 17, 1), (0, 95, 14, 1), (-26, 88, 11, 1))
def arbol(s, k, x, y, h, rnd, cal=1, tono=1.0, den=1.0, tierra=True, bola=.80):
    """arbol de banqueta: tronco quieto, ramas y racimos que se mecen."""
    viento(s); e = h / 110; u = lambda a, b: (x + a * e, y + b * e); w = e
    if tierra: k.disc(x, y + .3, 9 * e, (.030, .026, .026), ry=1.3 * e)
    k.poly([u(-4.2, 0), u(-2.6, 7), u(-2.1, 40), u(-1.0, 50), u(2.2, 50), u(2.4, 40), u(2.9, 7), u(4.8, 0)], TR); k.z += 1
    for a, b, r, al in RAMAS: k.line(*u(.4 * (a > 0) - .2, 38 + abs(a) * .1), *u(a * .86, b - r * .2), (2.0 - abs(a) * .020) * w, TR, step=0)
    k.line(*u(1.7 * (1 if cal != -1 else -1), 4), *u(1.3 * (1 if cal != -1 else -1), 40), .8 * w, TH, step=0); l = max(3.4 * e, 2.2)
    for a, b, r, al in sorted(RAMAS if den > .8 else [(a, b, r * 1.34, al) for a, b, r, al in (RAMAS[1], RAMAS[2], RAMAS[5], RAMAS[6])], key=lambda q: -q[1]): racimo(s, k, *u(a + rnd.uniform(-3, 3), b + rnd.uniform(-2, 2)), r * e * rnd.uniform(.92, 1.12), rnd, l, al, cal if (a * cal > -6 and b < 86) or b < 66 else 0, 1 if b > 80 else 0, den, tono, bola=bola)
    s.copas.append((k, x, y, h))
def caidas(s):
    """hojas que se sueltan: bajan flotando de lado a lado y dando vueltas. Cuatro grupos para todos los arboles."""
    G = [s.L.group() for _ in range(4)]; rnd = random.Random(3); u = BAR / 4
    for k, x, y, h in s.copas:
        for i, g in enumerate(G): q = k.sub(gr=g); q.z = k.z + 5; a = rnd.uniform(-.34, .34) * h; o = hoja(q, x + a, y + h * .62, rnd.uniform(3.0, 4.2) * max(.8, h / 110), rnd.uniform(0, 180), rnd.choice(((.42, .27, .09), (.50, .34, .12), (.24, .22, .10))), w=.46); k.z = q.z
    for i, g in enumerate(G):
        D = 44 + 3 * i; A = 9 + 2 * i; sg = 1 if i % 2 else -1; X = [sg * A * (1 if j % 2 else -1) * (.5 if j == 0 else 1) - 3 for j in range(3)]; dx = sum(X)      # baja tres tiempos meciendose, se apaga y vuelve a la copa
        s.compas([(4 * i + m, t, q) for m, t, q in [(0, 1007, alf_(g, 1, .12)), (0, 901, mov_(g, 0, -D, 3 * u, 0)), (12, 1007, alf_(g, 0, .25)), (15, 901, mov_(g, -dx, D, 0, 0))] + [(4 * j, 901, mov_(g, x, 0, u, 13)) for j, x in enumerate(X)] + [(4 * j, 1346, rot_(g, None, sg * (150 if j % 2 else -70), u, 13)) for j in range(3)]]); s.T.alpha(.06, g, 0)
        if i: s.T.move(.06, g, dx, -D, 0)                                      # las que empiezan despues pasan primero por su vuelta a la copa
# ---------------------------------------------------------------- arboles, faroles y sus reflejos
FAROL = [(-75.7 - 25 + 311.58 * (tq(44, 4 + 8 * n) - T0) / 1.3) for n in range(-2, 9)]   # la cabeza del farol pasa sobre el cubo en los tiempos 2 y 4 de cada compas
# ---------------------------------------------------------------- clima
def lluvia(s):
    """tres cortinas de lluvia (lejos, en medio y pegada a la camara). Cada una son las mismas rayas que bajan y vuelven a empezar sin que se note."""
    rnd = random.Random(77)
    for zl, z, n, H, D, l, w, c, v, W in ((-3, -480, 26, 190, .40, 11, .34, (.62, .68, .78), .20, 470), (1, 300, 22, 190, .29, 21, .46, (.72, .78, .88), .30, 470), (7, 900, 9, 230, .215, 44, .80, (.80, .86, .95), .20, 480)):
        dx = H * .20; g = s.L.group(); k = s.ink(INF, -421, 421, zl, z=z, gr=[g], ky=1.); a = 78.7
        for _ in range(n):
            x, y = rnd.uniform(-W, W), rnd.uniform(-170, -170 + H); e = rnd.uniform(.7, 1.25)
            for j in range(3 if H < 200 else 3): k.rect(x + j * dx, y + j * H, l * e, w, c, rot=-a, step=0, ch=s.ve(v))
        s.bucle(D + .004, [(0, 901, mov_(g, dx, H, 0, 0)), (.0, 901, mov_(g, -dx, -H, D, 0))])
def aves(s):
    """parvada que cruza frente a la luna batiendo las alas."""
    A, B = s.L.group(), s.L.group(); rnd = random.Random(4); k = s.movil(tq(44, 10), tq(47, 0), 330, -330, -3, z=-1000, ky=1.); O = (.030, .037, .050)
    for x, y, e in ((0, 196, 1), (19, 203, .9), (22, 186, .95), (40, 207, .85), (44, 181, .85), (62, 172, .8)): k.disc(x, y, 3.4 * e, O, ry=.95 * e); k.tri((x - 3.0 * e, y + .3 * e), (x - 5.0 * e, y), (x - 3.0 * e, y - .4 * e), O); k.sub(gr=A).disc(x + 1.0 * e, y + 1.9 * e, 4.4 * e, O, ry=.85 * e, rot=66); k.sub(gr=B).disc(x + 1.8 * e, y + 1.8 * e, 4.0 * e, sc(O, 1.5), ry=.75 * e, rot=48)
    s.compas([(0, 1346, rot_(A, None, -92, .22, 13)), (2, 1346, rot_(A, None, 92, .21, 13)), (0, 1346, rot_(B, None, -84, .23, 13)), (2, 1346, rot_(B, None, 84, .20, 13))], 4); s.T.move(tq(44, 10), k.gm, 0, 16, 1.6, 13); s.T.move(tq(44, 10) + 1.6, k.gm, 0, -10, 2.0, 13)
