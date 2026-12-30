"""util.py: cosas sueltas hechas en 3D (metros; el plano de juego es y=0, x a la derecha, z arriba). S: escena de b3."""
import math, random
from mathutils import Vector, noise
def follaje(S, m, c, R, n, t=.16, sy=1., sz=1., ms=None):
    """nube de hojas: n hojitas (rombos) repartidas en un elipsoide, mas en la orilla."""
    r = S.rnd
    for i in range(n):
        while True:
            d = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
            if .05 < d.length < 1: break
        d = d.normalized() * d.length ** .45; p = Vector(c) + Vector((d.x * R, d.y * R * sy, d.z * R * sz)); u = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized(); v = u.orthogonal().normalized(); q = t * r.uniform(.6, 1.35); S.cuad(m if not ms or r.random() < .6 else r.choice(ms), p - u * q, p + v * q * .55, p + u * q, p - v * q * .55)
def rama(S, m, a, d, L, g, n, hojas, r):
    """tronco que se va dividiendo; hojas: lista donde se apuntan las puntas."""
    p = Vector(a); d = Vector(d).normalized(); k = 3
    for i in range(k): q = p + d * L / k; S.viga(m, p, q, g * (1 - .12 * i), 7, g * (1 - .12 * (i + 1))); p = q; d = (d + Vector((r.uniform(-.16, .16), r.uniform(-.16, .16), r.uniform(-.02, .12)))).normalized()
    if n == 0: hojas.append(p); return
    for i in range(r.choice((2, 3, 3))): e = (d + Vector((r.uniform(-.85, .85), r.uniform(-.7, .7), r.uniform(-.05, .45)))).normalized(); rama(S, m, p, e, L * r.uniform(.62, .82), g * .62, n - 1, hojas, r)
def arbol(S, x, y, z, alto=5., m='tronco', h='hoja', copa=1.05, n=260, niv=2, hs=None, t=.17, sz=.75):
    H = []; rama(S, m, (x, y, z), (0, 0, 1), alto * .42, alto * .032, niv, H, S.rnd); [follaje(S, h, p, copa * S.rnd.uniform(.8, 1.2), n, t, 1, sz, hs) for p in H]; return H
def roca(S, m, c, r, sx=1, sy=1, sz=1, k=.35, e=1.2, n=16, semilla=0):
    """bola deformada con ruido, aplastada: piedra."""
    V = []; j_ = max(6, n * 2 // 3); o = Vector((semilla * 7.3, semilla * 3.1, 0))
    for j in range(j_ + 1):
        for i in range(n): a, b = math.pi * j / j_, 2 * math.pi * i / n; d = Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))); q = 1 + k * (noise.noise(d * e + o) + .5 * noise.noise(d * e * 2.3 + o)); V.append((c[0] + d.x * q * r * sx, c[1] + d.y * q * r * sy, c[2] + d.z * q * r * sz))
    S.malla(m, V, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(j_) for i in range(n)])
def aro(S, m, c, R, r, n=24, k=6, eje='y', a0=0, a1=2 * math.pi):
    """dona (o arco) alrededor del eje y (de frente) o z (acostada)."""
    P = []
    for i in range(n + 1): a = a0 + (a1 - a0) * i / n; P.append((c[0] + R * math.cos(a), c[1], c[2] + R * math.sin(a)) if eje == 'y' else (c[0] + R * math.cos(a), c[1] + R * math.sin(a), c[2]))
    for p, q in zip(P, P[1:]): S.viga(m, p, q, r, k)
def torno(S, m, x, y, P, n=20):
    """solido de revolucion parado en (x, y): P [(radio, z)]."""
    V = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z) for r, z in P for i in range(n)]
    S.malla(m, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))])
def cajab(S, m, x0, x1, y0, y1, z0, z1, b=.04):
    """caja con los cantos biselados (en el perfil de frente)."""
    S.prisma(m, [(x0 + b, z0), (x1 - b, z0), (x1, z0 + b), (x1, z1 - b), (x1 - b, z1), (x0 + b, z1), (x0, z1 - b), (x0, z0 + b)], y0 + b, y1); S.prisma(m, [(x0 + 2 * b, z0 + b), (x1 - 2 * b, z0 + b), (x1 - b, z0 + 2 * b), (x1 - b, z1 - 2 * b), (x1 - 2 * b, z1 - b), (x0 + 2 * b, z1 - b), (x0 + b, z1 - 2 * b), (x0 + b, z0 + 2 * b)], y0, y0 + b)
# ---------------------------------------------------------------- calle y obra
def cono(S, x, z=0., k=1., y=0.):
    S.mat('naranja', (.85, .16, .03), .5, tex='ruido', esc=2., k=.35); S.mat('reflejante', (.86, .86, .84), .35); S.mat('goma', (.03, .03, .032), .8); S.caja('goma', x - .27 * k, x + .27 * k, y - .27 * k, y + .27 * k, z, z + .05 * k); torno(S, 'naranja', x, y, [(.205 * k, z + .05 * k), (.15 * k, z + .30 * k)]); torno(S, 'reflejante', x, y, [(.152 * k, z + .30 * k), (.112 * k, z + .47 * k)]); torno(S, 'naranja', x, y, [(.113 * k, z + .47 * k), (.085 * k, z + .60 * k)]); torno(S, 'reflejante', x, y, [(.086 * k, z + .60 * k), (.066 * k, z + .69 * k)]); torno(S, 'naranja', x, y, [(.067 * k, z + .69 * k), (.035 * k, z + .84 * k), (.03 * k, z + .86 * k)])
def cajon(S, x0, x1, z0, z1, d=1., m='tabla'):
    """caja de madera con marcos, tablas y clavos."""
    S.mat('tabla', (.30, .185, .095), .72, tex='madera', esc=1.1, bump=.25); S.mat('tabla2', (.42, .27, .145), .68, tex='madera', esc=1.4, bump=.25); S.mat('hueco', (.02, .015, .012), .9); S.mat('clavo', (.25, .24, .23), .4, .8); b = .11; S.caja('hueco', x0 + .03, x1 - .03, -.02, d, z0 + .03, z1 - .03); n = max(3, round((z1 - z0) / .24)); h = (z1 - z0) / n
    for i in range(n): S.caja(m, x0 + .03, x1 - .03, -.05, .02, z0 + i * h + .012, z0 + (i + 1) * h - .012)
    for a, c, e, g in ((x0, x1, z0, z0 + b), (x0, x1, z1 - b, z1), (x0, x0 + b, z0 + b, z1 - b), (x1 - b, x1, z0 + b, z1 - b)): S.caja('tabla2', a, c, -.11, -.04, e, g)
    S.prisma('tabla2', [(x0 + b, z0 + b), (x0 + b + .13, z0 + b), (x1 - b, z1 - b - .0), (x1 - b - .13, z1 - b)], -.10, -.045); S.caja('tabla2', x0, x1, -.11, d, z1 - .035, z1 + .0); [S.bola('clavo', (a, -.115, c), .018, 6, 4) for a in (x0 + .055, x1 - .055) for c in (z0 + .055, z1 - .055)]
def jersey(S, x0, x1, z=0., h=1.):
    """muro de concreto de obra con franjas reflejantes."""
    S.mat('concreto', (.36, .345, .32), .82, tex='concreto', esc=.9, bump=.35); S.mat('naranja', (.85, .16, .03), .5, tex='ruido', esc=2., k=.35); S.mat('reflejante', (.86, .86, .84), .35)
    P = [(-.32, z), (-.32, z + .09 * h), (-.17, z + .36 * h), (-.10, z + h - .03), (-.07, z + h), (.07, z + h), (.10, z + h - .03), (.17, z + .36 * h), (.32, z + .09 * h), (.32, z)]; S.prismax('concreto', P, x0 + .015, x1 - .015); n = int((x1 - x0) / .36)
    for i in range(n): a = x0 + .12 + i * .36; m = 'naranja' if i % 2 else 'reflejante'; yy = lambda q: -.172 + (.07) * (q - .36 * h) / (.64 * h); lo, hi = .50 * h, .78 * h; S.cuad(m, (a, yy(lo) - .006, z + lo), (a + .30, yy(lo) - .006, z + lo), (min(x1 - .05, a + .42), yy(hi) - .006, z + hi), (a + .12, yy(hi) - .006, z + hi))
def valla(S, x, z=0., w=1.5):
    """barrera de obra con tablas a rayas y lampara."""
    S.mat('naranja', (.85, .16, .03), .5, tex='ruido', esc=2., k=.35); S.mat('reflejante', (.86, .86, .84), .35); S.mat('fierro', (.16, .155, .15), .45, .7, tex='metal', esc=1.5); S.emi('ambar', (1, .36, .03), 3.2)
    for sg in (-1, 1): a = x + sg * w * .40; S.viga('fierro', (a, -.28, z), (a, 0, z + 1.0), .022, 6); S.viga('fierro', (a, .28, z), (a, 0, z + 1.0), .022, 6)
    for h in (.42, .74):
        n = int(w / .2)
        for i in range(n): a = x - w / 2 + i * w / n; S.prisma('naranja' if i % 2 else 'reflejante', [(a, z + h), (a + w / n, z + h), (a + w / n, z + h + .2), (a, z + h + .2)], -.13, -.09) if i in (0, n - 1) else S.prisma('naranja' if i % 2 else 'reflejante', [(a - .05, z + h), (a + w / n - .05, z + h), (a + w / n + .05, z + h + .2), (a + .05, z + h + .2)], -.13, -.09)
    for sg in (-1, 1): a = x + sg * w * .40; S.caja('fierro', a - .05, a + .05, -.05, .05, z + 1.0, z + 1.06); S.bola('ambar', (a, 0, z + 1.13), .085, 12, 8)
def varillas(S, x, n=3, z=0., p=.62, h=.95):
    """concreto roto con varillas de acero dobladas: pica."""
    r = S.rnd; S.mat('concreto', (.36, .345, .32), .82, tex='concreto', esc=.9, bump=.35); S.mat('oxido', (.30, .115, .045), .7, .5, tex='metal', esc=3., k=.8); S.mat('punta', (.72, .66, .60), .3, .9); w = n * p
    for i in range(n * 2): roca(S, 'concreto', (x - w / 2 + (i + .5) * w / (n * 2), r.uniform(-.1, .2), z + .08), r.uniform(.17, .25), 1, 1, .75, .45, 1.6, 10, i + r.random() * 50)
    for i in range(n):
        a = x - w / 2 + (i + .5) * p
        for q, hh, dx in ((0, h, r.uniform(-.05, .05)), (-.17, h * .62, -.12), (.17, h * .70, .13)): P = [(a + q, 0, z), (a + q + dx * .3, -.02, z + hh * .5), (a + q + dx, -.03, z + hh - .10)]; S.tubo('oxido', P, .032, 7); S.viga('punta', P[-1], (a + q + dx * 1.25, -.03, z + hh), .032, 7, .004)
def tarima(S, x0, x1, z0, z1, d=1.1):
    """pila de tubos de concreto acostados, con cinchos y una plancha de acero encima."""
    S.mat('concreto', (.36, .345, .32), .82, tex='concreto', esc=.9, bump=.35); S.mat('plancha', (.24, .235, .23), .42, .85, tex='metal', esc=.8, k=.6); S.mat('hueco', (.02, .015, .012), .9); h = z1 - z0 - .07; R = h / 2 if h < 1.3 else h / 4; n = max(1, round((x1 - x0) / (2 * R + .02))); R_ = (x1 - x0) / n / 2
    for j in range(1 if h < 1.3 else 2):
        for i in range(n): c = (x0 + R_ * (2 * i + 1), 0, z0 + R + j * 2 * R); q = 26; V = [(c[0] + e * R_ * math.cos(2 * math.pi * k / q), y, c[2] + e * R * math.sin(2 * math.pi * k / q)) for y in (-.12, d) for e in (1., .80) for k in range(q)]; F = [(k, (k + 1) % q, q + (k + 1) % q, q + k) for k in range(q)] + [(k, 2 * q + k, 2 * q + (k + 1) % q, (k + 1) % q) for k in range(q)] + [(q + k, q + (k + 1) % q, 3 * q + (k + 1) % q, 3 * q + k) for k in range(q)]; S.malla('concreto', V, F); S.cuad('hueco', *[(c[0] + .82 * R_ * math.cos(2 * math.pi * k / q), d * .8, c[2] + .82 * R * math.sin(2 * math.pi * k / q)) for k in range(q)])
    S.caja('plancha', x0 - .02, x1 + .02, -.2, d, z1 - .07, z1); [S.bola('plancha', (x0 + .1 + i * .3, -.2, z1 - .035), .02, 6, 4) for i in range(int((x1 - x0) / .3))]
def tambo(S, x, z=0.):
    """tambo de lata con lumbre (la flama se pinta en el juego)."""
    S.mat('lata', (.14, .055, .035), .55, .7, tex='metal', esc=1.6, k=.9); S.emi('brasa', (1, .20, .02), 3); torno(S, 'lata', x, 0, [(.29, z), (.30, z + .02), (.30, z + .27), (.315, z + .29), (.30, z + .31), (.30, z + .56), (.315, z + .58), (.30, z + .60), (.30, z + .84), (.31, z + .86)], 26); torno(S, 'brasa', x, 0, [(.27, z + .84), (.27, z + .866)])
    for i in range(5):
        for j in range(2): S.caja('brasa', x - .21 + i * .10, x - .21 + i * .10 + .045, -.32 + .06 * abs(i - 2) ** 1.4 * .5, -.2, z + .10 + j * .28, z + .16 + j * .28)
def farol(S, x, y, z=0., h=5., luz=900, brazos=2):
    S.mat('forja', (.035, .037, .040), .4, .8, tex='metal', esc=2.); S.emi('bombilla', (1, .62, .28), 3.4); torno(S, 'forja', x, y, [(.20, z), (.20, z + .25), (.12, z + .35), (.085, z + .9), (.075, z + 1.0), (.055, z + 1.1), (.05, z + h - .5), (.08, z + h - .45), (.04, z + h - .3)], 14)
    for sg in ((-1, 1) if brazos == 2 else (1,)):
        P = [(x, y, z + h - .75), (x + sg * .25, y, z + h - .52), (x + sg * .52, y, z + h - .50), (x + sg * .62, y, z + h - .62)]; S.tubo('forja', P, .026, 6); c = (x + sg * .62, y, z + h - .95); torno(S, 'forja', c[0], c[1], [(.03, c[2] + .36), (.19, c[2] + .20), (.20, c[2] + .17)]); torno(S, 'bombilla', c[0], c[1], [(.15, c[2] + .17), (.165, c[2] + .02), (.09, c[2] - .13), (.02, c[2] - .15)]); S.punto((c[0], c[1] - .3, c[2] - .2), (1, .70, .38), luz * .5, .15)
def musgo(S, m, x0, x1, y, z0, z1, n, r=.12):
    """manchas de musgo: racimos de bolitas aplastadas."""
    q = S.rnd
    for _ in range(n):
        a, b = q.uniform(x0, x1), q.uniform(z0, z1)
        for _ in range(q.randrange(7, 15)): S.bola(m, (a + q.gauss(0, r * 1.6), y, b + q.gauss(0, r * .8)), r * q.uniform(.25, .6), 7, 5, 1, .25, .8)
def baranda(S, x0, x1, y, z=0., h=1.1):
    S.mat('forja', (.035, .037, .040), .4, .8, tex='metal', esc=2.); n = round((x1 - x0) / 2.5); w = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * w; torno(S, 'forja', a, y, [(.075, z), (.075, z + .12), (.045, z + .18), (.045, z + h - .05), (.075, z + h), (.075, z + h + .05), (.02, z + h + .14)], 10); [S.viga('forja', (a, y, z + q), (a + w, y, z + q), g, 6) for q, g in ((h, .035), (h - .16, .018), (.16, .02))]
        for j in range(1, 12): S.viga('forja', (a + j * w / 12, y, z + .16), (a + j * w / 12, y, z + h - .16), .012, 4)
        for j in range(6): aro(S, 'forja', (a + (j * 2 + 1) * w / 12, y, z + h - .08), .07, .010, 10, 4)
def banca(S, x, y, z=0., w=1.8):
    S.mat('forja', (.035, .037, .040), .4, .8, tex='metal', esc=2.); S.mat('tabla2', (.42, .27, .145), .68, tex='madera', esc=1.4, bump=.25)
    for i in range(4): S.caja('tabla2', x - w / 2, x + w / 2, y - .42 + i * .11, y - .33 + i * .11, z + .44, z + .475)
    for i in range(4): S.caja('tabla2', x - w / 2, x + w / 2, y + .06 + i * .02, y + .09 + i * .02, z + .54 + i * .11, z + .63 + i * .11)
    for sg in (-1, 1): a = x + sg * (w / 2 - .15); S.tubo('forja', [(a, y - .45, z), (a, y - .40, z + .43), (a, y + .02, z + .43), (a, y + .14, z + .98)], .025, 6); S.viga('forja', (a, y + .02, z + .43), (a, y + .15, z), .025, 6); aro(S, 'forja', (a, y - .30, z + .56), .11, .018, 12, 5)
def maceta(S, x, y, z=0., w=1.3, h=.55, n=500, arb=0):
    S.mat('piedra2', (.30, .285, .265), .8, tex='concreto', esc=1.2, bump=.3); S.mat('tierra', (.05, .035, .025), .95); S.mat('hoja', (.055, .095, .028), .55); S.mat('hoja2', (.095, .13, .035), .55); cajab(S, 'piedra2', x - w / 2, x + w / 2, y, y + 1, z, z + h, .05); S.caja('piedra2', x - w / 2 - .05, x + w / 2 + .05, y - .05, y + 1.05, z + h - .02, z + h + .07); S.caja('tierra', x - w / 2 + .1, x + w / 2 - .1, y + .1, y + .9, z + h, z + h + .08); [follaje(S, 'hoja', (x + q * w, y + .4, z + h + .28), .34, n // 3, .075, 1, .8, ['hoja2']) for q in (-.28, 0, .28)]
# ---------------------------------------------------------------- cloaca
def tubazo(S, x0, x1, z0, z1, y=0.):
    """tubo grueso de fierro acostado, con bridas y tornillos: sirve de bloque."""
    S.mat('tubof', (.115, .125, .115), .42, .8, tex='metal', esc=.9, k=.8); S.mat('oxido', (.30, .115, .045), .7, .5, tex='metal', esc=1.5, k=.8); R = (z1 - z0) / 2; c = (z0 + z1) / 2; S.viga('tubof', (x0 + .02, y + R * .4, c), (x1 - .02, y + R * .4, c), R * .93, 34)
    for a in (x0, (x0 + x1) / 2 - .11, x1 - .22): S.viga('oxido', (a, y + R * .4, c), (a + .22, y + R * .4, c), R, 34); [S.viga('tubof', (a - .02, y + R * .4 + R * .86 * math.cos(t), c + R * .86 * math.sin(t)), (a + .25, y + R * .4 + R * .86 * math.cos(t), c + R * .86 * math.sin(t)), .035, 6) for t in [math.pi + i * math.pi / 5 for i in range(-3, 4)]]
def tambot(S, x, z=0.):
    """tambo de quimicos, abollado y goteando acido."""
    S.mat('amarillo', (.46, .33, .03), .5, .3, tex='metal', esc=1.6, k=.8); S.mat('negro_', (.004, .005, .004), 1.); S.emi('acido', (.35, 1, .06), 1.5); torno(S, 'amarillo', x, .1, [(.29, z), (.30, z + .02), (.30, z + .30), (.32, z + .32), (.30, z + .34), (.30, z + .62), (.32, z + .64), (.30, z + .66), (.30, z + .93), (.32, z + .95), (.30, z + .97)], 28); S.prisma('negro_', [(x - .15, z + .36), (x + .15, z + .36), (x, z + .60)], -.215, -.205); S.prisma('acido', [(x - .018, z + .43), (x + .018, z + .43), (x + .03, z + .54), (x - .03, z + .54)], -.225, -.215); S.bola('acido', (x, -.22, z + .40), .02, 8, 6); torno(S, 'acido', x, .1, [(.27, z + .94), (.27, z + .975)])
    for a, b, l in ((-.2, .97, .35), (-.12, .97, .18), (.17, .97, .5)): S.viga('acido', (x + a, -.2 + abs(a) * .5, z + b), (x + a, -.215 + abs(a) * .5, z + b - l), .022, 6, .035)
def reja(S, x, n=3, z=0., p=.62):
    """reja de coladera arrancada: barrotes torcidos y afilados."""
    r = S.rnd; S.mat('tubof', (.115, .125, .115), .42, .8, tex='metal', esc=.9, k=.8); S.mat('punta', (.72, .66, .60), .3, .9); w = n * p; S.caja('tubof', x - w / 2, x + w / 2, -.12, .12, z, z + .09)
    for i in range(n * 3): a = x - w / 2 + (i + .5) * w / (n * 3); h = (.95, .62, .70)[i % 3] * r.uniform(.92, 1.0); d = r.uniform(-.08, .08); S.viga('tubof', (a, 0, z + .05), (a + d * .5, 0, z + h * .6), .035, 7); S.viga('tubof', (a + d * .5, 0, z + h * .6), (a + d, -.02, z + h - .13), .035, 7); S.viga('punta', (a + d, -.02, z + h - .13), (a + d * 1.2, -.02, z + h), .035, 7, .004)
    S.viga('tubof', (x - w / 2 + .05, 0, z + .34), (x + w / 2 - .05, 0, z + .36), .022, 6)
def colgantes(S, x, n, z, p=.62):
    """barrotes y sales que cuelgan del techo."""
    r = S.rnd; S.mat('sal', (.34, .31, .22), .5, tex='concreto', esc=1.5, bump=.4); S.mat('punta', (.72, .66, .60), .3, .9); w = n * p; S.caja('sal', x - w / 2, x + w / 2, -.1, .2, z - .06, z + .15)
    for i in range(n * 3): a = x - w / 2 + (i + .5) * w / (n * 3); h = (.95, .55, .68)[i % 3] * r.uniform(.92, 1.); S.viga('sal', (a, 0, z), (a, 0, z - h * .55), .085, 8, .05); S.viga('sal', (a, 0, z - h * .55), (a, 0, z - h), .05, 8, .004)
