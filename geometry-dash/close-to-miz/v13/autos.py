"""Coches vistos de lado, en metros (mirando a la derecha, suelo en 0): taxi, sedan, camioneta, autobus y los dos de carreras.
Las ruedas de todos comparten un solo giro por sentido, y la suspension un solo vaiven."""
from calle import *
def prepara(s):
    if hasattr(s, 'rg'): return
    L = s.L; s.rg = {1: L.group(), -1: L.group()}; s.bote = L.group(); s.spray = L.group(); s.bucle(.238, [(0, 901, mov_(s.bote, 0, .55, .11, 13)), (.119, 901, mov_(s.bote, 0, -.55, .11, 13))])
    for d, g in s.rg.items(): s.T.at(1346, T0, k51=g, k68=d * 1130 * (TF - T0), k10=TF - T0)
    s.bucle(.16, [(0, 1007, alf_(s.spray, .55, .07)), (.08, 1007, alf_(s.spray, 1, .07))])
def capa(q, zl, z=-900): r = q.sub(la=q.la.sub(zl=zl), z=z); r.Z, r.g, r.t = q.Z, q.g, q.t; return r
class Auto:
    """lapiz con coordenadas del coche. e: unidades por metro."""
    def __init__(s, c, k, x, y, e, dir=1): prepara(c); s.c, s.k, s.x, s.y, s.e, s.d = c, k, x, y, e, dir; s.q = k.sub(gr=c.bote); s.q.z = k.z + 1
    def P(s, *p): return [(s.x + s.d * a * s.e, s.y + b * s.e) for a, b in p]
    def pol(s, P, c, n=0, **q): s.q.poly(s.P(*(curve(P, n) if n else P)), c, **q)
    def raya(s, P, w, c, **q): s.q.path(s.P(*P), max(.22, w * s.e), c, **q)
    def caja(s, a, b, u, v, c, **q): (x0, y0), (x1, y1) = s.P((a, b), (u, v)); s.q.box(min(x0, x1), y0, max(x0, x1), y1, c, **q)
    def luz(s, a, b, rx, ry, c, v=.42, k=None): (x, y), = s.P((a, b)); s.c.luz(k or s.q, x, y, rx * s.e, ry * s.e, c, v)
    def rueda(s, a, r, rin=(.36, .37, .41), rayos=3, tapa=.10, ancho=.055, disco=None):
        """llanta con dibujo, rin, rayos que giran y brillo quieto."""
        (x, y), = s.P((a, r)); k, e = s.k, s.e; k.disc(x, y, r * e, (.020, .019, .023)); k.disc(x, y, r * e * .93, (.044, .042, .048)); k.disc(x, y, r * e * .70, sc(rin, .45)); q = k.sub(gr=s.c.rg[s.d]); q.z = k.z + 1
        if disco: k.disc(x, y, r * e * .46, disco)
        for i in range(rayos): q.rect(x, y, r * e * 1.34, ancho * e * 1.7, rin, rot=180 * i / rayos, step=0)
        k.z = q.z + 1; k.disc(x, y, r * e * tapa / .33, sc(rin, 1.3)); s.q.z = max(s.q.z, k.z)
    def sombra(s, a, b): (x, y), (u, _) = s.P((a, .02), (b, .02)); s.k.disc((x + u) / 2, y, abs(u - x) / 2, (.008, .008, .011), ry=.12 * s.e, ch=s.c.ve(.76))
    def faros(s, a, b, z=3.6, v=.12):
        """cono de los faros sobre la lluvia y su mancha en lo mojado."""
        s.luz(a + z * .50, b - .10, z * .58, .40, (1, .90, .70), .12); s.luz(a + z * .24, b - .02, z * .30, .26, (1, .92, .74), .30); s.luz(a + .02, b, .55, .42, (1, .95, .84), .58); s.luz(a + z * .5, .02, z * .5, .10, (1, .90, .70), .42)
    def espejo(s, luces):
        """reflejos alargados en la calle de adelante."""
        r = capa(s.k, 3, -915); rnd = random.Random(5)
        for a, c, w, v in luces:
            (x, _), = s.P((a, 0)); s.c.luz(r, x, YH_ - 62 - s.k.la.by * 0, w * s.e, 15, c, v * .8)
            for i in range(5): r.sub(gr=s.c.rizos[i % 3]).disc(x + rnd.uniform(-.2, .2) * w * s.e, -50 - 5.4 * i, w * s.e * rnd.uniform(.25, .5), mix(c, (1, 1, 1), .3), ry=.5, ch=s.c.ve(v), step=0)
YH_ = 0
def arco(a, r, y=.34, n=7, d0=16):
    """recorte redondo de la salpicadera, de derecha a izquierda, centrado en a."""
    return [(a + r * math.cos(math.radians(v)), y + r * math.sin(math.radians(v))) for v in [d0 + (180 - 2 * d0) * i / (n - 1) for i in range(n)]]
def salpica(s, A, a, n=4):
    """rocio que levantan las llantas: motitas y neblina detras."""
    q = A.k.sub(gr=s.spray); rnd = random.Random(int(a * 9) + 3); q.z = A.k.z + 2
    for i in range(n): (x, y), = A.P((a - .25 - .30 * i, .08 + .05 * i)); s.luz(q, x, y, (.34 + .10 * i) * A.e, (.13 + .05 * i) * A.e, (.52, .55, .62), .20 if i < 2 else .12)
    for i in range(5): (x, y), = A.P((a - rnd.uniform(.2, 1.0), rnd.uniform(.05, .34))); q.rect(x, y, .10 * A.e, .022 * A.e, (.70, .74, .82), rot=20 * A.d, step=0, ch=s.ve(.58))
def sedan(s, k, x, y, e, dir=1, c=(.74, .50, .07), taxi=True):
    A = Auto(s, k, x, y, e, dir); V, K = (.050, .062, .080), (.020, .020, .024); A.sombra(-2.45, 2.45); [A.k.disc(*A.P((a, .36))[0], .43 * e, K) for a in (-1.45, 1.47)]; A.rueda(-1.45, .33); A.rueda(1.47, .33)
    # carroceria con los arcos de las ruedas recortados
    q = A.q; q.z = k.z - 8; A.pol([(-2.46, .34), (-2.52, .58), (-2.45, .90), (-2.28, 1.0), (-1.55, 1.03), (1.05, 1.01), (1.70, .94), (2.24, .83), (2.45, .70), (2.50, .48), (2.44, .29), (1.92, .27)] + arco(1.47, .43) + [(1.02, .25), (-1.0, .25)] + arco(-1.45, .43) + [(-1.90, .30)], c)
    A.pol([(-1.74, 1.01), (-1.12, 1.39), (-.74, 1.46), (.12, 1.47), (.52, 1.40), (1.17, 1.0)], sc(c, .92)); A.pol([(-1.45, 1.03), (-1.0, 1.345), (-.62, 1.395), (-.62, 1.03)], V); A.pol([(-.54, 1.03), (-.54, 1.40), (.12, 1.40), (.42, 1.345), (.90, 1.03)], V); A.pol([(.98, 1.02), (.50, 1.375), (.60, 1.37), (1.15, 1.01)], (.10, .12, .15))
    A.pol([(-.36, 1.03), (.0, 1.03), (.24, 1.40), (-.02, 1.40)], (.16, .19, .235), ch=s.ve(.58)); (hx, hy), (px, py) = A.P((.10, 1.19), (-.92, 1.17)); q.disc(hx, hy, .115 * e, (.022, .020, .024)); A.caja(-.10, 1.03, .26, 1.12, (.022, .020, .024)); q.disc(px, py, .105 * e, (.028, .026, .032))
    A.pol([(-2.48, .30), (-2.51, .50), (-1.90, .50), (-1.94, .30)], sc(c, .55)); A.pol([(-1.0, .25), (-1.02, .46), (1.02, .46), (.98, .25)], sc(c, .50)); A.pol([(1.98, .27), (1.94, .48), (2.50, .47), (2.44, .29)], sc(c, .55)); A.raya([(-2.44, .905), (-1.55, .955), (1.05, .94), (1.75, .875), (2.36, .755)], .030, sc(c, 1.55)); A.raya([(-1.70, 1.03), (-1.10, 1.405), (-.74, 1.468), (.12, 1.478), (.50, 1.412)], .026, mix(sc(c, 1.6), FAR, .35))
    for a in (-.58, .74): A.raya([(a, .34), (a + (.03 if a > 0 else 0), 1.0)], .018, sc(c, .42))
    for a in (-.98, .22): A.caja(a, .845, a + .20, .885, sc(c, 1.5))
    A.raya([(-2.44, .60), (2.46, .58)], .030, sc(c, .62)); A.pol([(2.16, .80), (2.44, .69), (2.465, .57), (2.26, .60)], (1, .96, .86), ch=s.lz.b); A.pol([(-2.475, .84), (-2.30, .88), (-2.28, .66), (-2.505, .64)], NEO, ch=s.lz.r); A.luz(-2.48, .75, .50, .34, NEO, .42); A.caja(2.40, .31, 2.49, .40, K); A.pol([(.92, 1.03), (1.06, 1.03), (1.03, 1.16), (.93, 1.16)], sc(c, .6))
    if taxi:
        for i in range(17): A.caja(-1.30 + i * .15, .70 if i % 2 else .745, -1.225 + i * .15, .745 if i % 2 else .79, K, step=0)
        A.caja(-.42, 1.47, .06, 1.505, K); A.pol([(-.40, 1.50), (-.34, 1.66), (-.02, 1.66), (.04, 1.50)], (1, .93, .74), ch=s.lz.c); A.luz(-.18, 1.58, .55, .30, (1, .84, .50), .42)
    A.k.z = max(k.z, q.z) + 1; A.faros(2.44, .66); salpica(s, A, -1.75); A.espejo([(2.7, (1, .88, .64), .55, .42), (-2.5, NEO, .36, .42)]); return A
def camioneta(s, k, x, y, e, dir=1, c=(.50, .50, .52)):
    A = Auto(s, k, x, y, e, dir); V, K = (.050, .062, .080), (.020, .020, .024); A.sombra(-2.7, 2.7); [A.k.disc(*A.P((a, .38))[0], .46 * e, K) for a in (-1.75, 1.80)]; A.rueda(-1.75, .35, rayos=2); A.rueda(1.80, .35, rayos=2); q = A.q; q.z = k.z - 8
    A.pol([(-2.74, .38), (-2.80, .72), (-2.78, 2.20), (-2.62, 2.42), (.95, 2.42), (1.48, 2.30), (2.08, 1.38), (2.60, 1.18), (2.78, .95), (2.80, .42), (2.29, .30)] + arco(1.80, .46, .37) + [(1.32, .30), (-1.27, .30)] + arco(-1.75, .46, .37) + [(-2.23, .32)], c); A.pol([(1.04, 1.40), (1.04, 2.12), (1.40, 2.10), (1.90, 1.40)], V); A.pol([(1.18, 1.40), (1.34, 1.40), (1.62, 1.90), (1.50, 2.06)], (.16, .19, .235), ch=s.ve(.58)); q.disc(*A.P((1.30, 1.66))[0], .12 * e, K); A.caja(1.10, 1.40, 1.48, 1.54, K)
    A.pol([(-2.78, .38), (-2.80, .62), (-2.20, .62), (-2.27, .32)], sc(c, .5)); A.caja(-1.24, .30, 1.30, .58, sc(c, .5)); A.pol([(2.32, .30), (2.28, .60), (2.80, .60), (2.80, .42)], sc(c, .5)); A.raya([(-2.72, 2.385), (.95, 2.395), (1.44, 2.28)], .035, mix(sc(c, 1.5), FAR, .4)); [A.raya([(a, .60), (a, 2.34)], .018, sc(c, .55)) for a in (-.86, .94)]; A.caja(1.02, 1.205, 1.20, 1.245, sc(c, .45))
    A.pol([(2.52, 1.16), (2.78, .94), (2.795, .78), (2.56, .84)], (1, .96, .86), ch=s.lz.b); A.pol([(-2.80, 1.30), (-2.70, 1.30), (-2.70, .86), (-2.80, .86)], NEO, ch=s.lz.r); A.luz(-2.78, 1.08, .50, .45, NEO, .42); (a, b), = A.P((-1.62, 1.52)); texto(q, 'MIZ', a, b, .66 * e, .11 * e, (.80, .10, .18)); (a, b), = A.P((.12, 1.50)); [q.disc(a + d * .13 * e, b + .10 * e, .17 * e, (.80, .10, .18), step=0) for d in (-1, 1)]; q.tri((a - .285 * e, b + .02 * e), (a, b - .34 * e), (a + .285 * e, b + .02 * e), (.80, .10, .18))
    A.k.z = max(k.z, q.z) + 1; A.faros(2.76, .88); salpica(s, A, -2.05); A.espejo([(3.0, (1, .88, .64), .55, .42), (-2.8, NEO, .36, .42)]); return A
def autobus(s, k, x, y, e, dir=1, c=(.100, .150, .205)):
    A = Auto(s, k, x, y, e, dir); K = (.020, .020, .024); rnd = random.Random(12); A.sombra(-5.7, 5.7); [A.k.disc(*A.P((a, .52))[0], .62 * e, K) for a in (-3.0, 3.35)]; A.rueda(-3.0, .48, rayos=2, ancho=.09); A.rueda(3.35, .48, rayos=2, ancho=.09); q = A.q; q.z = k.z - 8
    A.pol([(-5.75, .42), (-5.80, .9), (-5.78, 2.80), (-5.62, 3.02), (5.45, 3.02), (5.72, 2.72), (5.84, 1.20), (5.82, .42), (4.0, .36)] + arco(3.35, .61, .50) + [(2.70, .36), (-2.35, .36)] + arco(-3.0, .61, .50) + [(-3.65, .36)], c); A.caja(-5.2, 3.02, -1.4, 3.24, sc(c, .8)); A.raya([(-5.62, 3.02), (5.45, 3.02), (5.70, 2.74)], .05, mix(sc(c, 2.2), FAR, .3)); A.caja(-5.78, 1.16, 5.80, 1.26, NEO, ch=s.lz.r); A.caja(-5.70, .40, -3.68, .66, sc(c, .5)); A.caja(-2.32, .37, 2.68, .66, sc(c, .5)); A.caja(4.02, .37, 5.80, .66, sc(c, .5))
    A.caja(-5.55, 1.42, 4.62, 2.52, K); LU = (1, .90, .66)
    for i in range(9):                                                      # ventanas con gente
        a = -5.45 + i * 1.12; A.caja(a, 1.48, a + 1.03, 2.46, sc(LU, rnd.uniform(.80, 1)), step=0 if i else 1, ch=s.lz.c)
    q.z += 1
    for i in range(9):
        a = -5.45 + i * 1.12
        for d in ((.28, .74) if rnd.random() < .35 else (.5,) if rnd.random() < .75 else ()): (u, v), = A.P((a + d, 1.92)); q.disc(u, v, .145 * e, (.13, .09, .08), step=0); A.caja(a + d - .20, 1.48, a + d + .20, 1.74, (.13, .09, .08), step=0)
        A.caja(a, 2.36, a + 1.03, 2.40, (.55, .44, .30), step=0)
    A.pol([(4.78, .62), (4.78, 2.50), (5.60, 2.50), (5.72, 1.36), (5.74, .62)], (.045, .055, .070)); A.pol([(4.88, .74), (4.88, 2.38), (5.20, 2.38), (5.20, .74)], sc(LU, .72), ch=s.lz.c); q.disc(*A.P((5.42, 1.82))[0], .15 * e, K); A.caja(5.28, 1.36, 5.62, 1.62, K); A.caja(2.6, 2.60, 4.6, 2.90, K); (a, b), = A.P((3.6, 2.75)); texto(q, '44 MIZ', a, b, .20 * e, .045 * e, (1, .62, .16), ch=s.lz.c)
    A.pol([(5.66, 1.04), (5.82, 1.00), (5.82, .80), (5.62, .82)], (1, .96, .86), ch=s.lz.b); A.caja(-5.82, .80, -5.74, 1.10, NEO, ch=s.lz.r); A.luz(-5.8, .95, .5, .4, NEO, .42); A.luz(-.4, 1.95, 5.6, 1.0, (1, .78, .44), .20); A.k.z = max(k.z, q.z) + 1; A.faros(5.80, .90, 4.4); salpica(s, A, -3.4, 5); A.espejo([(6.1, (1, .88, .64), .55, .42), (-1.5, (1, .78, .44), 2.6, .20), (-5.8, NEO, .36, .42)]); return A
def carreras(s, k, x, y, e, dir=1, c=(.62, .035, .075), n=NEO, conductor=True):
    """deportivo de carreras: bajo y ancho, aleron, tomas de aire, luz de neon por debajo y fuego en el escape."""
    A = Auto(s, k, x, y, e, dir); V, K = (.040, .050, .066), (.016, .016, .020); A.sombra(-2.3, 2.3); A.luz(0, .06, 2.7, .30, n, .58); A.luz(0, .02, 1.9, .12, mix(n, (1, 1, 1), .4), .42); [A.k.disc(*A.P((a, .37))[0], .42 * e, K) for a in (-1.32, 1.38)]; A.rueda(-1.32, .345, rin=(.52, .52, .56), rayos=5, ancho=.032, disco=(.30, .05, .06)); A.rueda(1.38, .335, rin=(.52, .52, .56), rayos=5, ancho=.032, disco=(.30, .05, .06)); q = A.q; q.z = k.z - 8
    A.raya([(-1.98, .92), (-1.92, 1.15)], .05, K); A.pol([(-2.34, 1.13), (-2.30, 1.22), (-1.70, 1.20), (-1.66, 1.15)], K); A.raya([(-2.32, 1.215), (-1.70, 1.200)], .022, sc(c, 1.7))
    A.pol([(-2.20, .26), (-2.28, .60), (-2.20, .86), (-1.82, .945), (-1.20, .985), (-.62, 1.10), (-.02, 1.145), (.40, 1.09), (1.00, .845), (1.68, .725), (2.14, .565), (2.31, .38), (2.26, .22), (1.83, .20)] + arco(1.38, .42, .35) + [(.93, .18), (-.87, .18)] + arco(-1.32, .43, .36) + [(-1.79, .23)], c)
    A.pol([(-.92, .985), (-.50, 1.075), (-.02, 1.11), (.36, 1.06), (.86, .860), (-.40, .875)], V); A.pol([(-.02, .872), (.14, .868), (.36, 1.055), (.20, 1.085)], (.18, .21, .26), ch=s.ve(.58)); A.raya([(-.46, .875), (-.40, 1.09)], .035, c)
    if conductor: q.disc(*A.P((-.10, .985))[0], .085 * e, (.80, .80, .84)); A.caja(-.10, .955, .02, .995, K)
    A.pol([(-.98, .72), (-.56, .80), (-.62, .46), (-.84, .36)], K); A.pol([(-2.26, .28), (-2.28, .46), (-1.78, .44), (-1.82, .25)], sc(c, .42)); A.pol([(-.86, .18), (-.88, .32), (.94, .30), (.90, .18)], K); A.pol([(1.84, .21), (1.82, .36), (2.31, .36), (2.26, .22)], K); A.raya([(-2.18, .855), (-1.80, .925), (-1.18, .958), (-.5, .862), (.95, .82), (1.66, .70), (2.12, .545)], .026, sc(c, 1.7)); A.raya([(-.92, 1.03), (-.55, 1.115), (-.02, 1.152), (.38, 1.10)], .022, mix(sc(c, 1.8), (1, 1, 1), .3)); A.raya([(-.56, .60), (.92, .52)], .020, sc(c, .45)); A.raya([(.34, .34), (.42, .86)], .016, sc(c, .45))
    A.pol([(1.76, .665), (2.10, .555), (2.16, .485), (1.86, .555)], (.92, .96, 1), ch=s.lz.b); A.pol([(-2.265, .74), (-1.98, .80), (-1.98, .735), (-2.275, .665)], NEO, ch=s.lz.r); A.luz(-2.28, .72, .62, .30, NEO, .58); A.raya([(-.84, .19), (.92, .19)], .030, mix(n, (1, 1, 1), .4), ch=s.lz.r); (a, b), = A.P((.06, .62)); texto(q, '44' if c[0] > .3 else '7', a, b, .24 * e, .045 * e, (.92, .92, .95)); A.k.z = max(k.z, q.z) + 1; A.faros(2.14, .52, 3.4, .12); salpica(s, A, -1.65, 5); A.espejo([(2.5, (1, .92, .74), .6, .42), (-.2, n, 1.6, .30), (-2.3, NEO, .42, .42)]); return A
