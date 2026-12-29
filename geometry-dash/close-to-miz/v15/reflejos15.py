"""reflejos15.py: el asfalto mojado de la calle. Cada casa, ventana, letrero y farol se refleja en su mismo plano, boca abajo y a la altura que le toca ( y = hz + (hc + h) * a ): el reflejo
camina pegado a lo que refleja y las casas de cerca tapan a las de lejos tambien en el agua. Un piso rugoso casi no corre la imagen de lado y mucho hacia abajo: por eso lo encendido
sale como hebras verticales de orillas suaves, mas fuertes a la altura que les toca, y las siluetas acaban en un difuminado. Nada de rayas acostadas."""
from muelle15 import *
YC, YF = 515.4, 605.                                                           # renglones del asfalto: donde acaba el bordillo de alla y donde empieza el de aca
bajo = lambda W, h, a: W.hz + (W.hc + h) * a                                   # donde se ve en el piso algo que esta a la altura h
tono = lambda a: mix((.128, .134, .162), (.066, .060, .072), min(1., a / AF) ** 1.4)      # que tan oscura se refleja una casa a tamano a
CAL, ORO, FRIA = (1, .76, .44), (1, .64, .30), (.80, .87, 1.)
class Agua:
    def __init__(s, C): s.C, s.G, s.r = C, C.rizos, random.Random(31)
    def f(s, zona, a, v, z, X=None, W=VA, ex=60):
        """tintero en el plano a. v: el grupo que prende lo que se refleja; si no hay, X: lugar de la calle (se prende mientras cabe en la pantalla)."""
        if v is None and X is not None: v = velo(s.C, X - (ANCHO + ex - W.V) / (E_ * a), X + (W.V + ex) / (E_ * a))
        return Foto(hoja(s.C, zona, a, 1, v), 1, z)
    def orilla(s, f, q0, q1, y, c, n=3):
        """la orilla de abajo de una silueta, corrida hacia abajo: no acaba en una raya."""
        h = 7 + 5 * n; f.k.lin(f.p(q1, y - .6), f.p(q0, y - .6), f.p(q1, min(YF, y + h)), c, ch=s.C.ve(.76), step=0)
    def costado(s, f, q, e, y, c, a, tope=30.):
        """el costado de una silueta (e: hacia que lado queda el agua clara): unas hebras oscuras de distinto largo."""
        w = min(tope * .4, 5 * (.5 + .5 * a / AF)); u, v = sorted((q - e * .6, q + e * w)); H = y - YC
        if H > 6: f.k.lin(f.p(v, YC), f.p(u, YC), f.p(v, YC + H * s.r.uniform(.6, .95)), c, ch=s.C.ve(.58), step=0)
    def casa(s, F, h, z, c=None, a=None, zona=None):
        """silueta de un frente."""
        a = a or F.a; f = s.f(zona or F.zona or 'calle', a, F.v, z); y = min(YF, bajo(F.W, h, a)); q0, q1 = F.W.q(F.X0, a), F.W.q(F.X1, a)
        if y > YC + 2: f.box(q0, YC, q1, y, c or tono(a), step=0)
        [s.costado(f, q, e, y, c or tono(a), a) for q, e in ((q0, -1), (q1, 1))]
        if YC + 2 < y < YF - 4: s.orilla(f, q0, q1, y, c or tono(a))
        return f
    def muro(s, M, H, z, zona, paso=.03, c=None):
        """silueta de un muro de lado: laminas de lejos a cerca; cada una sale de su orilla lejana y la siguiente le tapa lo que sobra."""
        a1 = M.A[-1]; a0 = M.A[0]; n = max(1, int(round((a0 - a1) / paso))); A = [round(a1 + (a0 - a1) * i / n, 2) for i in range(n + 1)]; W = M.W
        for i, (a, b) in enumerate(zip(A, A[1:])):
            h = H((a + b) / 2) if callable(H) else H; y = min(YF, bajo(W, h, (a + b) / 2))
            if y < YC + 2: continue
            f = s.f(zona, a, M.v, z + i); q = W.q(M.X, a); w = min(max(abs(M.Da - M.X), abs(M.Db - M.X)), (W.V if M.m > 0 else ANCHO - W.V) / (E_ * a)) * E_ * (b - a) + 2; u, v = sorted((q, q - M.m * w)); k = c or tono((a + b) / 2); f.box(u, YC, v, y, k, step=0)
            if i == 0: s.costado(f, q, M.m, y, k, a)                            # la punta de alla del muro: ahi vuelve a verse el cielo
            if y < YF - 4: s.orilla(f, u, v, y, k, 2)
    def hebras(s, f, q, w, y, H, c, v, n, gr=(), ancho=1.):
        """n hebras verticales de luz alrededor de q, que tiemblan por turnos."""
        r = s.r
        for i in range(n): x = q + w * ((i + r.random()) / n * 2 - 1); u = 1 - .55 * abs(x - q) / max(w, 1); f.sub(gr=list(gr) + [s.G[i % 3]], hd=True if i % 3 == 2 else None).glow(x, y + H * r.uniform(-.16, .26), r.uniform(1.5, 3.4) * ancho, H * r.uniform(.20, .42) * u, tuple(min(1, a * r.uniform(.86, 1.12)) for a in c), v, step=0)
    def estela(s, f, q, w, c, v=1., y0=516., y1=604., n=None, gr=None):
        """la luz de un farol o una vitrina en el asfalto: halo, cuerpo y centro claro, estirados hacia abajo, y hebras a los lados."""
        g0 = list(gr or []); H = y1 - y0; y = y0 + H * .44; k = f.sub(gr=g0); i = 0 if v > .8 else 1 if v > .6 else 2; b = mix(c, (1, 1, 1), .42)
        k.glow(q, y + H * .05, w * 2.1, H * .66, c, (.30, .30, .20)[i], step=0); k.glow(q, y, w * .86, H * .58, c, (.58, .58, .42)[i], step=0); k.glow(q, y - H * .04, w * .36, H * .44, b, (.76, .58, .42)[i], step=0)
        s.hebras(f, q, w * .95, y, H, mix(c, (1, 1, 1), .16), (.42, .42, .30)[i], n or max(3, int(round(2 + w / 6))), g0, .8 + w / 60)
    def letrero(s, f, q0, q1, y0, y1, c, v=.58, halo=.30, paso=4.6, gr=None, muerde=.12):
        """algo parejo y encendido (un letrero, una ventana) en espejo: franjas verticales juntas, cada una con su largo, fuertes a la altura que les toca y corridas hacia abajo."""
        r = s.r; g0 = list(gr or []); y0, y1 = max(YC, y0), min(YF, y1); w = q1 - q0; m = (q0 + q1) / 2; h = y1 - y0
        if h <= 0: return
        if halo: f.sub(gr=g0).glow(m, y0 + h * .55, w * .72 + 9, h * .85 + 12, c, halo, step=0)
        n = max(1, int(round(w / 22))); X = [q0 + w * i / n for i in range(n + 1)]; k = f.sub(gr=g0)
        for u, e in zip(X, X[1:]):
            a = y0 + h * r.uniform(.26, .44); t = sc(c, r.uniform(.86, 1.06)); lo = min(YF, y1 + h * r.uniform(.05, .45) + 3); up = max(YC, y0 - h * r.uniform(.02, .20) - 1)
            k.k.lin(k.p(e + .3, a), k.p(u - .3, a), k.p(e + .3, lo), t, ch=s.C.ve(v), step=0); k.k.lin(k.p(u - .3, a), k.p(e + .3, a), k.p(u - .3, up), t, ch=s.C.ve(v), step=0)
def cielo_(s, A):
    """lo que devuelve el cielo: un claro ancho debajo del punto de fuga, que las casas de cerca van tapando."""
    f = Foto(s.pl['luna'], 1, -988); f.glow(648, 548, 330, 74, (.34, .40, .50), .42, step=0); f.glow(648, 536, 150, 62, (.50, .58, .68), .42, step=0); f.glow(648, 530, 54, 58, (.72, .79, .86), .30, step=0); r = A.r
    for i in range(9): x = r.gauss(0, 1) * 46; f.sub(gr=[A.G[i % 3]], z=-987, hd=True if i % 3 == 1 else None).glow(648 + x, 540 + r.uniform(-8, 22), r.uniform(5, 15), r.uniform(20, 40), (.80, .86, .92) if i % 3 else (.56, .64, .74), .30 if abs(x) < 50 else .20, step=0)
def cruce_(s, A):
    H, W, z = s.casas, VA, 'cruce'; v1, v2, v3 = s.v1, s.v2, s.v3; X_ = lambda F, x: F.X0 + x / E_
    A.muro(H['AI'], lambda a: 303 if a > .35 else 430 if a > .28 else 350 if a > .20 else 520, -985, z); A.muro(H['AD'], lambda a: 393 if a > .35 else 400 if a > .24 else 470, -985, z)
    # faroles y letreros de la avenida, que se juntan hacia el fondo
    for a, k in ((.40, 1.), (.33, .8), (.27, .6), (.22, .5)):
        for X in (-147., 140.6): f = A.f(z, a, None, -978, X); y = bajo(W, 330, a); A.estela(f, W.q(X, a), 30 * a, ORO, .9 * k, max(516, y - 44 - 60 * a), min(604, y + 26))
    for n, X, a, h0, h1, c, ch in (('AI', -224., .33, 170, 300, MORA, v3), ('AD', 217.5, .37, 170, 300, ROJO, v1), ('AI', -224., .38, 200, 262, AZUL, v3)): f = A.f(z, a, se_ve(s, H[n], X, a, 1 if n == 'AI' else -1), -977); q = W.q(X, a); A.letrero(f, q - 15 * a, q + 15 * a, bajo(W, h0, a), bajo(W, h1, a), c, .58, .30)
    M = H['MET']; f = A.casa(M, 303, -974); a = M.a; [A.letrero(f, W.q(X_(M, 34 + 37 * i - 12), a), W.q(X_(M, 34 + 37 * i + 12), a), bajo(W, 196, a), bajo(W, 256, a), (.98, .74, .44), .42, 0, 6.5) for i in (0, 1, 2, 4, 5, 7)]
    A.letrero(f, W.q(X_(M, 158), a), W.q(X_(M, 266), a), bajo(W, 134, a), bajo(W, 166, a), (1, .20, .24), .58, .42, 3.6); [A.estela(f, W.q(X_(M, x), a), w, CAL, v, 516, 580) for x, w, v in ((54, 15, .8), (112, 15, .7), (265, 20, .9))]
    T = H['TIE']; f = A.casa(T, 393, -974); [A.letrero(f, W.q(X_(T, 40 + 68 * i - 15), a), W.q(X_(T, 40 + 68 * i + 15), a), bajo(W, 206, a), bajo(W, 262, a), (.98, .74, .44), .42, 0, 6.5) for i in (1, 4, 7)]
    for x, w, c, k in ((83, 40, (1, .22, .20), CAL), (226, 32, (.30, .56, 1), (.74, .82, .96)), (473, 46, (.30, .80, 1), (.70, .84, .96))): A.letrero(f, W.q(X_(T, x - w), a), W.q(X_(T, x + w), a), bajo(W, 146, a), bajo(W, 172, a), c, .58, .42, 3.6); A.estela(f, W.q(X_(T, x - 18), a), 15, k, .7, 528, 588)
    A.estela(f, W.q(X_(T, 347), a), 17, (1, .70, .38), .75, 516, 584)
    for X, L in ((-180., 72), (172., -92)):                                    # los semaforos
        a = .45; f = A.f(z, a, None, -972, X, ex=120); q = W.q(X, a) + L; [A.estela(f, q, 8, c, .9, 540, 602, gr=[g]) for c, g in (((1, .20, .16), s.sem[0]), ((.24, 1, .56), s.sem[1]))]
    # la esquina del DINER y el BAR
    A.muro(H['W0'], 596, -980, z, .04); F = H['BAR']; f = A.casa(F, 596, -973); a = F.a; q = W.q(X_(F, F.L - 40), a); A.letrero(f, q - 15 * a, q + 15 * a, bajo(W, 236, a), 604, ROJO, .58, .42, 4.); A.estela(f, W.q(X_(F, F.L - 78), a), 24, CAL, .8, 516, 588); A.letrero(f, W.q(X_(F, F.L - 104), a), W.q(X_(F, F.L - 42), a), bajo(W, 146, a), bajo(W, 174, a), (.32, .62, 1), .58, .30, 3.6)
    A.muro(H['W1'], 643, -970, z, .04)
    for a, w, v in ((.56, 20, .7), (.60, 24, .8), (.65, 28, .9)): f = A.f(z, a, H['W1'].v, -963); q = W.q(XB, a) - 5; A.estela(f, q, w, CAL, v, 516, 590); A.letrero(f, q - 26 * a, q + 26 * a, bajo(W, 162, a), 604, (1, .20, .24), .42, .20, 5)
    F = H['B1']; f = A.casa(F, 643, -966); A.letrero(f, W.q(-560, AF), W.q(-486, AF), 515, bajo(W, 118, AF), (.86, .62, .36), .58, .30, 5.5); A.letrero(f, W.q(-640, AF), W.q(-478, AF), bajo(W, 160, AF), 604, (1, .20, .24), .58, .30, 4)
def esquina_(s, A):
    """los dos edificios de cerca, con sus vitrinas, y los faroles de la banqueta."""
    H, W, a = s.casas, VA, AF; q = lambda F, x: W.q(F.X0 + x / E_, a)
    A.muro(H['W2'], HB2, -970, 'cruce', .06); A.muro(H['W3'], HB2, -970, 'callejon', .06); A.muro(H['W4'], HB3, -970, 'callejon', .06); A.muro(H['W5'], HB3, -970, 'calle', .06)
    F = H['B2']; f = A.casa(F, HB2, -964)                                      # el cafe: se ve por dentro, con sus lamparas y sus travesanos
    f.k.z = -963; f.box(q(F, 22), YC, q(F, 146), bajo(W, 112, a), (.250, .155, .092), step=0); f.k.z = -962; A.letrero(f, q(F, 24), q(F, 144), bajo(W, 70, a), bajo(W, 104, a), (.80, .54, .28), .58, .30, 4.6, muerde=.05); A.letrero(f, q(F, 24), q(F, 144), YC, bajo(W, 66, a), (.52, .33, .18), .42, 0, 5.4, muerde=.05); f.k.z = -961
    [f.sub(gr=[A.G[i]]).box(q(F, x - 2), YC, q(F, x + 2), bajo(W, 112, a), (.070, .055, .055), step=0) for i, x in enumerate((63, 105))]; [A.estela(f, q(F, x), 13, (1, .84, .54), .95, 534, 590) for x in (44, 86, 128)]
    A.letrero(f, q(F, 13), q(F, 155), bajo(W, 118, a), bajo(W, 143, a), (.34, .070, .072), .58, 0, 4.2, muerde=.06); A.letrero(f, q(F, 181), q(F, 207), bajo(W, 46, a), bajo(W, 86, a), (.84, .58, .30), .58, .30, 4.6); A.letrero(f, q(F, 0), q(F, F.L), bajo(W, 158, a), bajo(W, 172, a), (.175, .160, .168), .42, 0, 4.6, muerde=.03)
    F = H['B3']; f = A.casa(F, HB3, -964); f.k.z = -963; A.letrero(f, q(F, 150), q(F, 336), YC, 604, (.150, .132, .130), .58, 0, 6.4, muerde=.03); f.box(q(F, 462), YC, q(F, 556), bajo(W, 128, a), (.250, .160, .098), step=0); f.k.z = -962; A.letrero(f, q(F, 464), q(F, 554), bajo(W, 62, a), bajo(W, 120, a), (.84, .58, .32), .58, .30, 4.6, muerde=.05); [A.estela(f, q(F, x), 14, (1, .82, .52), .9, 530, 592) for x in (486, 530)]
    for X, k in ((500., .9), (820., 1.), (1690., 1.), (1960., 1.)): f = A.f('calle', .76, None, -958, X); A.estela(f, W.q(X, .76), 27, ORO, k, 517, 604)
    f = A.f('callejon', .62, None, -960, 872.); A.estela(f, W.q(872., .62), 15, CAL, .7, 524, 590)
def callejon_(s, A):
    H, W, z = s.casas, VA, CJ
    for X, w, h, v in s.azot:                                                  # las casas bajas del fondo: abajo de ellas vuelve a verse el cielo
        y = bajo(W, h, .24)
        if y > YC + 3: f = A.f(z, .24, v, -986); u, e = W.q(X, .24), W.q(X + w, .24); y0 = max(YC + 3, y - 9); f.box(u, YC, e + .3, y0, tono(.24), step=0); A.orilla(f, u, e, y0, tono(.24)); [A.costado(f, q, k, y, tono(.24), .24, 7.) for q, k in ((u, -1), (e, 1))]
    F = H['ALTA']; f = A.casa(F, 905, -976, zona=z); [A.letrero(f, W.q(F.X1 - (52 + 74 * i + 18) / E_, .40), W.q(F.X1 - (52 + 74 * i - 18) / E_, .40), bajo(W, h0, .40), bajo(W, h0 + 72, .40), (.98, .72, .42), .42, .20, 6) for i, h0 in ((0, 150), (2, 150), (1, 270), (3, 270))]; A.muro(H['AL'], 905, -977, z, .04)
    F = H['TQ']; f = A.casa(F, 545, -976, zona=z); [A.letrero(f, W.q(F.X0 + (46 + 78 * i - 18) / E_, .36), W.q(F.X0 + (46 + 78 * i + 18) / E_, .36), bajo(W, h0, .36), bajo(W, h0 + 70, .36), (.98, .72, .42), .42, .20, 6) for i, h0 in ((1, 170), (0, 300), (2, 300))]; A.muro(H['TL'], 545, -977, z, .03)
    f = A.f(z, .55, None, -968, 1286.); u = W.q(1286., .55); [f.sub(gr=[A.G[i % 3]]).box(u - 4 + e, YC + 11 * i, u + 4 + e, YC + 11 * i + 10.6, (.070, .062, .070), step=0) for i, e in enumerate((0, .8, -.6, 1., -.9, .5, -.4, .8))]      # el poste
    A.estela(f, W.q(1262., .55), 20, ORO, .9, 517, 602); A.estela(A.f(z, .40, None, -975, 1015.), W.q(1015., .40), 13, ORO, .7, 540, 600)
    for X0, X1, a in ((850, 984, .55), (1212, 1443, .56)): f = A.f(z, a, None, -969, (X0 + X1) / 2, ex=130); u, e, y = W.q(X0, a), W.q(X1, a), bajo(W, 200, a); f.box(u, YC, e, y, (.072, .066, .078), ch=s.ve(.42), step=0); [f.sub(gr=[A.G[i % 3]]).box(u + (e - u) * i / 3 - 1.4, YC, u + (e - u) * i / 3 + 1.4, y, (.066, .060, .068), ch=s.ve(.76), step=0) for i in range(4)]; f.sub(gr=[A.G[1]]).box(u, y - 1.4, e, y + 1, (.066, .060, .068), ch=s.ve(.76), step=0)
    for X in (945., 1278.): f = A.f(z, .74, None, -959, X); A.estela(f, W.q(X, .74), 26, FRIA, .75, 517, 604)
    f = A.f(z, .75, None, -960, 1018., ex=120); u = W.q(1018., .75); f.glow(u, 566, 92, 54, (1, .14, .26), .30, step=0); f.k.z += 1; [f.sub(gr=[A.G[i % 3]], ch=s.flechas[i]).k.glow(*f.p(u - 32 + 23.6 * i, 560 + (i % 2) * 3), 6.4 / E_, 30 / E_, sc(NEO, .62), step=0) for i in range(4)]; A.hebras(f, u, 50, 562, 60, NEO, .30, 7)
def muelle_(s, A):
    H, W, z = s.casas, VC, MU; sale = lambda a, X, ex=0.: (lambda u, v: u + .6 * (v - u))(*tras(a, X, X)) if a < .6 else X - (ANCHO + ex - W.V) / (E_ * a)      # lo de atras sale de la casa de la esquina: se prende mientras ella lo tapa
    for a, h, w in ((.22, HTO, 508.), (.11, HTO, 508.)):                       # las torres del puente
        v = velo(s, max(1150, XEJE - 1010 / (E_ * a)), FIN); f = A.f(z, a, v, -984); q0 = W.q(XP(a) - w / 2 / E_, a); q1 = q0 + w * a; y = min(YF, bajo(W, h, a)); c = mix((.110, .124, .156), (.070, .072, .090), a / .22); f.box(q0, YC, q1, y, c, step=0); [A.costado(f, u, e, y, c, a) for u, e in ((q0, -1), (q1, 1))]
        if y < YF: A.orilla(f, q0, q1, y, c)
        else: [A.estela(f, q0 + x * a, 7, CAL, .7, 530, 582) for x in (52, 256, 456)]
    for i in range(29, 18, -1):                                                # el tablero cruza el piso en diagonal, con sus luces
        a = i / 100; De = max(1200., XEJE - 990 / (E_ * a))
        if De > 2340: continue
        f = A.f(z, a, velo(s, De, FIN), -983); b = a + .01; x = W.q(XP(a, -88), a); e = lambda D: .01 * E_ * (XEJE - 88 - D); wx, wm = e(De) + .8, e((De + 2345) / 2); u0, u1, v0 = bajo(W, h_tab(a) - 104, a), bajo(W, h_tab(a) + 4, a), bajo(W, h_tab(b) - 104, b)
        if u0 > YC - 6: para(f, (x, max(YC, u0)), (x + wx, max(YC, u0) + (v0 - u0) / wm * wx), (x, min(YF, u1)), bru((.084, .078, .092), a, .3), -983)
        [f.sub(gr=[A.G[(i + j) % 3]], z=-981).glow(x + wm * (j + .5) / 2, min(YF - 6, bajo(W, h_tab(a) + 17, a)) + 4, 2.6 + 7 * a, 9 + 24 * a, (1, .80, .50), .42, step=0) for j in range(2)]
    for n, h in (('MU2', 262), ('MU1', lambda a: 287 if a > .37 else 393)): A.muro(H[n], h, -980 if n == 'MU2' else -977, z)
    A.casa(H['LIB'], 287, -973)
    for a, c, w, k in ((.41, CAL, 26, 1.), (.405, (1, .24, .24), 18, .7), (.35, (1, .72, .44), 20, .8), (.34, (.80, .36, 1), 15, .7), (.29, (.34, .70, 1), 14, .7), (.23, (1, .74, .30), 12, .7)): f = A.f(z, a, velo(s, sale(a, 1800.), FIN), -971); A.estela(f, W.q(1800, round(a, 2)) + 9, w, c, k, 516, 540 + 100 * a)
    for X, a, w, k in ((1975., .50, 22, 1.), (1924., .28, 13, .8), (1902., .17, 9, .6)): f = A.f(z, a, velo(s, sale(a, X), FIN), -968); A.estela(f, W.q(X, a), w, ORO, k, 516, 520 + 170 * a)
    a = .76                                                                    # la baranda, boca abajo
    for i in range(12):
        u, w = 2040 + 110 * i, 2040 + 110 * (i + 1); D0 = u - (ANCHO - W.V + 10) / (E_ * a)
        if D0 > 2340: break
        f = A.f(z, a, velo(s, max(1150, D0), FIN), -960); q0, q1 = W.q(u, a), W.q(w, a); g = A.G[i % 3]; O = (.052, .050, .060); [f.sub(gr=[g]).box(q0, bajo(W, h0, a), q1 + .6, bajo(W, h1, a), O, ch=s.ve(.76), step=0) for h0, h1 in ((42, 46.6), (27.4, 30))]; [f.sub(gr=[g]).box(q0 + (q1 - q0) * j / 2 - 2.2, YC, q0 + (q1 - q0) * j / 2 + 2.2, bajo(W, 48, a), O, ch=s.ve(.76), step=0) for j in range(2)]
def reflejos(s): s.flechas = [s.L.channel(red(.30)) for _ in range(4)]; A = Agua(s); cielo_(s, A); cruce_(s, A); callejon_(s, A); muelle_(s, A); esquina_(s, A)
