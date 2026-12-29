"""Escenario 1: la recta de salida vista hacia adelante. Luna enorme detras del arco de acero, ciudad, puente con el tren, arboles, faroles, muros con flechas, publico y asfalto mojado.
Medidas en metros. Cada adorno tiene su movimiento; los bucles son compartidos (un grupo de triggers mueve todos los arboles, otro todas las flechas...)."""
from guion import *
from carrera import tira
LUNA = (62, 138, 41)                                                           # luna: x, y sobre el horizonte, radio
ACE, ACL, ACH = (.040, .036, .050), (.098, .088, .116), (.250, .226, .284)     # acero: sombra, cara y canto con luz
ROV, ROS = (1, .16, .25), (.42, .045, .085)                                    # rojo encendido y apagado
MARES = ((-.32, .42, .27, 5), (.10, .40, .17, 3), (.34, .18, .22, 4), (.66, .33, .10, 2), (.56, -.06, .15, 3), (.38, -.20, .10, 2), (-.62, .16, .24, 5), (-.60, -.10, .17, 3), (-.46, -.34, .12, 2), (-.18, -.34, .18, 4), (-.10, .74, .09, 2), (.14, .75, .07, 2), (-.18, .08, .13, 3))
CRATERES = ((-.08, -.70, .060), (-.27, .12, .045), (-.50, .10, .035), (.30, -.46, .055), (.46, -.52, .042), (.10, -.54, .048), (.22, -.70, .042), (.02, -.14, .032), (.72, -.32, .045), (-.32, -.62, .048), (.38, .60, .036), (.60, .58, .032), (.86, .06, .030), (-.78, .42, .034), (-.12, -.88, .034), (.52, -.72, .034), (.16, .02, .028))
def luna(P, k, x, y, r):
    """luna llena: mares de borde nitido en tres tonos, crateres con su sombra, rayos y el borde oscurecido."""
    s = P.v; rnd = random.Random(17); s.luz(k, x, y, r * 4.4, r * 4.0, (.46, .40, .50), .30); s.luz(k, x, y, r * 2.3, r * 2.3, (.78, .70, .76), .30); s.luz(k, x, y, r * 1.42, r * 1.42, (1, .94, .92), .58); k.disc(x, y, r + .6, (.80, .74, .75)); k.disc(x - .3, y + .3, r - .6, (.925, .885, .860)); k.disc(x - r * .05, y + r * .05, r * .90, (.970, .938, .908)); c = lambda a, b, e, col, ch=None: k.disc(x + a * r, y + b * r, e * r, col, ry=e * r * .88, step=0, **({'ch': ch} if ch else {}))
    for f_, col, e in ((1.0, (.845, .795, .795), 1.28), (.9, (.755, .705, .725), 1.0), (.8, (.675, .625, .660), .56)):
        k.z += 1; R = random.Random(5)
        for a, b, m, n in MARES:
            for j in range(n): u, v = R.uniform(0, 6.28), R.uniform(.1, .85); A, B = a + m * v * math.cos(u) * f_, b + m * v * .8 * math.sin(u) * f_; w = m * R.uniform(.42, .72) * e; d = math.hypot(A, B); w = min(w, .96 - d); (c(A, B, w, col) if w > .02 else None)
    k.z += 1; [k.line(x - .08 * r, y - .70 * r, x + (-.08 + l * math.cos(a)) * r, y + (-.70 + l * math.sin(a)) * r, .55, (1, .985, .96), step=0, ch=s.ve(.42)) for a, l in ((.35, .5), (.8, .7), (1.2, .55), (1.75, .8), (2.2, .5), (2.75, .55))]
    for a, b, m in CRATERES: k.disc(x + a * r, y + b * r, m * r, (.80, .75, .755)); k.disc(x + a * r - m * r * .22, y + b * r + m * r * .22, m * r * .76, (.995, .975, .950))
    s.luz(k, x + .52 * r, y - .50 * r, r * .72, r * .72, (.56, .50, .58), .30)
def nubarron(s, k, x, y, w, h, rnd, claro, medio, oscuro, gr, luz_, n=7):
    """cumulo: lobulos grandes con copetes chicos en el borde de arriba (primero la luz del borde, luego el cuerpo) y la base deshecha en bruma."""
    q = k.sub(gr=gr); q.z = k.z + 1; rf = rnd.uniform(0, 6); per = lambda u: max(0, 1 - u * u) ** .55 * (.66 + .34 * math.sin(3.6 * u + rf)); B = []; a0 = math.atan2(luz_[1] - y - h * .4, luz_[0] - x)
    for i in range(n): u = -1 + 2 * (i + .5) / n + rnd.uniform(-.06, .06); R = h * (.20 + .24 * per(u)) * rnd.uniform(.85, 1.15); B.append((x + u * w * .46, y + h * per(u) * .62 - R * .25, R))
    P_ = [(X + R * .78 * math.cos(a), Y + R * .74 * math.sin(a), R * rnd.uniform(.22, .44)) for X, Y, R in B for a in [math.radians(v + rnd.uniform(-9, 9)) for v in (18, 52, 88, 122, 158)] if rnd.random() < .92]; dx, dy = math.cos(a0), math.sin(a0)
    for X, Y, R in P_: q.disc(X + dx * .7, Y + max(.2, dy) * .9, R, mix(medio, claro, rnd.uniform(.55, 1)), ry=R * .90, step=0)
    q.z += 1
    for X, Y, R in B: q.disc(X + dx * .6, Y + .7, R, mix(medio, claro, .65), ry=R * .88, step=0)
    q.z += 1
    for X, Y, R in P_: q.disc(X - dx * R * .10, Y - R * .14, R * .95, medio, ry=R * .86, step=0)
    q.z += 1
    for X, Y, R in B: q.disc(X, Y - .3, R - .2, medio, ry=R * .87, step=0)
    q.z += 1
    for X, Y, R in B[::1]: a = a0 + rnd.uniform(-.5, .5); q.disc(X + R * .34 * math.cos(a), Y + R * .30 * max(.1, math.sin(a)), R * .56, mix(medio, claro, .22), ry=R * .46, ch=s.ve(.58), step=0)
    q.z += 1
    for X, Y, R in B: q.disc(X - dx * R * .22, Y - R * .42, R * .88, mix(oscuro, medio, .35), ry=R * .62, ch=s.ve(.58), step=0)
    q.z += 1
    for i in range(6): u = -.84 + .336 * i; q.glow(x + u * w * .5, y - h * .06, w * .20, h * .30, oscuro, ch=s.ve(.76), step=0)
    k.z = max(k.z, q.z)
def cielo(P, t0, t1, W=560, ya=0.0):
    """cielo de noche con degradado, estrellas que titilan, la luna y tres grupos de nubes que caminan. Debajo del horizonte lo tapa el asfalto: ahi no se pinta."""
    s, L, T = P.v, P.L, P.T; k = P.tinta(None, 0, orden=9000); rnd = random.Random(5); k.box(-W, -6, W, 360, (.046, .038, .062)); k.lin((-W, -8), (W, -8), (-W, 190), (.190, .164, .222), ch=s.ve(.76)); k.lin((W, 360), (-W, 360), (W, 130), (.014, .012, .022)); G = [L.group() for _ in range(3)]; x, y, r = LUNA; ST = s.comp('estrellas', 2); k.z += 1
    for i in range(34): a, b = rnd.uniform(-430, 430), rnd.uniform(110, 300); q = k.sub(gr=ST[i % 2]) if i % 3 else k; q.disc(a, b, rnd.choice((.5, .6, .8, 1.0)), (.92, .88, .95), ch=s.ve(rnd.choice((.42, .58, .76))), step=0)
    if s.una('estrellas'): s.bucle(1.9, [(0, 1007, alf_(ST[0], .25, .5)), (.55, 1007, alf_(ST[0], 1, .4)), (.95, 1007, alf_(ST[1], .3, .45)), (1.45, 1007, alf_(ST[1], 1, .4))]); C1, C2, C3 = (.300, .268, .340), (.140, .122, .168), (.066, .056, .084); nb = lambda a, b, w, h, g, n, f_=1, c=2, fi=1.0: nubarron(s, k, a, b, w, h, rnd, sc(C1, f_), sc(C2, .6 + .4 * f_), C3, G[g], (x, y), n)
    for i in range(12): a, b = rnd.uniform(-460, 460), rnd.uniform(60, 260); w = rnd.uniform(80, 170); k.sub(gr=G[i % 2]).glow(a, b, w, w * rnd.uniform(.12, .20), rnd.choice(((.026, .022, .036), (.034, .029, .046), (.150, .130, .180))), ch=s.ve(rnd.choice((.42, .58))), zo=k.z + 1)
    nb(214, 146, 210, 78, 0, 6, 1.4); nb(-236, 150, 300, 104, 1, 7, 1.0); nb(-420, 112, 220, 80, 1, 5, .8); m = k.sub(gr=P.movil('luna')); m.z = k.z + 1; luna(P, m, x, y, r); k.z = m.z
    nb(-40, 98, 210, 58, 2, 6, 1.35); nb(158, 92, 160, 44, 2, 5, 1.6)
    for a, b, w, h, c, v in ((x - 30, y - 9, 58, 5.6, (.066, .056, .084), .76), (x + 18, y - 17, 46, 4.6, (.090, .078, .112), .58), (x + 40, y + 8, 34, 3.4, (.080, .068, .100), .58), (x - 8, y - 24, 70, 7, (.058, .050, .076), .76)): k.sub(gr=G[2]).glow(a, b, w, h, c, ch=s.ve(v), zo=k.z + 1)
    k.z += 2; ya and [T.move(max(.06, t0 - .3), g, dx * ya / 8.1, 0, 0) for g, dx in zip(G, (-46, 34, -78))]; [T.move(t0, g, dx * (t1 - t0) / 8.1, 0, t1 - t0) for g, dx in zip(G, (-46, 34, -78))]; k.lin((-W, -8), (W, -8), (-W, 96), (.250, .217, .286), ch=s.ve(.42)); P.nubes = G
def ciudad(P):
    """dos planos de torres: siluetas en la bruma y torres con pisos, parteluces y ventanas que se prenden y se apagan."""
    s = P.v; rnd = random.Random(8); k = P.tinta(300, 0, orden=5000); x = -470
    while x < 470:
        w = rnd.uniform(16, 38); h = rnd.choice((26, 34, 42, 52, 64, 78)) * rnd.uniform(.8, 1.15); c = sc((.150, .128, .176), rnd.uniform(.80, 1.05)); k.box(x, -8, x + w, h, c)
        if rnd.random() < .45: k.box(x + w * .2, h, x + w * .62, h + rnd.uniform(3, 9), c)
        k.z += 1
        for _ in range(int(w * h / 230)): a, b = x + rnd.uniform(2, w - 5), rnd.uniform(8, h - 3); k.box(a, b, a + rnd.choice((1.8, 3.6, 5.2)), b + 1.7, sc((.86, .66, .44), rnd.uniform(.5, .9)), step=0, ch=s.lz.c)
        x += w + rnd.choice((-3, 0, 2, 7))
    k.lin((-480, -10), (480, -10), (-480, 84), (.235, .205, .268), ch=s.ve(.58)); k = P.tinta(110, 0, orden=4000)
    T_ = ((-214, -160, 206, 1, .92, .66, None, 10), (-150, -112, 128, 1, .74, .50, None, 0), (-66, -36, 96, -1, .76, .50, None, 16), (22, 50, 104, -1, .78, .46, None, 0), (112, 166, 236, -1, 1.0, .72, None, 34), (172, 206, 140, -1, .84, .50, None, 0))
    for a, b, t, l, to, lu, ne, an in sorted(T_, key=lambda q: q[4]): cl.torre(s, k, a, b, t, rnd, l, to, lu, ne, an)
    k.lin((-490, -12), (490, -12), (-490, 66), (.215, .186, .245), ch=s.ve(.76)); r = [int(v * 255 + .5) for v in red(1.9)]
    s.bucle(4 * BEAT, [(0, 1006, dict(k51=s.v2, k45=.05, k46=.10, k47=.60, k7=r[0], k8=r[1], k9=r[2]))] + [(a, 1007, alf_(s.vent[i], v, .06)) for i, a, v in ((0, .1, .0), (0, 1.0, 1), (1, .5, .0), (1, 1.6, 1), (2, .8, .0), (2, 1.3, 1), (3, .3, .0), (3, .7, 1), (4, 1.2, 0), (4, 1.8, 1))]) if s.una('ciudad') else None
def armazon(k, x0, y0, x1, y1, a, n, c=ACL, cs=ACE, w=1.0, hi=ACH, cruz=False):
    """viga de celosia entre dos puntos: dos cordones, montantes y diagonales. a: canto."""
    d = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / d, (y1 - y0) / d; nx, ny = -uy * a / 2, ux * a / 2; p = lambda u, s_: (x0 + (x1 - x0) * u + nx * s_, y0 + (y1 - y0) * u + ny * s_); k.z += 1
    for i in range(n):
        A, B = p(i / n, -1 if i % 2 else 1), p((i + 1) / n, 1 if i % 2 else -1); k.line(*A, *B, w * .62, cs, step=0)
        if cruz: A, B = p(i / n, 1 if i % 2 else -1), p((i + 1) / n, -1 if i % 2 else 1); k.line(*A, *B, w * .62, cs, step=0)
    k.z += 1; [k.line(*p(i / n, -1), *p(i / n, 1), w * .62, c, step=0) for i in range(n + 1)]; k.z += 1; [k.line(*p(0, s_), *p(1, s_), w * 1.25, c, step=0) for s_ in (-1, 1)]; k.z += 1; [k.line(p(0, s_)[0] + (-w * .4 if abs(uy) > .7 else 0), p(0, s_)[1] + (0 if abs(uy) > .7 else w * .4), p(1, s_)[0] + (-w * .4 if abs(uy) > .7 else 0), p(1, s_)[1] + (0 if abs(uy) > .7 else w * .4), w * .36, hi, step=0) for s_ in (-1, 1)]
def flecha(k, x, y, w, h, g, c, ch, dirx=1, **q):
    """un galon > : dos bandas. w: avance de la punta, h: alto total, g: grueso."""
    for sg in (1, -1): k.quad((x - dirx * w / 2, y + sg * h / 2), (x - dirx * w / 2 + dirx * g, y + sg * h / 2), (x + dirx * w / 2, y - sg * .2), (x + dirx * w / 2 - dirx * g, y - sg * .2), c, ch=ch, step=0 if sg < 0 else 1, **q)
def arco(P, z=19, pan='flechas'):
    """arco de acero: patas de celosia, dos vigas, letrero con flechas que corren, lamparas que se turnan, semaforo de tres luces y cables."""
    s, L, T = P.v, P.L, P.T; e = P.u(z); k = P.tinta(z, 4, exacto=True); Y = lambda m: (m - P.H) * e; X = 7.3 * e; g0 = Y(0); w = .055 * e
    for sg in (-1, 1):                                                       # patas: dos postes con celosia, base de concreto y luces rojas en cruz
        x = sg * X; k.box(x - .85 * e, g0 - 1, x + .85 * e, g0 + .55 * e, (.120, .108, .132)); k.box(x - .85 * e, g0 + .47 * e, x + .85 * e, g0 + .58 * e, (.300, .275, .320)); [k.quad((x - .8 * e + i * .4 * e, g0 + .05 * e), (x - .6 * e + i * .4 * e, g0 + .05 * e), (x - .45 * e + i * .4 * e, g0 + .42 * e), (x - .65 * e + i * .4 * e, g0 + .42 * e), (.62, .48, .10), step=0) for i in range(4)]
        armazon(k, x, g0 + .5 * e, x, Y(7.9), .95 * e, 9, w=w * 1.5, cruz=True)
        if sg > 0:
            for j in range(3): y = Y(1.5 + .9 * j); q = k.sub(ch=s.v1); [q.line(x - .30 * e, y - .30 * e, x + .30 * e, y + .30 * e, w * 2.2, ROV), q.line(x - .30 * e, y + .30 * e, x + .30 * e, y - .30 * e, w * 2.2, ROV, step=0)]; k.z = q.z; s.luz(k, x, y, .9 * e, .9 * e, ROV, .42)
        k.box(x - .5 * e, Y(4.1), x + .5 * e, Y(4.4), ACE); k.box(x - .42 * e, Y(4.16), x + .42 * e, Y(4.34), ROV, ch=s.lz.r); s.luz(k, x, Y(4.25), 1.2 * e, .7 * e, ROV, .42)
    armazon(k, -X - .5 * e, Y(7.45), X + .5 * e, Y(7.45), .85 * e, 26, w=w * 1.4); armazon(k, -X, Y(5.35), X, Y(5.35), .42 * e, 30, w=w * 1.1); k.z += 1
    for a in (-5.6, -3.9, 3.9, 5.6): k.line(a * e, Y(7.05), a * e, Y(5.55), w * .8, ACL, step=0)
    P.lam = s.comp('lam', 3)                                      # lamparas rojas de la viga de abajo: se encienden de tres en tres
    for i in range(9): x = (-6.2 + 1.55 * i) * e; q = k.sub(gr=P.lam[i % 3]); k.box(x - .30 * e, Y(5.16), x + .30 * e, Y(5.42), (.13, .025, .040)); q.z = k.z + 1; q.box(x - .27 * e, Y(5.19), x + .27 * e, Y(5.39), ROV, ch=s.lz.r); q.box(x - .20 * e, Y(5.25), x + .20 * e, Y(5.33), (1, .62, .66), ch=s.lz.r); s.luz(q, x, Y(5.28), 1.0 * e, .7 * e, ROV, .42); k.z = q.z
    for x in (-4.5, 4.5): k.box((x - .55) * e, Y(7.36), (x + .55) * e, Y(7.64), (.10, .09, .10)); k.box((x - .5) * e, Y(7.40), (x + .5) * e, Y(7.60), (1, .95, .88), ch=s.lz.b); s.luz(k, x * e, Y(7.5), 2.2 * e, 1.3 * e, (1, .90, .80), .42); s.luz(k, x * e, Y(7.5), .9 * e, .6 * e, (1, .97, .92), .58)
    # letrero
    a, b = 2.3 * e, .82 * e; y = Y(7.35); [k.box(x * e - w, y, x * e + w, y + 1.35 * e, ACL) for x in (-1.6, 1.6)]; k.box(-a - 1.6, y - b - 1.6, a + 1.6, y + b + 1.6, ACH); k.box(-a - .8, y - b - .8, a + .8, y + b + .8, ACE); k.box(-a, y - b, a, y + b, (.030, .018, .026)); P.fle = s.comp('fle', 4, .34)
    for i, ch in enumerate(P.fle): flecha(k, (-1.42 + .95 * i) * e, y, .56 * e, 1.0 * e, .40 * e, ROV, ch)
    s.luz(k, 0, y, a * 1.5, b * 2.6, ROV, .20)
    r = [int(v * 255 + .5) for v in red(1.55)]; s.una('fle') and s.bucle(4 * BEAT / 4 * 2, [(i * .119, 1006, dict(k51=ch, k45=.03, k46=.07, k47=.40, k7=r[0], k8=r[1], k9=r[2])) for i, ch in enumerate(P.fle)] + [(.476 + i * .119, 1006, dict(k51=ch, k45=.03, k46=.07, k47=.40, k7=r[0], k8=r[1], k9=r[2])) for i, ch in enumerate(P.fle)])
    s.una('lam') and s.bucle(BEAT * 1.5, [(i * BEAT / 2 + d, 1007, alf_(g, v, u)) for i, g in enumerate(P.lam) for d, v, u in ((0, .18, .10), (BEAT * .5, 1, .06))])
    # semaforo: caja con tres focos; cada foco tiene su grupo rojo y su grupo verde
    y = Y(4.05); [k.box(x * e - w, y, x * e + w, Y(5.2), ACL) for x in (-1.3, 1.3)]; k.box(-1.95 * e, y - .62 * e, 1.95 * e, y + .62 * e, ACH); k.box(-1.90 * e, y - .57 * e, 1.90 * e, y + .57 * e, (.020, .017, .024)); P.rojo, P.verde = [L.group() for _ in range(3)], L.group()
    for i, g in enumerate(P.rojo):
        x = (-1.2 + 1.2 * i) * e; R = .46 * e; k.disc(x, y, R * 1.08, (.085, .075, .095)); k.disc(x, y, R * .96, (.105, .018, .032)); q = k.sub(gr=g); q.z = k.z; q.disc(x, y, R * .96, ROV); q.disc(x, y, R * .52, (1, .66, .70)); s.luz(q, x, y, R * 3.6, R * 3.2, ROV, .42); v = k.sub(gr=P.verde); v.z = q.z; v.disc(x, y, R * .96, (.16, .94, .48)); v.disc(x, y, R * .52, (.80, 1, .88)); s.luz(v, x, y, R * 4.6, R * 4.0, (.16, .92, .48), .42); k.z = v.z
        k.quad((x - R * 1.1, y + R * .30), (x - R * .8, y + R * .95), (x + R * .8, y + R * .95), (x + R * 1.1, y + R * .30), (.050, .044, .058)) if 0 else None
    return k
def muro(P, X, z0=4.3, z1=17.6, alto=1.35, sg=None):
    """muro negro de la pista en perspectiva: paneles, flechas rojas que corren, tira de luz arriba, focos blancos al pie y malla con postes."""
    s, L = P.v, P.L; sg = 1 if X > 0 else -1; k = P.pared(X, orden=20); W = lambda z, y: P.P(X, y, z); Q = lambda a, b, y0, y1, c, **q: k.quad(W(a, y0), W(b, y0), W(b, y1), W(a, y1), c, **q); S = P.fm = s.comp('fm', 4, .40)
    Q(z0, z1, 0, alto, (.052, .045, .062)); Q(z0, z1, alto * .86, alto, (.105, .092, .122)); Q(z0, z1, 0, alto * .12, (.022, .019, .028)); n = 6; Z = [z0 * (z1 / z0) ** (i / n) for i in range(n + 1)]
    for i, (a, b) in enumerate(zip(Z, Z[1:])):                               # paneles
        d = b - a; Q(a, a + .06, 0, alto, (.016, .014, .020)); Q(a + .08, a + .12, .04, alto, (.150, .132, .168), step=0); Q(a + d * .10, b - d * .08, alto * .18, alto * .80, (.034, .028, .040)); m = 2 if d > 1.6 else 1
        for j in range(3):                                                 # flecha: dos cuadrilateros en perspectiva
            c = a + d * (.17 + .25 * j); w_, t = d * .17, d * .13; ch = S[(i * 3 + j) % 4]; [k.quad(W(c, y), W(c + t, y), W(c + w_ * (1 + d_) + t, alto * .49 + sg_ * alto * .23 * d_), W(c + w_ * (1 + d_), alto * .49 + sg_ * alto * .23 * d_), ROV, ch=ch, step=0 if y > .8 else 1) for y, sg_ in ((alto * .26, 1), (alto * .72, -1)) for d_ in (.03,)]
    zf = 74; Q(z1 - .02, zf, 0, alto, (.070, .061, .080)); Q(z1 - .02, zf, alto * .80, alto, (.150, .132, .168)); k.z += 1; [Q(a, a * 1.045, .05, alto * .78, ((.030, .026, .036), (.200, .178, .216))[i % 2], step=0) for i, a in enumerate(z1 * 1.13 ** (j + .4) for j in range(11))]; Q(z1, zf, alto + .02, alto + .08, (.80, .12, .20), ch=s.lz.r)
    Q(z0, z1, alto, alto + .075, (.10, .02, .035)); k.z += 1; [(Q(a, a + d, alto + .012, alto + .062, c, ch=ch, step=0), Q(a + d * .04, a + d * .96, alto + .028, alto + .046, mix(c, (1, 1, 1), .62), ch=ch, zo=k.z + 1)) for a, d, c, ch in [(z0 * (z1 / z0) ** (i / 12), z0 * (z1 / z0) ** (i / 12) * .105, ROV if i % 4 != 2 else (1, .94, .92), s.lz.r if i % 4 != 2 else s.lz.b) for i in range(12)]]; k.z += 2                          # tira de luz
    for i in range(5): a = z0 * (z1 / z0) ** ((i + .5) / 5); x, y = W(a, alto + .05); s.luz(k, x, y, 1.5 * P.u(a), .55 * P.u(a), ROV, .30)
    for i in range(4): a = z0 * (z1 / z0) ** ((i + .7) / 4.4); Q(a, a + .10 * a, .06, .17, (1, .95, .92), ch=s.lz.b); x, y = W(a * 1.05, .12); s.luz(k, x, y, .8 * P.u(a), .32 * P.u(a), (1, .90, .88), .42)
    # malla: postes, dos rieles y alambre en rombos
    k = P.pared(X * 1.02, orden=24); h0, h1 = alto, alto + 1.15; [Q2 for Q2 in ()]; Q = lambda a, b, y0, y1, c, **q: k.quad(P.P(X * 1.02, y0, a), P.P(X * 1.02, y0, b), P.P(X * 1.02, y1, b), P.P(X * 1.02, y1, a), c, **q); m = 9; Z = [z0 * (z1 / z0) ** (i / m) for i in range(m + 1)]
    for a, b in zip(Z, Z[1:]):
        for j in range(3): c, d = a + (b - a) * j / 3, a + (b - a) * (j + 1) / 3; k.line(*P.P(X * 1.02, h0, c), *P.P(X * 1.02, h1, d), .012 * P.u(a) + .16, (.110, .098, .124), step=0); k.line(*P.P(X * 1.02, h1, c), *P.P(X * 1.02, h0, d), .012 * P.u(a) + .16, (.110, .098, .124), step=0)
    k.z += 1; Q(z0, z1, h1 - .05, h1, (.215, .192, .240), step=0); [Q(a, a + .0075 * a, h0, h1 + .06, (.120, .106, .136), step=0) for a in Z]
def bucles(P):
    s = P.v; r = [int(v * 255 + .5) for v in red(1.5)]; s.una('fm') and s.bucle(BEAT * 2, [(i * BEAT / 4 + b * BEAT, 1006, dict(k51=ch, k45=.04, k46=.08, k47=.34, k7=r[0], k8=r[1], k9=r[2])) for b in (0, 1) for i, ch in enumerate(P.fm)])
def suelo(P, meta=(9.4, 9.95, 10.55), cajon=(7.2, 8.5), cebra=True):
    """asfalto mojado: base, brillo hacia el horizonte, juntas que van al punto de fuga, linea de salida a cuadros, cajones, paso de cebra y charcos."""
    s = P.v; f, H = P.f, P.H; k = P.tinta(None, 1, [P.sue], orden=8000); W = 600; k.box(-W, -152, W, .6, (.044, .037, .052)); k.box(-W, -330, W, -149.6, (.020, .017, .026)); k.lin((-W, .6), (W, .6), (-W, -46), (.176, .150, .196)); k.lin((-W, -150), (W, -150), (-W, -40), (.020, .017, .026)); g = lambda x, z: P.P(x, 0, z)
    rnd = random.Random(9); k = P.tinta(None, 1, [P.sue], orden=7000)
    for i in range(26): x = rnd.uniform(-9, 9); a = rnd.uniform(3, 12); b = a * rnd.uniform(1.3, 2.4); k.quad(g(x, a), g(x + rnd.uniform(.10, .5), a), g(x + rnd.uniform(.10, .5), b), g(x, b), sc((.060, .051, .070), rnd.uniform(.6, 1.7)), step=0, ch=s.ve(.58))       # vetas del asfalto
    for z in (3.4, 4.6, 6.4, 8.8, 12.5, 17, 24): q = P.piso(z, 6900); q.quad(g(-12, z), g(12, z), g(12, z * 1.012), g(-12, z * 1.012), (.018, .015, .022)); q.quad(g(-12, z * 1.012), g(12, z * 1.012), g(12, z * 1.018), g(-12, z * 1.018), (.120, .104, .134), step=0)
    Z = [2.6 * 1.62 ** i for i in range(8)]
    for sg in (-1, 1):
        q = P.raya(sg * 6.3, 6500)
        for x0, x1, c, ch in ((6.36, 6.18, (.62, .56, .60), s.ve(.76)), (6.05, 5.98, (.72, .11, .18), s.lz.r)): q.z += 1; [q.quad(g(sg * x0, a), g(sg * x1, a), g(sg * x1, b), g(sg * x0, b), c, ch=ch, step=0) for a, b in zip(Z, Z[1:])]
    for a, b in ((13, 14.6), (17, 19.4), (23, 26.6), (32, 38), (46, 56)): q = P.piso((a * b) ** .5, 6000); q.quad(g(-.09, a), g(.09, a), g(.09, b), g(-.09, b), (.66, .60, .64), ch=s.ve(.76))
    z = meta; q = P.piso(z[1], 6000); n = 20; w = 12.0 / n; q.quad(g(-6.0, z[0]), g(6.0, z[0]), g(6.0, z[2]), g(-6.0, z[2]), (.070, .060, .078)); q.z += 1      # linea de salida a cuadros
    for j in (0, 1): [q.quad(g(-6 + w * i, z[j]), g(-6 + w * (i + 1), z[j]), g(-6 + w * (i + 1), z[j + 1]), g(-6 + w * i, z[j + 1]), (.78, .72, .74), step=0) for i in range(n) if (i + j) % 2]
    q = P.piso(27, 6000); cebra and [q.quad(g(-5.8 + 1.17 * i, 25.6), g(-5.8 + 1.17 * i + .62, 25.6), g(-5.8 + 1.17 * i + .62, 29), g(-5.8 + 1.17 * i, 29), (.60, .55, .58), step=0, ch=s.ve(.76)) for i in range(10)]
    for sg in (-1, 1):                                                       # cajon de salida de cada coche
        for a, b, c, d in ((1.5, 4.5, cajon[1], cajon[1] * 1.021), (1.5, 1.66, *cajon), (4.34, 4.5, *cajon)): q = P.piso((c * d) ** .5, 6000); q.quad(g(sg * a, c), g(sg * b, c), g(sg * b, d), g(sg * a, d), (.70, .64, .67), ch=s.ve(.76))
    for x, z, w in ((-3.4, 12.6, 1.5), (4.2, 15.5, 1.8), (.8, 7.0, 1.0), (-4.9, 6.2, .8), (3.0, 5.2, .9), (-1.4, 21, 2.2)): q = P.piso(z, 5900); a, b = g(x, z); e = P.u(z); q.disc(a, b, w * e, (.115, .098, .130), ry=w * e * H / z * .72, ch=s.ve(.76)); q.disc(a + w * e * .1, b + .4, w * e * .8, (.210, .182, .226), ry=w * e * H / z * .42, ch=s.ve(.42))
# ---------------------------------------------------------------- lo que hay a los lados
def corona(k, x, y, w, c, **q):
    """corona blanca de los estandartes y del letrero."""
    h = w * .62; P_ = [(-.50, -.42), (.50, -.42), (.58, .34), (.30, .02), (.0, .56), (-.30, .02), (-.58, .34)]; k.poly([(x + a * w, y + b * h * 1.2) for a, b in P_], c, **q); [k.disc(x + a * w, y + b * h * 1.2, w * .065, c, **q) for a, b in ((-.58, .38), (0, .62), (.58, .38))]; k.box(x - w * .5, y - h * .66, x + w * .5, y - h * .56, c, **q)
def estandarte(P, k, x, y, w, h, i, rnd):
    """estandarte rojo con corona, colgado de un brazo del farol: se mece, se le corre una onda y la punta aletea."""
    s, L = P.v, P.L; k.box(x - w * .62, y, x + w * .62, y + h * .022, ACL); k.box(x - w * .62, y + h * .014, x + w * .62, y + h * .022, ACH); g = L.group(); c = s.punto(k, x, y); q = k.sub(gr=g); q.z = k.z + 1; R, D = (.36, .030, .062), (.20, .016, .036); a, b = x - w / 2, x + w / 2
    q.poly([(a, y), (b, y), (b, y - h * .93), (x, y - h), (a, y - h * .93)], R); q.quad((a, y), (a + w * .30, y), (a + w * .16, y - h * .95), (a, y - h * .93), D); q.quad((b - w * .16, y), (b, y), (b, y - h * .93), (b - w * .26, y - h * .955), sc(R, 1.30)); q.lin((a, y), (b, y), (a, y - h * .30), (.10, .008, .020), ch=s.ve(.58)); [q.line(a + w * u, y, a + w * (u + .03), y - h * .94, w * .012, D, step=0) for u in (.42, .66)]
    o = q.sub(gr=s.fl[i % 3]); o.z = q.z + 1; o.quad((a + w * .04, y - h * .62), (b - w * .04, y - h * .55), (b - w * .04, y - h * .66), (a + w * .04, y - h * .74), sc(R, 1.5), ch=s.ve(.42)); o.quad((a + w * .04, y - h * .80), (b - w * .04, y - h * .74), (b - w * .04, y - h * .80), (a + w * .04, y - h * .87), D, ch=s.ve(.58)); q.z = o.z; corona(q, x, y - h * .42, w * .56, (.90, .82, .82)); q.box(a, y - h * .035, b, y - h * .022, (.62, .10, .15)); P.est.append((g, c)); k.z = q.z
def vaiven(P):
    """una rafaga: los estandartes, los faldones y las banderas comparten el mismo bucle."""
    s = P.v; A = []
    for i, (g, c) in enumerate(P.est): d = .11 * i; A += [(d, 1346, rot_(g, c, 4.4, .62)), (d + .64, 1346, rot_(g, c, -6.2, .74)), (d + 1.40, 1346, rot_(g, c, 1.8, .40))]
    if A: s.bucle(BAR, A)
    s.una('flc') and s.bucle(BEAT * 2, [(.10 * i + d, 901, mov_(g, dx, dy, u)) for i, g in enumerate(s.comp('flc', 3)) for d, dx, dy, u in ((0, .3, -1.5, .22), (.23, -.5, 2.4, .26), (.50, .2, -.9, .16))])
    s.una('fl') and s.bucle(BEAT * 2, [(.12 * i + d, 901, mov_(g, dx, dy, u)) for i, g in enumerate(s.fl) for d, dx, dy, u in ((0, .5, -4.6, .30), (.31, -.5, 4.6, .38))])
def persona_(P, k, x, y, e, rnd, i, det=2, luz_=1, tel=False, brazos=1):
    """alguien del publico. (x, y): pies; e: unidades por metro. det 2: cerca (pelo, cuello, chaqueta, brazos con codo, telefono); 1: medio; 0: lejos. luz_: lado de la luz calida."""
    s = P.v; g = P.salto[i % 3]; q = k.sub(gr=g, hd=i % 2 == 1); q.z = k.z + 1; h = rnd.uniform(.94, 1.06); m = lambda a, b: (x + a * e, y + b * e * h); R = rnd.choice(((.150, .030, .048), (.060, .054, .074), (.090, .082, .104), (.046, .050, .070), (.170, .150, .150), (.110, .070, .050))); PI = rnd.choice(((.46, .30, .24), (.38, .23, .18), (.24, .145, .115))); PE = rnd.choice(((.035, .026, .028), (.075, .045, .034), (.022, .019, .026))); BO = mix(R, (1, .66, .38), .42)
    if det == 0: q.disc(*m(0, 1.60), .125 * e, sc(PI, .72)); q.box(*m(-.22, .70), *m(.22, 1.44), sc(R, .9)); [q.line(*m(sg * .20, 1.38), *m(sg * .34, 1.86), .10 * e, sc(R, .9), step=0) for sg in (-1, 1)] if brazos else None; k.z = q.z; return
    q.poly([m(-.25, .60), m(.25, .60), m(.27, 1.36), m(.12, 1.47), m(-.12, 1.47), m(-.27, 1.36)], R); q.quad(m(luz_ * .15, .60), m(luz_ * .25, .60), m(luz_ * .27, 1.36), m(luz_ * .20, 1.40), BO); q.box(*m(-.055, 1.42), *m(.055, 1.54), sc(PI, .62)); q.disc(*m(0, 1.63), .118 * e, PI, ry=.140 * e * h)
    if det == 2: q.disc(*m(-luz_ * .035, 1.665), .124 * e, PE, ry=.122 * e); q.disc(*m(luz_ * .045, 1.615), .085 * e, mix(PI, (1, .70, .45), .25), ry=.105 * e); q.line(*m(0, .62), *m(0, 1.40), .02 * e, sc(R, .55)); q.box(*m(-.25, .60), *m(.25, .66), sc(R, .6))
    else: q.disc(*m(-luz_ * .03, 1.68), .118 * e, PE, ry=.105 * e)
    if tel:                                                                    # graba con el telefono: brazos al frente y pantalla prendida
        [q.path([m(sg * .24, 1.34), m(sg * .30, 1.52), m(sg * .07, 1.80)], .085 * e, sc(R, .82)) for sg in (-1, 1)]; q.box(*m(-.115, 1.76), *m(.115, 1.92), (.012, .011, .016)); q.box(*m(-.10, 1.775), *m(.10, 1.905), (.60, .66, .80), ch=s.lz.b); q.box(*m(-.06, 1.80), *m(.02, 1.85), ROV); s.luz(q, *m(0, 1.84), .30 * e, .24 * e, (.70, .76, .95), .30)
    elif brazos:
        for sg in (-1, 1): b = q.sub(gr=P.brazo[(i + (sg > 0)) % 4]); b.z = q.z + 1; b.line(*m(sg * .24, 1.32), *m(sg * .36, 1.60), .095 * e, sc(R, .84)); b.line(*m(sg * .36, 1.58), *m(sg * .28, 1.92), .078 * e, sc(R, .84 if sg != luz_ else 1.6)); b.disc(*m(sg * .28, 1.97), .062 * e, PI); q.z = b.z
    k.z = q.z
GR = {26: 1.5, 22: 1.35, 19: 1.25, 15: 1.05, 14.5: 1.0, 11: .80, 10.5: .78, 8.2: .62, 7.2: .55}                         # altura de la grada en cada fila
FILAS = ((26, (7.6, 8.3, 8.9, 9.6, 10.3, 11.1, 12), 0), (19, (7.7, 8.4, 9.1, 9.9, 10.6, 11.4), 0), (14.5, (7.6, 8.3, 9.0, 9.8, 10.5, 11.3), 1), (11, (7.7, 8.4, 9.2, 10.0, 10.9), 2), (8.2, (7.8, 8.6, 9.5, 10.4), 2))
def brincos(P):
    """el publico de este escenario brinca en tres tiempos y mueve los brazos."""
    s = P.v; P.salto, P.brazo = s.comp('salto', 3), s.comp('brazo', 4)
    if not s.una('gente'): return
    r = P.salto; s.bucle(BEAT * 2, [(BEAT * j + BEAT / 3 * i + d, 901, mov_(g, 0, dy, u, e)) for j in (0, 1) for i, g in enumerate(r) for d, dy, u, e in ((0, 5.2, .15, 3), (.16, -5.2, .15, 2))] + [(BEAT / 2 * i + d, 901, mov_(g, a * (1, -1)[i % 2], b, u, 13)) for i, g in enumerate(P.brazo) for d, a, b, u in ((0, 1.1, .5, .22), (.24, -2.2, -.2, .40), (.66, 1.1, -.3, .24))])
def publico(P, filas=FILAS, ban=((14.5, 8.7, ROV), (11, 9.4, (.86, .82, .84)), (19, 9.3, ROV)), sem=21):
    """gente detras de las vallas: brincan en tres tiempos, mueven los brazos, graban y ondean banderas."""
    s, L = P.v, P.L; P.salto, P.brazo, D_ = s.comp('salto', 3), s.comp('brazo', 4), s.comp('flash', 6); rnd = random.Random(sem); P.destellos = []
    for sg in (-1, 1):
        for z, xs, det in filas:
            k = P.tinta(z, 2, orden=z + .5); e = P.u(z)
            for i, X in enumerate(xs): a, b = P.P(sg * (X + rnd.uniform(-.15, .15)), GR[z], z); persona_(P, k, a, b, e, rnd, i + int(z), det, -sg, tel=det and rnd.random() < .34, brazos=rnd.random() < .85)
            if det:
                g = D_[len(P.destellos) % 6]; X = sg * rnd.uniform(7.9, 10); a, b = P.P(X, 1.7 + GR[z], z); q = k.sub(gr=g); q.z = k.z + 1; q.disc(a, b, .07 * e, (1, 1, 1)); s.luz(q, a, b, 1.3 * e, 1.0 * e, (.92, .90, 1), .58); [q.line(a - u * .5 * e, b - v * .5 * e, a + u * .5 * e, b + v * .5 * e, .03 * e, (1, 1, 1), step=0) for u, v in ((1, 0), (0, 1))]; k.z = q.z; P.destellos.append(g)
        for z, X, c in ban:                                                  # banderas
            k = P.tinta(z, 2, orden=z + .2); e = P.u(z); a, b = P.P(sg * X, 1.55 + GR[z], z); q = k.sub(gr=P.salto[1]); q.line(a, b, a + .10 * e, b + 1.75 * e, .045 * e, (.30, .27, .32)); n = 5; w = .26 * e; u = -sg
            for i in range(n): o = q.sub(gr=s.comp('flc', 3)[i % 3]); o.z = q.z + 1; o.box(a + .10 * e + u * w * i, b + 1.02 * e, a + .10 * e + u * (w * (i + 1) + .3), b + 1.72 * e, sc(c, (.62, .82, .56, .74, .50)[i]), step=0)
    brincos(P)
    if not s.una('flash'): return
    n = 6; s.bucle(BEAT * 4, [((i * .618 % 1) * 1.7 + d, 1049, ver_(g, v)) for i, g in enumerate(D_) for d, v in ((0, 1), (.05, 0))]); [P.T.toggle(.06, g, False) for g in D_]
def faroles(P, filas=((70, 7.6, 0), (48, 7.6, 0), (26, 7.6, 1), (14.5, 7.8, 0), (11, 7.7, 1))):
    """faroles con cono de luz, su reflejo largo en el asfalto y los estandartes."""
    s = P.v; rnd = random.Random(8); P.est = []
    for sg in (-1, 1):
        for z, X, est in filas:
            k = P.tinta(z, 2, orden=z); x, y = P.P(sg * X, 0, z); e = P.u(z) / 26; cs.lampara(s, k, x, y, e, -sg, chica=z > 20)
            if est: u = P.u(z); k.z += 1; k.box(min(x, x + sg * 1.5 * u), y + 5.15 * u, max(x, x + sg * 1.5 * u), y + 5.22 * u, ACL); estandarte(P, k, x + sg * .85 * u, y + 5.05 * u, 1.05 * u, 2.5 * u, len(P.est), rnd)
            P.espejo(sg * (X - 1.3), z, 6.3, .34, FAR, .42 if z < 40 else .30, 6 if z < 40 else 3)
ARB = ((70, -11, 9, 2, .55, .72), (70, 11.5, 10, 2, .55, .72), (48, -10.5, 10, 2, .55, .78), (48, 10, 9.4, 2, .55, .78), (35, -11, 10.4, 1, .6, .84), (35, 11.6, 11, -1, .6, .84), (26, -10.5, 10.8, 1, .75, .92), (26, 11, 10, -1, .75, .92), (19, -11.6, 11.8, 1, 1.25, 1.12), (14.5, -18.8, 10.8, 1, .9, 1.0))
def arboles(P, filas=ARB, sem=31):
    s = P.v; rnd = random.Random(sem)
    for z, X, h, cal, den, t in filas: x, y = P.P(X, 0, z); k = P.tinta(z, 2, orden=z + 1.5); cv.arbol(s, k, x, y, h * P.u(z), rnd, cal, t, den * getattr(P, 'ralo', 1), tierra=False, bola=.80 if z > 30 else .56)
def cafe(P):
    """cafeteria redonda de la izquierda: techo curvo con neon rojo, ventanales encendidos y gente cenando."""
    s = P.v; k = P.tinta(12.4, 2, orden=17.5); rnd = random.Random(4); C, R = (-16.6, 16.2), 6.6; A = [math.radians(v) for v in (28, 36, 44, 52, 60, 68, 76, 84, 92, 100)]; pt = lambda a, y, r=R: P.P(C[0] + r * math.sin(a), y, C[1] - r * math.cos(a)); q4 = lambda a, b, y0, y1, c, r=R, **q: k.quad(pt(a, y0, r), pt(b, y0, r), pt(b, y1, r), pt(a, y1, r), c, **q); k.z += 1
    for i, (a, b) in enumerate(zip(A, A[1:])):
        v = 1 - .055 * i; q4(a, b, 0, 1.0, sc((.060, .050, .068), v), step=0); q4(a, b, 1.0, 3.05, sc((.92, .70, .46), v * .92), step=0, ch=s.lz.c); q4(a, b, 3.05, 4.25, sc((.085, .072, .096), v), step=0)
    k.z += 1; k.poly([pt(a, 1.0) for a in A] + [pt(a, 1.75) for a in A[::-1]], (.42, .24, .14), ch=s.ve(.58)); k.poly([pt(a, 2.6) for a in A] + [pt(a, 3.05) for a in A[::-1]], (1, .92, .74), ch=s.ve(.42))
    for i in range(7):                                                       # lamparas y mesas con gente
        a = A[0] + (A[-1] - A[0]) * (i + .5) / 7.4; x, y = pt(a, 2.55, R * .9); e = P.f / (C[1] - R * .9 * math.cos(a)); k.line(x, y, x, y + .5 * e, .03 * e, (.12, .08, .07)); k.poly([(x - .20 * e, y - .14 * e), (x + .20 * e, y - .14 * e), (x + .06 * e, y + .04 * e), (x - .06 * e, y + .04 * e)], (.36, .06, .06)); s.luz(k, x, y - .18 * e, .7 * e, .45 * e, (1, .93, .70), .42)
        p = k.sub(gr=s.gente[i % 2]); p.z = k.z; x, y = pt(a + .035, 1.0, R * .95); O = (.115, .070, .062); p.poly([(x - .24 * e, y), (x + .24 * e, y), (x + .20 * e, y + .42 * e), (x - .20 * e, y + .42 * e)], O); p.disc(x, y + .60 * e, .13 * e, O, ry=.155 * e); k.z = p.z
        if i % 2: k.box(x - .62 * e, y, x - .26 * e, y + .16 * e, (.30, .18, .12)); k.disc(x - .44 * e, y + .22 * e, .05 * e, (.95, .85, .70))
    k.z += 1; [q4(a - .008, a + .008, 1.0, 3.05, (.050, .042, .056), step=0) for a in A]; [q4(a, b, y - .03, y + .03, (.050, .042, .056), step=0) for a, b in zip(A, A[1:]) for y in (1.0, 2.35, 3.05)]
    for y0, y1, c, ch, st in ((3.42, 3.62, (.34, .30, .37), None, 1), (4.25, 4.38, (.30, .27, .33), None, 1), (3.98, 4.16, ROV, s.v1, 1), (4.04, 4.10, (1, .62, .66), s.v1, 1)): k.z += st; [q4(a, b, y0, y1, c, step=0, **({'ch': ch} if ch else {})) for a, b in zip(A, A[1:])]
    for a in A[1:-1:2]: x, y = pt(a, 4.05); s.luz(k, x, y, 52, 22, ROV, .30)
    k.z += 1; k.poly([pt(a, 4.38) for a in A] + [pt(a, 4.75, R * .86) for a in A[::-1]], (.048, .040, .054)); s.una('cena') and s.bucle(BEAT * 4, [(d, 901, mov_(s.gente[g], dx, 0, .5)) for g, d, dx in ((0, .1, 1.4), (0, 1.1, -1.4), (1, .5, -1.2), (1, 1.4, 1.2))])
def moderno(P, X=9.7, sem=6):
    """edificio de cristal de la derecha, visto de canto: los pisos corren hacia el punto de fuga."""
    s = P.v; k = P.pared(X, orden=18, banda=2); W = lambda z, y: P.P(X, y, z); Q = lambda a, b, y0, y1, c, **q: k.quad(W(a, y0), W(b, y0), W(b, y1), W(a, y1), c, **q); z0, z1 = 7.3, 16.6; rnd = random.Random(sem); Z = [z0 + (z1 - z0) * (i / 7) ** 1.0 for i in range(8)]; Q(z0, z1, 0, 15, (.046, .039, .054)); Q(z1 - .35, z1, 0, 15, (.120, .106, .136))
    for f_, y in enumerate((.35, 4.0, 7.3, 10.6)):
        h = 2.7; Q(z0, z1 - .5, y, y + h, (.034, .030, .042)); on = [rnd.random() < (.95, .72, .55, .45)[f_] for _ in Z]
        for i, (a, b) in enumerate(zip(Z, Z[1:])):
            if on[i]: g = s.vent[rnd.randrange(5)] if rnd.random() < .3 and f_ else None; c = rnd.choice(((.96, .86, .74), (.94, .80, .60), (.88, .84, .84))); kw = dict(gr=g) if g else {}; Q(a + .08, b - .08, y + .1, y + h - .1, sc(c, .54 if f_ else .80), ch=s.lz.c, **kw); Q(a + .08, b - .08, y + h * .74, y + h * .84, (1, .98, .94), ch=s.lz.b, **kw); Q(a + .08, b - .08, y + .1, y + h * .36, (.30, .22, .18), ch=s.ve(.58), **kw); u = a + (b - a) * rnd.uniform(.25, .55); ti = rnd.randrange(3); (([Q(a + .08, b - .08, y + h * (.36 + .105 * j), y + h * (.36 + .105 * j) + .07, (.36, .30, .27), step=0, **kw) for j in range(4)]) if ti == 0 else (Q(u, u + .34, y + .1, y + 1.25, (.10, .075, .085), **dict(kw, gr=[s.gente[i % 2]] + ([g] if g else []))), k.disc(*W(u + .17, y + 1.50), .135 * P.u(u), (.10, .075, .085), ry=.17 * P.u(u), **dict(kw, gr=[s.gente[i % 2]] + ([g] if g else [])))) if ti == 1 else (Q(u, u + .9, y + .75, y + .84, (.14, .10, .10), **kw), Q(u + .2, u + .5, y + .84, y + 1.25, (.20, .24, .34), **kw), Q(u + .06, u + .12, y + .1, y + .75, (.14, .10, .10), **kw)))
            else: Q(a + .08, b - .08, y + .1, y + h - .1, (.056, .050, .070)); k.tri(W(a + .1, y + h * .2), W(a + .1, y + h * .8), W(b - .3, y + h - .12), (.110, .098, .134), ch=s.ve(.42))
        k.z += 1; [Q(a - .05, a + .05, y - .1, y + h + .1, (.022, .019, .028), step=0) for a in Z]; Q(z0, z1, y + h + .10, y + h + .55, (.074, .064, .086)); Q(z0, z1, y + h + .50, y + h + .56, (.210, .186, .234))
    Q(z0, z1, 3.12, 3.30, ROV, ch=s.v3); Q(z0, z1, 3.18, 3.24, (1, .60, .66), ch=s.v3); [s.luz(k, *W(a, 3.2), 1.5 * P.u(a), .7 * P.u(a), ROV, .30) for a in (8.5, 11, 14)]
def panel(P, X, z, y, w, que):
    """pantalla LED cuadrada en un poste: corazon que late o triangulo de play que parpadea."""
    s, L = P.v, P.L; k = P.tinta(z, 2, orden=z - .4); e = P.u(z); x, b = P.P(X, y, z); g0 = P.P(X, 0, z)[1]; r = w * e / 2; k.box(x - .09 * e, g0, x + .09 * e, b, ACE); k.box(x - .03 * e, g0, x + .02 * e, b, ACL); k.box(x - r - 2.2, b - r - 2.2, x + r + 2.2, b + r + 2.2, ACH); k.box(x - r - 1.3, b - r - 1.3, x + r + 1.3, b + r + 1.3, ACE); k.box(x - r, b - r, x + r, b + r, (.034, .014, .022)); c = L.group()
    if que == 'corazon': g = L.group(); q = k.sub(gr=g); q.z = k.z + 1; cen = s.punto(k, x, b); q._c(q.la.put(3623, x, b - r * .04, r * .84 / 15, r * .80 / 15, None, **q._kw({})), (1, .14, .28)); q.disc(x - r * .24, b + r * .18, r * .10, (1, .72, .78), ry=r * .07, rot=-35); s.luz(k, x, b, r * 2.2, r * 2.0, (1, .10, .22), .30); s.bucle(BEAT, [(0, 2067, esc_(g, cen, 1.18, 1.18, .07, 3)), (.08, 2067, esc_(g, cen, 1.18, 1.18, .26, 2, True))]); k.z = q.z
    else: g = L.group(); q = k.sub(gr=g); q.z = k.z + 1; q.tri((x - r * .46, b - r * .58), (x - r * .46, b + r * .58), (x + r * .62, b), (.96, .92, .92)); s.luz(q, x, b, r * 1.9, r * 1.8, (.90, .86, .92), .30); s.bucle(BEAT * 2, [(0, 1007, alf_(g, 1, .04)), (BEAT * 1.5, 1007, alf_(g, .5, .10))]); k.box(x - r * .8, b - r * .86, x + r * .8, b - r * .80, (.25, .23, .26)); m = L.group(); u = k.sub(gr=m); u.z = k.z + 1; u.box(x - r * .8, b - r * .88, x - r * .62, b - r * .78, ROV); s.bucle(BEAT * 4, [(0, 901, mov_(m, r * 1.42, 0, BEAT * 4 - .08, 0)), (BEAT * 4 - .06, 901, mov_(m, -r * 1.42, 0, 0, 0))]); k.z = max(q.z, u.z)
    s.luz(k, x, b, r * 3.0, r * 2.6, (1, .14, .26) if que == 'corazon' else (.80, .76, .84), .20)
def puente(P, t0, t1):
    """paso elevado al fondo: vigas, pilares, foquitos, coches con sus faros y el tren con las ventanas prendidas."""
    s, L, T = P.v, P.L, P.T; k = P.tinta(70, 0, orden=2000); C, D, H = (.066, .057, .078), (.105, .091, .122), (.205, .180, .226); y = 40; k.box(-520, y - 9, 520, y, C); k.box(-520, y - 9.6, 520, y - 8.6, D); k.box(-520, y - 1.2, 520, y, H); k.z += 1
    for i in range(20): a = -300 + i * 30; k.line(a, y - 8.6, a + 15, y - 1.4, .7, D, step=0); k.line(a + 15, y - 1.4, a + 30, y - 8.6, .7, D, step=0)
    for a in (-170, 44, 205): k.poly([(a - 13, y - 9), (a + 13, y - 9), (a + 5, y - 19), (a - 5, y - 19)], sc(C, .9)); k.box(a - 4.6, -8, a + 4.6, y - 18, sc(C, .85)); k.box(a - 4.6, -8, a - 3.4, y - 18, D)
    k.z += 1; [(k.disc(a, y - 4.8, .9, (1, .80, .50), step=0, ch=s.lz.c)) for a in range(-300, 310, 34)]; [k.box(a - .3, y, a + .3, y + 15, D, step=0) for a in range(-294, 310, 96)]; k.box(-520, y + 14, 520, y + 14.4, D)
    g = L.group(); q = P.tinta(70, 0, [g], orden=1999); x0, x1, d = -330, 560, t1 - t0; [cl.vagon(s, q, x0 - i * 54.6, y, 1 if i == 0 else 0) for i in range(6)]; s.luz(q, x0 - 136, y + 10, 200, 30, (1, .74, .40), .20); T.move(t0, g, x1 - x0, 0, d); P.trafico = [(g, x0 - x1 + 260, 200)]; P.junta_([g], 1)      # el tren entero entra a la vista de una vez, no vagon por vagon
    # coches por debajo, en la calle que cruza al fondo
    for sg, n, y1, v, c in ((1, 5, 5.0, 230, (1, .95, .86)), (-1, 5, 8.6, 190, (1, .16, .22))):
        g = L.group(); q = P.tinta(70, 0, [g], orden=1990); rnd = random.Random(3 + n); u = [-sg * (60 + 72 * i + rnd.uniform(-12, 12)) for i in range(n + 3)]
        for a in u: q.poly([(a - 8, y1 - 2.4), (a + 8, y1 - 2.4), (a + 7.4, y1 + .8), (a + 4, y1 + 1.2), (a + 2, y1 + 3.2), (a - 3.4, y1 + 3.2), (a - 5.6, y1 + 1.0), (a - 8, y1 + .6)], (.050, .044, .060)); q.disc(a + sg * 8, y1 - .6, 1.0, c); s.luz(q, a + sg * 13, y1 - .8, 12, 4, c, .42)
        T.move(t0, g, sg * v * d / 2, 0, d); P.trafico.append((g, -sg * v * d * .45, sg * v)); P.junta_([g], 2 + (sg < 0))
def helicoptero_(P, t0, t1, x0, y0, x1, y1):
    """helicoptero que cruza el cielo con su rotor, luces de aviso y un foco que barre la calle."""
    s, L, T = P.v, P.L, P.T; g = L.group(); q = P.tinta(None, 0, [g, P.parte('helicoptero')], orden=1500); D, E, F, k = (.030, .026, .036), (.072, .064, .086), (.190, .170, .212), 1.0; p = lambda a, b: (x0 + a * k, y0 + b * k); cen = s.punto(q, *p(-4, -7)); fo = L.group(); u = q.sub(gr=fo); u.z = 1; X, Y = p(-4, -7)
    for i in range(7): w = (i + 1.4) / 7.4; u._tri((X - 46 * w * 1.0, Y - 200 * w), (X, Y), (X + 46 * w, Y - 200 * w), (.92, .88, .94), u._kw(dict(ch=s.ve(.07))))
    s.luz(u, X, Y, 14, 11, (1, .96, .94), .76); q.z = u.z + 1
    for A_, c in ((((-16, 2), (-12, 7), (-2, 9), (-2, -4)), E), (((-16, 2), (-13, -3), (-2, -6), (-2, 2)), D), (((-2, 9), (9, 8), (12, 1), (-2, 1)), F), (((-2, 1), (12, 1), (8, -5), (-2, -6)), D), (((9, 7), (32, 3), (32, 1), (10, 1)), E), (((30, 1), (36, 9), (39, 9), (35, 1)), F), (((-14, 3), (-11, 6), (-7, 6.5), (-7, 2)), (.22, .20, .27)), (((-5, 6.5), (0, 6.8), (0, 3), (-5, 2.6)), (.80, .62, .38))): q.poly([p(*v) for v in A_], c)
    q.line(*p(-14, -9), *p(8, -9), 1.0, D); q.line(*p(-9, -9), *p(-8, -4), .8, D, step=0); q.line(*p(4, -9), *p(3, -4), .8, D, step=0); q.line(*p(-1, 9), *p(-1, 12), 1.6, D); r1, r2, ro = L.group(), L.group(), L.group(); q.disc(*p(-1, 12.4), 33, (.20, .18, .23), ry=1.5, ch=s.ve(.30)); q.line(*p(-33, 12.4), *p(31, 12.4), 1.0, (.13, .12, .16), gr=r1); q.line(*p(-15, 12.4), *p(13, 12.4), 1.3, (.16, .14, .19), gr=r2); T.alpha(.05, r2, 0, 0); ct = s.punto(q, *p(36, 7)); [q.line(p(36, 7)[0] - 4.4 * math.cos(a), p(36, 7)[1] - 4.4 * math.sin(a), p(36, 7)[0] + 4.4 * math.cos(a), p(36, 7)[1] + 4.4 * math.sin(a), .6, (.20, .18, .23), gr=ro) for a in (0, 1.57)]
    s.bucle(.08, [(0, 1007, alf_(r1, 0, 0)), (0, 1007, alf_(r2, 1, 0)), (.04, 1007, alf_(r1, 1, 0)), (.04, 1007, alf_(r2, 0, 0))]); s.bucle(.5, [(0, 1346, rot_(ro, ct, 900, .5, 0))]); a, b = L.group(), L.group(); q.sub(gr=a).disc(*p(34, 9), 1.4, (1, .5, .56)); s.luz(q, *p(34, 9), 10, 10, ROV, .76, gr=a); s.luz(q, *p(-10, -5), 8, 8, (.96, .96, 1), .76, gr=b); s.bucle(BEAT * 2, [(0, 1049, ver_(a, 1)), (.10, 1049, ver_(a, 0)), (BEAT, 1049, ver_(b, 1)), (BEAT + .08, 1049, ver_(b, 0))]); P.heli = (g, x1 - x0, y1 - y0); P.junta_([g], 4); T.move(t0, g, x1 - x0, y1 - y0, t1 - t0); s.bucle(BEAT * 4, [(0, 1346, rot_(fo, cen, -36, BEAT * 2 - .02)), (BEAT * 2, 1346, rot_(fo, cen, 36, BEAT * 2 - .02))])
def reflejos(P):
    """las luces del arco, los muros, las pantallas y la luna, largas sobre el asfalto mojado."""
    s = P.v; rnd = random.Random(12)
    for i, x in enumerate((-6.2, -3.1, 0, 3.1, 6.2)): P.espejo(x * .92, 19, 4.6 if i % 2 else 5.6, .42, ROV, .42, 7, gr=[P.lam[(2 * i) % 3]] if i % 2 else [])
    for x in (-4.5, 4.5): P.espejo(x, 19, 6.2, .55, (1, .93, .86), .42, 8)
    for i, x in enumerate((-1.2, 0, 1.2)): P.espejo(x, 19, 4.05, .40, ROV, .42, 4, gr=[P.rojo[i]]); P.espejo(x, 19, 4.05, .46, (.16, .92, .48), .42, 5, gr=[P.verde])                     # semaforo
    for sg in (-1, 1):
        for z, w in ((7.6, .34), (11.2, .32), (15.4, .30)): P.espejo(sg * 6.0, z, 1.5, w, ROV, .42, 5)
    P.espejo(-9.0, 14.5, 6, .7, ROV, .30, 5); P.espejo(8.6, 14.5, 6, .6, (.95, .88, .84), .30, 5); k = P.piso(26, 5000); x, y0, r = LUNA                                    # la luna: columna ancha de rizos
    s.luz(k, x, -46, 66, 60, (.52, .46, .56), .30); s.luz(k, x, -44, 26, 58, (.86, .78, .82), .30); k.z += 1
    for i in range(34): u = rnd.random() ** .8; w = (3 + 17 * u) * rnd.uniform(.5, 1.2); k.sub(gr=s.rizos[i % 3]).disc(x + rnd.gauss(0, 5 + 13 * u), -3 - 86 * u, w, (1, .95, .92), ry=.32 + 1.2 * u * rnd.uniform(.5, 1), ch=s.ve(rnd.choice((.42, .58, .30))), step=0)
    for i in range(40): z = 3.6 * (26 / 3.6) ** rnd.random(); X = rnd.uniform(-6, 6); q = P.piso(z, 5500); a, b = P.P(X, 0, z); q.sub(gr=s.rizos[i % 3]).disc(a, b, rnd.uniform(.10, .34) * P.u(z), rnd.choice(((.50, .44, .54), (.62, .54, .62), (.55, .20, .26), (.70, .50, .34))), ry=rnd.uniform(.012, .022) * P.u(z), ch=s.ve(rnd.choice((.30, .42))), step=0)                    # destellos sueltos en lo mojado
    s.bucle(BEAT * 1.5, [(BEAT * .5 * i + d, 901, mov_(g, dx, 0, u)) for i, g in enumerate(s.rizos) for d, dx, u in ((0, 2.6, .30), (.31, -4.4, .24), (.56, 1.8, .14))])
def lluvia(P):
    """dos cortinas de lluvia pegadas a la camara; cada una son las mismas rayas que caen y vuelven a empezar."""
    s, L = P.v, P.L; rnd = random.Random(77)
    for b, n, H, D, l, w, c, v, W, zo in ((5, 26, 190, .36, 13, .36, (.70, .66, .76), .20, 470, 3), (6, 15, 230, .25, 30, .60, (.84, .80, .90), .20, 480, 2)):
        dx = H * .16; g = P.llu = s.comp(f'lluvia{b}')[0]; k = P.tinta(None, b, [g], orden=zo); a = 80.9
        for _ in range(n): x, y = rnd.uniform(-W, W), rnd.uniform(-90, -90 + H); e = rnd.uniform(.7, 1.25); [k.rect(x + j * dx, y + j * H, l * e, w, c, rot=-a, step=0, ch=s.ve(v)) for j in range(3)]
        s.una(f'lluvia{b}') and s.bucle(D + .004, [(0, 901, mov_(g, dx, H, 0, 0)), (.0, 901, mov_(g, -dx, -H, D, 0))])
def vapor(P, filas=((17, -6.0), (17, 6.1), (30, -4.6), (30, 5.0), (12.5, 6.5), (12.5, -6.6))):
    """vapor que sale de las rejillas junto a los muros: bocanadas que suben, crecen y se deshacen."""
    s, L, T = P.v, P.L, P.T; rnd = random.Random(9); G = s.comp('vapor', 4); pe = 2.4
    for z, X in filas:
        k = P.tinta(z, 4 if z < 18 else 2, orden=z - .5); x, y = P.P(X, 0, z); e = P.u(z) / 17
        for i, g in enumerate(G): q = k.sub(gr=g); q.z = k.z + 1; [q.glow(x + rnd.uniform(-7, 7) * e, y + (5 + 9 * j) * e, rnd.uniform(16, 24) * e, rnd.uniform(11, 15) * e, (.46, .40, .48), ch=s.ve(.30 if j else .20), step=0) for j in range(2)]
    if not s.una('vapor'): return
    for i, g in enumerate(G): T.alpha(.06, g, 0); d = i * pe / 4; s.bucle(pe, [(d + a, t, q) for a, t, q in ((0, 1007, alf_(g, 1, .40)), (0, 901, mov_(g, 20, 30, 1.7, 3)), (.8, 1007, alf_(g, 0, .85)), (1.72, 901, mov_(g, -20, -30, 0, 0)))])
def delante(P):
    """rama y barandal desenfocados por delante de la camara: dan profundidad al mover la toma."""
    s = P.v; rnd = random.Random(3); g = P.parte('delante'); k = P.tinta(1.8, 5, [g], orden=4); V_ = {**cv.VER}; e = 1.0
    for x, y, r in ((-520, 250, 70), (-455, 262, 62), (-396, 258, 50), (-350, 272, 40), (-535, 190, 54), (-470, 205, 44)): cv.racimo(s, k, x, y, r, rnd, 17, 1, 2, 0, 1.3, .55)
    k = P.tinta(1.8, 5, [g], orden=3); y = -150; k.box(-700, y - 90, -120, y, (.012, .010, .015)); k.box(-700, y - 5, -120, y, (.060, .052, .068)); k.box(-560, y - 26, -300, y - 14, (.70, .10, .17), ch=s.lz.r); s.luz(k, -430, y - 20, 190, 40, ROV, .42)
LEJOS = ('cielo', 'ciudad')                                                       # lo unico que se ve en las tomas de la carrera; lo demas es la parte 'recta'
def base(P, t0, t1, cuenta=False, partes=None, ya=0.0):
    for nom, fn in ((nom, fn) for nom, fn in (('cielo', lambda: cielo(P, t0, t1, ya=ya)), ('ciudad', lambda: ciudad(P)), ('puente', lambda: puente(P, t0, min(t1, t0 + 8.1))), ('suelo', lambda: suelo(P)), ('arco', lambda: arco(P)), ('muros', lambda: [muro(P, x) for x in (-6.9, 6.9)]), ('bucles', lambda: bucles(P)), ('faroles', lambda: faroles(P)), ('arboles', lambda: arboles(P)), ('cafe', lambda: cafe(P)), ('moderno', lambda: moderno(P)),
                    ('paneles', lambda: (panel(P, -11.5, 12, 6.1, 2.2, 'corazon'), panel(P, 10.6, 17, 6.9, 2.4, 'play'))), ('publico', lambda: publico(P)), ('reflejos', lambda: reflejos(P)), ('vapor', lambda: vapor(P)), ('lluvia', lambda: lluvia(P)), ('delante', lambda: delante(P)), ('helicoptero', lambda: helicoptero_(P, tq(49, 8), tq(50, 8), 300, 168, -70, 150)), ('vaiven', lambda: vaiven(P))) if partes is None or nom in partes):
        P.extra = [] if nom in LEJOS else [P.parte('recta')]; n, m = len(P.obs), len(P.L.new); fn()
        if cuenta: print(f'   {nom:12} piezas {len(P.obs) - n:5} triggers {len(P.L.new) - m - len(P.obs) + n:4}')
    P.extra = []
def fondo(P, hace):
    """escenario de la carrera: solo cielo y ciudad, y los bucles que mueven a la gente, las flechas y las banderas de la calle que corre por delante."""
    hace(); P.est, P.fm = [], P.v.comp('fm', 4, .40); brincos(P); bucles(P); vaiven(P)
def prueba(sh):
    t0, t1 = tq(50), tq(51); P = Plato(sh, t0, runs=[(t0, t1)], H=1.2); base(P, t0, t1, True); P.cierra(); P.filma(t0, t1, [(t0, -1.2, .7, 1.12, 20, -66), (tq(50, 8), 0, 1.2, 1.0, 0, -66), (t1, 1.6, 2.6, 1.0, -14, -60)]); print('niveles', P.niveles, 'objetos', P.n)
