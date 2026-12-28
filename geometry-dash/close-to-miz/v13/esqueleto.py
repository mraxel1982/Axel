"""Animales y personas articulados. Cada hueso es un grupo que gira sobre su articulacion (la rodilla va dentro del muslo, el pie dentro de la pierna...).
Los angulos no estan puestos a ojo: se da por donde pasa el pie en cada momento de la zancada y las articulaciones se resuelven por cinematica inversa."""
from calle import *
def ang(a, b): return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
def gira(p, c, a): a = math.radians(a); x, y = p[0] - c[0], p[1] - c[1]; return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))
def ik(H, A, l1, l2, lado):
    """donde queda la articulacion de en medio."""
    dx, dy = A[0] - H[0], A[1] - H[1]; d = max(abs(l1 - l2) * 1.02 + 1e-6, min(math.hypot(dx, dy), (l1 + l2) * .998)); a = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); b = math.atan2(dy, dx) + lado * a; J = (H[0] + l1 * math.cos(b), H[1] + l1 * math.sin(b)); c = math.atan2(A[1] - J[1], A[0] - J[0]); return J, (J[0] + l2 * math.cos(c), J[1] + l2 * math.sin(c))
def envu(a): return (a + 180) % 360 - 180
class Huesos:
    """un ciclo de n claves en per segundos, repetido con un solo bucle de triggers. X: de medidas del cuerpo a unidades del plano. dir 1: mira a la derecha."""
    def __init__(s, c, k, x, y, e, per, n, dir=1): s.c, s.k, s.x, s.y, s.e, s.per, s.n, s.dir, s.acts = c, k, x, y, e, per, n, dir, []
    def P(s, p): return (s.x + s.dir * p[0] * s.e, s.y + p[1] * s.e)
    def giro(s, padre, C, A, gr=None):
        """grupo que gira sobre C (que cuelga de los grupos padre) siguiendo los angulos A[j] (uno por clave, 0 en la primera)."""
        g = gr or s.c.L.group(); c = s.c.punto(s.k, *s.P(C), *padre); d = s.per / s.n
        for j in range(s.n):
            q = envu(A[(j + 1) % s.n] - A[j])
            if abs(q) > .35: s.acts.append((j * d, 1346, rot_(g, c, -q * s.dir, d, 0)))
        return g
    def mueve(s, g, D):
        d = s.per / s.n
        for j in range(s.n):
            dx, dy = (D[(j + 1) % s.n][i] - D[j][i] for i in (0, 1))
            if abs(dx) + abs(dy) > .002: s.acts.append((j * d, 901, mov_(g, dx * s.dir * s.e, dy * s.e, d, 0)))
    def cadena(s, padre, poses, dib):
        """poses[j] = [articulacion0, articulacion1, ..., punta] en la clave j, ya en el sistema del padre. dib[i](tinta, a, b) pinta el hueso i en la primera clave."""
        gr = list(padre); m = len(poses[0]) - 1; D = [[envu(ang(p[i], p[i + 1]) - ang(poses[0][i], poses[0][i + 1])) for p in poses] for i in range(m)]
        for i in range(m): A = [envu(D[i][j] - (D[i - 1][j] if i else 0)) for j in range(s.n)]; g = s.giro(gr, poses[0][i], A); gr = gr + [g]; q = s.k.sub(gr=[h for h in gr]); q.z = s.k.z + (m - i); dib[i](q, s.P(poses[0][i]), s.P(poses[0][i + 1]), s.e)
        s.k.z += m + 1; return gr
    def anda(s, t0, t1): s.c.bucle(s.per, s.acts, t0, t1)
def hueso(k, a, b, wa, wb, c, tapa=True):
    """hueso con carne: trapecio con las puntas redondas."""
    d = math.dist(a, b) or 1; nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d; k.quad((a[0] + nx * wa / 2, a[1] + ny * wa / 2), (b[0] + nx * wb / 2, b[1] + ny * wb / 2), (b[0] - nx * wb / 2, b[1] - ny * wb / 2), (a[0] - nx * wa / 2, a[1] - ny * wa / 2), c, step=0)
    if tapa: k.disc(*a, wa / 2, c, step=0); k.disc(*b, wb / 2, c, step=0)
# ---------------------------------------------------------------- el perro
def perro(s, k, x, y, h, t0, t1, per=.36, n=8, dir=1, pelo=(.255, .150, .082), collar=NEO, marca=(.60, .47, .33)):
    """perro de patas largas al galope: el lomo se arquea y se estira, las cuatro patas pisan en orden, orejas y cola van sueltas. h: altura a la cruz."""
    H = Huesos(s, k, x, y, h, per, n, dir); F = [j / n for j in range(n)]; cs = lambda f, c, a=1: math.cos(2 * math.pi * a * (f - c)); M = (-.44, .82); lej, luz, piel = sc(pelo, .58), (.74, .54, .34), sc(pelo, 1.45)
    af = [-8 * cs(f, .86) + 5 * cs(f, .10) for f in F]; ar = [11 * cs(f, .86) + 4 * cs(f, .10) for f in F]; bob = [(0, .045 * cs(f, .34, 2) + .02 * cs(f, .86)) for f in F]; B = s.L.group(); H.mueve(B, bob); z0 = k.z + 1
    k0 = lambda A: [a - A[0] for a in A]; FB = H.giro([B], M, k0(af)); RB = H.giro([B], M, k0(ar)); dt = [b[1] - bob[0][1] for b in bob]
    # el dibujo se hace en la primera clave: cada mitad del cuerpo ya girada
    pf = lambda p: gira(p, M, af[0]); pr = lambda p: gira(p, M, ar[0]); y0 = bob[0][1]; up = lambda p: (p[0], p[1] + y0); Q = lambda f, P: [H.P(up(f(p))) for p in P]
    def pie(f, d, xf, xb, alto):
        if f < d: return (xf + (xb - xf) * f / d, 0.)
        u = (f - d) / (1 - d); return (xb + (xf - xb) * (.5 - .5 * math.cos(math.pi * u)) - .10 * math.sin(math.pi * u) * (1 - u), alto * math.sin(math.pi * u ** .86))
    def pata(delante, fase, col, z):
        R = (.06, .66) if delante else (-.92, .70); poses = []
        for j, f in enumerate(F):
            q = (f - fase) % 1; d = .21; A_ = (af if delante else ar)[j]; W = lambda p: gira((p[0], p[1] - bob[j][1]), M, -A_)          # del mundo al cuerpo
            if delante: T_ = pie(q, d, .60, -.40, .33); u = 0 if q < d else math.sin(math.pi * (q - d) / (1 - d)); an = math.radians(80 - 25 * (q / d if q < d else 0) - 105 * u); K = (T_[0] - .14 * math.cos(an), T_[1] + .14 * math.sin(an)); J, K = ik(R, W(K), .32, .31, -1); poses.append([R, J, K, W(T_)])
            else: T_ = pie(q, d, R[0] + .58, R[0] - .44, .27); u = 0 if q < d else math.sin(math.pi * (q - d) / (1 - d)); an = math.radians(74 - 34 * (q / d if q < d else 1 - (q - d) / (1 - d)) - 48 * u); K = (T_[0] - .25 * math.cos(an), T_[1] + .25 * math.sin(an)); J, K = ik(R, W(K), .35, .35, 1); poses.append([R, J, K, W(T_)])
        g = [B, FB if delante else RB]; k.z = z; G = lambda p: up(gira(p, M, (af if delante else ar)[0]))
        e = h; W3 = (.17, .095, .070, .055) if delante else (.25, .125, .075, .060); pos = [[p for p in q] for q in poses]
        # las poses estan en el sistema del cuerpo; se dibujan llevadas a la primera clave
        dib = [lambda q, a, b, e, i=i: (hueso(q, a, b, W3[i] * e, W3[i + 1] * e, mix(col, sc(marca, .62 if col == lej else 1), .75) if i == 2 else col), q.disc(b[0] + dir * .035 * e, b[1] + .018 * e, .055 * e, mix(col, sc(marca, .62 if col == lej else 1), .8), ry=.036 * e, step=0) if i == 2 else None) for i in range(3)]
        H.cadena(g, [[up(gira(p, M, (af if delante else ar)[0])) for p in q] for q in pos], dib)
    pata(True, .54, lej, z0); pata(False, .07, lej, z0)
    # cola, mitad de atras y mitad de delante
    k.z = z0 + 6; r0, r1, r2 = (-1.10, .92), (-1.36, .96), (-1.60, 1.08); c1 = [10 * cs(f, .30) for f in F]; g1 = H.giro([B, RB], up(pr(r0)), k0(c1)); hueso(k.sub(gr=[B, RB, g1]), *Q(pr, (r0, r1)), .085 * h, .055 * h, pelo); g2 = H.giro([B, RB, g1], up(pr(r1)), k0([14 * cs(f, .42) for f in F])); hueso(k.sub(gr=[B, RB, g1, g2]), *Q(pr, (r1, r2)), .055 * h, .024 * h, pelo)
    q = k.sub(gr=[B, RB]); q.z = z0 + 8; q.poly(Q(pr, curve([(-.34, .98), (-.70, .985), (-.98, .97), (-1.13, .86), (-1.08, .66), (-.86, .60), (-.60, .60), (-.34, .58)], 3)), pelo); q.disc(*Q(pr, ((-.94, .80),))[0], .175 * h, pelo); q.poly(Q(pr, [(-.98, .93), (-.74, .945), (-.72, .80), (-.90, .72), (-1.04, .80)]), piel, ch=s.ve(.42))
    q.path(Q(pr, [(-.36, .975), (-.70, .985), (-.96, .965), (-1.09, .89)]), .022 * h, luz)
    q = k.sub(gr=[B, FB]); q.z = z0 + 11; q.poly(Q(pf, curve([(-.52, .98), (-.20, 1.00), (.04, 1.00), (.22, .88), (.25, .70), (.12, .50), (-.10, .43), (-.36, .52), (-.54, .60)], 3)), pelo); q.poly(Q(pf, [(-.06, 1.00), (.12, 1.13), (.27, 1.30), (.44, 1.14), (.26, .76)]), pelo)
    q.path(Q(pf, [(-.50, .975), (-.20, .995), (-.02, 1.00), (.12, 1.12), (.25, 1.28)]), .022 * h, luz); q.poly(Q(pf, [(.10, .80), (.235, .82), (.225, .66), (.13, .54), (.06, .62)]), marca); q.poly(Q(pf, [(-.40, .95), (-.05, .965), (.02, .80), (-.12, .70), (-.38, .76)]), piel, ch=s.ve(.42))
    # cabeza: va a contramano del cuerpo para mirar siempre al frente
    ca = up(pf((.30, 1.18))); hg = H.giro([B, FB], ca, k0([-.75 * a for a in af])); q = k.sub(gr=[B, FB, hg]); q.z = z0 + 14; qh = lambda P: [H.P(up(gira(pf(p), pf((.30, 1.18)), -.75 * af[0]))) for p in P]
    fue = marca; o1 = [18 * cs(f, .20) for f in F]; og = H.giro([B, FB, hg], up(gira(pf((.33, 1.37)), pf((.30, 1.18)), -.75 * af[0])), k0(o1)); q.sub(gr=og).poly(qh([(.28, 1.33), (.105, 1.52), (.24, 1.475), (.43, 1.385)]), sc(pelo, .78)); q.sub(gr=og).poly(qh([(.32, 1.36), (.19, 1.475), (.40, 1.385)]), sc(pelo, 1.8), zo=q.z + 1); q.z += 2
    q.poly(qh([(.48, 1.115), (.715, 1.150), (.69, 1.080), (.52, 1.045), (.44, 1.07)]), sc(pelo, .8)); q.poly(qh([(.575, 1.120), (.690, 1.135), (.712, 1.035), (.672, .995), (.625, 1.030)]), (.66, .17, .21))
    q.poly(qh(curve([(.24, 1.24), (.27, 1.36), (.38, 1.425), (.49, 1.395), (.555, 1.328), (.70, 1.290), (.775, 1.255), (.780, 1.190), (.72, 1.150), (.56, 1.120), (.42, 1.085), (.30, 1.12)], 2)), pelo); q.poly(qh([(.565, 1.225), (.755, 1.215), (.745, 1.165), (.60, 1.135), (.50, 1.140)]), fue); q.disc(*qh([(.505, 1.378)])[0], .020 * h, fue); q.disc(*qh([(.778, 1.243)])[0], .030 * h, (.012, .011, .014)); q.disc(*qh([(.515, 1.338)])[0], .021 * h, (1, .74, .34)); q.disc(*qh([(.520, 1.338)])[0], .010 * h, (.02, .015, .015)); q.path(qh([(.275, 1.375), (.38, 1.418), (.49, 1.388), (.56, 1.322), (.72, 1.278)]), .018 * h, luz)
    k.z = z0 + 18; q = k.sub(gr=[B, FB]); q.z = z0 + 18; a, b = Q(pf, ((.10, 1.12), (.33, .93))); q.line(*a, *b, .075 * h, collar, ch=s.lz.r); q.line(*a, *b, .028 * h, (1, .72, .76), ch=s.lz.r); s.luz(q, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .42 * h, .36 * h, collar, .42)
    pata(True, .45, pelo, z0 + 20); pata(False, .0, pelo, z0 + 20); q = k.sub(gr=[B, FB]); H.anda(t0, t1); k.z = z0 + 28; return H
# ---------------------------------------------------------------- persona caminando con paraguas
def persona(s, k, x, y, h, t0, t1, dir=1, per=1.04, n=8, abrigo=(.120, .066, .060), pant=(.045, .048, .060), sombrilla=(.52, .075, .12), piel=(.52, .36, .28), pelo=(.06, .04, .035)):
    """camina de verdad: talon, planta, punta; rodilla que dobla al pasar, brazo que va y viene, y el paraguas se mece. h: estatura."""
    H = Huesos(s, k, x, y, h, per, n, dir); F = [j / n for j in range(n)]; B = s.L.group(); bob = [(0, .010 * math.cos(4 * math.pi * (f - .30))) for f in F]; H.mueve(B, bob); z0 = k.z + 1; hip = (0, .515); y0 = bob[0][1]; up = lambda p: (p[0], p[1] + y0)
    gz = lambda f, c, w: math.exp(-(((f - c + .5) % 1 - .5) / w) ** 2)
    def pierna(fase, col, z):
        poses = []
        for j, f in enumerate(F):
            q = (f - fase) % 1; mu = 24 * math.cos(2 * math.pi * (q - .02)) + 3; ro = 5 + 14 * gz(q, .13, .07) + 58 * gz(q, .72, .12); pi = 90 - 0 + (-14 * gz(q, .0, .07) + 34 * gz(q, .62, .08) + 6 * gz(q, .82, .08)); a = math.radians(-90 + mu); R = up(hip); K = (R[0] + .245 * math.cos(a), R[1] + .245 * math.sin(a)); b = a - math.radians(ro); T_ = (K[0] + .235 * math.cos(b), K[1] + .235 * math.sin(b)); c = b + math.radians(180 - pi); poses.append([R, K, T_, (T_[0] + .085 * math.cos(c), T_[1] + .085 * math.sin(c))])
        k.z = z; dib = [lambda q, a, b, e: hueso(q, a, b, .105 * e, .078 * e, col), lambda q, a, b, e: hueso(q, a, b, .078 * e, .052 * e, col), lambda q, a, b, e: (hueso(q, a, b, .046 * e, .034 * e, (.022, .020, .024)), q.disc(*a, .034 * e, (.022, .020, .024), step=0))]; H.cadena([B], poses, dib)
    pierna(.5, sc(pant, .62), z0); pierna(0, pant, z0 + 6); Q = lambda P: [H.P(up(p)) for p in P]; q = k.sub(gr=[B]); q.z = z0 + 12
    q.poly(Q(curve([(-.085, .80), (-.060, .845), (.045, .850), (.080, .800), (.085, .64), (.110, .40), (-.120, .40), (-.100, .62)], 2)), abrigo); q.poly(Q([(.03, .85), (.085, .79), (.110, .40), (.045, .40)]), sc(abrigo, .62)); q.path(Q([(-.082, .80), (-.098, .62), (-.118, .41)]), .012 * h, sc(FAR, .52)); q.box(*Q([(-.10, .588)])[0], *Q([(.092, .604)])[0], sc(abrigo, .5))
    a, b = Q([(.012, .905)])[0]; q.disc(a, b, .056 * h, piel); q.disc(a - dir * .018 * h, b + .012 * h, .058 * h, pelo); q.disc(a + dir * .012 * h, b - .006 * h, .043 * h, piel); q.box(*Q([(-.030, .835)])[0], *Q([(.030, .870)])[0], sc(piel, .7))
    br = [18 * math.cos(2 * math.pi * f) for f in F]; g = H.giro([B], up((-.01, .80)), [v - br[0] for v in br]); r = k.sub(gr=[B, g]); r.z = z0 + 20; m = gira((-.03, .62), (-.01, .80), br[0]); u = gira((.02, .47), (-.01, .80), br[0]); hueso(r, *Q([(-.01, .80), m]), .062 * h, .050 * h, sc(abrigo, 1.25)); hueso(r, *Q([m, u]), .050 * h, .036 * h, sc(abrigo, 1.15)); r.disc(*Q([u])[0], .022 * h, piel, step=0)
    # el paraguas: gajos, varillas y mango; se mece con el paso
    pg = H.giro([B], up((.06, .72)), [2.4 * math.sin(4 * math.pi * f) for f in F]); r = k.sub(gr=[B, pg]); r.z = z0 + 24; r.line(*Q([(.075, .66)])[0], *Q([(.055, 1.16)])[0], .012 * h, (.20, .19, .20)); hueso(r, *Q([(.02, .78), (.075, .70)]), .056 * h, .036 * h, sc(abrigo, .9)); c = (.055, 1.0); W, Y = .34, .175; A = lambda f, t=1: (c[0] + W * math.sin(f) * t, c[1] + Y * math.cos(f)); r.z += 1; bord = [math.radians(v) for v in (-90, -54, -18, 18, 54, 90)]
    cos_ = lambda f, t: (c[0] + W * math.sin(f) * math.sin(t * math.pi / 2), c[1] + Y * math.cos(t * math.pi / 2))
    for i, (f, f2) in enumerate(zip(bord, bord[1:])): lo = ((cos_(f, 1)[0] + cos_(f2, 1)[0]) / 2, c[1] + .028); r.poly(Q([cos_(f, 0), cos_(f2, .4), cos_(f2, .72), cos_(f2, 1), lo, cos_(f, 1), cos_(f, .72), cos_(f, .4)]), sc(sombrilla, (.58, .82, 1.08, 1.32, .92)[i]), step=0)
    r.path(Q([A(math.radians(v)) for v in range(-84, 85, 24)]), .010 * h, (.95, .60, .48)); r.disc(*Q([(c[0], c[1] + Y + .012)])[0], .010 * h, (.5, .5, .5)); H.anda(t0, t1); k.z = z0 + 30; return H
