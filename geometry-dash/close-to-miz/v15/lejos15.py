"""lejos15.py: la ciudad de atras hecha con cajas de verdad: torres con su frente y su costado, la fila de casas en la bruma, el viaducto curvo con su parapeto y sus columnas, y el tren que lo recorre."""
from medio15 import *
CA = 'calle'
za = lambda a: int(-962 + (a - .06) * 240)                                     # escalon de lo muy lejano (capa -5)
TF_, TL_ = (.050, .064, .090), (.108, .134, .172)                              # torre: frente en sombra y costado con luna
CAL_, FRI_ = (.95, .77, .50), (.62, .75, .86)                                  # ventanas calidas y frias
def bruma(c, h, H, a): u = min(1., max(0., 1 - (h - 91) * a / 210)); return mix(mix(c, NIE2, max(0., .52 - 2.2 * a)), (.135, .160, .202), .72 * u ** 1.5)
def rasca(C, q0, q1, y1, a, sem, lit=.34, D=0., tono=1., fr=0., techo='caja', antena=0, neon_=None, piso=138, fondo=.02, D0=None, D1=None, nl=7):
    """torre: q0, q1, y1 son sus orillas y su azotea como se ven con la camara en D. Se prende o se apaga cuando la tapa el edificio de la cochera."""
    W = VA; X0, X1 = W.X(q0, a, D), W.X(q1, a, D); H = W.h(y1, a); z = za(a) * 1; r = random.Random(sem); u, v = tras(a, X0, X1); m = (u + v) / 2 if v > u + 8 else None; m = m and next((d for d in sorted((PASO * i for i in range(25)), key=lambda d: abs(d - m)) if u + 2 < d < v - 2), m); Da = m if D0 == 'tapada' else D0 or 0.; Db = m if D1 == 'tapada' else D1 or FIN
    F = Frente(C, W, X0, X1, a, -5, z, sal=0., zona=CA, hasta=Db, desde=Da); L = F.L; F.ok and C.casas.__setitem__('T%d' % sem, F)
    if not F.ok: return None
    c0 = mul(TF_, tono); cl = mul(TL_, tono); k = lambda h: bruma(c0, h, H, a)
    for h0, h1, c in tramos(60, H, k, .022, (H - 60) / 14): F.r(0, L, h0, h1 + 2, c, 0, 0)
    n = int((H - 60) / piso); b = max(3, int(round(L / nl / 11))); w = L / b; hb = 91 + 46 / a
    for i in range(1, 4): F.r(L * i / 4 - 3 / a * .08, L * i / 4 + 3 / a * .08, 60, H, mul(k(H * .7), 1.28), 0, 1, hd=True)
    for j in range(n):
        h = H - piso * (j + .92)
        if h < hb: break
        F.r(0, L, h, h + piso * .46, mul(k(h), .66), 0, 1, hd=True if j % 2 else None); p = lit * (.35 + 1.3 * r.random()); i = 0
        while i < b:
            if r.random() < p:
                e = 1 + (r.random() < .45) + (r.random() < .25); e = min(e, b - i); c = CAL_ if r.random() < .62 - fr else FRI_; q = r.uniform(.42, .92); F.r(w * i + w * .14, w * (i + e) - w * .14, h + piso * .05, h + piso * .42, bruma(mul(c, q), h, H, a * .8), 0, 2, hd=True if r.random() < .4 else None); i += e
            i += 1
    F.r(0, L, H - 16 / a * .08, H, mul(k(H), 1.7), 0, 3); F.r(-1.2 / a, L + 1.2 / a, H, H + 1.2 / a, mul(k(H), 2.0), 0, 3)
    if techo == 'caja': F.r(L * .22, L * .66, H, H + 9 / a, mul(k(H), 1.1), 0, 1); F.r(L * .22, L * .66, H + 8.4 / a, H + 9.4 / a, mul(k(H), 2.), 0, 2)
    elif techo == 'corona':
        for i, (e, h_) in enumerate(((.12, 12), (.24, 22), (.36, 30))): F.r(L * e, L * (1 - e), H, H + h_ / a, mul(k(H), 1.05 + .12 * i), 0, 1); F.r(L * e, L * (1 - e), H + (h_ - .9) / a, H + h_ / a, mul(k(H), 2.1), 0, 2)
        [F.r(L * e - .7 / a, L * e + .7 / a, H + h_ / a, H + (h_ + 5) / a, mul(k(H), 1.5), 0, 1) for e, h_ in ((.13, 12), (.87, 12), (.25, 22), (.75, 22))]
    if antena: x = L * (.44 if techo == 'caja' else .5); h = H + (30 if techo == 'corona' else 9) / a; F.r(x - .8 / a, x + .8 / a, h, h + antena / a, mul(k(H), 1.2), 0, 1); s_ = dict(gr=[C.focos[sem % 2]]); F.disco(x, h + antena / a, 1.9 / a, (1, .24, .24), 0, 3, **s_); F.brillo(x, h + antena / a, 12 / a, 12 / a, (1, .16, .18), .42, 0, 2, **s_)
    if neon_: [F.r(*q, neon_, 0, 4, ch=C.v2) for q in ((0, L, H - 2.6 / a, H - .4 / a), (0, 1.8 / a, H - 24 / a, H), (L - 1.8 / a, L, H - 24 / a, H))]; F.brillo(L / 2, H - 6 / a, L * .8, 26 / a, neon_, .30, 0, 3)
    for mira, X in ((1, X1), (-1, X0)):                                        # los costados: el que mira al centro es el que se ve, y le da la luna
        M = Lado(C, W, X, a, round(a - fondo, 2), mira, -5, z - 4, paso=1, Da=Da, Db=Db, A=[a, round(a - fondo, 2)], zona=CA); ks = lambda h: bruma(cl, h, H, a)
        for t in M:
            for h0, h1, c in tramos(60, H * .93, ks, .024, H / 9): t.filo(h0, h1 + 3, c, 0)      # una sola tira por costado: con un ancho fijo se saldria por el otro lado de la torre
            t.filo(H * .84, H, ks(H), 1); t.filo(H - 1.6 / a, H, mul(ks(H), 1.6), 2)
            for j in range(1, n, 2):
                h = H - piso * (j + .92)
                if h < hb: break
                t.filo(h, h + piso * .50, mul(ks(h), .74), 1, hd=True if j % 4 == 3 else None)
                if r.random() < lit * 1.5: q = r.uniform(.05, .62); t.filo(h + piso * .06, h + piso * .42, bruma(mul(CAL_ if r.random() < .5 else FRI_, r.uniform(.45, .85)), h, H, a * .8), 2, u0=q, u1=q + r.uniform(.16, .34))
    return F
def torres(C):
    C.focos = G = [C.L.group(), C.L.group()]; C.compas([(4 * i + d, 1007, alf_(g, a, u)) for i, g in enumerate(G) for d, a, u in ((0, 1, .05), (1, .12, .30))], 2); tp = 'tapada'
    rasca(C, 60, 262, -60, .17, 1, .30, tono=1.25, fr=.25, techo='nada', nl=9, piso=150); rasca(C, 325, 410, 48, .12, 2, .34, antena=15, tono=1.05); rasca(C, 530, 576, 236, .08, 3, .22, techo='corona', antena=16, tono=.80, D1=tp); rasca(C, 737, 788, 216, .09, 4, .34, tono=1.25, fr=.3, D1=tp)
    rasca(C, 838, 900, 66, .08, 5, .40, antena=26, fr=.45, D1=tp); rasca(C, 966, 1020, 238, .07, 6, .55, tono=1.1, D1=tp); rasca(C, 1015, 1078, 148, .10, 7, .30, tono=1.35, fr=.35, antena=10, D1=tp); rasca(C, 1180, 1268, 56, .13, 8, .34, tono=.92, neon_=(1, .20, .26), D1=tp); rasca(C, 1120, 1190, 176, .11, 9, .32, D=900, tono=1.15, D1=tp)
    rasca(C, 285, 380, -50, .12, 11, .36, D=2274, tono=1.05, fr=.2, D0=tp); rasca(C, 440, 512, 52, .10, 12, .34, D=2274, tono=1.1, antena=18, D0=tp); rasca(C, 537, 586, 206, .08, 13, .24, D=2274, tono=.95, neon_=(1, .20, .26), D0=tp)
def con_velo(h, v): q = copy.copy(h); q.vl = v; return q
def horizonte15(C):
    """fila corrida de casas y edificios bajos en la bruma: esconde el pie de las torres y no deja ver cielo por debajo."""
    W = VA; a = .10; hj = hoja(C, CA, a, -5); V = {}; r = random.Random(41); X = -3650.; y0 = 436; rj = (1, .24, .28); f = Foto(Plano(C, 1., 0, -80, 1445, -5), -5, -949); [f.k.lin(f.p(455 * i + 456, 432), f.p(455 * i, 432), f.p(455 * i + 456, 286), (.150, .176, .220), ch=C.ve(.58), step=0) for i in range(3)]
    while X < 5400:
        w = r.uniform(150, 330); q = W.q(X, a); e = abs(q - 655); y = r.uniform(322, 372) if r.random() < .75 else r.uniform(300, 326)
        if e < 62: y = max(y, 366)
        if 1350 < X < 2100: y = max(y, 352)
        u, v = tras(a, X, X + w); D1 = FIN if X + w < 1500 else next((d for d in (870., 1000., 1130., 1260., 1390., 1520., 1650., 1760.) if d > u + 4), 1760.); g = V.get(D1) or V.setdefault(D1, Foto(con_velo(hj, velo(C, 0, D1) or False), -5, -946)); g.k.z = -946; q1 = W.q(X + w, a); c = mix(mul((.088, .104, .136), r.uniform(.72, 1.12)), (.120, .146, .188), .30); g.box(q, y, q1 + .5, y0, c, step=0); g.k.z += 1; g.box(q, y, q1, y + 1.1, mul(c, 1.6), step=0); g.box(q1 - 2, y, q1, y0, mul(c, 1.25), step=0) if r.random() < .5 else None
        for i in range(int((q1 - q) / 7)):
            for j in range(int((404 - y) / 8)):
                if r.random() < .20: x = q + 3 + 7 * i; g.sub(hd=True if r.random() < .5 else None).box(x, y + 5 + 8 * j, x + 3, y + 7.6 + 8 * j, mul((.92, .70, .42), r.uniform(.55, .95)) if r.random() < .7 else (.42, .52, .60), step=0)
        t = r.random(); m = (q + q1) / 2
        if t < .22: g.box(m - 6, y - 6, m + 5, y, c, step=0)
        elif t < .34: g.box(m - 3.6, y - 13, m + 3.6, y - 5, mul(c, .85), step=0); g.poly([(m - 4.4, y - 13), (m, y - 17), (m + 4.4, y - 13)], mul(c, 1.3), step=0); [g.line(m + d, y - 5, m + d, y, .8, mul(c, .8), step=0) for d in (-2.8, 2.8)]
        elif t < .46: g.line(m, y, m, y - 14, .8, mul(c, 1.2), step=0)
        elif t < .54 and e > 70: g.box(q + 4, y - 7, q1 - 4, y - 1.6, (.10, .03, .04), step=0); g.box(q + 5, y - 6.2, q1 - 5, y - 2.4, rj, ch=C.v2, step=0); g.glow(m, y - 4, 30, 14, rj, .30, step=0)
        X += w + r.choice((0, 0, 0, 18))
# ---------------------------------------------------------------- el viaducto
HV = 760.                                                                      # altura de la via
ZX = np.array([1.9, 2.36, 2.9, 3.6, 4.35, 5.4, 6.7, 8.8, 12.2, 15.]); XX = np.array([-1010., -931, -858, -762, -665, -431, -50, 787, 2565, 4100])
def curva(x, y):
    """curva suave (cubica natural) que pasa por los puntos dados."""
    n = len(x); h = np.diff(x); A = np.eye(n); b = np.zeros(n)
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; b[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    m = np.linalg.solve(A, b)
    def f(v): v = np.asarray(v, float); i = np.clip(np.searchsorted(x, v) - 1, 0, n - 2); u, w = x[i + 1] - v, v - x[i]; return (m[i] * u ** 3 + m[i + 1] * w ** 3) / (6 * h[i]) + (y[i] / h[i] - m[i] * h[i] / 6) * u + (y[i + 1] / h[i] - m[i + 1] * h[i] / 6) * w
    return f
_cv = curva(ZX, XX); XV = lambda a: float(_cv(1 / a))
_z = np.linspace(2.0, 14.5, 4001); _s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_cv(_z)), 500 * np.diff(_z)))]); ZS = lambda s: float(np.interp(s, _s, _z)); SZ = lambda z: float(np.interp(z, _z, _s))      # largo recorrido por la via
def pv(z, D, h=0.): a = 1 / z; return VA.V + (float(_cv(z)) - D) * E_ * a, VA.y(HV + h, a)       # donde se ve ese punto de la via
VISTAS = ((0., 260.), (260., 560.), (560., 900.), (900., 1190.), (1190., 1536.), (1536., 1920.))      # por el hueco del callejon se sigue viendo lo lejano hasta que la casa de la esquina lo tapa (1920)
def tapa_via(a, b): u, v = tras(a, XV(a), XV(b)); m = round((u + v) / 2 / PASO) * PASO; return min(1920., m if u < m < v else (u + v) / 2)      # avance en que esa lamina queda detras de la casa de la esquina
def viaducto15(C):
    """laminas de .01: cada una llega de su orilla lejana a la cercana y la que sigue le tapa lo que sobra. Se dibuja una vez por cada tramo del camino, con la inclinacion justa."""
    r = random.Random(3); K0, K1 = (.105, .098, .112), (.058, .060, .078); C.via = []
    for D0, D1 in VISTAS:
        m = (D0 + D1) / 2
        for i in range(36, 7, -1):
            a = i / 100; b = round(a + .01, 2); (x0, y0), (x1, y1) = pv(1 / a, m), pv(1 / b, m); ancho_ = x0 - x1 + .0165 * (D1 - D0) / 2 + 1.2
            De = min(D1, tapa_via(a, b))
            if x0 + (m - D0) * E_ * a < -14 or x1 - (De - m) * E_ * b > ANCHO + 14 or De <= D0 or (D0 >= 1190 and a > .165): continue      # fuera de la pantalla en todo el tramo, no solo a la mitad
            g = velo(C, D0, De, True)
            zl = -1 if a <= .17 else -3; z = zm(.17) + 3 * (i - 8) if zl == -1 else -930 + 3 * (i - 17); f = Foto(hoja(C, 'cruce' if D0 < 1190 else CA, a, zl, g if g is not None else False), zl, z); dx = -ancho_; o = m * E_ * a      # la hoja pide las columnas de cuando la camara estaba en 0, no en m
            def franja_(h0, h1, c, dz=0, **k): t0, t1, b0, b1 = VA.y(HV + h1, a), VA.y(HV + h1, b), VA.y(HV + h0, a), VA.y(HV + h0, b); s = ((t1 - t0) + (b1 - b0)) / 2 / (x1 - x0); f.k.z = z + dz; A, B, Q = [f.p(o + p, y) for p, y in ((x0 + .6, b0), (x0 + .6 + dx, b0 + s * dx), (x0 + .6, t0))]; q = f.k.sub(**k) if k else f.k; q.aff(SOLID, (B[0] + Q[0]) / 2, (B[1] + Q[1]) / 2, B[0] - A[0], B[1] - A[1], Q[0] - A[0], Q[1] - A[1], c)
            c = lambda k_, v=.62: aire_(k_, a, v); franja_(-178, -52, c((.036, .038, .052)), 0); franja_(-66, 0, c(K1), 0); franja_(-20, 2, c(K0), 1); franja_(-1, 34, c(mul(K0, .80)), 1); franja_(30, 36, c((.250, .245, .285), .4), 2); franja_(-24, -19, c((.030, .032, .044)), 1, hd=True)
            if i % 2 == 0: q = f.k.sub(hd=True); q.z = z + 2; w = max(.5, 5 * a); X, Y0, Y1 = x0 - 1, VA.y(HV + 34, a), VA.y(HV - 62, a); q.quad(*[f.p(o + p, y) for p, y in ((X - w, Y0), (X, Y0), (X, Y1), (X - w, Y1))], c((.040, .042, .056)))
    for z in (2.95, 3.65, 4.45, 5.35, 6.2, 7.1, 8.1, 9.2):                     # columnas: cabezal en T, fuste con su cara de luz y base
        a = round(1 / z, 2); X = XV(a) - 95; zl = -1 if a <= .17 else -3; f = Foto(hoja(C, 'cruce', a, zl, velo(C, max(0, X - 720 / a), min(1190, X + 440 / a))) if a > .165 else hoja(C, CA, a, zl, velo(C, max(0, X - 720 / a), tapa_via(a, round(a + .01, 2)))), zl, (zm(.17) - 6 if zl == -1 else -934) - (0 if zl == -1 else 1)); q, y = VA.q(X, a), lambda h: VA.y(h, a); c = lambda k_, v=.6: aire_(k_, a, v); w = 72 * a; k0, k1, k2 = c((.074, .072, .090)), c((.150, .134, .142), .5), c((.042, .043, .058))
        f.quad((q - 210 * a, y(HV - 118)), (q + 176 * a, y(HV - 96)), (q + w, y(HV - 236)), (q - w, y(HV - 236)), k0); f.box(q - w, y(HV - 238), q + w, y(0), k0); f.k.z += 1; f.box(q + w * .30, y(HV - 238), q + w, y(0), k1, step=0); f.box(q - w, y(HV - 238), q - w * .62, y(0), k2, step=0); f.quad((q + 176 * a, y(HV - 96)), (q + 60 * a, y(HV - 104)), (q + w * .30, y(HV - 236)), (q + w, y(HV - 236)), k1, step=0); f.quad((q - 210 * a, y(HV - 118)), (q + 176 * a, y(HV - 96)), (q + 176 * a, y(HV - 112)), (q - 210 * a, y(HV - 134)), k2, step=0)
        f.box(q - w * 1.25, y(26), q + w * 1.25, y(0), k0, step=0)
def tren15(C):
    """el tren: rebanadas que siguen la curva de la via en su propio lugar, siempre detras del parapeto. Se aleja con las luces rojas de cola encendidas."""
    T = C.T; pl = Plano(C, 1., 0, -400, 1800, -3); s0, v, lc, n = SZ(4.05), 235., 250., 3; N = 6 * n; t1 = T0 + 1890 / VX; tm = T0 + 1.5; r = random.Random(6); D = lambda t: (t - T0) * VX; K = [T0 + .004] + [T0 + .004 + .55 * i for i in range(1, 11)] + [t1]; at = lambda j, t, h=0.: pv(ZS(s0 + v * (t - T0) + lc * (j + .5) / n), D(t), h)
    ON = C.L.group(); T.toggle(t1, ON, False); C.capas.append((ON, 2.)) if False else None
    for j in range(N - 1, -1, -1):
        g = C.L.group(); z = ZS(s0 + v * (tm - T0) + lc * (j + .5) / n); a = 1 / z; (xa, ya), (xb, yb) = [pv(ZS(s0 + v * (tm - T0) + lc * (j + u) / n), D(tm)) for u in (0, 1)]; xm, ym = at(j, tm); w = xb - xa; m = (yb - ya) / w; x0, y0 = at(j, K[0]); dx, dy = x0 - xm, y0 - ym; f = Foto(pl, -3, -996 + (N - 1 - j) % 2, gr=[g, ON]); c = lambda k_, q=.45: aire_(k_, a, q)
        def b(u0, u1, h0, h1, k_, dz=0, **o): X0, X1 = xa + w * u0 + dx, xa + w * u1 + dx; Y = lambda x, h: ya + dy + m * (x - xa - dx) - h * a; f.k.z = -996 + dz; q = f.k.sub(**o) if o else f.k; A, B, Q = f.p(X0, Y(X0, h0)), f.p(X1, Y(X1, h0)), f.p(X0, Y(X0, h1)); q.aff(SOLID, (B[0] + Q[0]) / 2, (B[1] + Q[1]) / 2, B[0] - A[0], B[1] - A[1], Q[0] - A[0], Q[1] - A[1], c(k_, .25 if max(k_) > .5 else .45))
        i = j % n; b(-.22, 1.22, -40, 168, (.190, .200, .228), 0); b(-.22, 1.22, 150, 172, (.105, .112, .134), 2); b(-.22, 1.22, 168, 174, (.52, .57, .64), 3); b(-.22, 1.22, 40, 52, (.30, .31, .345), 2); b(-.22, 1.22, 30, 40, (.44, .10, .13), 2, hd=True)
        for u in (.10, .57): b(u, u + .33, 72, 136, (1, .82, .52) if r.random() < .86 else (.30, .30, .33), 4, ch=C.lz.c)
        if i == 0: b(-.06, .05, -40, 176, (.028, .030, .040), 5)                # la union entre un vagon y otro
        if i == 1: b(.42, .55, 40, 146, (.115, .122, .145), 4); b(.475, .49, 40, 146, (.05, .05, .062), 5, hd=True)
        if j == 0:                                                             # la cola: cara redonda, ventana y luces rojas
            b(-.40, 0, -40, 160, (.135, .140, .162), 5); b(-.40, -.34, -40, 150, (.33, .35, .39), 6); b(-.32, -.06, 84, 140, (.98, .82, .56), 6, ch=C.lz.c); b(-.30, -.20, 48, 62, (1, .16, .16), 7); b(-.14, -.05, 48, 62, (1, .16, .16), 7); f.k.z = -988; X = xa - w * .2 + dx; f.glow(X, ya + dy - 55 * a, 26, 18, (1, .16, .16), .42, step=0)
        [T.move(ta, g, (at(j, tb)[0] - at(j, ta)[0]) / E_, -(at(j, tb)[1] - at(j, ta)[1]) / E_, tb - ta) for ta, tb in zip(K, K[1:])]
def lejos(s): torres(s); horizonte15(s); viaducto15(s); tren15(s)
