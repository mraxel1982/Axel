"""cruce15.py: lo que rodea a la avenida: la esquina del DINER, la casa del BAR, arboles con hojas, tanque de agua, la manzana que cierra el hueco de la derecha y las banquetas de adelante."""
from medio15 import *
import calle_vida
XB, HB1 = -478., 643.
PISOS1 = ((233, 301), (359, 433), (480, 554))
LUCES += [Luz(-560, 178, .74, (1., .20, .20), .80, 105), Luz(-425, 178, .60, (1., .20, .20), .80, 100), Luz(-426, 356, .50, FAROL, 1.05, 125), Luz(-540, 70, .78, (1., .74, .44), .5, 80)]
def letras_lado(M, t, txt, a0, a1, h, alto, c, ch, dz=9, sal=3.):
    """palabra en un muro de lado. Se dibuja una vez por vista del muro (ver Lado.vistas), con el ancho justo: se abre y se cierra con el, sin que las letras se encimen."""
    n = len(txt); T_ = sorted(M, key=lambda q: q.a)
    for i, l in enumerate(txt):
        m = a0 + (a1 - a0) * (i + .5) / n; t = max([q for q in T_ if q.a <= m + 1e-6] or T_[:1], key=lambda q: q.a); c0 = (m - t.a) / t.d; w = abs(a0 - a1) / n / t.d * .70; P = LET[l]; k = t.f.k; w0 = t.w; hn = max(p[0] for p in P if p) or 1.
        for o, g in M.V:
            t.w = o * E_ * t.d; an = w * t.w; k.z = t.z + dz + 14; gr = dict(gr=[g]) if g else {}
            if an < 1.: t.banda(h - alto * .40, h + alto * .40, mul(c, .8), dz + 14, u0=c0 - .3 * w, u1=c0 + .3 * w, sal=sal, **gr); continue
            gr_ = min(1.8, .36 + .26 * an) / E_; u = lambda x: c0 - (x / hn - .5) * w * M.m; y = lambda v, x: t.y(h - alto / 2 + alto * v / 4, u(x)); prev = None
            for p in P + [None]:
                if p and prev: k.line(*t.f.p(t.q(u(prev[0]), sal), y(prev[1], prev[0])), *t.f.p(t.q(u(p[0]), sal), y(p[1], p[0])), gr_, c, ch=ch, step=0, **gr)
                prev = p
        t.w = w0
def esquina_diner(C):
    W = VA; amb = (.30, .285, .355); V = ((.67, .65), (.64, .62), (.60, .58), (.57, .55)); z = 'cruce'; v1 = C.v1
    M, muro, pied, fier = muro_lado(C, W, XB, .69, .53, 1, -950, HB1, V, PISOS1, {(0, 1), (2, 0), (3, 2), (1, 1), (3, 0)}, amb, 171, corn=30, zoc=(0, 0), aires=((1, 0), (3, 1)), sal=17, zona=z); C.casas['W1'] = M
    for t in M:
        q = t.a; j = t.i; t.banda(0, 18, mul(muro(8, q), .42), 1); t.banda(204, 220, mul(pied(212, q), .60), 2, sal=6); t.banda(217, 221, mul(pied(219, q), 1.1), 3, sal=6)
        if .54 <= q < .68:                                                     # vitrinas del DINER y de los discos: vidrio, repisas, toldo a rayas y banda de neon
            fin, ini = abs(q - .54) < .004, abs(q - .67) < .004; tipo = 'puerta' if j in (7, 8) else 'vidrio'; k = .86 + .12 * ((j * 7) % 5) / 4
            if tipo == 'vidrio':
                t.banda(18, 122, mul((.86, .62, .36), k), 2); t.banda(98, 122, mul((1., .84, .56), k), 3); t.banda(18, 46, (.27, .155, .10), 3); [t.banda(h, h + 2.2, (.34, .20, .12), 4) for h in (46, 70, 92)]; [t.banda(h, h + t.r.uniform(8, 16), mul(t.r.choice(((.66, .20, .14), (.80, .62, .30), (.24, .32, .40), (.34, .42, .24), (.46, .30, .18))), .9), 5, u0=u, u1=u + .3, hd=True) for h in (48.2, 72.2) for u in (.08, .52)]
                t.banda(18, 122, (.05, .042, .048), 6, u0=0., u1=.10) if j % 2 == 0 else None
            else: t.banda(0, 124, (.06, .045, .048), 2); t.banda(8, 108, (.52, .36, .20), 3, u0=.2 if j == 8 else 0., u1=None if j == 8 else .8); t.banda(56, 104, (.92, .70, .42), 4, u0=.3 if j == 8 else 0., u1=None if j == 8 else .7)
            t.banda(122, 160, (.070, .034, .034), 3); c = (.48, .075, .075) if j % 2 else (.60, .53, .47); t.pon(((t.q(0, 0), t.y(150, 0)), (t.q(0, 34), t.y(122, 0)), (t.q(t.e, 0), t.y(150, t.e))), mul(c, .95), 10); t.banda(110, 122, mul(c, .60), 11, sal=34); t.banda(120, 122, mul(c, 1.15), 12, sal=34)
            t.banda(160, 202, (.060, .020, .026), 5, sal=3); [t.banda(h, h + 2.2, ROJO, 7, sal=3, ch=v1) for h in (164, 170, 190, 196)]; t.banda(172, 189, (.040, .014, .020), 6, sal=3)
            if fin: t.cara(110, 122, 0, 34, (.28, .05, .05), 11); t.cara(160, 202, 0, 6, (.12, .04, .05), 9)
        else: t.banda(18, 204, mul(pied(110, q), .52), 1); [t.banda(h, h + 2, mul(pied(110, q), .34), 2) for h in range(38, 200, 22)]
    letras_lado(M, None, 'RECORDS', .655, .545, 180.5, 15, (1, .86, .84), None)
    for h in (353, 474): balcon(M, h, .63, .55, 34, fier, alto=42)
    escalera(M, 353, 474, .61, .56, 8, 24, fier); escalera(M, 240, 353, .61, .57, 8, 24, fier)
    # el frente: solo se alcanza a ver su orilla derecha en los primeros instantes
    F = Frente(C, W, -646., XB, AF, 1, -700, zona=z); F.amb = (.17, .155, .20); L = F.L; w = 38; Xc = [L - 48, L - 124, L - 200]; col = lambda x, h: ilum(LADR, F.X0 + x / E_, h, AF, FRE, F.amb); p = lambda x, h, k: mul(ilum(PIED, F.X0 + x / E_, h, AF, FRE, F.amb), k); C.casas['B1'] = F
    VV = [(x - w / 2, x + w / 2, a, b) for x in Xc for a, b in PISOS1]; ti = [(22, L - 96, 26, 118), (L - 78, L - 14, 26, 118)]
    fachada(F, col, 222, 612, VV, evita=[(x - w / 2 - 8, x + w / 2 + 8, a - 15, b + 16) for x in Xc for a, b in PISOS1], sem=51); fachada(F, lambda x, h: mul(col(x, h), .8), 0, 160, ti, sem=52)
    for i, x in enumerate(Xc):
        for j, (a, b) in enumerate(PISOS1): ventana(F, x, a, b, w, col, (i, j) in {(1, 0), (0, 2), (1, 2), (2, 1), (0, 0)}, 90 + 7 * i + j, ac=(i, j) in {(0, 1), (1, 1)})
    remate(F, HB1, 30, col); F.r(0, L, 202, 220, p(L - 60, 210, .6), 0, 5); F.r(0, L, 217, 222, p(L - 60, 212, 1.2), .01, 14)
    for i in range(22): h = 224 + 18 * i; F.r(L - (17 if i % 2 else 25), L, h, h + 16.4, p(L - 8, h, .8 if i % 3 else .95), 0, 3)
    for a, b, *_ in ti:
        F.r(a - 14, b + 14, 20, 124, (.66, .46, .26), -.02, 0); F.r(a - 14, b + 14, 98, 124, (.98, .80, .52), -.02, 1); F.r(a - 14, b + 14, 20, 50, (.26, .15, .10), -.02, 1); r = random.Random(int(a)); [F.r(a + (b - a) * u, a + (b - a) * u + r.uniform(6, 12), 50, r.uniform(62, 84), r.choice(((.66, .20, .14), (.80, .62, .30), (.24, .32, .40), (.40, .25, .15))), -.02, 2) for u in (.06, .22, .38, .55, .70, .86)]
        F.r(a - 12, a, 20, 124, (.12, .075, .05), -.01, 0); F.r(b, b + 12, 20, 124, (.12, .075, .05), -.01, 0); m = max(2, int((b - a) / 46)); [F.r(a + (b - a) * i / m - 1.7, a + (b - a) * i / m + 1.7, 26, 118, (.05, .042, .048), -.01, 2) for i in range(m + 1)]; F.r(a - 5, b + 5, 0, 26, p(a, 14, .42), 0, 4); F.r(a - 5, b + 5, 24, 28, p(a, 26, 1.1), 0, 5)
    F.r(0, L, 160, 202, (.055, .018, .024), .01, 16); [F.r(0, L, h, h + 2.2, ROJO, .01, 18, ch=v1) for h in (164, 170, 190, 196)]; neon(F, 'DINER', L - 104, 180.5, 17, 3.6, (1, .3, .3), .01, 20, tubo=(1, .90, .88)); F.brillo(L - 80, 180, 190, 70, (1, .16, .18), .30, 0, 13); toldo(F, 12, L - 6, 150, 122, (.48, .075, .075), 4, 14, 24, (.60, .53, .47), .95)
def casa_bar(C, Dz):
    """la casa que sigue: su frente asoma por el hueco (letrero de BAR y tienda DELI) y su lado sigue hacia el fondo."""
    W = VA; z = 'cruce'; amb = (.32, .31, .38); M = pared_larga(C, W, XB, 1, [dict(a0=.47, a1=.39, H=596, alb=(.46, .35, .34), pisos=((210, 268), (322, 384), (438, 500)), luces=.6, tienda=((.98, .74, .44), ((.10, .16, .28), (.28, .34, .44)), None))], zm(.39), amb, 0, Dz, sem=12, zona=z); C.casas['W0'] = M
    F = Frente(C, W, -610., XB, .47, -1, zm(.47) + 24, zona=z); F.amb = (.27, .25, .31); C.casas['BAR'] = F; L = F.L; col = lambda x, h: aire_(ilum((.46, .35, .34), F.X0 + x / E_, h, .47, FRE, F.amb, 0), .47, .4); xs = [L - 42, L - 112, L - 182]; ti = [(L - 128, L - 16, 18, 112)]
    fachada(F, col, 0, 572, [(x - 14, x + 14, a, b) for x in xs for a, b in ((330, 392), (446, 508))] + ti, hil=14, sueltos=.10, sem=55, tol=.03); ventanitas(F, xs, 330, 392, 28, col, {0, 2}, 61); ventanitas(F, xs, 446, 508, 28, col, {1}, 62); p = lambda h, k: mul(aire_(ilum(PIED, F.X0 + 100, h, .47, FRE, F.amb, 0), .47, .4), k)
    F.r(0, L, 560, 596, p(575, .5), 0, 5); losa(F, 578, 596, p); tienda(F, *ti[0][:2], 16, luz=(.98, .74, .44), tela=(.10, .16, .30), tela2=(.28, .34, .46), letra='DELI', cl=(.32, .62, 1), ch=C.v3, hl=160)
    X = L - 40; F.r(X - 17, X + 17, 236, 316, (.05, .02, .028), 0, 38); [F.r(*q, ROJO, 0, 39, ch=C.v1) for q in ((X - 17, X + 17, 314, 316.4), (X - 17, X + 17, 236, 238.4), (X - 17, X - 14.6, 236, 316), (X + 14.6, X + 17, 236, 316))]; [neon(F, l, X, h, 17, 3.4, (1, .24, .26), 0, 41, tubo=(1, .84, .80), ch=C.v1) for l, h in (('B', 298), ('A', 276), ('R', 254))]; F.brillo(X, 276, 74, 96, (1, .18, .20), .42, 0, 37)
def arbol15(C, W, X, a, h, R, sem, zona=None, zl=-1, z=None, tono=1., cal=1, Da=0., Db=FIN, luz=.5, n=9):
    """arbol de banqueta: tronco con ramas y copa de racimos; cada racimo tiene su sombra, su cuerpo y hojas con luz, y se mece con el viento."""
    calle_vida.viento(C); d = R / E_ + 20; D0, D1 = max(Da, X - (ANCHO - W.V) / (E_ * a) - d), min(Db, X + W.V / (E_ * a) + d); f = Foto(hoja(C, zona, a, zl, velo(C, D0, D1)) if zona else Hoja(C, a, zl, D0, D1), zl, z if z is not None else zm(a) + 44); r = random.Random(sem); q, y = W.q(X, a), lambda v: W.y(v, a); w = R * a
    T1, T2 = aire_((.060, .046, .044), a, .5), aire_((.21, .135, .085), a, .3); f.disc(q, y(0), w * .22, (.020, .020, .026), ry=w * .035, ch=C.ve(.58)); f.quad((q - w * .055, y(h * .62)), (q + w * .05, y(h * .62)), (q + w * .085, y(0)), (q - w * .10, y(0)), T1); f.quad((q + w * .012, y(h * .62)), (q + w * .05, y(h * .62)), (q + w * .085, y(0)), (q + w * .035, y(0)), T2)
    for b in (-.52, -.20, .22, .55): f.line(q, y(h * .52), q + w * b, y(h * (.92 - abs(b) * .22)), w * .055, T1)
    P = [(r.uniform(-.13, .13) + .72 * math.cos(b) * (.55 if i % 3 == 0 else 1.), r.uniform(-.1, .1) + .60 * math.sin(b)) for i, b in enumerate([6.2832 * i / (n - 1) + .4 for i in range(n - 1)])] + [(0, 0)]; P.sort(key=lambda p: (p[1] + .25 * cal * p[0]))
    for i, (u, v) in enumerate(reversed(P)): calle_vida.racimo(C, f.k, *f.p(q + u * w, y(h) - v * w), w * r.uniform(.40, .50) / E_, r, max(2.2, w * .085 / E_ * 1.65), alto=v > .15, cal=cal if r.random() < .30 + luz * (u * cal + .6) else 0, den=.85, tono=tono * r.uniform(1.55, 1.95), bola=.66)
    return f
def tanque(C, W, X, a, h0, h1, h2, h3, R, zona, zl=-1, z=None, Da=0., Db=FIN):
    """tanque de agua: patas con sus cruces, tina redonda (duelas con luz de un lado), aros y techo de cono."""
    f = Foto(hoja(C, zona, a, zl, velo(C, max(Da, X - (ANCHO + 20 - W.V) / (E_ * a) - R / E_), min(Db, X + (W.V + 20) / (E_ * a) + R / E_))), zl, z or zm(a) - 6); q, y, w = W.q(X, a), lambda v: W.y(v, a), R * a; k = lambda c, v=.55: aire_(c, a, v); O, L_ = k((.052, .044, .054)), k((.25, .15, .12))
    for u in (-.78, -.28, .28, .78): f.line(q + w * u * 1.18, y(h0), q + w * u * .92, y(h1), 3.4 if abs(u) > .5 else 2.4, O, step=0); f.line(q + w * u * 1.18 + 1.2, y(h0), q + w * u * .92 + 1.2, y(h1), .8, L_, step=1)
    for i in range(3): a0, a1 = h0 + (h1 - h0) * i / 3, h0 + (h1 - h0) * (i + 1) / 3; f.line(q - w * .86, y(a0), q + w * .80, y(a1), 1.3, O, step=0); f.line(q + w * .86, y(a0), q - w * .80, y(a1), 1.3, O, step=0); f.line(q - w * .84, y(a1), q + w * .84, y(a1), 1.6, O, step=0)
    f.box(q - w * 1.10, y(h1 + 8), q + w * 1.10, y(h1 - 3), O); n = 9
    for i in range(n):
        b0, b1 = math.pi * i / n, math.pi * (i + 1) / n; x0, x1 = q - w * math.cos(b0), q - w * math.cos(b1); u = (i + .5) / n; c = mix((.115, .080, .084), (.050, .046, .060), min(1, abs(u - .20) * 1.5)); c = suma(c, (.055, .072, .092), max(0, u - .80) * 3.2); f.box(x0 - .2, y(h2), x1 + .2, y(h1 + 8), k(c), step=0)
    f.k.z += 1; [f.box(q - w * 1.01, y(h + 3), q + w * 1.01, y(h - 1), k((.030, .028, .036)), step=0) for h in (h1 + 14, h1 + (h2 - h1) * .38, h1 + (h2 - h1) * .68, h2 - 6)]; f.poly([(q - w * 1.12, y(h2)), (q, y(h3)), (q + w * 1.12, y(h2))], k((.070, .064, .080))); f.poly([(q - w * 1.12, y(h2)), (q, y(h3)), (q - w * .22, y(h2))], k((.135, .100, .108))); f.box(q - w * 1.14, y(h2 + 2), q + w * 1.14, y(h2 - 3), k((.040, .036, .046))); f.line(q, y(h3), q, y(h3 + 16), 1.2, O)
    [f.box(q + w * u - .6, y(h1 + 26), q + w * u + .6, y(h1 + 4), O, step=0) for u in (-1.06, -.7, -.35, 0, .35, .7, 1.06)]; f.box(q - w * 1.08, y(h1 + 27), q + w * 1.08, y(h1 + 25), k((.10, .085, .092))); return f
def manzana_derecha(C):
    """cierra el hueco entre las tiendas y el edificio de la esquina: bodega baja, barda, tanque de agua y arboles."""
    W = VA; z = 'cruce'; F = Frente(C, W, 500., 850., .36, -1, zm(.36), zona=z); F.amb = (.26, .255, .32); L = F.L; al = (.44, .35, .34); col = lambda x, h: aire_(ilum(al, F.X0 + x / E_, h, .36, FRE, F.amb, 0), .36, .45); xs = [120 + 74 * i for i in range(6)]
    fachada(F, col, 0, 250, [(x - 17, x + 17, 120, 184) for x in xs], hil=16, sueltos=.10, sem=71, tol=.03); ventanitas(F, xs, 120, 184, 34, col, {0, 2, 5}, 72); p = lambda h, k: mul(aire_(ilum(PIED, F.X0 + 200, h, .36, FRE, F.amb, 0), .36, .45), k)
    F.r(0, L, 236, 262, p(250, .5), 0, 5); losa(F, 250, 262, p); [cajon(F, x - 20, x + 20, 262, 290, p) for x in (70, 420)]; F.r(300, 372, 0, 92, (.055, .050, .058), 0, 5); [F.r(302, 370, h, h + 3, aire_((.13, .115, .12), .36, .4), 0, 6) for h in range(6, 92, 11)]
    tanque(C, W, 706., .33, 0, 480, 662, 742, 128, z); arbol15(C, W, 652., .39, 232, 118, 3, z, tono=.95, cal=-1, Db=1184., z=zm(.39) + 10); arbol15(C, W, 790., .42, 250, 110, 5, z, tono=.9, cal=1, Db=832., z=zm(.42) + 10); farol(C, W, 716., .43, 330, -1, Da=0, Db=1184., zona=z)
BAN, ASF = (.118, .108, .118), (.098, .100, .116)                             # banqueta y asfalto mojado
def banquetas(C):
    """lo que hay entre los edificios y la calle: banqueta con su bordillo, charcos que brillan y tapas; en las bocacalles sigue el asfalto con su cebra."""
    W = VA; S = C.suelo2 = Suelo(C, W, 'calle', 1, -996); y0, y1 = 486.6, 515.4; k = 'calle'; tr = lambda a, b: velo(C, max(0, a - 740), min(FIN, b + 660))
    base_piso(C, W, 1, -999, -1100, 860, y0, y1, mul(BAN, .82), BAN, a=.85); base_piso(C, W, 1, -999, 860, 1440, y0, y1, (.112, .108, .126), (.088, .084, .096), a=.85); base_piso(C, W, 1, -999, 1440, 2040, y0, y1, mul(BAN, .80), mul(BAN, .98), a=.76); base_piso(C, W, 1, -999, 2040, 3400, 496.6, y1, mul(BAN, .90), mul(BAN, .98), a=.76)
    # la boca de la avenida: asfalto, bordillos que doblan la esquina y la cebra de aca
    v = tr(-190, 190); S.raya(-168, 164, 1., .69, ASF, 2, vl=v); bk = lambda q: lambda a: mul((.36, .34, .345), q * (.7 + .3 * (a - .69) / .3))
    for X, e in ((-168, -1), (164, 1)): S.raya(X, X + e * 5, .93, .69, bk(1.05), 4, vl=v); S.raya(X - e * 4.5, X, .94, .69, (.040, .038, .046), 4, vl=v)
    [S.raya(x - 10, x + 10, .84, .71, (.36, .362, .395) if i % 4 != 2 else (.255, .26, .285), 3, vl=v) for i, x in enumerate(range(-148, 160, 37))]; S.raya(-160, 160, .895, .88, (.33, .332, .36), 3, vl=v)
    # bordillo de la calle, con sus juntas y la orilla que brilla
    for X0, X1 in ((-900, -168), (164, 880), (1424, 1812)):
        v = tr(X0, X1); S.orilla(X0, X1, .75, mul(BAN, .62), .9, 2, vl=v); S.orilla(X0, X1, .82, mul(BAN, .58), 1., 2, vl=v); S.orilla(X0, X1, .93, (.050, .046, .054), 6., 5, 3.3, vl=v); S.orilla(X0, X1, .93, (.33, .31, .32), 1.5, 6, 0., vl=v); S.orilla(X0, X1, .93, (.012, .012, .016), 1.4, 6, 6.4, vl=v)
        f = S.lam(.93, v); r = random.Random(int(X0)); f.k.z = S.z + 7; x = X0 + 30
        while x < X1: q = W.q(x, .93); f.sub(hd=True).box(q, 508.6, q + 1.3, 514.4, (.020, .019, .024), step=0); x += r.uniform(62, 96)
    S.orilla(864, 1430, .97, (.27, .255, .27), 1.2, 4, 1.2, vl=tr(860, 1440)); S.orilla(864, 1430, .97, (.030, .028, .034), 1.6, 4, 2.7, vl=tr(860, 1440))
    # charcos y manchas de luz: cada tienda, farol y ventana tine el piso que tiene enfrente
    for X, a, w, c, v_, h in ((-560, .74, 150, (1, .70, .40), .30, 12), (-470, .76, 120, (1, .34, .26), .20, 10), (-250, .80, 170, (.40, .46, .54), .20, 9), (0, .78, 210, (.46, .54, .64), .20, 9), (250, .80, 160, (.38, .44, .52), .20, 9), (430, .78, 130, (1, .62, .32), .20, 10), (600, .84, 170, (.62, .70, .80), .30, 9), (650, .74, 110, (1, .72, .42), .30, 11), (748, .73, 60, (1, .66, .34), .42, 10), (820, .80, 120, (1, .62, .32), .20, 9),
                              (905, .78, 110, (1, .62, .34), .20, 9), (1010, .82, 170, (.50, .52, .62), .20, 9), (1150, .76, 200, (.56, .58, .70), .30, 10), (1330, .82, 150, (.48, .50, .60), .20, 9), (1500, .78, 120, (.40, .38, .44), .20, 8), (1675, .76, 120, (1, .64, .34), .30, 10), (1742, .73, 80, (1, .76, .46), .42, 11), (1830, .76, 100, (1, .72, .44), .30, 11), (1960, .78, 130, (1, .64, .34), .20, 10)):
        S.charco(X, a, w * E_, c, v_, 8, ry=h, vl=tr(X - w, X + w))
    r = random.Random(77)
    for i in range(46):                                                        # agua en las juntas: rayitas claras y manchas secas
        X = -520 + 72 * i + r.uniform(-24, 24); a = r.choice((.72, .77, .80, .85, .88, .91)); w = r.uniform(12, 40); f = S.lam(a, tr(X - 30, X + 30)); f.k.z = S.z + 9; y = W.y(0, a); q = W.q(X, a); f.sub(hd=True if i % 3 else None).box(q - w, y - .5, q + w * .7, y + .45, (.42, .44, .50) if i % 2 else (.050, .048, .056), ch=C.ve(.42), step=0)
    for X, a, w in ((330, .80, 17), (1210, .84, 18), (1590, .82, 16)): f = S.lam(a, tr(X - 30, X + 30)); f.k.z = S.z + 10; q, y = W.q(X, a), W.y(0, a); f.disc(q, y, w * a * 1.3, (.050, .048, .056), ry=2.6, step=0); f.disc(q, y - .5, w * a * 1.12, (.125, .118, .130), ry=1.9, step=1)
def acera_lado(C, X, e, a1, vl=None):
    """banqueta que acompana un muro de lado hacia el fondo, con su bordillo."""
    S = C.suelo; S.raya(min(X, X + 58 * e), max(X, X + 58 * e), .69, a1, lambda a: aire_(mul(BAN, 1.12), a, .55), 1); S.raya(X + 56 * e if e > 0 else X - 60, X + 60 * e if e > 0 else X - 56, .69, a1, lambda a: aire_((.36, .335, .34), a, .55), 2); S.raya(X + 60 * e if e > 0 else X - 66, X + 66 * e if e > 0 else X - 60, .69, a1, lambda a: aire_((.040, .038, .046), a, .55), 2)
def esquinas(C):
    acera_lado(C, XB, 1, .40); acera_lado(C, X2, -1, .45)
    esquina_diner(C); casa_bar(C, 560.); manzana_derecha(C); farol(C, VA, -427., .50, 365, 1, Da=0, Db=560., zona='cruce'); arbol15(C, VA, -452., .44, 205, 96, 9, 'cruce', tono=1., cal=1, Db=560.)
def cruce(s): banquetas(s); esquinas(s)
