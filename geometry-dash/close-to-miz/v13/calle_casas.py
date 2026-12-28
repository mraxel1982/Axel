"""La fila principal de la calle (plano Z 1.9): casas de ladrillo con sus negocios, la avenida que se aleja, el callejon y el muelle.
Las paredes que se alejan son perspectiva exacta: al avanzar la camara su ancho crece o se encoge en linea recta, asi que basta un trigger de escala por pared."""
from calle import *
ZC, QG = 1.9, -H0 / 1.9                                                        # plano de las fachadas y su suelo
A0, A1, B0, B1, C0, C1 = -150, 110, 350, 560, 650, 950                       # casa A, avenida, casa B, callejon, casa C, muelle
class Fuga:
    """pared (X fijo) que va de Z0 a Z1. lado -1: se ve antes de que la camara llegue a X (se encoge); 1: se ve despues (crece). Alturas h en unidades del plano Z = 1."""
    def __init__(s, c, X, lado, Z0, Z1, a, b, zl=-1, z=-890, gr=()):
        s.c, s.X, s.lado, s.Z0, s.Z1, s.e, s.pf = c, X, lado, Z0, Z1, 1 / Z0 - 1 / Z1, X / Z0; tx = T0 + X / VX; a, b = (max(a, T0 - .04), min(b, tx)) if lado < 0 else (max(a, tx), min(b, TF)); s.t = (a, b); D = lambda t: max(0, VX * (t - T0)); s.W = abs(X - D(a if lado < 0 else b)) * s.e
        g = c.L.group(); s.k = c.ink(Z0, s.pf - 1, s.pf + 1, zl, z=z, gr=[g] + list(gr), va=False); s.g = g; s.ok = b > a + .02
        # el trozo se queda quieto con su borde delantero, que entra o sale de la pantalla en otro momento que el fondo de la pared
        r = 1 - 1 / Z0; ta, tb = (a, b) if s.ok else (T0, T0 + .1); c.pega(ta, s.k.g, r, tb - ta + .03); _, cx, cy, _, _ = c.L.cam(ta); s.k.la.bx, s.k.la.by = cx - (cx - c.cx0) / Z0, cy - (cy - c.cy0) / Z0 + YH - c.cy0
        s.ce = c.punto(s.k, s.pf, 0)
        if lado < 0: c.T.scale(a, g, s.ce, .01, 1, b - a); c.T.toggle(b, g, False)
        else: c.T.toggle(.05, g, False); c.T.scale(a - .3, g, s.ce, .01, 1, 0); c.T.toggle(a + .01, g, True); o = c.T.scale(a, g, s.ce, .01, 1, b - a); o['153'] = '1'
    def x(s, Z): return s.pf + s.lado * s.W * (1 / s.Z0 - 1 / Z) / s.e
    def trap(s, Za, Zb, h0, h1, c, step=1, **q):
        """trapecio exacto entre las alturas h0 y h1, de Za a Zb: un rectangulo y dos triangulos rectos sin girar."""
        k = s.k; xa, xb = s.x(Za), s.x(Zb); a0, a1, b0, b1 = h0 / Za, h1 / Za, h0 / Zb, h1 / Zb; lo, hi = max(a0, b0), min(a1, b1); k.z += step
        if hi <= lo: k.box(xa, (a0 + b0) / 2, xb, (a1 + b1) / 2, c, step=0, **q); return
        k.box(xa, lo, xb, hi, c, step=0, **q)
        for p, r, d in ((a1, b1, 1), (a0, b0, -1)):
            m = lo if d < 0 else hi; e = max(p, r) if d > 0 else min(p, r)
            if abs(e - m) > .12: xe, xo = (xa, xb) if p == e else (xb, xa); k._tri((xo, m - d * .15), (xe, m - d * .15), (xe, e), c, k._kw(dict(q)))
    def vano(s, Z, dz, h0, h1, c, step=1, **q): xa, xb = s.x(Z), s.x(Z + dz); m = (1 / Z + 1 / (Z + dz)) / 2; s.k.z += step; return s.k.box(xa, h0 * m, xb, h1 * m, c, step=0, **q)
    def casa(s, Za, Zb, h, rnd, c, tienda=None, luz=.45, piso=82, extra=None):
        """una casa vista de lado, como capas que se tapan: remate, cornisa, pared, ventanas por piso y, abajo, un negocio."""
        k, cc, d0 = s.k, s.c, -H0; cerca = Za < 2.4; s.trap(Za, Zb, h - 14 if cerca else d0, h + 4, sc(c, 2.5)) if cerca else None; s.trap(Za, Zb, h - 14 if cerca else d0, h, sc(c, 1.6)); s.trap(Za, Zb, d0, h - 10, c); (None if cerca else k.line(s.x(Za), h / Za, s.x(Zb), h / Zb, 1.15, mix(sc(c, 2.6), FRI, .10))); n = max(1, int((1 / Za - 1 / Zb) / .055)); y0 = 62 if tienda else 4; N = int((h - 20 - y0) / piso)
        for j in range(N):
            y = y0 + 20 + j * piso
            for i in range(n):
                f0, f1 = (1 / Za - (1 / Za - 1 / Zb) * (i + a) / n for a in (.24, .76)); Z, dz = 1 / f0, 1 / f1 - 1 / f0; on = rnd.random() < luz; (s.vano(Z - dz * .10, dz * 1.2, y - 9, y - 3, sc(c, 1.9)), s.vano(Z - dz * .04, dz * 1.08, y - 3, y + 55, sc(c, .42))) if cerca else s.vano(Z - dz * .06, dz * 1.12, y - 5, y + 55, sc(c, .42)); s.vano(Z + dz * .08, dz * .84, y, y + 50, sc((.90, .68, .40), rnd.uniform(.5, .95)) if on else (.050, .060, .078), **({'ch': cc.lz.c} if on else {}))
                a = .08 if cerca else .12; s.vano(Z + dz * (.50 - a / 2), dz * a, y, y + 50, sc(c, .42)); s.vano(Z + dz * .08, dz * .84, y + 24, y + (27 if cerca else 28.5), sc(c, .42), step=0)
        if tienda:
            co, ch = tienda; O = (.034, .027, .033)
            e = (1 / Za - 1 / Zb); Z = lambda u: 1 / (1 / Za - e * u)
            for h_, b_, col, q in ((62, d0, O, None), (55, 45, co, ch), (41, 24, mix(co, (.12, .05, .05), .66), None))[:3 if Za < 3.6 else 2]:
                if q and cerca:                                                                       # de cerca es un letrero: caja oscura, un tubo arriba y otro abajo, y las letras
                    s.trap(Za, Zb, 43.6, 57, sc(O, 2.0)); [s.trap(Za, Zb, b0, b0 + 1.3, co, ch=q) for b0 in (44.6, 54.8)]; [s.vano(Z(u), Z(u + w) - Z(u), 47.4 + d, 53.2, mix(co, (1, .9, .9), .45), step=0, ch=q) for u, w, d in ((.13, .055, 0), (.21, .055, 0), (.29, .02, 0), (.335, .055, 0), (.45, .055, 0), (.53, .055, 1.6), (.61, .055, 0), (.69, .02, 0), (.735, .055, 1.6), (.815, .055, 0))]
                else: s.trap(Za, Zb, b_, h_, col, **({'ch': q} if q else {}))
            s.trap(Z(.07), Z(.93), -33, 21, (.82, .60, .34), ch=cc.lz.c); s.k.z += 1; [s.vano(Z(u), Z(u + .03) - Z(u), -33, 21, O, step=0) for u in ((.34, .64) if Za < 3 else (.5,))]; m = Z(.5); k.z += 1; cc.luz(k, s.x(m), 46 / m, abs(s.x(Zb) - s.x(Za)) * .8, 58 / m, co, .42)
def suelo_linea(c, X, a, b, izq, der, Z0=ZC, Z1=1e5, z=-895, zl=-1):
    """raya del suelo que va al punto de fuga (X fijo): a un lado un color y al otro otro. izq, der: colores del suelo a cada lado."""
    for lado, col in ((-1, der), (1, izq)):
        f = Fuga(c, X, lado, Z0, Z1, a, b, zl, z)
        if f.ok: x = f.x(Z1); f.k._tri((x, 0), (f.pf, 0), (f.pf, -H0 / Z0), col, f.k._kw({}))
def letrero(s, k, x, y, w, h, t, c, ch, fondo=(.030, .024, .030), lineas=True, tam=None, claro=None):
    """caja de neon: marco oscuro, renglones de tubo y la palabra."""
    k.box(x - w / 2 - 1, y - h / 2 - 1, x + w / 2 + 1, y + h / 2 + 1, sc(fondo, 2.2)); k.box(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fondo); s.luz(k, x, y, w * .72, h * 1.9, c, .42)
    if lineas: k.z += 1; [k.box(x - w / 2 + 1, y + d - .45, x + w / 2 - 1, y + d + .45, c, step=0, ch=ch) for d in (h / 2 - 1.3, -h / 2 + 1.3)]
    e = tam or h * .52; cl = claro or mix(c, (1, 1, 1), .62)
    if lineas: u = ancho(t, e) / 2 + 4; [k.box(x + sg * u, y + d - .4, x + sg * (w / 2 - 3), y + d + .4, c, step=0, ch=ch) for sg in (-1, 1) for d in (-1.7, 0, 1.7) if w / 2 - 3 > u + 2]
    s.luz(k, x, y, ancho(t, e) * .62, e * .9, c, .58); return texto(k, t, x, y, e, e * .19, cl, ch=ch)
def casa_a(s):
    """DINER, RECORDS, DELI y BAR."""
    rnd = random.Random(21); fl = s.fl; c = (.182, .100, .084); k = s.ink(ZC, A0 - 6, A1 + 8, -1, z=-600); x0, x1, top = A0, 14, 182; cols, fil = (-134, -104, -74, -44, -10), (64, 107, 150); ev = [(x - 10, y - 16, x + 10, y + 17) for x in cols for y in fil]
    muro(k, x0, 38, x1, top, c, rnd, evita=ev); sombra(k, x0, 70, x1, top, s.ve(.58), 'arriba', (.020, .016, .022)); sombra(k, x0, 38, x1, 92, s.ve(.30), 'abajo', (.62, .16, .14)); [k.box(x0 - .6, y, x1 + .6, y + 2.2, sc(c, 1.75)) for y in (83.5, 126.5)]
    for j, y in enumerate(fil):
        for i, x in enumerate(cols): lu = None if rnd.random() < .50 else rnd.uniform(.6, 1); ventana(s, k, x, y, 15, 26, rnd, lu, gr=s.vent[rnd.randrange(5)] if rnd.random() < .4 else None); (aire(s, k, x, y - 9.5, 11, 6.4) if rnd.random() < .22 and i < 3 else None)
    escape(k, -60, 4, (50.5, 93.5, 136.5), 11); cornisa(k, x0, x1, top, 11, sc(c, .9)); k.box(x0 + 12, top + 11, x0 + 26, top + 25, sc(c, .7)); k.box(x0 + 11, top + 25, x0 + 27, top + 27, sc(c, 1.3))        # chimenea
    # casa baja de al lado
    c2 = (.134, .092, .080); a, b, t2 = 14, A1, 138; muro(k, a, 38, b, t2, c2, rnd, evita=[(x - 9, y - 15, x + 9, y + 16) for x in (34, 62, 90) for y in (62, 103)]); sombra(k, a, 60, b, t2, s.ve(.58), 'arriba', (.018, .015, .021)); k.lin((a, t2), (a, 38), (a + 20, t2), (.010, .008, .012), ch=s.ve(.76))
    for y in (62, 103):
        for x in (34, 62, 90): ventana(s, k, x, y, 14, 24, rnd, None if rnd.random() < .45 else rnd.uniform(.6, 1), piedra=(.125, .112, .108), gr=s.vent[rnd.randrange(5)] if rnd.random() < .4 else None)
    cornisa(k, a, b, t2, 9, sc(c2, .95)); k.box(a + 60, t2 + 9, a + 72, t2 + 20, sc(c2, .8)); [k.line(a + 30 + d, t2 + 9, a + 30 + d * .4, t2 + 27, .5, (.10, .10, .12), step=0) for d in (-4, 4)]; [k.box(a + 24, t2 + 16 + 4 * i, a + 36, t2 + 16.6 + 4 * i, (.10, .10, .12), step=0) for i in range(3)]         # antena
    # planta baja: zocalo y negocios
    k.box(x0, QG, b, 38, (.070, .046, .042)); k.box(x0 - 1.5, 38, b + 1.5, 40.4, (.20, .13, .115)); k.box(x0, QG, b, QG + 5, (.095, .078, .074))
    for x, w, t in ((-110, 70, 'bar'), (-34, 66, 'libros')): escaparate(s, k, x - w / 2 + 12, x + w / 2 - 2, QG + 8, 15, rnd, t); puerta(s, k, x - w / 2 + 4, QG, 13, 33, rnd)
    escaparate(s, k, 44, 98, QG + 8, 13, rnd, 'cafe', c=(.90, .74, .50)); puerta(s, k, 30, QG, 13, 32, rnd)
    toldo(s, k, -148, -74, 14.5, 11, (.62, .10, .13), (.64, .58, .55), 11, fl); toldo(s, k, -68, 6, 14.5, 11, (.62, .10, .13), (.64, .58, .55), 11, fl); toldo(s, k, 20, 102, 13, 10, (.10, .22, .36), (.50, .56, .62), 11, fl)
    letrero(s, k, -111, 33.5, 76, 13, 'DINER', NEO, s.v1); letrero(s, k, -31, 33.5, 78, 13, 'RECORDS', NEO, s.v1, tam=6.2); letrero(s, k, 66, 31, 46, 11, 'DELI', (.16, .52, 1), s.v3)
    k.box(16, 45, 26.5, 98, (.030, .022, .028)); s.luz(k, 21, 71, 26, 44, NEO, .42); k.z += 1; [k.box(*q, NEO, step=0, ch=s.v2) for q in ((16.6, 45.6, 17.3, 97.4), (25.2, 45.6, 25.9, 97.4), (16.6, 45.6, 25.9, 46.3), (16.6, 96.7, 25.9, 97.4))]; texto(k, 'BAR', 21, 71, 11, 1.5, (1, .74, .76), vert=True, borde=(NEO, s.ve(.58), .9), ch=s.v2); s.kA = k
def casa_b(s):
    """HOTEL y, en la azotea, el letrero grande que se prende palabra por palabra."""
    rnd = random.Random(33); fl = s.fl; c = (.160, .114, .090); k = s.ink(ZC, B0 - 12, B1 + 6, -1, z=-600); top = 122; cols = (372, 402, 432, 462, 492, 522, 546); fil = (60, 98); muro(k, B0, 38, B1, top, c, rnd, evita=[(x - 9, y - 15, x + 9, y + 16) for x in cols for y in fil]); sombra(k, B0, 60, B1, top, s.ve(.58), 'arriba', (.018, .015, .021)); sombra(k, B0, 38, B1, 84, s.ve(.30), 'abajo', (.60, .22, .15)); k.box(B0 - .6, 78.4, B1 + .6, 80.4, sc(c, 1.7))
    for y in fil:
        for x in cols: ventana(s, k, x, y, 14, 24, rnd, None if rnd.random() < .40 else rnd.uniform(.6, 1), piedra=(.170, .150, .138), gr=s.vent[rnd.randrange(5)] if rnd.random() < .4 else None)
    cornisa(k, B0, B1, top, 9, sc(c, .95)); k.box(B0, QG, B1, 38, (.066, .050, .044)); k.box(B0 - 1.5, 38, B1 + 1.5, 40.4, (.185, .145, .125)); k.box(B0, QG, B1, QG + 5, (.095, .080, .076))
    escaparate(s, k, 384, 448, QG + 8, 13, rnd, 'cafe'); puerta(s, k, 372, QG, 13, 32, rnd); escaparate(s, k, 472, 548, QG + 8, 13, rnd, 'libros', c=(.80, .70, .60)); puerta(s, k, 460, QG, 13, 32, rnd); toldo(s, k, 363, 452, 13, 10, (.60, .11, .14), (.62, .56, .52), 13, fl); toldo(s, k, 454, 556, 13, 10, (.08, .24, .30), (.52, .58, .58), 15, fl)
    letrero(s, k, 410, 31, 74, 11.5, 'PIZZA', (1, .34, .16), s.v1); letrero(s, k, 506, 31, 84, 11.5, 'MUSIC', (.20, .74, .95), s.v3)
    X = B0 - 5.5; k.box(X - 5, 44, X + 5, 112, (.030, .022, .028)); s.luz(k, X, 78, 26, 54, (1, .16, .42), .42); k.z += 1; [k.box(*q, (1, .18, .44), step=0, ch=s.v2) for q in ((X - 4.6, 44.4, X - 3.9, 111.6), (X + 3.9, 44.4, X + 4.6, 111.6), (X - 4.6, 44.4, X + 4.6, 45.1), (X - 4.6, 110.9, X + 4.6, 111.6))]; texto(k, 'HOTEL', X, 78, 9.4, 1.35, (1, .78, .86), vert=True, borde=((1, .18, .44), s.ve(.58), .8), ch=s.v2)
    # letrero de azotea sobre su armazon
    y = 150; O, P = (.060, .064, .076), (.105, .112, .130); [(k.line(a, top + 9, a, y + 14, .9, O, step=0), k.line(a, top + 9, a + 13, y - 11, .6, O, step=0), k.line(a + 13, top + 9, a, y - 11, .6, O, step=0)) for a in range(366, 552, 26)]; [k.box(362, b, 550, b + .9, P) for b in (y - 12, y + 12.5)]; G = []
    for t, x in (('CLOSE', 402), ('TO', 463), ('MIZ', 517)): h = 19; texto(k, t, x, y, h, 3.0, (.085, .040, .050), sp=1.0); g = s.L.group(); G.append(g); q = k.sub(gr=g); q.z = k.z + 1; s.luz(q, x, y, ancho(t, h) * .80, 27, NEO, .58); texto(q, t, x, y, h, 1.7, (1, .84, .86), sp=1.0, borde=(NEO, None, .75), ch=s.lz.r); k.z = q.z
    T = s.T; [T.toggle(.05, g, False) for g in G]
    for g, on in zip(G, (((44, 8), (44, 14), (45, 0)), ((45, 2), ), ((45, 4), ))): T.toggle(tq(*on[0]), g, True); [T.toggle(tq(b, e), g, bool(i % 2)) for i, (b, e) in enumerate(on[1:])] if len(on) > 1 else None
    for b, e in ((45, 8), (46, 0), (46, 8)): [(T.toggle(tq(b, e) - .07, g, False), T.toggle(tq(b, e), g, True)) for g in G[2:]]
def casa_c(s):
    """la casa grande del callejon: escaleras, aparatos de aire, grafiti y cortina de metal."""
    rnd = random.Random(44); c = (.142, .092, .082); k = s.ink(ZC, C0 - 4, C1 + 6, -1, z=-600); top = 204; cols = (674, 712, 750, 800, 838, 876, 926); fil = (66, 112, 158); muro(k, C0, QG, C1, top, c, rnd, paso=6.4, evita=[(x - 11, y - 17, x + 11, y + 18) for x in cols for y in fil]); sombra(k, C0, 80, C1, top, s.ve(.58), 'arriba', (.016, .013, .019)); [k.box(C0 - .6, y, C1 + .6, y + 2.4, sc(c, 1.7)) for y in (39, 87, 133)]
    for y in fil:
        for x in cols: ventana(s, k, x, y, 17, 28, rnd, None if rnd.random() < .58 else rnd.uniform(.6, 1), piedra=(.150, .122, .114), gr=s.vent[rnd.randrange(5)] if rnd.random() < .4 else None); (aire(s, k, x, y - 10, 12, 7) if rnd.random() < .26 else None)
    escape(k, 694, 768, (50, 96, 142), 12); escape(k, 858, 942, (50, 96, 142), 12); cornisa(k, C0, C1, top, 12, sc(c, .9)); k.box(784, QG, 787, top, (.055, .046, .048)); k.box(784, QG, 784.8, top, (.14, .115, .11))        # bajante
    x, w, y0, y1 = 838, 62, QG, 28; k.box(x - w / 2 - 2.4, y0, x + w / 2 + 2.4, y1 + 5, (.090, .076, .074)); k.box(x - w / 2, y0, x + w / 2, y1, (.150, .140, .142)); k.z += 1; [k.box(x - w / 2, y0 + i * 3.4, x + w / 2, y0 + i * 3.4 + .7, (.088, .080, .084), step=0) for i in range(15)]; s.grafiti(k, x, y0 + 22, 44, 1)
    s.grafiti(k, 722, -2, 58, 0); aire(s, k, 772, 20, 22, 17, vent=s.aspas); aire(s, k, 906, 14, 22, 17, vent=s.aspas); puerta(s, k, 890, QG, 14, 36, rnd, luz=False, c=(.10, .12, .13)); k.box(882, 17, 898, 19, (.20, .19, .19)); s.luz(k, 890, 12, 22, 26, FAR, .42); k.disc(890, 16.4, 1.8, (1, .90, .70), ch=s.lz.c)
def grafiti(s, k, x, y, w, n):
    """firma con aerosol: letras gordas con sombra, contorno y chorreados."""
    P, Q, R = ((.92, .14, .30), (.96, .62, .20), (.92, .92, .94)) if n == 0 else ((.18, .60, .74), (.88, .90, .94), (.90, .16, .34)); e = w / 58; t = 'MIZ' if n == 0 else 'CTM'; k.disc(x, y, w * .56, sc(P, .30), ry=13 * e, ch=s.ve(.30)); texto(k, t, x + 1.4, y - 1.2, 17 * e, 6.6 * e, (.02, .016, .022), sp=1.5); texto(k, t, x, y, 17 * e, 5.4 * e, sc(Q, .62), sp=1.5); texto(k, t, x, y + .5, 17 * e, 3.4 * e, sc(P, .72), sp=1.5); k.z += 1
    for i in range(5): a = x - w * .4 + i * w * .2; k.box(a, y - 9 * e - 3 - (i * 7 % 5), a + .8, y - 6 * e, sc(P, .60), step=0)
    k.line(x - w * .5, y - 12 * e, x + w * .5, y - 10.6 * e, 1.0, sc(R, .60)); [k.disc(x + a * e, y + b * e, 1.1 * e, sc(R, .70), step=0) for a, b in ((-26, 11), (27, 12), (24, -7))]
Calle.grafiti = grafiti
def avenida(s):
    """la avenida entre la casa A y la B: paredes que se alejan, banquetas, semaforos y luces hasta el fondo."""
    rnd = random.Random(9); X0, X1 = A1 * ZC, B0 * ZC; a, b = T0, s.cuando(ZC, -MED, B0); k = s.ink(ZC, A1, B0, -1, z=-899, a=a, b=b); k.box(A1 - 2, QG, B0 + 2, 1, (.040, .044, .054)); k.lin((A1, 1), (B0, 1), (A1, QG), (.150, .140, .140), ch=s.ve(.58)); suelo_linea(s, X0 + 62, a, b, (.076, .072, .078), (.040, .044, .054), z=-897); suelo_linea(s, X1 - 62, a, b, (.040, .044, .054), (.076, .072, .078), z=-896)
    R, V, M = (1, .20, .24), (.20, .70, .95), (.78, .30, .95)
    for X, l, H_, cs in ((X0, 1, None, ((1.9, 2.5, 268, (.082, .060, .056), (R, s.v1)), (2.5, 3.1, 330, (.058, .046, .048), None), (3.5, 4.3, 300, (.060, .054, .060), (V, s.v3)), (4.3, 5.6, 390, (.066, .064, .074), (R, s.v1)), (5.6, 8, 340, (.080, .084, .098), None))), (X1, -1, None, ((1.9, 2.5, 250, (.094, .070, .058), (M, s.v3)), (2.5, 3.1, 318, (.084, .066, .060), (R, s.v1)), (3.5, 4.3, 352, (.078, .068, .070), (V, s.v3)), (4.3, 5.6, 300, (.080, .076, .084), (R, s.v1)), (5.6, 8, 420, (.088, .092, .106), None)))):
        f = Fuga(s, X, l, ZC, 8, a, b)
        for za, zb, h, c, t in reversed(cs): f.casa(za, zb, h, rnd, c, tienda=t)
        f.k.box(f.x(3.1), -13, f.x(3.5), 40, (.11, .12, .14), ch=s.ve(.42))                      # neblina de la bocacalle
def callejon(s):
    """entre la casa B y la C: paredes, reja de malla, contenedores, un gato y la luz de la pared."""
    rnd = random.Random(17); X0, X1 = B1 * ZC, C0 * ZC; a, b = s.cuando(ZC, MED, B1), s.cuando(ZC, -MED, C0); k = s.ink(2.6, B1 * ZC / 2.6 - 170, C0 * ZC / 2.6 + 150, -1, z=-899); k.box(B1 * ZC / 2.6 - 6, -17, C0 * ZC / 2.6 + 8, -6, (.050, .048, .054))
    x0, x1 = B1 * ZC / 2.6 - 4, C0 * ZC / 2.6 + 4; muro(k, x0, -16, x1, 74, (.094, .066, .060), rnd, paso=5.4, sueltos=.10); ventana(s, k, (x0 + x1) / 2 - 12, 44, 11, 18, rnd, .9, tipo=3); ventana(s, k, (x0 + x1) / 2 + 14, 44, 11, 18, rnd, None); k.box(x0, 74, x1, 77, (.17, .125, .115)); s.luz(k, (x0 + x1) / 2, 2, 40, 34, FAR, .30); k.box(x0 + 26, -16, x0 + 40, 12, (.055, .060, .064)); k.disc((x0 + x1) / 2 + 2, 20, 1.6, (1, .88, .64), ch=s.lz.c); s.luz(k, (x0 + x1) / 2 + 2, 14, 24, 26, FAR, .42)
    # tanque de agua en la azotea de atras
    X, Y = (x0 + x1) / 2 + 4, 77; O = (.040, .038, .044); [k.line(X + d, Y, X + d * .72, Y + 25, 1.5, O, step=0) for d in (-13, -5, 5, 13)]; [k.line(X - 12, Y + 2 + 11 * i, X + 11, Y + 12 + 11 * i, .6, O, step=0) for i in (0, 1)]; k.box(X - 14, Y + 24, X + 14, Y + 26.4, (.075, .066, .070)); k.box(X - 12.5, Y + 26, X + 12.5, Y + 50, (.092, .062, .058)); k.lin((X - 12.5, Y + 50), (X - 12.5, Y + 26), (X + 9, Y + 50), (.030, .024, .028), ch=s.ve(.76)); k.z += 1; [k.box(X - 12.5 + 4.2 * i, Y + 26, X - 12.1 + 4.2 * i, Y + 50, (.050, .036, .036), step=0) for i in range(1, 6)]; [k.box(X - 12.8, Y + 30 + 8 * i, X + 12.8, Y + 30.9 + 8 * i, (.150, .112, .108), step=0) for i in range(3)]; k.tri((X - 14.5, Y + 50), (X, Y + 60), (X + 14.5, Y + 50), (.070, .054, .056)); k.line(X - 14.5, Y + 50.2, X, Y + 60, .6, (.19, .16, .165)); baliza_(s, k, X, Y + 61)
    for X, l, H_, c in ((X0, 1, 238, (.074, .056, .050)), (X1, -1, 390, (.080, .056, .054))): f = Fuga(s, X, l, ZC, 2.6, a - .4 if l < 0 else a, b); f.casa(ZC, 2.6, H_, rnd, c, luz=.35) if f.ok else None
    # reja, contenedores y gato, un poco mas atras de la banqueta
    k = s.ink(2.05, (B1 - 4) * ZC / 2.05, (C0 + 4) * ZC / 2.05, -1, z=-640); a, b, g = (B1 - 3) * ZC / 2.05, (C0 + 3) * ZC / 2.05, -20.5; M_ = (.17, .165, .172); n = 12; h = 40; [(k.line(a + (b - a) * i / n, g, a + (b - a) * (i + 5) / n, g + h, .32, M_, step=0) if i + 5 <= n else None, k.line(a + (b - a) * (i + 5) / n, g, a + (b - a) * i / n, g + h, .32, M_, step=0) if i + 5 <= n else None) for i in range(-0, n)]; [k.box(x - .8, g, x + .8, g + h + 3, (.135, .130, .138)) for x in (a, (a + b) / 2, b)]; k.box(a, g + h, b, g + h + 1.1, (.21, .205, .214)); contenedor(s, k, b - 24, g, 40, 25)
    gato(s, k, b - 30, g + 27.5)
def baliza_(s, k, x, y): k.disc(x, y, 1.2, (1, .16, .20), ch=s.v2); s.luz(k, x, y, 9, 9, (1, .10, .16), .42)
def contenedor(s, k, x, y, w, h):
    c = (.055, .098, .078); k.poly([(x - w / 2, y + h * .8), (x + w / 2, y + h * .8), (x + w / 2 - 2, y + 2), (x - w / 2 + 2, y + 2)], c); k.box(x - w / 2 - 1.4, y + h * .76, x + w / 2 + 1.4, y + h * .86, sc(c, 1.7)); k.poly([(x - w / 2, y + h * .86), (x + w / 2, y + h * .86), (x + w / 2 - 1, y + h * 1.06), (x - w / 2 + 3, y + h * 1.06)], (.040, .044, .046)); k.z += 1; [k.box(x - w * .36 + i * w * .18, y + 4, x - w * .36 + i * w * .18 + 1.4, y + h * .72, sc(c, 1.35), step=0) for i in range(5)]; [k.disc(x + d, y + 1.4, 1.8, (.05, .05, .05), step=0) for d in (-w * .36, w * .36)]; k.quad((x - w * .30, y + h * .3), (x - w * .10, y + h * .3), (x - w * .10, y + h * .6), (x - w * .30, y + h * .6), (.30, .29, .27))
def gato(s, k, x, y):
    """gato sentado en el contenedor: mueve la cola y las orejas, y le brillan los ojos."""
    N, E = (.022, .020, .026), (.120, .110, .124); k.z += 1; k.disc(x, y + 3.4, 3.6, N, ry=4.6); k.disc(x + 1.8, y + 9.4, 2.7, N); k.tri((x - .4, y + 10.4), (x + .1, y + 13.8), (x + 1.9, y + 11.6), N); k.tri((x + 2.0, y + 11.6), (x + 3.7, y + 13.8), (x + 4.2, y + 10.4), N); k.line(x - 3.2, y + 5, x - 1.2, y + 8.6, .5, E); g = s.L.group(); q = k.sub(gr=g); q.z = k.z + 1; [q.disc(x + d, y + 9.8, .62, (.90, 1, .42), ry=.78, step=0) for d in (.9, 2.9)]; k.z = q.z; P = [(x - 2.4, y + .8), (x - 6.4, y + .3), (x - 9.6, y + 2.2), (x - 10.6, y + 5.6), (x - 9, y + 8.4)]; c1, c2 = s.L.group(), s.L.group(); a = s.punto(k, *P[0], ); b = s.punto(k, *P[2], c1); q = k.sub(gr=c1); q.z = k.z + 1; q.path(P[:3], 1.9, N); q.sub(gr=c2).path(P[2:], 1.6, N); k.z = q.z + 2; s.cola = (c1, a, c2, b); s.ojos = g
