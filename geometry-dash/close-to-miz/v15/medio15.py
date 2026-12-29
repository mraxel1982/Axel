"""medio15.py: lo que hay entre los edificios de cerca y el cielo: la avenida del cruce, el callejon y el muelle. Mismas reglas que casas15 (cada cosa a su distancia), con menos detalle mientras mas lejos."""
from casas15 import *
NIE2 = (.120, .146, .188)                                                      # aire de la ciudad a lo lejos
zm = lambda a: int(-985 + 1500 * (a - .08))                                    # escalon de lo que esta a tamano a (capa -1)
def aire_(c, a, k=.62): w = k * max(0., 1 - a / AF); return tuple(u * (1 - w) + v * w for u, v in zip(c, NIE2))
def pasos(a0, a1, corte=.30):
    """de cerca a lejos: laminas de .01 cerca y de .02 a lo lejos, donde ya no se nota."""
    A, a = [round(a0, 2)], round(a0, 2)
    while a > a1 + .004: a = round(a - (.01 if a > corte + .004 else .02), 2); A.append(max(a, round(a1, 2)))
    return A
class Suelo:
    """piso que se va a lo lejos. La base es de color parejo (no necesita moverse); lo pintado (cebras, rayas, bordillos, charcos) va en laminas, cada una a su distancia, para que corra hacia el punto de fuga."""
    def __init__(s, C, W, zona, zl, z): s.C, s.W, s.zona, s.zl, s.z = C, W, zona, zl, z; s.F = {}
    def lam(s, a, vl=None):
        a = round(a, 2)
        if (a, vl) not in s.F: s.F[a, vl] = Foto(hoja(s.C, s.zona, a, s.zl, vl), s.zl, s.z)
        return s.F[a, vl]
    def raya(s, X0, X1, a0, a1, c, dz=1, vl=None, **k):
        """franja que corre hacia el fondo entre X0 y X1, de a0 (cerca) a a1 (lejos)."""
        A = pasos(a0, a1); W = s.W
        for p, q in zip(A, A[1:]):
            m = round(p if p - q < .015 else (p + q) / 2, 2); f = s.lam(m, vl); y0, y1 = W.y(0, q), W.y(0, p); f.k.z = s.z + dz; f.box(W.q(X0, (p + q) / 2) if p - q > .015 else W.q(X0, m), y0 - .12, W.q(X1, (p + q) / 2) if p - q > .015 else W.q(X1, m), y1 + .12, c if not callable(c) else c(m), step=0, **k)
    def orilla(s, X0, X1, a, c, w=1.2, dz=2, dy=0., vl=None, **k):
        """linea paralela a la pantalla."""
        f = s.lam(a, vl); f.k.z = s.z + dz; y = s.W.y(0, a) + dy; n = max(1, int((X1 - X0) * E_ * a / 520) + 1)
        for i in range(n): f.box(s.W.q(X0 + (X1 - X0) * i / n, a), y - w / 2, s.W.q(X0 + (X1 - X0) * (i + 1) / n, a) + .4, y + w / 2, c, step=0, **k)
    def charco(s, X, a, rx, c, v=.42, dz=3, ry=None, vl=None, **k):
        f = s.lam(a, vl); f.k.z = s.z + dz; f.glow(s.W.q(X, a), s.W.y(0, a), rx * a, (ry or rx * .10) * a, c, v, step=0, **k)
def base_piso(C, W, zl, z, X0, X1, y0, y1, c0, c1, a=.69, zona='calle', n=None, sale=(0, 0)):
    """color del piso entre dos renglones: un fondo y un degradado encima, partidos en tramos que se prenden al verse."""
    pl = hoja(C, zona, a, zl); q0, q1 = W.q(X0, a), W.q(X1, a); n = n or max(1, int((q1 - q0) / 420) + 1)
    for i in range(n):
        u, v = q0 + (q1 - q0) * i / n, q0 + (q1 - q0) * (i + 1) / n; f = Foto(pl, zl, z, tramo=(u, v))
        if not f.vive: continue
        f.box(u - .4, y0, v + .4, y1, c1, step=0); f.k.z = z + 1; f.k.lin(f.p(v + .4, y0), f.p(u - .4, y0), f.p(v + .4, y1), c0, step=0)
def farol(C, W, X, a, h, mira=1, zl=-1, z=None, base=0., c=(1, .68, .34), Da=0., Db=FIN, luz=1., zona=None):
    """farol de la calle a tamano a: poste, brazo, lampara, su aire encendido y su reflejo en el piso mojado."""
    d = (20 + 170 * a) / (E_ * a); D0, D1 = max(Da, X - (ANCHO - W.V) / (E_ * a) - d), min(Db, X + W.V / (E_ * a) + d)
    if D1 <= D0 + 2: return None
    f = Foto(hoja(C, zona, a, zl, velo(C, D0, D1)) if zona else Hoja(C, a, zl, D0, D1), zl, z if z is not None else zm(a) + 40); q, y = W.q(X, a), lambda v: W.y(v, a); e = a / .69; k = aire_((.075, .070, .078), a); l = aire_((.40, .25, .13), a, .3); w = 5.6 * e; L = 44 * e * mira
    f.box(q - w * .5, y(h - 26), q + w * .5, y(base), k, step=0); f.box(q - w * .5 * (1 if mira > 0 else -.1), y(h - 40), q - w * .1 if mira > 0 else q + w * .5, y(base + 90), l, step=1); f.box(q - w * .95, y(base + 62), q + w * .95, y(base), mul(k, .8), step=1)
    P = [(q, y(h - 30)), (q + L * .06, y(h - 14)), (q + L * .22, y(h - 3)), (q + L * .46, y(h))]; f.path(P, w * .95, k); f.path([(u, v - w * .30) for u, v in P], w * .30, l); f.quad((q + L * .40, y(h + 4)), (q + L * 1.18, y(h + 1)), (q + L * 1.22, y(h - 7)), (q + L * .36, y(h - 6)), k)
    f.quad((q + L * .46, y(h - 6)), (q + L * 1.18, y(h - 6.5)), (q + L * 1.06, y(h - 11.5)), (q + L * .56, y(h - 11)), (1, .93, .74), ch=C.lz.c); m = q + L * .8; f.glow(m, y(h - 9), 84 * e, 66 * e, c, .30 * luz, step=1); f.glow(m, y(h - 8), 38 * e, 24 * e, (1, .78, .46), .42 * luz, step=0)
    if a > .5: f.sub(hd=True).glow(m, y(h - 130), 62 * e, 150 * e, (1, .66, .34), .12, step=0)
    return f, m, e
def losa(F, h0, h1, p):
    """cornisa de un frente mediano. Solo vuela si la casa esta cerca: a esta distancia un plano son mas de metro y medio, y la losa se despegaria del muro."""
    d = .01 if F.a >= .55 else 0.; L = F.L; F.r(-2, L + 2, h0 - 3, h0, p(h1, .22), d, 11); F.r(-3, L + 3, h0, h1, p(h1, .95), d, 12); F.r(-4, L + 4, h1 - 3.5, h1 + 2, p(h1, 1.5), d, 16)
def cajon(F, x0, x1, h, h1, p):
    """caseta o aparato en la azotea: se para un plano atras de la cornisa, con su costado, su orilla de luz y sus rejillas."""
    F.r(x0, x1, h - 16, h1, p(h1, .42), -.02, 0); F.r(x0, x1, h - 16, h1, p(h1, .80), -.01, 0); F.r(x0 - 1.5, x1 + 1.5, h1 - 2.6, h1 + 1, p(h1, 1.5), -.01, 1); [F.r(x0 + 5, x1 - 5, k, k + 2, p(h1, .45), -.01, 1, hd=True) for k in range(int(h) + 6, int(h1) - 7, 6)]
def ventanitas(F, xs, h0, h1, w, col, luces, sem, pie=True):
    """ventanas de un frente mediano: hueco de verdad. El vidrio va un plano atras solo si la casa esta cerca; de lejos taparia media ventana, y basta la sombra del dintel."""
    r = random.Random(sem); e = -.01 if F.a >= .55 else 0.; g, z = (12, 0) if e else (0, 1)
    for i, x in enumerate(xs):
        luz = i in luces; a, b, c = cristal(r, luz); a, b, c = [aire_(q, F.a, .25 if luz else .5) for q in (a, b, c)]; m = (h0 + h1) / 2; j = aire_(mul(ilum(LADR, F.X0 + x / E_, m, F.a, FRE, F.amb), .7), F.a); F.r(x - w / 2 - g, x + w / 2 + g, h0 - (3 if e else 0), h1 + (4 if e else 0), j if e else mul(j, .5), e, z); F.r(x - w / 2 + 2, x + w / 2 - 2, m, h1 - 3, a, e, z + 1); F.r(x - w / 2 + 2, x + w / 2 - 2, h0 + 2, m, b, e, z + 1); F.r(x - w / 2, x + w / 2, m - 1.6, m + 1.6, (.07, .06, .065) if not luz else (.24, .15, .09), e, z + 2)
        if not e: F.r(x - w / 2, x + w / 2, h1 - 6, h1, mul(j, .30), 0, z + 2)
        if luz and r.random() < .6: F.r(x - w / 2 + 2, x - w / 2 + 2 + w * .2, h0 + 2, h1 - 3, mul(a, .7), e, z + 2, hd=True)
        if not luz: F.r(x - w * .28, x - w * .06, m, h1 - 3, c, e, z + 2, hd=True)
        p = aire_(ilum(PIED, F.X0 + x / E_, m, F.a, FRE, F.amb), F.a); F.r(x - w / 2 - 4, x + w / 2 + 4, h1, h1 + 9, mul(p, .9), 0, 4); F.r(x - w / 2 - 5, x + w / 2 + 5, h0 - 6, h0, mul(p, 1.2), 0, 4) if pie else None
def tienda(F, x0, x1, sem, luz=(1., .80, .50), h0=18, h1=118, tela=(.42, .10, .10), tela2=(.55, .50, .44), letra=None, cl=(1, .20, .24), ch=None, hl=None, puerta=True, ray=True):
    """local de un frente mediano: interior con luz un plano atras, marco en el hueco, toldo que vuela y letrero de neon."""
    r = random.Random(sem); k = .72; e = -.01; F.r(x0 - 26, x1 + 26, h0 - 3, h1 + 5, mul(luz, .62), e, 0); F.r(x0 - 26, x1 + 26, h1 - 22, h1 + 5, mul(luz, .95), e, 1); F.r(x0 - 26, x1 + 26, h0 - 3, h0 + 26, mul(luz, .28), e, 1); n = max(3, int((x1 - x0) / 13))
    for i in range(n): x = x0 + (x1 - x0) * (i + r.uniform(.1, .5)) / n; F.r(x, x + r.uniform(5, 9), h0 + 26, h0 + r.uniform(36, 60), mul(r.choice(((.62, .22, .14), (.80, .62, .32), (.26, .32, .34), (.44, .28, .16))), .95), e, 2, hd=True if i % 2 else None)
    for i in range(max(1, int((x1 - x0) / 70))): x = x0 + r.uniform(.2, .8) * (x1 - x0); F.disco(x, h0 + 48, 6.5, (.10, .07, .07), e, 3); F.r(x - 9, x + 9, h0, h0 + 42, (.11, .08, .085), e, 3)
    m = max(2, int(round((x1 - x0) / 52))); [F.r(x0 + (x1 - x0) * i / m - 1.8, x0 + (x1 - x0) * i / m + 1.8, h0, h1, (.055, .048, .052), 0, 1) for i in range(m + 1)]; F.r(x0, x1, h1 - 19, h1 - 16, (.055, .048, .052), 0, 1)
    p = aire_(mul(ilum(PIED, F.X0 + x0 / E_, 20, F.a, FRE, F.amb), .5), F.a, .4); F.r(x0 - 5, x1 + 5, 0, h0, p, 0, 4); F.r(x0 - 5, x1 + 5, h0 - 2.5, h0 + 1, mul(p, 1.9), 0, 5)
    if tela: toldo(F, x0 - 6, x1 + 6, h1 + 22, h1 - 4, aire_(tela, F.a, .3), 2, 8, 30, aire_(tela2, F.a, .3) if ray else aire_(mul(tela, .86), F.a, .3), 1., -.01)
    if letra:
        hl = hl or h1 + 40; X = (x0 + x1) / 2; an = ancho(letra, 17) / 2 + 9; F.r(X - an, X + an, hl - 14, hl + 14, (.030, .020, .028), 0, 38); [F.r(*q, mul(cl, .9), 0, 39, ch=ch) for q in ((X - an, X + an, hl + 12, hl + 14), (X - an, X + an, hl - 14, hl - 12), (X - an, X - an + 2, hl - 14, hl + 14), (X + an - 2, X + an, hl - 14, hl + 14))]; neon(F, letra, X, hl, 17, 3.4, cl, 0, 41, tubo=mix(cl, (1, 1, 1), .55), ch=ch); F.brillo(X, hl, an * 1.7, 52, cl, .30, 0, 37)
def pared_larga(C, W, X, mira, secs, z0, amb, Da=0., Db=FIN, zl=-1, sem=1, nieb=.62, zona=None, corte=.30, des=.55):
    """una acera entera de casas que se va al fondo. secs = [dict(a0, a1, H, alb, pisos, luces, tienda=(luz, toldo, neon))], de cerca a lejos."""
    A = [secs[0]['a0']]
    for q in secs: A += pasos(q['a0'], q['a1'], corte)[1:]
    M = Lado(C, W, X, secs[0]['a0'], secs[-1]['a1'], mira, zl, z0, paso=11, Da=Da, Db=Db, des=des, A=A, zona=zona); n = IZQ_ if mira < 0 else DER_
    for t in M:
        s = next(q for q in secs if q['a1'] - .004 < t.a < q['a0'] - .004); a = t.a; T_ = [q for q in A if s['a1'] - .004 < q < s['a0'] - .004]; j, m = T_.index(a), len(T_); alb = s.get('alb', LADR); H = s['H']; col = lambda h: aire_(ilum(alb, X, h, a, n, amb, 0), a, nieb); pie = lambda h: aire_(ilum(PIED, X, h, a, n, amb, 0), a, nieb); r = random.Random(sem * 1000 + t.i); ancha = t.d > .015
        for h0, h1, c in tramos(0, H - 16, col, .03, 24.): t.banda(h0, h1, c, 0)
        t.banda(H - 26, H - 16, mul(pie(H), .42), 1); t.filo(H - 17, H, mul(pie(H), .80), 2, sal=12); t.filo(H - 2.6, H, mul(pie(H), 1.35), 3, sal=12)
        if j == m - 1: t.banda(0, H - 16, mul(col(H / 2), .70), 1, u0=0., u1=.10 if ancha else .2)                # la junta con la casa que sigue
        if ancha or j % 2 == 1:                                                # ventanas de arriba
            u0, u1 = (.30, .72) if ancha else (.10, None)
            for f_, (h0, h1) in enumerate(s['pisos']):
                luz = r.random() < s.get('luces', .4); P, Q, _ = cristal(r, luz); P, Q = aire_(P, a, .30 if luz else nieb), aire_(Q, a, .30 if luz else nieb); t.banda(h0, h1, P, 2, u0=u0, u1=u1); t.banda(h0, (h0 + h1) / 2, Q, 3, u0=u0, u1=u1); t.banda(h1, h1 + 8, mul(pie(h1), .85), 3, sal=2, u0=max(0, u0 - .08), u1=u1 and u1 + .08); t.banda(h0 - 6, h0, mul(pie(h0), 1.15), 3, sal=3, u0=max(0, u0 - .08), u1=u1 and u1 + .08)
                if not ancha: t.cara(h0, h1, -7, 0, mul(col(h0), .7), 3, u=.10); t.banda(h0, h1, (.07, .065, .08), 4, u0=.62, u1=.74)
        if s.get('tienda'):
            c, tela, nl = s['tienda']; tipo = 'pilar' if (j in (0, m - 1) and m > 4) else 'puerta' if j == m // 2 else 'cerrada' if s.get('cierra') and j > m // 2 else 'vidrio'; cl = aire_(c, a, .30); t.banda(0, 16, mul(pie(8), .45), 2)
            if tipo == 'vidrio':
                k = r.uniform(.72, 1.02); t.banda(16, 114, mul(cl, k), 2); t.banda(90, 114, mul(cl, k * 1.18), 3); t.banda(16, 42, aire_((.22, .13, .09), a, .5), 3); [t.banda(42, r.uniform(54, 78), aire_(r.choice(((.60, .22, .14), (.76, .58, .30), (.26, .32, .36), (.40, .26, .16))), a, .4), 4, u0=u, u1=u + .24, hd=True) for u in ((.12, .42, .70) if ancha else (.15, .55))]; t.banda(16, 114, (.055, .05, .06), 5, u0=0., u1=.08); t.banda(84, 87, (.055, .05, .06), 5)
            elif tipo == 'puerta': t.banda(0, 118, (.06, .05, .055), 2); t.banda(8, 104, mul(cl, .55), 3, u0=.18, u1=.80); t.banda(52, 100, mul(cl, .92), 4, u0=.28, u1=.72); t.cara(0, 118, -5, 0, mul(col(60), .8), 4)
            elif tipo == 'cerrada': t.banda(12, 114, mul(pie(60), .42), 2); [t.banda(h, h + 2.4, mul(pie(60), .60), 3) for h in range(18, 112, 10)]
            else: t.banda(0, 126, mul(pie(60), .62), 2)
            if tipo == 'pilar' and j == 0: ct = aire_(mul(tela[1], .52), a, .35); f_ = t.foto(t.q(0, 26)); f_.k.z = t.z + 10; f_.k.quad(*[f_.p(t.q(0, v), t.y(k, 0)) for v, k in ((0, 136), (26, 112), (26, 103), (0, 103))], ct, step=0)
            t.banda(114, 142, mul(col(120), .45), 3); cc = aire_(tela[j % len(tela)], a, .35)
            if tipo != 'pilar' and tipo != 'cerrada': t.pon(((t.q(0, 0), t.y(136, 0)), (t.q(0, 26), t.y(112, 0)), (t.q(t.e, 0), t.y(136, t.e))), cc, 7); t.banda(103, 113, mul(cc, .62), 8, sal=26); t.banda(111.5, 113, mul(cc, 1.25), 9, sal=26)
            if nl and 0 < j < m - 1: t.banda(140, 168, (.035, .025, .035), 5, sal=3); t.banda(142, 144, nl[0], 6, sal=3, ch=nl[1]); t.banda(164, 166, nl[0], 6, sal=3, ch=nl[1]); t.banda(148, 160, mix(nl[0], (1, 1, 1), .45), 7, u0=.22, u1=.78, sal=3, ch=nl[1])
        if j == 0 and s is not secs[0] and H > secs[secs.index(s) - 1]['H']:    # la parte de enfrente de la casa mas alta, que asoma sobre la de adelante
            h_ = secs[secs.index(s) - 1]['H']; b = t.M.A[t.i]; f = Foto(hoja(C, zona, b, zl, M.v), zl, t.z + 9) if zona else t.f; f.k.z = t.z + 9; q0 = W.q(X, b); w_ = -mira * 230 * b; u, v = min(q0, q0 + w_), max(q0, q0 + w_); f.box(u, W.y(H, b), v, W.y(h_ - 20, b), aire_(ilum(alb, X, H - 40, b, FRE, amb, 0), b, nieb), step=0); f.k.z += 1; f.box(u - 2, W.y(H, b) - 1, v + 2, W.y(H - 14, b), mul(pie(H), .8), step=0); f.box(u - 2, W.y(H, b) - 1, v + 2, W.y(H - 2.6, b), mul(pie(H), 1.3), step=1)
    return M
def se_ve(C, M, X, a, mira, ancho_=30):
    """grupo de un letrero de canto (y de su reflejo): sobresale del muro, asi que se sigue viendo hasta que la esquina de la casa lo tapa."""
    k = (5 + ancho_) * a / (E_ * (M.A[0] - a)); return velo(C, *((max(0., M.tope[0], X - k), M.Vb) if mira > 0 else (M.Va, min(M.tope[1], X + k))))
def cartel(C, W, X, a, h0, h1, c, ch, M=None, ancho_=30, mira=1, zl=-1, letras=None, Da=0., Db=FIN, zona=None):
    """letrero de canto, colgado de un muro de lado: mira hacia nosotros y vive en un solo plano."""
    v = se_ve(C, M, X, a, mira, ancho_) if M else None
    f = Foto(hoja(C, zona, a, zl, v) if zona else Hoja(C, a, zl, M.Va if M else Da, M.Vb if M else Db, velo=v), zl, zm(a) + 30); q, y, e = W.q(X, a), lambda h: W.y(h, a), a * mira; x0, x1 = q + 5 * e, q + (5 + ancho_) * e
    f.box(q, y(h1 - 8), x1, y(h1 - 11), (.06, .055, .065)); f.box(min(x0, x1), y(h1), max(x0, x1), y(h0), (.025, .015, .025)); f.box(min(x0, x1) + .8, y(h1 - 3), max(x0, x1) - .8, y(h0 + 3), c, ch=ch); f.box(min(x0, x1) + 1.9, y(h1 - 6), max(x0, x1) - 1.9, y(h0 + 6), (.05, .02, .035))
    if letras: X_, Y_ = f.p((x0 + x1) / 2, y((h0 + h1) / 2)); al = min((h1 - h0 - 16) / (1.32 * len(letras)), 22) * a / E_; texto(f.k, letras, X_, Y_, al, al * .24, mix(c, (1, 1, 1), .55), vert=True)
    else: [f.box(min(x0, x1) + 3.4, y(h), max(x0, x1) - 3.4, y(h - 9), mix(c, (1, 1, 1), .4), ch=ch, step=0) for h in range(int(h0) + 18, int(h1) - 4, 17)]
    f.glow((x0 + x1) / 2, y((h0 + h1) / 2), 62 * a, (h1 - h0) * .8 * a, c, .30); return f
# ---------------------------------------------------------------- la avenida
XL, XR = -236., 229.5                                                          # sus dos aceras de casas
MET = (-433., XL); TIE = (XR, 566.)
ROJO, MORA, AZUL, VERD = (1, .20, .26), (.80, .34, 1), (.30, .62, 1), (.24, .90, .62)
def avenida15(C):
    W = VA; Dz = 1190.; amb = (.36, .35, .42); C.casas = getattr(C, 'casas', {}); r = random.Random(4); z = 'cruce'
    base_piso(C, W, -1, -999, -1500, 727, 432, 487.4, (.196, .222, .262), (.112, .113, .130)); S = C.suelo = Suelo(C, W, z, -1, -997)
    tono = lambda k: lambda a: aire_(mul((.42, .39, .40), k), a, .55)
    for e, X in ((-1, XL), (1, XR)):                                           # acera, bordillo y cuneta de cada lado, hasta la esquina
        S.raya(X, X - e * 62, .46, .12, lambda a: aire_((.205, .185, .185), a, .6), 1); S.raya(X - e * 62, X - e * 66, .46, .12, tono(.95), 2); S.raya(X - e * 66, X - e * 73, .46, .12, lambda a: aire_((.045, .044, .052), a, .55), 2)
        x0, x1 = (MET[0] - 30, X + 66) if e < 0 else (X - 66, TIE[1] + 40); [S.orilla(x0, x1, a, aire_((.198, .180, .182), a, .6), .98, 1) for a in (.43, .44, .45, .46)]; S.orilla(x0, x1, .46, (.40, .37, .375), 1.3, 3, .6); S.orilla(x0, x1, .46, (.042, .041, .049), 2.6, 2, 2.6)
    S.raya(-7, -2.4, .40, .13, tono(1.05), 2); S.raya(2.4, 7, .40, .13, tono(.92), 2)
    [S.raya(x - 8, x + 8, .42, .38, (.40, .405, .44) if i % 5 else (.30, .305, .335), 2) for i, x in enumerate(range(-150, 160, 27))]; S.raya(-160, 160, .37, .36, (.36, .365, .40), 2)      # cebra de enfrente y su raya de alto
    for x, a, w, c, v in ((0, .16, 170, (.50, .58, .68), .30), (0, .26, 210, (.42, .50, .60), .30), (-60, .20, 60, (1, .70, .38), .20), (62, .18, 60, (1, .70, .38), .20), (-120, .33, 90, (1, .66, .34), .20), (126, .31, 80, (1, .62, .32), .20)): S.charco(x, a, w * E_, c, v, ry=26)
    for x, a, w, c, v in ((-350, .47, 150, (1, .72, .42), .30), (-255, .48, 90, (.96, .34, .30), .20), (-190, .50, 80, (.80, .40, .95), .20), (300, .47, 130, (1, .32, .26), .20), (390, .48, 130, (.38, .62, 1), .20), (520, .47, 150, (.36, .66, 1), .20), (10, .56, 260, (.48, .56, .66), .20)): S.charco(x, a, w, c, v, ry=16)
    # las dos aceras de casas
    v1, v3 = C.v1, C.v3; rj, gr_, mo, ve_ = ((.42, .10, .10), (.55, .50, .44)), ((.20, .22, .28), (.26, .12, .12)), ((.24, .12, .34), (.34, .18, .46)), ((.10, .26, .22), (.15, .34, .29))
    A = [dict(a0=.42, a1=.35, H=303, pisos=((196, 256),), luces=.75, tienda=((1., .78, .48), rj, (ROJO, v1))), dict(a0=.35, a1=.28, H=430, alb=(.44, .34, .34), pisos=((190, 250), (300, 360)), luces=.5, tienda=((.86, .60, .52), mo, (MORA, v3))), dict(a0=.28, a1=.20, H=350, alb=(.50, .40, .36), pisos=((190, 255),), luces=.5, cierra=True, tienda=((.96, .74, .48), ve_, None)), dict(a0=.20, a1=.12, H=520, alb=(.40, .36, .38), pisos=((190, 260), (320, 390), (440, 500)), luces=.45, tienda=((.96, .72, .46), gr_, None))]
    C.casas['AI'] = M = pared_larga(C, W, XL, 1, A, zm(.10), amb, 0, Dz - 6, sem=3, zona=z); [cartel(C, W, XL, a, h0, h1, c, ch, M, w, letras=t, zona=z) for a, h0, h1, c, ch, w, t in ((.33, 170, 300, MORA, v3, 30, 'HOTEL'), (.26, 160, 240, VERD, v3, 30, None), (.18, 170, 300, ROJO, v1, 34, None), (.38, 200, 262, AZUL, v3, 26, None))]
    A2 = [dict(a0=.42, a1=.35, H=393, pisos=((200, 260), (300, 352)), luces=.4, tienda=((1., .74, .44), rj, (ROJO, v1))), dict(a0=.35, a1=.24, H=400, alb=(.44, .34, .34), pisos=((190, 250), (300, 360)), luces=.5, tienda=((.95, .66, .42), ((.36, .16, .30), (.46, .24, .38)), ((1, .36, .72), v3))), dict(a0=.24, a1=.12, H=470, alb=(.40, .36, .38), pisos=((190, 260), (320, 390)), luces=.45, tienda=((.96, .72, .46), ve_, None))]
    C.casas['AD'] = M2 = pared_larga(C, W, XR, -1, A2, zm(.10), amb, 0, Dz - 6, sem=7, zona=z); [cartel(C, W, XR, a, h0, h1, c, ch, M2, w, -1, letras=t, zona=z) for a, h0, h1, c, ch, w, t in ((.37, 170, 300, ROJO, v1, 32, 'MOTEL'), (.28, 160, 240, VERD, v3, 30, None))]
    [farol(C, W, X, a, 330, m, Da=0, Db=Dz - 6, zona=z) for a in (.40, .33, .27, .22, .18, .15) for X, m in ((XL + 58, 1), (XR - 58, -1))]
    fondo_avenida(C); metro15(C, amb, Dz); tiendas15(C, amb, Dz); semaforos15(C)
def fondo_avenida(C):
    """el final de la avenida: edificios que se pierden en la bruma, un puente que cruza y luces chiquitas."""
    W = VA; f = Foto(hoja(C, 'cruce', .11, -1), -1, zm(.09)); r = random.Random(8); base = W.y(0, .11) + 1; q0 = W.q(-420, .11)
    for x0, x1, y in ((-420, -300, 372), (-300, -215, 384), (-215, -130, 366), (-130, -70, 392), (-70, 10, 402), (10, 80, 396), (80, 150, 378), (150, 260, 388), (260, 420, 368), (420, 640, 380)):
        a, b = W.q(x0, .11), W.q(x1, .11); c = mix(NIE2, (.086, .100, .130), r.uniform(.2, .9)); f.box(a, y, b, base, c, step=0); f.box(a, y, b, y + 1.1, mul(c, 1.4), step=0)
        for _ in range(int((b - a) / 6)): x, h = r.uniform(a + 1, b - 3), r.uniform(y + 4, 424); f.sub(hd=True).box(x, h, x + r.uniform(1.4, 2.6), h + 1.5, r.choice(((.62, .48, .30), (.40, .44, .50), (.70, .54, .32))), step=0)
    f.k.z += 2; f.glow(652, 424, 92, 34, (.42, .50, .60), .42, step=0); f.glow(652, 428, 46, 15, (.62, .66, .70), .30, step=0)
    g = Foto(hoja(C, 'cruce', .15, -1), -1, zm(.135)); c, l = (.082, .096, .124), (.165, .182, .215); u, v = W.q(-330, .15), W.q(420, .15); g.box(u, 381, v, 389, c, step=0); g.k.z += 1; g.box(u, 380.2, v, 381.8, l, step=0); g.box(u, 387.6, v, 389.6, (.05, .058, .078), step=0); [g.box(W.q(x, .15) - 2.6, 389, W.q(x, .15) + 2.6, W.y(0, .15), c, step=0) for x in (-196, -92, 92, 196)]; [g.box(W.q(x, .15) - .8, 382.6, W.q(x, .15) + .8, 384.6, (1, .74, .40), step=0) for x in range(-180, 200, 45)]
def semaforos15(C):
    """dos semaforos colgados de su brazo: rojo, y verde cuando entra el golpe; su luz en el piso la pone reflejos15."""
    W = VA; T = C.T; GR, GV = C.sem = C.L.group(), C.L.group(); t = tq(45, 4); T.toggle(.05, GV, False); T.toggle(t, GR, False); T.toggle(t, GV, True); a = .45; k0, k1 = (.052, .050, .060), (.22, .16, .10)
    for X, L, h in ((-180, 72, 255), (172, -92, 255)):
        f = Foto(hoja(C, 'cruce', a, -1), -1, zm(a) + 60); q, y = W.q(X, a), lambda v: W.y(v, a); f.box(q - 1.8, y(h + 26), q + 1.8, y(0), k0, step=0); f.box(q - 1.8, y(h + 26), q - .8, y(0), k1, step=1); f.box(q - 3.4, y(16), q + 3.4, y(0), k0, step=0); f.path([(q, y(h + 14)), (q + L * .5, y(h + 28)), (q + L, y(h + 25))], 2.4, k0); f.path([(q, y(h + 13)), (q + L * .5, y(h + 27) - 1), (q + L, y(h + 24) - 1)], .8, (.16, .13, .11)); x1 = q + L; Y0 = y(h); f.box(x1 - 7.5, Y0 - 18, x1 + 7.5, Y0 + 18, (.060, .052, .040)); f.box(x1 - 6, Y0 - 16.5, x1 + 6, Y0 + 16.5, (.155, .118, .046))
        for i, (c, g) in enumerate((((1, .16, .14), GR), ((1, .66, .16), None), ((.22, 1, .56), GV))):
            Y = Y0 - 10.6 + 10.6 * i; f.disc(x1, Y, 4.1, sc(c, .16), step=0)
            if g: u = f.sub(gr=[g]); u.k.z += 1; u.disc(x1, Y, 4.0, c, step=0); u.disc(x1 - .8, Y - .8, 1.7, mix(c, (1, 1, 1), .6), step=1); u.glow(x1, Y, 26, 22, c, .42, step=0)
def metro15(C, amb, Dz):
    """la esquina del METRO: frente con ventanas altas, letrero rojo, toldo a rayas y tiendas."""
    F = Frente(C, VA, MET[0], MET[1], .42, -1, zm(.42) + 20, sal=.03, zona='cruce'); C.casas['MET'] = F; F.amb = (.30, .29, .36); L = F.L; col = lambda x, h: aire_(ilum(LADR, F.X0 + x / E_, h, .42, FRE, F.amb, 0), .42, .4); xs = [34 + 37 * i for i in range(8)]; V = [(x - 12, x + 12, 196, 256) for x in xs] + [(16, 150, 18, 118), (170, 206, 0, 118), (224, 306, 18, 118)]
    fachada(F, col, 0, 285, V, hil=14, sueltos=.10, sem=31, tol=.03); ventanitas(F, xs, 196, 256, 24, col, {0, 1, 2, 4, 5, 7}, 8); p = lambda h, k: mul(aire_(ilum(PIED, F.X0 + 100, h, .42, FRE, F.amb, 0), .42, .4), k)
    F.r(0, L, 262, 303, p(280, .55), 0, 5); losa(F, 284, 303, p); F.r(0, L, 170, 178, p(174, .8), 0, 5); cajon(F, 60, 128, 303, 336, p)
    tienda(F, 16, 150, 5, tela=(.46, .10, .10), tela2=(.60, .55, .48)); tienda(F, 224, 306, 9, luz=(1., .74, .42), tela=None); F.r(170, 206, 0, 118, (.09, .06, .05), 0, 1); F.r(176, 200, 22, 108, (.98, .74, .42), 0, 2); F.r(186.5, 189.5, 4, 112, (.10, .07, .05), 0, 3); F.r(166, 210, 118, 126, p(120, .9), 0, 5)
    X = 212; F.r(X - 56, X + 56, 134, 166, (.05, .02, .028), 0, 38); F.r(X - 54, X + 54, 136, 164, (.80, .10, .13), 0, 39, ch=C.v2); F.r(X - 51, X + 51, 139, 161, (.30, .035, .05), 0, 40); neon(F, 'METRO', X, 150, 14, 3.2, (1, .3, .3), 0, 42, tubo=(1, .93, .90)); F.brillo(X, 150, 110, 60, (1, .18, .20), .30, 0, 37); F.r(0, 12, 0, 285, p(150, .55), 0, 6); F.r(L - 12, L, 0, 285, p(150, .55), 0, 6)
def tiendas15(C, amb, Dz):
    """la manzana de la derecha: tres pisos, letreros de neon y toldos."""
    F = Frente(C, VA, TIE[0], TIE[1], .42, -1, zm(.42) + 20, sal=.03, zona='cruce'); C.casas['TIE'] = F; F.amb = (.26, .25, .32); L = F.L; al = (.46, .35, .34); col = lambda x, h: aire_(ilum(al, F.X0 + x / E_, h, .42, FRE, F.amb, 0), .42, .4); xs = [40 + 68 * i for i in range(8)]; T = ((24, 142), (164, 288), (310, 384), (410, 536)); V = [(x - 15, x + 15, a, b) for x in xs for a, b in ((206, 262), (302, 352))] + [(a, b, 18, 118) for a, b in T]
    fachada(F, col, 0, 372, V, hil=14, sueltos=.10, sem=33, tol=.03); ventanitas(F, xs, 206, 262, 30, col, {1, 4, 7}, 18); ventanitas(F, xs, 302, 352, 30, col, {0, 2, 3, 6}, 19); p = lambda h, k: mul(aire_(ilum(PIED, F.X0 + 160, h, .42, FRE, F.amb, 0), .42, .4), k)
    F.r(0, L, 358, 393, p(376, .5), 0, 5); losa(F, 376, 393, p); F.r(0, L, 182, 190, p(186, .75), 0, 5); cajon(F, 230, 300, 393, 434, p); cajon(F, 470, 500, 393, 420, p)
    tienda(F, *T[0], 11, tela=(.46, .09, .09), tela2=(.58, .52, .46), letra='PIZZA', cl=(1, .22, .20), ch=C.v2); tienda(F, *T[1], 12, luz=(.74, .80, .92), tela=(.12, .16, .26), tela2=(.30, .34, .42), letra='CAFE', cl=(.30, .56, 1), ch=C.v3); tienda(F, *T[2], 13, luz=(1., .70, .40), tela=None); tienda(F, *T[3], 14, luz=(.66, .78, .90), tela=(.10, .22, .26), tela2=(.26, .40, .44), letra='MUSICA', cl=(.30, .80, 1), ch=C.v3)
    F.r(0, 12, 0, 372, p(150, .55), 0, 6); F.r(L - 12, L, 0, 372, p(150, .55), 0, 6)
def medio(s): avenida15(s)
