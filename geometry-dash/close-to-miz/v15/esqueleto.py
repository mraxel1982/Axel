"""Personas articuladas. Cada hueso es un grupo que gira sobre su articulacion (la rodilla va dentro del muslo, el pie dentro de la pierna...)."""
from calle import *
def ang(a, b): return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
def gira(p, c, a): a = math.radians(a); x, y = p[0] - c[0], p[1] - c[1]; return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))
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
    def anda(s, t0, t1): (s.c.compas([(round(t * 16 / BAR), i, kv) for t, i, kv in s.acts], 2, (t0, t1)) if hasattr(s.c, 'compas') else s.c.bucle(s.per, s.acts, t0, t1))      # en la calle, un paso por tiempo
def hueso(k, a, b, wa, wb, c, tapa=True):
    """hueso con carne: trapecio con las puntas redondas."""
    d = math.dist(a, b) or 1; nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d; k.quad((a[0] + nx * wa / 2, a[1] + ny * wa / 2), (b[0] + nx * wb / 2, b[1] + ny * wb / 2), (b[0] - nx * wb / 2, b[1] - ny * wb / 2), (a[0] - nx * wa / 2, a[1] - ny * wa / 2), c, step=0)
    if tapa: k.disc(*a, wa / 2, c, step=0); k.disc(*b, wb / 2, c, step=0)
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
