"""callejon15.py: el callejon entre las dos casas de cerca: patios con reja, contenedores, poste con sus cables, la casa alta y las azoteas del fondo, y la armazon con las dos pantallas."""
from cruce15 import *
CJ = 'callejon'
LUCES += [Luz(1262, 352, .55, FAROL, .95, 105), Luz(1015, 300, .40, FAROL, .8, 110)]
def bote(C, W, X, a, ancho_, alto, hondo, c, sem, lleno=False, z=None):
    """contenedor de basura: caja con canto, costillas, tapa inclinada con luz y ruedas."""
    w = ancho_ * E_; F = Frente(C, W, X - ancho_ / 2, X + ancho_ / 2, round(a - .01 * hondo, 2), 1 if a > .6 else -1, z if z is not None else (-745 if a > .6 else zm(a) + 34), sal=.04, zona=CJ); F.amb = (.33, .32, .37); r = random.Random(sem); m = lambda k, h=60: aire_(mul(ilum(c, X, h, a, FRE, F.amb, 0), k), a, .35); d = .01 * hondo
    F.disco(w / 2, 1, w * .62, (.018, .017, .022), 0, 0, rh=5, ch=C.ve(.76)); F.caja(4, w - 4, 8, alto * .82, m(1.), m(.55), None, d, 2); k = lambda *q, **z_: F.r(*q, **z_)
    for i in range(5): x = 10 + (w - 20) * i / 4; F.r(x - 2.6, x + 2.6, 10, alto * .80, m(.66), d, 20); F.r(x - 2.6, x - 1.4, 10, alto * .80, m(1.5), d, 21)
    F.r(4, w - 4, alto * .74, alto * .82, m(.70), d, 22); F.r(4, w - 4, alto * .805, alto * .82, m(1.9), d, 23); F.cuad((0, alto * .82), (w, alto * .82), (w - 5, alto), (5, alto), aire_((.050, .050, .058), a, .35), d, 24); [F.cuad((5 + (w - 10) * i / 3 + 2, alto * .84), (5 + (w - 10) * (i + 1) / 3 - 2, alto * .84), (5 + (w - 10) * (i + 1) / 3 - 4, alto * .98), (5 + (w - 10) * i / 3 + 4, alto * .98), aire_((.092, .092, .104), a, .35), d, 25) for i in range(3)]; F.r(3, w - 3, alto * .985, alto * 1.01, aire_((.24, .225, .235), a, .35), d, 26)
    [F.disco(x, 5, 5.5, (.020, .020, .024), d, 20) for x in (14, w - 14)]; F.r(w * .30, w * .70, alto * .36, alto * .60, m(.80), d, 21); F.r(w * .36, w * .64, alto * .46, alto * .50, m(1.45), d, 22)
    if lleno: [F.disco(w * u, alto * v, w * q, aire_((.030, .030, .037), a, .35), d, 23, rh=w * q * .8) for u, v, q in ((.25, 1.0, .13), (.52, 1.05, .16), (.76, 1.0, .12))]
    for _ in range(4): x, h = r.uniform(12, w - 22), r.uniform(14, alto * .7); F.r(x, x + r.uniform(5, 13), h, h + r.uniform(1.5, 4), aire_((.24, .13, .085), a, .35), d, 22, hd=True)
    return F
def reja(C, W, X0, X1, a, alto, postes=3, z=None, paso=8.4, base=0):
    """malla de alambre: postes, tubo de arriba, tramado en diagonal y alambre de puas."""
    D0, D1 = max(200, X0 - (ANCHO - W.V) / (E_ * a) - 6), min(2030, X1 + W.V / (E_ * a) + 6); f = Foto(hoja(C, CJ, a, 1 if a > .5 else -1, velo(C, D0, D1)), 1 if a > .5 else -1, z if z is not None else (-800 if a > .5 else zm(a) + 30)); q0, q1, y0, y1 = W.q(X0, a), W.q(X1, a), W.y(alto, a), W.y(base, a); O, L_ = aire_((.105, .092, .096), a, .4), aire_((.36, .29, .255), a, .3)
    f.box(q0, y0, q1, y1, (.050, .046, .054), ch=C.ve(.30), step=0); m = f.sub(ch=C.ve(.42)); H = y1 - y0; n = int((q1 - q0 + H) / paso)
    for i in range(1, n):
        x = q0 + paso * i; a0, b0 = (x, y1) if x < q1 else (q1, y1 - (x - q1)); a1, b1 = (x - H, y0) if x - H > q0 else (q0, y1 - (x - q0)); k = m.sub(hd=True if i % 2 else None); k.line(a0, b0, a1, b1, .62, (.27, .245, .255), step=0); k.line(q0 + q1 - a0, b0, q0 + q1 - a1, b1, .62, (.235, .215, .225), step=0)
    f.k.z += 2; [(f.box(x - 1.7, y0 - 5, x + 1.7, y1, O, step=0), f.box(x - 1.7, y0 - 5, x - .7, y1, L_, step=0)) for x in [q0 + (q1 - q0) * i / postes for i in range(postes + 1)]]; f.k.z += 1; f.box(q0, y0 - 1.2, q1, y0 + 1.2, O, step=0); f.box(q0, y0 - 1.3, q1, y0 - .4, L_, step=0); f.box(q0, y1 - 3, q1, y1 - 1.6, O, step=0)
    [f.line(q0, y0 - 2.2 - i * 2, q1, y0 - 2.2 - i * 2, .5, (.17, .155, .165), step=0) for i in range(2)]; return f
def bolsas(C, W, X, a, sem, n=4):
    """bolsas de basura amontonadas, con el brillo del plastico."""
    F = Frente(C, W, X - 40, X + 40, a, 1, -742, zona=CJ); r = random.Random(sem); F.disco(66, 1, 62, (.018, .017, .022), 0, 0, rh=4.5, ch=C.ve(.76))
    for i in range(n): x, h, q = 34 + 24 * i + r.uniform(-5, 5), (15 if i % 2 else 13), r.uniform(15, 20); F.disco(x, h, q, (.036, .036, .044), 0, 2 + 4 * i, rh=q * .92); F.cuad((x - 5, h + q * .7), (x + 4, h + q * .7), (x + 6, h + q * 1.35), (x - 7, h + q * 1.3), (.030, .030, .037), 0, 3 + 4 * i); F.disco(x - q * .32, h + q * .30, q * .30, (.125, .125, .145), 0, 4 + 4 * i, rh=q * .14); F.disco(x + q * .30, h + q * .05, q * .22, (.20, .135, .09), 0, 4 + 4 * i, rh=q * .09)
def casa_alta(C):
    """la casa alta que sale detras de la esquina: frente a .40 y su lado hacia el fondo, con escalera de emergencia."""
    W = VA; a = .40; F = Frente(C, W, 690., 917., a, -1, zm(a) - 4, zona=None); F.amb = (.245, .235, .30); H = 905; L = F.L; al = (.42, .36, .37); col = lambda x, h: aire_(ilum(al, F.X0 + x / E_, h, a, FRE, F.amb, 0), a, .42); xs = [L - 52 - 74 * i for i in range(5)]; P = [(150 + 120 * j, 222 + 120 * j) for j in range(6)]; r = random.Random(14)
    fachada(F, col, 0, H - 26, [(x - 18, x + 18, h0, h1) for x in xs for h0, h1 in P], hil=17, sueltos=.10, sem=81, tol=.03)
    for j, (h0, h1) in enumerate(P): ventanitas(F, xs, h0, h1, 36, col, {i for i in range(5) if r.random() < .30}, 83 + j)
    p = lambda h, k: mul(aire_(ilum(PIED, 860, h, a, FRE, F.amb, 0), a, .42), k); F.r(0, L, H - 44, H - 20, p(H, .5), 0, 5); losa(F, H - 20, H, p); F.r(0, L, 128, 138, p(130, .8), 0, 5); cajon(F, L - 150, L - 104, H, H + 64, p); cajon(F, L - 60, L - 30, H, H + 40, p)
    C.casas['ALTA'] = F; amb = (.255, .245, .31); M = Lado(C, W, 917., a, .32, 1, -1, zm(.32) + 4, paso=10, Da=700., Db=2030., vuelo=90); C.casas['AL'] = M; muro = lambda h, q: aire_(ilum(al, 917., h, q, DER_, amb, 0), q, .5); pi = lambda h, q: aire_(ilum(PIED, 917., h, q, DER_, amb, 0), q, .5); fi = lambda h, q: aire_(mul(ilum(FIER, 930., h, q, DER_, amb, 0), 1.2), q, .4)
    for t in M:
        q = t.a
        for h0, h1, c in tramos(0, H - 26, lambda h: muro(h, q), .03, 28.): t.banda(h0, h1, c, 0)
        t.banda(H - 44, H - 20, mul(pi(H, q), .5), 1); t.filo(H - 20, H, mul(pi(H, q), .9), 2, sal=9); t.filo(H - 3, H, mul(pi(H, q), 1.4), 3, sal=9)
        if t.i in (1, 2, 5, 6):
            for j, (h0, h1) in enumerate(P):
                luz = random.Random(j * 7 + t.i // 4).random() < .4; A, B, _ = cristal(random.Random(j), luz); t.banda(h0, h1, aire_(A, q, .4), 2); t.banda(h0, (h0 + h1) / 2, aire_(B, q, .4), 3); t.banda(h1, h1 + 9, mul(pi(h1, q), .85), 3); t.banda(h0 - 6, h0, mul(pi(h0, q), 1.15), 3, sal=3)
                if t.i in (2, 6): t.cara(h0, h1, -8, 0, mul(muro(h0, q), .7), 4)
    for h in (258, 378, 498, 618): balcon(M, h, .39, .34, 26, fi, base=8, alto=40)
    for h in (258, 378, 498): escalera(M, h, h + 120, .38, .35, 6, 19, fi)
def con_velo(h, v): q = copy.copy(h); q.vl = v; return q
def azoteas(C):
    """las casas bajas donde termina el callejon, con sus tinacos y sus ventanas; atras de ellas, la bruma."""
    W = VA; a = .24; hj = Hoja(C, a, -1, 200., 2030.); V = {}; C.azot = []; r = random.Random(33); y0 = W.y(0, a) + 1; X = 640.
    while X < 2260:
        w, h = r.uniform(74, 150), r.uniform(250, 420); u, v = tras(a, X, X + w); D1 = next(d for d in (1400., 1560., 1720., 1880., 2030.) if d > u + 4); f = V.get(D1) or V.setdefault(D1, Foto(con_velo(hj, velo(C, 200., D1)), -1, zm(a) - 20)); f.k.z = zm(a) - 20; q0, q1 = W.q(X, a), W.q(X + w, a); C.azot.append((X, w, h, f.pl.vl)); c = aire_(mul((.150, .128, .146), r.uniform(.8, 1.15)), a, .55); f.box(q0, W.y(h, a), q1 + .3, y0, c, step=0); f.k.z += 1; f.box(q0 - 1, W.y(h, a) - 1, q1 + 1, W.y(h - 9, a), mul(c, 1.35), step=0); f.box(q0, W.y(h - 9, a), q0 + 2, y0, mul(c, .7), step=0)
        for i in range(int(w / 26)):
            for j in range(int((h - 60) / 62)):
                x = q0 + 5 + i * 26 * E_ * a; y = W.y(100 + 62 * j, a)
                if r.random() < .55: L_ = r.random() < .45; f.box(x, y - 7.5, x + 5, y, aire_((.92, .66, .36), a, .30) if L_ else aire_((.070, .080, .102), a, .5), step=0, **({} if L_ else dict(hd=True)))
        u = r.random()
        if u < .34: x = (q0 + q1) / 2; Y = W.y(h, a); [f.line(x + d, Y, x + d * .8, Y - 9, 1., c, step=0) for d in (-5, 5)]; f.box(x - 6.5, Y - 21, x + 6.5, Y - 9, mul(c, .85), step=0); f.poly([(x - 7.5, Y - 21), (x, Y - 27), (x + 7.5, Y - 21)], mul(c, 1.2))
        elif u < .62: x = q0 + (q1 - q0) * r.uniform(.2, .6); f.box(x, W.y(h, a) - 8, x + 13, W.y(h, a), mul(c, .9), step=0)
        else: x = q0 + (q1 - q0) * r.uniform(.2, .8); f.line(x, W.y(h, a), x, W.y(h, a) - 20, .9, mul(c, .8), step=0); f.line(x - 5, W.y(h, a) - 15, x + 5, W.y(h, a) - 15, .8, mul(c, .8), step=0)
        X += w + r.choice((0, 0, 0, 14))
    g = Foto(Hoja(C, .20, -1, 200., 1700.), -1, zm(.20) - 30)
    for i in range(7): g.glow(W.q(760 + 270 * i, .20), 412, 170, 62, (.36, .36, .43), .30, step=0)
def casa_tanque(C):
    """la bodega del lado derecho con el tanque de agua en la azotea."""
    W = VA; a = .36; F = Frente(C, W, 1389., 1600., a, -1, zm(a) - 4, hasta=1750.); F.amb = (.23, .225, .285); H = 545; L = F.L; al = (.40, .34, .35); col = lambda x, h: aire_(ilum(al, F.X0 + x / E_, h, a, FRE, F.amb, 0), a, .45); xs = [46 + 78 * i for i in range(4)]; P = ((170, 240), (300, 370), (420, 490)); fachada(F, col, 0, H - 24, [(x - 18, x + 18, h0, h1) for x in xs for h0, h1 in P], hil=17, sueltos=.10, sem=91, tol=.03); [ventanitas(F, xs, h0, h1, 36, col, l, 92 + j) for j, ((h0, h1), l) in enumerate(zip(P, ({1}, {0, 2}, {3})))]
    p = lambda h, k: mul(aire_(ilum(PIED, 1420, h, a, FRE, F.amb, 0), a, .45), k); F.r(0, L, H - 40, H - 18, p(H, .5), 0, 5); losa(F, H - 18, H, p); C.casas['TQ'] = F; amb = (.25, .24, .305)
    M = Lado(C, W, 1389., a, .30, -1, -1, zm(.30) + 4, paso=10, Da=200., Db=1750., vuelo=90); C.casas['TL'] = M; muro = lambda h, q: aire_(ilum(al, 1389., h, q, IZQ_, amb, 0), q, .5); pi = lambda h, q: aire_(ilum(PIED, 1389., h, q, IZQ_, amb, 0), q, .5)
    for t in M:
        for h0, h1, c in tramos(0, H - 24, lambda h: muro(h, t.a), .03, 28.): t.banda(h0, h1, c, 0)
        t.banda(H - 40, H - 18, mul(pi(H, t.a), .5), 1); t.filo(H - 18, H, mul(pi(H, t.a), .9), 2, sal=9); t.filo(H - 3, H, mul(pi(H, t.a), 1.4), 3, sal=9)
        if t.i in (1, 4): [(t.banda(h0, h1, aire_((.075, .092, .122), t.a, .5), 2), t.cara(h0, h1, -8, 0, mul(muro(h0, t.a), .7), 4), t.banda(h1, h1 + 9, mul(pi(h1, t.a), .85), 3)) for h0, h1 in P]
    tanque(C, W, 1500., .33, H - 6, H + 78, H + 178, H + 224, 62, CJ, z=zm(.33), Da=0., Db=1750.)
def poste(C):
    """poste de madera con crucetas, transformador, farol y los cables que se mecen."""
    W = VA; a = .55; X = 1286.; f = Foto(hoja(C, CJ, a, 1, velo(C, 380, X + 740)), 1, -790); q, y = W.q(X, a), lambda h: W.y(h, a); H = 470
    f.quad((q - 3.6, y(H)), (q + 3.6, y(H)), (q + 5, y(0)), (q - 5, y(0)), (.066, .054, .052)); f.quad((q - 3.2, y(H)), (q - 1.6, y(H)), (q - 2.4, y(0)), (q - 4.6, y(0)), (.175, .128, .095)); f.line(q - 30, y(H - 26), q + 27, y(H - 33), 3.8, (.072, .060, .058)); f.line(q - 21, y(H - 56), q + 21, y(H - 60), 2.9, (.066, .055, .054)); [f.box(q + d - 1.6, y(H - 14), q + d + 1.6, y(H - 26), (.26, .27, .30), step=0) for d in (-25, -12, 12, 23)]; f.box(q + 5, y(H - 84), q + 20, y(H - 134), (.090, .092, .104)); f.box(q + 5, y(H - 84), q + 8, y(H - 134), (.17, .165, .18), step=0); f.box(q + 5, y(H - 84), q + 20, y(H - 88), (.20, .195, .21), step=0)
    f.path([(q - 2, y(H - 104)), (q - 17, y(H - 90)), (q - 33, y(H - 92))], 2.6, (.090, .076, .072)); f.quad((q - 44, y(H - 90)), (q - 25, y(H - 90)), (q - 28, y(H - 100)), (q - 41, y(H - 100)), (1, .86, .56), ch=C.lz.c); f.glow(q - 34, y(H - 106), 50, 42, (1, .68, .34), .42); f.sub(hd=True).glow(q - 34, y(H - 250), 46, 110, (1, .66, .34), .20, step=0)
    v = velo(C, 840, 1800)
    for i, (h0, h1, sag, X1) in enumerate(((H - 20, 500, 26, 848), (H - 30, 470, 30, 848), (H - 58, 430, 26, 848), (H - 20, 540, 22, 1445), (H - 30, 505, 24, 1445))):
        g = f.sub(gr=[C.vi[i % 3]]); g.k.z += 2; u0, u1 = q, W.q(X1, a); g.path([(u0 + (u1 - u0) * u, y(h0 + (h1 - h0) * u) + 4 * sag * u * (1 - u)) for u in (0, .14, .28, .42, .56, .70, .85, 1)], 1.0, (.045, .043, .052))
def portico15(C):
    """la armazon que cruza el callejon: dos vigas con profundidad, su pata, las lamparas y las dos pantallas que siguen la cancion."""
    W = VA; X0, X1 = 800., 1284.; T = C.T; v = velo(C, max(0, X0 - 640), X1 + 560); P = {a: Foto(hoja(C, CJ, a, 1, v), 1, z) for a, z in ((.71, -690), (.74, -640), (.75, -600))}; h0, h1 = 410., 488.; FE, L_ = (.050, .050, .060), (.215, .205, .225); n = 18
    for a, k in ((.71, .72), (.74, 1.)):
        f = P[a]; q = lambda X: W.q(X, a); y = lambda h: W.y(h, a); [f.line(q(X0), y(h), q(X1), y(h), 4.6, mul(FE, k)) for h in (h0, h1)]; [f.line(q(X0), y(h) - 1.9, q(X1), y(h) - 1.9, 1., mul(L_, k * g)) for h, g in ((h1, 1.), (h0, .7))]
        for i in range(n): u, w = X0 + (X1 - X0) * i / n, X0 + (X1 - X0) * (i + 1) / n; f.line(q(u), y((h0, h1)[i % 2]), q(w), y((h1, h0)[i % 2]), 2.2, mul((.085, .082, .096), k), step=0)
        f.k.z += 1; [f.box(q(X) - 2, y(h1), q(X) + 2, y(h0), mul(FE, k), step=0) for X in (X0 + 8, X0 + 150, X0 + 300, X1 - 4)]
        q_ = q(X1 - 6); f.box(q_ - 4.4, y(h1 + 6), q_ + 4.4, y(0), mul((.058, .057, .068), k)); f.box(q_ - 4.4, y(h1 + 6), q_ - 2.6, y(0), mul(L_, k)); f.box(q_ - 8, y(10), q_ + 8, y(0), mul(FE, k)); [f.line(q_ - 4, y(h0 - 60), q_ - 44, y(h0), 3., mul(FE, k), step=0)] if a > .72 else None
    b, s_ = P[.75], P[.74]; q = lambda X: W.q(X, .75); y = lambda h: W.y(h, .75)
    for i, (x0, x1, a0, a1) in enumerate(((958, 1078, 362, 466), (1146, 1254, 372, 466))):
        s_.k.z += 4; u0, u1 = W.q(x0, .74), W.q(x1, .74); s_.box(u0, W.y(a1, .74), u1, W.y(a0, .74), (.045, .043, .052)); s_.box(u0, W.y(a1, .74), u1, W.y(a1 - 4, .74), (.22, .21, .23)); a, d, c, e = q(x0), q(x1), y(a1), y(a0); f = b; [f.box(x - 3, y(h1), x + 3, c, FE) for x in (a + 12, d - 12)]; f.box(a, c, d, e, (.115, .110, .124)); f.box(a, c, d, c + 1.4, (.34, .32, .34)); f.box(a + 4.5, c + 4.5, d - 4.5, e - 4.5, (.016, .013, .019)); m, Y = (a + d) / 2, (c + e) / 2; f.glow(m, Y, 92, 58, NEO if i == 0 else (.80, .84, .95), .20)
        if i == 0:
            h = 38.
            for j in range(5):
                x = a + 28 + 23.6 * j; w = j == 0; col = (.96, .95, .97) if w else NEO; ch = C.lz.b if w else C.flechas[j - 1]
                for g in (-1, 1): Q = [(x - h * .42, Y + g * h / 2), (x - h * .42 + 15, Y + g * h / 2), (x + 15, Y - g * .25), (x, Y - g * .25)]; f.quad(*Q, (.20, .19, .21) if w else (.17, .032, .055), step=0); t = f.sub(); t.q = None; t.k.z += 1; t.quad(*Q, col, ch=ch, step=0)
            f.k.z += 2
        else: [f.box(m - v_, Y - v_, m + v_, Y + v_, cc, **({} if cc[0] < .1 else dict(ch=C.lz.b))) for v_, cc in ((14.5, (.95, .95, .97)), (9.4, (.016, .013, .019)))]
    f = P[.74]; f.k.z += 6
    for X in (945., 1278.): x, y_ = W.q(X, .74), W.y(h1, .74); f.box(x - 18, y_ - 2, x + 18, y_ + 8, (.10, .098, .112)); f.box(x - 16, y_ + 6, x + 16, y_ + 10, (1, .97, .90), ch=C.lz.c); f.glow(x, y_ + 9, 48, 28, (1, .92, .80), .42); f.sub(hd=True).glow(x, y_ + 112, 54, 132, (.80, .86, .98), .12)
def piso_callejon(C):
    """el piso mojado del callejon y del patio: refleja el cielo, con charcos y las sombras de las paredes."""
    W = VA; base_piso(C, W, -1, -999, 727, 1620, 432, 487.4, (.222, .206, .238), (.128, .120, .140)); S = C.suelo3 = Suelo(C, W, CJ, -1, -996); r = random.Random(12)
    for X, a, w, c, v, h in ((1080, .30, 200, (.46, .45, .53), .42, 26), (1100, .42, 190, (.46, .45, .53), .42, 20), (1120, .54, 190, (.44, .43, .51), .30, 16), (1090, .64, 230, (.40, .40, .48), .30, 14), (1262, .53, 80, (1, .68, .36), .42, 15), (1015, .39, 80, (1, .68, .36), .30, 18), (900, .62, 100, (.018, .018, .026), .58, 16), (1400, .62, 110, (.018, .018, .026), .58, 16), (895, .50, 90, (.018, .018, .026), .42, 20), (1420, .48, 110, (.018, .018, .026), .42, 20)): S.charco(X, a, w * E_, c, v, 2, ry=h)
    for i in range(34): X, a = r.uniform(900, 1410), r.uniform(.30, .67); w = r.uniform(10, 34); f = S.lam(a); f.k.z = S.z + 5; q, y = W.q(X, round(a, 2)), W.y(0, round(a, 2)); f.sub(hd=True if i % 2 else None).box(q - w * a * 1.6, y - .55, q + w * a * 1.6, y + .5, (.62, .61, .70) if i % 3 else (.060, .056, .068), ch=C.ve(.42), step=0)
    [S.orilla(864, 1430, a, (.070, .066, .078), .9, 4) for a in (.57, .66)]
def cosas(C):
    W = VA; reja(C, W, 850, 984, .55, 200, 2); reja(C, W, 1212, 1443, .56, 200, 4); reja(C, W, 950, 1108, .38, 200, 3, paso=6.4)
    bote(C, W, 902, .64, 74, 106, 4, (.24, .33, .30), 1); bote(C, W, 1338, .61, 84, 108, 4, (.23, .32, .29), 2, True); bote(C, W, 1012, .46, 76, 108, 3, (.24, .31, .32), 3); bolsas(C, W, 1236, .63, 4, 4)
    F = Frente(C, W, 1186, 1206, .62, 1, -741, zona=CJ); w = F.L; F.disco(w / 2, 1, w * .7, (.018, .017, .022), 0, 0, rh=4, ch=C.ve(.76)); n = 6                    # bote redondo de lamina
    for i in range(n): b0, b1 = math.pi * i / n, math.pi * (i + 1) / n; F.r(w / 2 - w / 2 * math.cos(b0), w / 2 - w / 2 * math.cos(b1), 2, 62, mix((.26, .25, .27), (.060, .060, .070), min(1, abs((i + .5) / n - .28) * 1.6)), 0, 2)
    [F.r(-1, w + 1, h, h + 3, (.075, .073, .083), 0, 4) for h in (18, 40, 58)]; F.disco(w / 2, 63, w * .54, (.15, .145, .16), 0, 5, rh=5); F.r(w * .4, w * .6, 66, 71, (.11, .105, .12), 0, 5)
    farol(C, W, 985., .40, 300, 1, zona='calle')
def callejon(s): calle_vida.viento(s); piso_callejon(s); azoteas(s); casa_alta(s); casa_tanque(s); poste(s); cosas(s)
