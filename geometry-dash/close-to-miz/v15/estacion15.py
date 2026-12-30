"""estacion15.py: la entrada del metro, armada de verdad: basamento, vidriera de enfrente (a = .84) y de atras (a = .74), techo curvo con espesor, tubos de luz colgados adentro, letrero, barandales
de la escalera y postes. Medidas: x = pixeles desde la orilla izquierda (X0), h = altura; H0: el piso de la estacion, a ras de la barda por donde corre el cubo."""
from muelle15 import *
X0, X1, AT, AD, H0 = 515., 700., .74, .84, 77.
PERFIL = ((-14, 172), (44, 203), (106, 229), (168, 246), (230, 254), (326, 226))          # el techo: sube curvo desde atras y baja en la visera de la entrada
FE, FL, FO = (.088, .092, .108), (.270, .275, .305), (.040, .042, .050)          # fierro, su orilla con luz, su sombra
VID, LUZ_ = (.330, .372, .372), (.93, .98, .97)
def techo(x):
    for (a, h), (b, k) in zip(PERFIL, PERFIL[1:]):
        if a <= x <= b: return h + (k - h) * (x - a) / (b - a)
    return PERFIL[0][1] if x < PERFIL[0][0] else PERFIL[-1][1]
def estacion(s):
    C, W = s, VA; F = Frente(C, W, X0, X1, AT, 1, -646, sal=.13, zona='calle'); C.casas['EST'] = F; L = F.L; d = lambda a: round(a - AT, 2); z = lambda a: int(round((a - AT) * 100)) * 7; r = random.Random(52)
    X = lambda x: X0 + x / E_
    def tira(P, h0, h1, c, a, zz, **k):
        """franja que sigue el techo: de h0 a h1 por debajo o por encima de su linea."""
        for (x0, y0), (x1, y1) in zip(P, P[1:]): f, _ = F.pl(d(a)); f.k.z = F.z0 + zz; f.k.quad(*[f.p(W.q(X(x), a), W.y(h, a)) for x, h in ((x0, y0 + h0), (x1, y1 + h0), (x1, y1 + h1), (x0, y0 + h1))], c, step=0, **k)
    # el aire encendido de adentro alcanza la pared de atras y el piso
    F.brillo(150, 176, 250, 120, (.62, .72, .74), .20, 0, -8)
    # --- pared de atras: murete de azulejo, vidrios y su herreria
    P = [(max(0, a), techo(max(0, a))) for a, _ in PERFIL[:-1]] + [(L, techo(L))]
    for (a, h), (b, k) in zip(P, P[1:]): F.cuad((a, H0 + 40), (b, H0 + 40), (b, k), (a, h), VID, 0, 0, ch=C.ve(.58)); F.velar(a, b, H0 + 60, min(h, k), (.60, .68, .68), .30, 0, 1, 'arriba')
    for i in range(6): F.r(L * i / 6, L * (i + 1) / 6, H0 - 3, H0 + 40, mul((.330, .312, .285), .82 + .05 * (3 - abs(i - 2.5))), 0, 2)
    [F.r(0, L, H0 + 9 * i - .6, H0 + 9 * i + .6, (.205, .192, .178), 0, 3, hd=True if i % 2 else None) for i in range(5)]; [F.r(x - .6, x + .6, H0, H0 + 40, (.215, .200, .186), 0, 3, hd=True) for x in range(18, int(L), 18)]; F.r(0, L, H0 + 38, H0 + 42, (.44, .43, .41), 0, 4)
    for x in (0, 58, 116, 174, 232, L): F.r(x - 2.2, x + 2.2, H0 + 40, techo(min(max(x, 0), L)), FE, 0, 5); F.r(x - 2.2, x - .9, H0 + 40, techo(min(max(x, 0), L)), mul(FL, .8), 0, 6, hd=True)
    F.r(0, 232, 156, 158.4, FE, 0, 5)
    # el plano de las lineas, pegado en el vidrio de atras
    F.r(126, 166, 128, 184, (.10, .105, .12), .01, z(.75)); F.r(128, 164, 130, 182, (.70, .735, .73), .01, z(.75) + 1)
    for c, Q in (((.80, .14, .18), ((131, 172), (144, 172), (152, 156), (161, 156))), ((.16, .36, .66), ((131, 142), (146, 142), (152, 160), (152, 178))), ((.86, .60, .14), ((134, 178), (134, 150), (160, 138)))): F.linea(Q, 2.2, c, .01, z(.75) + 2)
    # --- lados: basamento y vidrio
    for m, x, n in ((-1, -10., 'EI'), (1, L + 10., 'ED')):
        M = Lado(C, W, X(x), .85, AT, m, 1, F.z0 + 8, paso=16, A=[.85, .83, .81, .78, .74], zona='calle'); C.casas[n] = M
        for t in M: t.banda(0, H0 - 6, (.118, .113, .128) if m < 0 else (.150, .142, .155), 0); t.banda(H0 - 7, H0 + 1, (.235, .228, .245), 1); t.banda(34, 35.4, (.06, .058, .068), 1, hd=True)
        if m < 0:                                                              # el vidrio del costado, con su travesano
            for t in M: h = techo(0) - 2; t.banda(H0 + 22, h, mul(VID, 1.05), 2, sal=-10, ch=C.ve(.42)); t.banda(H0, H0 + 23, FE, 2, sal=-10); t.banda(h - 3, h + 5, mul(FE, 1.25), 3, sal=-10)
            for a in (.79,): t = min(M, key=lambda t: abs(t.a - a)); t.banda(H0 + 20, techo(0), FE, 4, u0=.0, u1=.32, sal=-10)
    # --- adentro: tubos de luz colgados del techo, escalera que baja y su barandal
    for x0, x1, a in ((26, 92, .79), (122, 196, .80), (232, 292, .79)):
        h = min(techo(x0), techo(x1)) - 20; F.r(x0 - 4, x1 + 4, h, h + 6, FE, d(a), z(a)); F.r(x0, x1, h - 5, h, LUZ_, d(a), z(a) + 1, ch=C.lz.b); F.brillo((x0 + x1) / 2, h - 4, (x1 - x0) * .95, 34, (.78, .90, .92), .42, d(a), z(a) + 2); [F.linea([(x, h + 5), (x, techo(x))], 1.2, FO, d(a), z(a) - 1) for x in (x0 + 8, x1 - 8)]
    for a, k in ((.77, .75), (.81, 1.)): c = mul((.46, .48, .50), k); F.linea([(238, 112), (258, 113), (L - 6, 84)], 3.4, c, d(a), z(a)); F.linea([(238, 113.4), (258, 114.4), (L - 6, 85.4)], 1., mul(c, 1.7), d(a), z(a) + 1, hd=True) if False else None; F.r(236.6, 239.8, H0, 112, c, d(a), z(a))
    # --- basamento de enfrente
    for i in range(5): a, b = -10 + (L + 20) * i / 5, -10 + (L + 20) * (i + 1) / 5; F.r(a, b, 0, H0 - 6, (.142, .136, .150) if i % 2 else (.150, .143, .157), d(.85), z(.85)); F.r(b - .8, b + .8, 0, H0 - 7, (.066, .063, .073), d(.85), z(.85) + 1)
    F.r(-12, L + 12, H0 - 7, H0 + 1, (.262, .255, .272), d(.85), z(.85) + 2); F.r(-12, L + 12, H0 - 1.4, H0 + 1, (.50, .50, .53), d(.85), z(.85) + 3); F.r(-10, L + 10, H0 - 10, H0 - 7, (.052, .050, .060), d(.85), z(.85) + 2)
    # --- vidriera de enfrente
    V = (0, 78, 156, 230)
    for i, (a, b) in enumerate(zip(V, V[1:])):
        F.cuad((a, H0 + 22), (b, H0 + 22), (b, techo(b)), (a, techo(a)), (.50, .57, .60), d(AD), z(AD), ch=C.ve(.12)); q = a + 14 + 9 * i; h = min(techo(a), techo(b)) - 4; F.cuad((q, H0 + 24), (q + 15, H0 + 24), (q + 15 + 26, h), (q + 26, h), (.70, .77, .80), d(AD), z(AD) + 1, ch=C.ve(.20)); F.cuad((q + 21, H0 + 24), (q + 24.5, H0 + 24), (q + 50.5, h), (q + 47, h), (.70, .77, .80), d(AD), z(AD) + 1, ch=C.ve(.20), hd=True) if False else None
        F.r(a, b, H0, H0 + 22, FE, d(AD), z(AD) + 2); F.r(a + 5, b - 5, H0 + 4, H0 + 17, mul(FE, .66), d(AD), z(AD) + 3); F.r(a, b, H0 + 20, H0 + 23, FL, d(AD), z(AD) + 3)
    for x, w in ((0, 7), (78, 5), (156, 5), (230, 9), (L, 9)): F.r(x - w / 2, x + w / 2, H0, techo(x), FE, d(AD), z(AD) + 4); F.r(x - w / 2, x - w / 2 + 1.5, H0, techo(x), FL, d(AD), z(AD) + 5); F.r(x + w / 2 - 1.4, x + w / 2, H0, techo(x), FO, d(AD), z(AD) + 5, hd=True)
    # --- letrero
    a, x0, x1, h0, h1 = .83, 236, 301, 197, 221; F.r(x0 - 2, x1 + 2, h0 - 2, h1 + 2, (.135, .130, .145), d(a), z(a)); F.r(x0, x1, h0, h1, (.030, .027, .034), d(a), z(a) + 1); f, _ = F.pl(d(a))
    for x in (x0 + 8.4, x1 - 8.4): F.disco(x, (h0 + h1) / 2, 6.2, (.93, .15, .20), d(a), z(a) + 2, ch=C.v1); F.disco(x, (h0 + h1) / 2, 3.7, (.99, .90, .90), d(a), z(a) + 3); F.disco(x, (h0 + h1) / 2, 2., (.93, .15, .20), d(a), z(a) + 4)
    f.k.z = F.z0 + z(a) + 2; calle_texto(f, W, X((x0 + x1) / 2), (h0 + h1) / 2, a, 'METRO', 8.2, 1.5, (.96, .97, .98)); F.brillo((x0 + x1) / 2, (h0 + h1) / 2, 52, 30, (1, .30, .32), .20, d(a), z(a) + 6); [F.linea([(x, h1), (x, techo(x))], 1.6, FE, d(a), z(a) - 1) for x in (x0 + 12, x1 - 12)]
    # --- techo: laminas de atras hacia aca; se le ve la panza con sus costillas, o el lomo mojado cuando la camara queda del lado que baja
    for i in range(15):
        a = round(.72 + .01 * i, 2); u = i % 4 == 0; tira(PERFIL, 5.4, 11, (.128, .136, .158) if u else (.156, .165, .190), a, z(a) + 5); tira(PERFIL, 0, 5.6, (.150, .152, .160) if u else (.300, .318, .318), a, z(a) + 5)
    a = .87; tira(PERFIL, -2, 12, (.112, .117, .136), a, z(a) + 5); tira(PERFIL, 10, 12.6, (.38, .39, .44), a, z(a) + 6); tira(PERFIL, -2, -.2, (.50, .54, .54), a, z(a) + 6)
    for m, x, h in ((-1, *PERFIL[0]), (1, *PERFIL[-1])):
        M = Lado(C, W, X(x), a, .72, m, 1, F.z0 + z(.73) + 1, paso=7, zona='calle')      # el canto: una tira por lamina, asi no salen dientes
        for t in M: t.banda(h - 2, h + 12, (.090, .094, .110) if m < 0 else (.118, .120, .136), 0); t.banda(h + 10, h + 12.6, (.30, .31, .35), 1)
def calle_texto(f, W, X, h, a, t, alto, w, c, **k):
    from calle import texto
    x, y = f.p(W.q(X, a), W.y(h, a)); texto(f.k, t, x, y, alto * a / E_, w * a / E_, c, **k)
