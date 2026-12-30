"""La carrera (102.87-104.77 s): persecucion por detras, toma lateral y toma baja de frente. Todo se mueve con triggers continuos."""
from cine import *
from via import *
import json
from noche import tq                                       # con el corrimiento de cada toma
ASF = (.070, .060, .074)
def asfalto(k, vx, vy, rnd, y1=-150, x1=390, c=ASF, luna=None, filas=9, cols=13, ch=None):
    """asfalto mojado en facetas, en perspectiva hacia (vx, vy). luna: x del reflejo de la luna."""
    ys = [vy - 1.5 - (vy - 1.5 - y1) * (i / filas) ** 1.9 for i in range(filas + 1)]; P = []
    for i, y in enumerate(ys): a = x1 * (1.0 + .25 * (y - y1) / (vy - y1)); P.append([(vx + (j / cols * 2 - 1) * a + (rnd.uniform(-9, 9) if 0 < j < cols else 0), y + (rnd.uniform(-1.6, 1.6) * i / filas if 0 < i < filas else 0)) for j in range(cols + 1)])
    k.z += 1
    for i in range(filas):
        for j in range(cols):
            q = [P[i][j], P[i][j + 1], P[i + 1][j + 1], P[i + 1][j]]; m = ((0, 1, 2), (2, 3, 0)) if rnd.random() < .5 else ((1, 2, 3), (3, 0, 1)); xm = sum(p[0] for p in q) / 4; f = .55 + .55 * i / filas; b = 0 if luna is None else math.exp(-((xm - luna) / (26 + 34 * i / filas)) ** 2) * (1 - .35 * i / filas)
            for t in m: u = rnd.uniform(.74, 1.28); b_ = b * rnd.uniform(.45, 1.25); col = tuple(v * f * u + b_ * w for v, w in zip(c, (.34, .30, .33))); A_ = [q[e] for e in t]; k._tri(*A_, col, {} if ch is None else {'ch': ch}, (1, 1, 1))
def copa(k, x, y, R, rnd, c, borde, n=7, sg=1, alto=1.0):
    """un mechon de hojas en facetas, con el lado de la farola calido."""
    k.z += 1; a0 = rnd.uniform(0, 6.28); O = [(x + R * rnd.uniform(.66, 1.18) * math.cos(a0 + 6.2832 * i / n), y + R * alto * rnd.uniform(.66, 1.18) * math.sin(a0 + 6.2832 * i / n)) for i in range(n)]; K = (x + rnd.uniform(-.25, .25) * R, y + rnd.uniform(-.2, .25) * R)
    for A_, B_ in zip(O, O[1:] + O[:1]): u = ((A_[0] + B_[0] + K[0]) / 3 - x) / R * -sg; v = ((A_[1] + B_[1] + K[1]) / 3 - y) / (R * alto); w = max(0, .75 * u - .30 * v); k._tri(A_, B_, K, mix(sc(c, rnd.uniform(.5, 1.5)), borde, min(1, w ** 1.4 * rnd.uniform(.5, 1.2))), {}, (1, 1, 1))
def arbol(k, x, y, R, rnd, c=(.050, .047, .043), borde=(.30, .20, .10), n=5, sg=1, suelo=None):
    """arbol: tronco y varios mechones irregulares."""
    if suelo is not None: k.z += 1; k.quad((x - R * .07, suelo), (x + R * .07, suelo), (x + R * .05, y), (x - R * .05, y), (.055, .044, .044))
    for i in range(n): a = 6.2832 * i / n + rnd.uniform(-.4, .4); d = 0 if i == n - 1 else R * rnd.uniform(.42, .68); copa(k, x + d * math.cos(a), y + d * .85 * math.sin(a), R * rnd.uniform(.44, .66), rnd, sc(c, rnd.uniform(.7, 1.3)), borde, sg=sg, n=6)
def farol(k, C, V, x, sg, z=1.0, h=6.8, luz_=True, c=(1, .86, .66)):
    """farola: poste, brazo, lampara, halo, haz y reflejo en el suelo mojado."""
    P = lambda a, b, d=z: V.P(a, b, d); u = V.n(1, z); (x0, y0), (x1, y1) = P(x, 0), P(x, h); br = P(x - sg * 1.5, h + .25); k.z += 1; k.quad((x0 - .10 * u, y0), (x0 + .10 * u, y0), (x1 + .07 * u, y1), (x1 - .07 * u, y1), (.115, .095, .100)); k.line(x1, y1, *br, .12 * u, (.115, .095, .100), step=0)
    if luz_: ch = C.al(.12); [k._tri((br[0] - w * u, br[1] - d * u), (br[0], br[1]), (br[0] + w * u, br[1] - d * u), (.80, .56, .36), k._kw(dict(ch=ch))) for w, d in ((.9, 2.2), (1.7, 4.2), (2.6, 6.4))]; C.luz(k, *br, 2.6 * u, 2.2 * u, CAL, .42)
    k.z += 1; k.quad((br[0] - .55 * u, br[1] - .10 * u), (br[0] + .55 * u, br[1] - .10 * u), (br[0] + .38 * u, br[1] + .16 * u), (br[0] - .38 * u, br[1] + .16 * u), c, ch=C.lz.c)
    a, b = P(x - sg * 1.5, 0); k.quad((a - .30 * u, b), (a + .30 * u, b), (a + .42 * u, b - 3.2 * u), (a - .42 * u, b - 3.2 * u), (.95, .66, .42), ch=C.al(.20)); k.quad((a - .13 * u, b), (a + .13 * u, b), (a + .18 * u, b - 2.2 * u), (a - .18 * u, b - 2.2 * u), (1, .84, .64), ch=C.al(.42))
def galon(k, p0, p1, h0, h1, sg, c, ch, n=2):
    """galones >> sobre un muro en perspectiva: p0 cerca, p1 lejos; h: altura en ese punto."""
    k.z += 1; L_ = lambda u, v: (p0[0] + (p1[0] - p0[0]) * u, (p0[1] + (h0 * v)) * (1 - u) + (p1[1] + h1 * v) * u)
    for i in range(n):
        a = i / n
        for v0, v1 in ((.18, .5), (.82, .5)): k.quad(L_(a, v0), L_(a + .22, v0), L_(a + .47, v1), L_(a + .25, v1), c, ch=ch)
def coche_(C, nom, capa, x, y, gr, k, chapa=None, pil=None, faro=None, drl=None, e=1.0):
    """estampa un coche de la carrera con sus luces en canales propios, en orden de pintado."""
    cl = {1: pil or C.lz.r, 4: faro or C.lz.b, 5: drl or C.lz.b}
    if chapa: cl[0] = chapa
    q = k.sub(gr=gr); n = estampa(q, nom, capa, x, y, e, clases=cl, orden=True, amin=.12); k.z = q.z; C.n += n; return n
def paso(sh, ch, t0, t1, per, hi=1.45, lo=1.0):
    """la luz de cada farola barre la carroceria."""
    r = [int(v * 255 + .5) for v in red(hi)]; return sh.loop(t0 + .02, t1, lambda m: sh.spawned(m, 1006, k51=ch, k45=round(per * .15, 3), k46=.01, k47=round(per * .6, 3), k7=r[0], k8=r[1], k9=r[2]), per)
def via_(C, clase, t0, t1, per, vp, f, h, D, S, **k):
    """modulos en perspectiva dentro de la capa de la toma (asi respetan el orden de pintado)."""
    V = clase(C.sh, t0, t1, per, vp=vp, f=f, h=h, D=D, S=S, **k); C.L.new[:] = [o for o in C.L.new if not (o.get('57') and str(V.g) in o['57'].split('.') and o.get('135') == '1')]; quita = {str(V.g)}; C.L.new[:] = [o for o in C.L.new if o.get('51') not in quita]; C.sh.planos.pop(V.g, None); V.la, V.g = C.la, C.g; V.cen = C.punto(*vp, [C.g]); return V
def t_caza(sh):
    """primera mitad del compas 54: persecucion. La camara va pegada al asfalto detras de los dos coches; la calle pasa volando."""
    L, T = sh.L, sh.T; t0, t1 = tq(54), tq(54, 8); C = Camara(sh, 'calle', t0, t1, [(t0, 0, 0, 1.06), (t1, 0, 4, 1.30, 0, 2)], dict(cielo=.10, lejos=.12)); vp = (0, 6); rnd = C.rnd; C.capa('cielo', mov=(-74, -58.5), e=1.12, sel=lambda Q, c, l: Q.max(1)[:, 1] > -8); C.capa('lejos', mov=(-20, 46), sel=lambda Q, c, l: Q.max(1)[:, 1] < 74)
    C.k.z += 2; k = C.ink(1.0); k.box(-400, -6, 400, 12, (.030, .026, .036)); asfalto(k, *vp, rnd, luna=6); V = via_(C, Via, t0, t1, .155, vp, 330, 1.35, 20, 7, near=.22)
    for s_ in (-1, 1):                                                          # muros bajos con filo rojo, fijos hacia el punto de fuga
        A_ = [V.P(s_ * 8.6, y, z) for y, z in ((0, .16), (1.05, .16), (1.05, 9), (0, 9))]; Z = (.16, .24, .36, .60, 1.1, 2.4, 9)
        for a, b in zip(Z, Z[1:]): k.z += 1; q = [V.P(s_ * 8.6, y, z) for y, z in ((0, a), (1.05, a), (1.05, b), (0, b))]; g = rnd.uniform(.85, 1.15); k.quad(*q, sc((.052, .042, .056), g)); k.quad(V.P(s_ * 8.6, 1.05, a), V.P(s_ * 8.6, 1.20, a), V.P(s_ * 8.6, 1.20, b), V.P(s_ * 8.6, 1.05, b), (.92, .10, .19), ch=C.lz.r); k.quad(V.P(s_ * 8.55, 0, a), V.P(s_ * 7.4, 0, a), V.P(s_ * 7.4, 0, b), V.P(s_ * 8.55, 0, b), (.80, .09, .17), ch=C.al(.30))
    C.k.z = k.z; base = C.k.z + 6
    for n in list(V.span())[::-1]:
        g = V.group(n); q = C.ink(1.0, z=base).sub(gr=g); q.z = base + (40 - n) * 12; sg = -1 if n % 2 else 1; P = V.P
        for s_ in (-1, 1): x, y = P(s_ * rnd.uniform(13.5, 17), rnd.uniform(4.2, 5.6)); arbol(q, x, y, V.n(rnd.uniform(3.0, 4.2)), rnd, sg=s_, suelo=P(0, .6)[1])
        farol(q, C, V, sg * 9.6, sg)
        for s_ in (-1, 1): p0, p1 = P(s_ * 8.55, 0, 1.0), P(s_ * 8.55, 0, 1.22); u0, u1 = V.n(1.0, 1.0), V.n(1.0, 1.22); galon(q, p0, p1, u0, u1, s_, (.95, .13, .22), C.lz.r)
        for x in (-3.9, 0, 3.9): q.quad(P(x - .09, 0, 1.0), P(x + .09, 0, 1.0), P(x + .09, 0, 1.30), P(x - .09, 0, 1.30), (.78, .72, .74))
        for _ in range(3): x = rnd.uniform(-7, 7); q.quad(P(x - .05, 0, .98), P(x + .05, 0, .98), P(x + .03, 0, 1.5), P(x - .03, 0, 1.5), (.62, .52, .56), ch=C.al(.20))
    C.k.z = base + 42 * 12; k = C.ink(1.0); ca, cr = L.group(), L.group(); cen = C.punto(*vp, [C.g]); lc = L.channel(red(1))
    for nom, g, x in (('negro', ca, 0), ('rojo', cr, 0)):
        q = k.sub(gr=g); estampa(q, 'r1', nom + '_r', vp[0], vp[1], clases={1: C.lz.r}, orden=True, amin=1.4, sel=lambda Q, c, l: Q[..., 1].mean(1) > -150); k.z = q.z
    veil = C.al(.30); [k.quad((x0, -40), (x1, -40), (x1 * 1.3, -150), (x0 * 1.3, -150), (.05, .042, .055), ch=veil) for x0, x1 in ((-190, 0), (0, 190))]
    for nom, g in (('rojo', cr), ('negro', ca)):
        coche_(C, 'r1', nom, *vp, g, k, chapa=lc); t, c, l = malla_('r1')[nom]; X = t[l == 1].reshape(-1, 2); x0, x1, y_ = X[:, 0].min(), X[:, 0].max(), X[:, 1].mean() + vp[1]; q = k.sub(gr=g); C.luz(q, (x0 + x1) / 2, y_, (x1 - x0) * .62, 20, ROJ, .30); [C.luz(q, x, y_, 24, 18, ROJ, .42) for x in (x0 + 8, x1 - 8)]; [(C.luz(q, x * 1.05, y_ - 84, 12, 46, ROJ, .42), C.luz(q, x * 1.05, y_ - 72, 5, 34, (1, .42, .48), .30)) for x in (x0 + 9, x1 - 9)]; k.z = q.z
    C.k.z = k.z; vibra(sh, ca, t0 + .03, t1, .7, .07); vibra(sh, cr, t0 + .05, t1, .7, .075); paso(sh, lc, t0, t1, .155)
    m = tq(54, 4); T.scale(max(.06, t0 - .3), ca, cen, 1.22, 1.22, 0, div=True); T.scale(t0 + .02, ca, cen, 1.22, 1.22, m - t0, 1, 2); T.scale(t0 + .02, cr, cen, 1.30, 1.30, t1 - t0 - .04, 1, 2, div=True); T.scale(m + .04, ca, cen, 1.10, 1.10, t1 - m - .06, 1, 2, div=True)
    T.move(t0 + .02, ca, -10, 0, .34, 1, 2); T.move(t0 + .38, ca, 16, 0, .50, 1, 2); T.move(t0 + .02, cr, 10, 0, .30, 1, 2); T.move(t0 + .34, cr, -14, 0, .55, 1, 2); T.shake(t0, .9, t1 - t0); C.pulsa([(54, (0, 4))], r=1.6); return C
def tira(rnd, a, b, paso_, f):
    x = a
    while x < b: f(x); x += paso_ * rnd.uniform(.82, 1.2)
def t_lado(sh):
    """tercer golpe del compas 54: toma lateral. Las llantas giran, el fondo pasa en capas a distinta velocidad y el rojo rebasa."""
    L, T = sh.L, sh.T; t0, t1 = tq(54, 8), tq(55); d = t1 - t0; C = Camara(sh, 'calle', t0, t1, [(t0, 0, 0, 1.08), (t1, 0, 0, 1.24, 0, 2)], dict(cielo=0, lejos=0)); k = C.ink(0); rnd = C.rnd; hy = 36; f = 470; P = lambda x, y, z: (f * x / (7.4 + z), hy + f * (y - .95) / (7.4 + z))
    lento, medio, cerca, veloz = (L.group() for _ in range(4)); [T.move(t0, g, -v * d, 0, d) for g, v in ((lento, 60), (medio, 1500), (cerca, 2700), (veloz, 4300))]
    C.capa('cielo', mov=(51.8, -46.5), e=1.12, gr=lento, sel=lambda Q, c, l: Q.max(1)[:, 1] > 20); C.capa('lejos', mov=(96, 74), gr=lento, sel=lambda Q, c, l: Q.max(1)[:, 1] < 104); k = C.ink(0); k.box(-400, hy - 14, 400, hy + 10, (.030, .025, .034)); q = k.sub(gr=medio); W0, W1 = -390, 390 + 1500 * d
    tira(rnd, W0, W1, 74, lambda x: arbol(q, x, hy + rnd.uniform(16, 28), rnd.uniform(22, 34), rnd, sg=rnd.choice((-1, 1)), suelo=hy - 6))
    def far(x): q.z += 1; y = hy - 8; q.rect(x, y + 47, 2.4, 94, (.12, .10, .105)); q.quad((x, y + 92), (x + 26, y + 97), (x + 26, y + 99.4), (x, y + 95), (.12, .10, .105)); [q._tri((x + 25 - w, y + 97 - h), (x + 25, y + 97), (x + 25 + w, y + 97 - h), (.80, .56, .36), q._kw(dict(ch=C.al(.12)))) for w, h in ((14, 34), (26, 64), (38, 96))]; C.luz(q, x + 25, y + 97, 34, 28, CAL, .42); q.z += 1; q.quad((x + 15, y + 95.4), (x + 35, y + 95.4), (x + 32, y + 99.6), (x + 18, y + 99.6), (1, .86, .66), ch=C.lz.c)
    tira(rnd, W0 + 40, W1, 205, far); k.z = q.z; asfalto(k, 0, hy - 8, rnd, y1=-150, x1=400, filas=7, cols=9, c=(.062, .053, .066)); q = k.sub(gr=cerca); W1 = 390 + 2700 * d; y0, y1 = P(0, 0, 5.2)[1], P(0, .95, 5.2)[1]
    k.z += 1; k.box(-400, y0, 400, y1, (.046, .038, .050)); k.box(-400, y1, 400, y1 + 3.4, (.94, .11, .20), ch=C.lz.r); k.box(-400, y0 - 7, 400, y0, (.55, .06, .12), ch=C.al(.30)); q.z = k.z
    def mur(x): q.z += 1; q.quad((x, y0), (x + 5, y0), (x + 5, y1), (x, y1), (.020, .017, .024)); [q.quad((x + 22 + 17 * i + a, y0 + (y1 - y0) * u), (x + 31 + 17 * i + a, y0 + (y1 - y0) * u), (x + 31 + 17 * i + b, y0 + (y1 - y0) * v), (x + 22 + 17 * i + b, y0 + (y1 - y0) * v), (.95, .13, .22), ch=C.lz.r) for i in range(3) for a, u, b, v in ((0, .18, 8, .5), (8, .5, 0, .82))]
    tira(rnd, W0, W1, 118, mur); [q.quad((x, y), (x + w, y + .4), (x + w - 14, y - h), (x - 10, y - h), c_, ch=C.al(v)) for x, y, w, h, c_, v in [(rnd.uniform(W0, W1), rnd.uniform(-128, y0 - 12), rnd.uniform(120, 260), rnd.uniform(1.2, 3), rnd.choice(((.62, .56, .60), (.86, .60, .40), (.80, .14, .24))), rnd.choice((.12, .20, .30))) for _ in range(40)]]; k.z = q.z
    lc = L.channel(red(1)); J = json.load(open(HERE + '/malla/derrape.json'))['ruedas']; G = {}
    for nom, x0, x1, e, dy in (('negro', 178, 104, .30, 0), ('rojo', -168, 44, .34, 0)):
        g = G[nom] = L.group(); estampa(k.sub(gr=g), 'r2', nom + '_r', 0, hy, clases={1: C.lz.r}, orden=True, amin=1.4, sel=lambda Q, c, l: Q[..., 1].mean(1) > -150); k.z += 480; w = max(abs(J[nom][0][0]), abs(J[nom][1][0])) + J[nom][0][2] * 2.4; y_ = hy + J[nom][0][1] - J[nom][0][2] * 1.33; q = k.sub(gr=g); q.quad((-w, y_ + 1), (w, y_ + 1), (w * 1.02, -150), (-w * 1.02, -150), (.045, .038, .050), ch=C.al(.58)); q.z += 1; q.poly([(-w, y_ - 4), (-w * .8, y_ + 3), (w * .8, y_ + 3), (w, y_ - 4), (w * .7, y_ - 9), (-w * .7, y_ - 9)], (.010, .008, .012)); k.z = q.z; coche_(C, 'r2', nom, 0, hy, g, k, chapa=lc)
        for cx, cy, R in J[nom]:                                                # llantas que giran
            r_ = L.group(); c = C.punto(cx, cy + hy, [C.g, g]); q = k.sub(gr=[g, r_])
            for i in range(5):
                for s_ in (-1, 1): a, b = 2 * math.pi * i / 5 + s_ * .16, 2 * math.pi * i / 5 + s_ * .34; u = lambda t, r__, w_=0: (cx + r__ * math.cos(t) - w_ * math.sin(t), cy + hy + r__ * math.sin(t) + w_ * math.cos(t)); q.quad(u(a, R * .16, -R * .06), u(b, R * .92, -R * .075), u(b, R * .92, R * .075), u(a, R * .16, R * .06), (.36, .335, .37) if s_ > 0 else (.24, .22, .25))
            q.z += 1; q.disc(cx, cy + hy, R * .20, (.10, .085, .10)); k.z = q.z + 1; T.rot(t0, r_, c, 2900, d + .02)
        x_ = [v for v in malla_('r2')[nom][0][malla_('r2')[nom][2] == 1].reshape(-1, 2)[:, 0]]; q = k.sub(gr=g); xt = float(np.mean(x_)); yt = hy + (6 if nom == 'rojo' else 8); C.luz(q, xt, yt, 30, 20, ROJ, .42); [q.quad((xt, yt + a - h), (xt, yt + a + h), (xt - ln, yt + a + h * .2), (xt - ln, yt + a - h * .2), (1, .16, .26), ch=C.al(v)) for a, h, ln, v in ((0, 3.4, 90, .30), (1, 1.8, 150, .42))]; X_ = malla_('r2')[nom][0][malla_('r2')[nom][2] == 5].reshape(-1, 2); xf, yf = float(X_[:, 0].max()), float(X_[:, 1].mean()) + hy; C.luz(q, xf - 6, yf, 34, 20, BLA, .42); [q.tri((xf - 4, yf), (xf + ln, yf + h * .35), (xf + ln, yf - h), (.90, .87, .92), ch=C.al(v)) for ln, h, v in (((100, 10.6, .12), (190, 21.8, .07), (290, 34.6, .07)) if nom == 'negro' else ((160, 17, .12), (310, 35.7, .07), (480, 57, .07)))]; k.z = q.z + 1
        T.move(max(.06, t0 - .3), g, x0, 0, 0); T.move(t0, g, x1 - x0, 0, d, 0, 2); vibra(sh, g, t0 + .03, t1, .6, .066)
    q = k.sub(gr=veloz); W1 = 420 + 4300 * d                                     # primer plano desenfocado: postes y luces que cruzan
    [C.luz(q, 60 + 580 * i, -120, 74, 32, (CAL, ROJ)[i % 2], .30) for i in range(int(W1 / 580) + 1)]; q.z += 1; [q.quad((x, -160), (x + 22, -160), (x + 19, 160), (x + 3, 160), (.016, .013, .020)) for x in (1330, 3080)]; C.k.z = q.z + 1; paso(sh, lc, t0, t1, .137, 1.5); T.shake(t0, 1.0, d); C.pulsa([(54, (8, 12))], r=1.7); return C
def t_rebasa(sh):
    """ultimo golpe del compas 54: camara baja delante de los coches; el rojo la rebasa y el negro se queda con los faros encendidos."""
    L, T = sh.L, sh.T; t0, t1 = tq(54, 12), tq(55, 4); d = t1 - t0; C = Camara(sh, 'calle', t0, t1, [(t0, 0, 0, 1.04), (t1, 0, 0, 1.18, 0, 2)], dict(cielo=0, lejos=0)); vp = (0, -26); rnd = C.rnd
    C.capa('cielo', mov=(18.2, -88.5), e=1.12, flipx=True, sel=lambda Q, c, l: Q.max(1)[:, 1] > -40); C.capa('lejos', mov=(-24, 14), flipx=True, sel=lambda Q, c, l: Q.max(1)[:, 1] < 44); C.k.z += 2; k = C.ink(0); k.box(-400, vp[1] - 10, 400, vp[1] + 6, (.030, .026, .036)); asfalto(k, *vp, rnd, luna=10); V = via_(C, ViaR, t0, t1, .155, vp, 330, .62, 20, 7, near=.22, off=.5); Z = (.13, .19, .28, .45, .8, 1.6, 9)
    for s_ in (-1, 1):
        for a, b in zip(Z, Z[1:]): k.z += 1; q = [V.P(s_ * 7.6, y, z) for y, z in ((0, a), (1.05, a), (1.05, b), (0, b))]; g = rnd.uniform(.85, 1.15); k.quad(*q, sc((.052, .042, .056), g)); k.quad(V.P(s_ * 7.6, 1.05, a), V.P(s_ * 7.6, 1.20, a), V.P(s_ * 7.6, 1.20, b), V.P(s_ * 7.6, 1.05, b), (.92, .10, .19), ch=C.lz.r); k.quad(V.P(s_ * 7.55, 0, a), V.P(s_ * 6.4, 0, a), V.P(s_ * 6.4, 0, b), V.P(s_ * 7.55, 0, b), (.80, .09, .17), ch=C.al(.30))
    C.k.z = k.z; base = C.k.z + 6; N_ = list(V.span())
    for i, n in enumerate(N_):
        g = V.group(n); q = C.ink(0, z=base).sub(gr=g); q.z = base + i * 12; sg = -1 if n % 2 else 1; P = V.P
        for s_ in (-1, 1): x, y = P(s_ * rnd.uniform(12.5, 16), rnd.uniform(4.0, 5.4)); arbol(q, x, y, V.n(rnd.uniform(3.0, 4.2)), rnd, sg=s_, suelo=P(0, .6)[1])
        farol(q, C, V, sg * 8.8, sg)
        for s_ in (-1, 1): p0, p1 = P(s_ * 7.55, 0, 1.0), P(s_ * 7.55, 0, 1.22); galon(q, p1, p0, V.n(1, 1.22), V.n(1, 1.0), s_, (.95, .13, .22), C.lz.r)
        for x in (-3.9, 0, 3.9): q.quad(P(x - .09, 0, 1.0), P(x + .09, 0, 1.0), P(x + .09, 0, 1.30), P(x - .09, 0, 1.30), (.78, .72, .74))
    C.k.z = base + (len(N_) + 2) * 12; k = C.ink(0); ca, cr = L.group(), L.group(); cen = C.punto(*vp, [C.g]); lc = L.channel(red(1))
    for nom, g in (('rojo', cr), ('negro', ca)):
        q = k.sub(gr=g); estampa(q, 'r3', nom + '_r', *vp, clases={1: C.lz.r}, orden=True, amin=1.4, sel=lambda Q, c, l: Q[..., 1].mean(1) > -150); k.z = q.z; t, c, l = malla_('r3')[nom]; F = t[l == 5].reshape(-1, 2); xm = float(F[:, 0].mean()); L_ = [(float(F[F[:, 0] < xm][:, 0].mean()), float(F[F[:, 0] < xm][:, 1].mean())), (float(F[F[:, 0] >= xm][:, 0].mean()), float(F[F[:, 0] >= xm][:, 1].mean()))]; q = k.sub(gr=g); [C.luz(q, x + vp[0], y + vp[1] - 58, 9, 44, (.95, .92, .98), .42) for x, y in L_]; k.z = q.z + 1; coche_(C, 'r3', nom, *vp, g, k, chapa=lc); q = k.sub(gr=g); e = 1.0 if nom == 'negro' else .72
        for x, y in L_: x += vp[0]; y += vp[1]; C.luz(q, x, y, 30 * e, 22 * e, BLA, .58); C.luz(q, x, y, 78 * e, 46 * e, BLA, .20); q.z += 1; q.quad((x - 90 * e, y), (x, y + .9), (x + 90 * e, y), (x, y - .9), (.98, .96, 1), ch=C.al(.42))
        k.z = q.z + 1
    C.k.z = k.z; vibra(sh, ca, t0 + .03, t1, .6, .07); paso(sh, lc, t0, t1, .155); T.scale(t0 + .02, ca, cen, 1.62, 1.62, d - .02, 0, 2); T.scale(t0 + .02, cr, cen, 6.2, 6.2, .62, 2, 2.6); T.move(t0 + .02, cr, 36, 0, .62, 2, 2.4); T.toggle(t0 + .65, cr, False); T.shake(t0 + .46, 3.0, .22); C.pulsa([(54, (12,)), (55, (0,))], r=1.7); return C
def t_derrape(sh):
    """compas 55, la musica se calla: el coche negro viene de frente, derrapa 180 grados (40 cuadros por segundo, con cada cuadro en movimiento) y tapa la pantalla."""
    L, T = sh.L, sh.T; J = json.load(open(HERE + '/malla/derrape.json')); f, h, TA, TD, FPS, n = J['f'], J['h'], J['TA'], J['TD'], J['FPS'], J['n']; t0 = tq(55); ts = t0 + TA; tn = ts + TD; t1 = tn + .10; C = Camara(sh, 'pistad', t0, t1, [(t0, 55, -58, 1.075), (ts, 55, -58, 1.09, 0, 2), (tn, 55, -56, 1.17, 2, 1.8)], dict(cielo=.15, ciudad=.30, port=.62, izq=.82, der=.82, piso=1, vallas=1.05, hojas=1.35, frente=1.45)); rnd = C.rnd
    C.capa('cielo', amin=.7); C.capa('ciudad', amin=.7); C.halos('ciudad', v=.26, amin=5); C.capa('port', amin=.7); C.halos('port', v=.34); C.halos('port', cl=(1,), lum=.6, v=.24, r=2.2, amin=9)
    for m in ('izq', 'der'): C.capa(m, amin=.7); C.halos(m, v=.42, cal=(1, .77, .54))
    C.capa('piso', amin=.7); C.capa('vallas', amin=.7); X0, Y0 = C.off(1); X0 += 55; Y0 += -77; S = lambda x, y, z: (X0 + f * x / z, Y0 + f * (y - h) / z); g_ = C.grupo(1); base = C.k.z + 2; R = lambda p, a, lx, lz: (p[0] + lx * math.cos(a) + lz * math.sin(a), p[1] - lx * math.sin(a) + lz * math.cos(a)); A = [tuple(v) for v in J['pos']]
    pos = lambda t: A[max(0, min(n - 1, int((t - ts) * FPS)))]
    # marcas de las llantas en el asfalto, que aparecen al paso del coche
    k = C.ink(1, z=base); prev = None
    for b in range(9):
        g = L.group(); q = k.sub(gr=g); T.toggle(max(.05, t0 - .3), g, False); tb = ts + .06 + b * .082; T.toggle(tb, g, True); a, c = pos(tb - .082), pos(tb)
        for lx in (-.8, .8):
            for lz, w in ((-1.30, .13), (1.34, .10)):
                p, q_ = R(a, a[2], lx, lz), R(c, c[2], lx, lz)
                if min(p[1], q_[1]) > .9: u, v = S(p[0], 0, p[1]), S(q_[0], 0, q_[1]); wa, wb = f * w / p[1], f * w / q_[1]; q.quad((u[0] - wa, u[1]), (u[0] + wa, u[1]), (v[0] + wb, v[1]), (v[0] - wb, v[1]), (.012, .010, .014), ch=C.al(.58))
        k.z = q.z + 1
    # humo: brota de las llantas traseras y se queda atras
    zs = k.z + 2; tt = ts + .05; j = 0; ch, ch2 = C.al(.76), C.al(.30)
    while tt < tn - .10:
        p = pos(tt); x, z = R(p, p[2], (-.8, .8)[j % 2], -1.35); z = max(1.5, z); u = f / z; r1 = u * rnd.uniform(1.0, 1.5) * (.75 + .5 * min(1, (tt - ts) / .4)); b_ = pos(tt + .05); vx, vz = b_[0] - p[0], b_[1] - p[1]; m_ = math.hypot(vx, vz) or 1; x -= vx / m_ * .9; z -= vz / m_ * .9; u = f / z; X, Y = S(x, .0, z); g = L.group(); cen = C.punto(X, Y + r1 * .5, [C.g, g_, g]); q = C.ink(1, z=zs + 3 * j).sub(gr=g, ch=ch); v = rnd.uniform(.80, 1.15); q.glow(X, Y + r1 * .6, r1 * 2.0, r1 * 1.6, sc((.44, .39, .45), .75 * v), ch=ch2); bocanada(q, X, Y + r1 * .62, r1, rnd, sc((.44, .39, .45), v), n=10 if r1 > 22 else 8, m=5 if r1 > 22 else 4); T.toggle(max(.05, t0 - .3), g, False); T.scale(max(.06, t0 - .25), g, cen, .22, .22, 0); T.toggle(tt, g, True); d_ = min(.80, tn - tt); p_ = 1 - (1 - d_ / .80) ** 2.2; F_ = (.22 + .78 * p_) / .22; T.scale(tt, g, cen, F_, F_, d_, 3, 2.2); T.move(tt, g, p_ * (rnd.uniform(-.5, .5) * u + (12 if x > 0 else -12)), .35 * u * p_, d_, 3, 2); T.rot(tt, g, cen, p_ * rnd.uniform(-50, 50), d_, 3, 2); tt += .042; j += 1
    zc = zs + 3 * j + 4; pi_, fa, dr = L.channel(red(1)), L.channel(red(1)), L.channel(red(1)); cl = {1: pi_, 4: fa, 5: dr}
    def luces(q, p):
        """resplandor de faros y pilotos segun a donde mira el coche; reflejo en el piso."""
        x, z, a = p; fx, fz = math.sin(a), math.cos(a)
        for lz, sg, col, lx, ly in ((2.12, 1, BLA, .70, .64), (-2.22, -1, ROJ, .72, .77)):
            for s_ in (-1, 1):
                wx, wz = R(p, a, s_ * lx, lz)
                if wz < .7: continue
                d = math.hypot(wx, wz); co = sg * -(fx * wx + fz * wz) / d; w = max(0, co)
                if w < .22: continue
                X, Y = S(wx, ly, wz); r = (16 + 120 / wz) * w ** (1.5 if sg > 0 else .7) * (1 if sg > 0 else .72)
                if sg < 0: C.luz(q, X, Y, r * 1.15, r * .85, col, .58 if w > .8 else .42 if w > .5 else .30)
                else:                                                                                            # faro: nucleo chico y fuerte, halo flojo y el destello horizontal de un lente de cine
                    C.luz(q, X, Y, r * 1.25, r * .92, col, .30 if w > .5 else .20); C.luz(q, X, Y, r * .52, r * .40, col, .76 if w > .5 else .42)
                    if w > .5: C.luz(q, X, Y, r * 2.6, r * 1.6, col, .12); q.z += 1; m = r * 2.3; q.quad((X - m, Y), (X, Y + .35 + 2.2 / wz), (X + m, Y), (X, Y - .35 - 2.2 / wz), (.98, .96, 1), ch=C.al(.42))
                gx, gy = S(wx, 0, wz); C.luz(q, gx, gy - 40 / wz * 3, 5 + 26 / wz, 14 + 150 / wz, col, .42 if w > .6 else .20)
    def sombra(q, p): x, z, a = p; P_ = [S(*(lambda w: (w[0], .0, max(.8, w[1])))(R(p, a, lx, lz))) for lx, lz in ((-1.05, -2.3), (1.05, -2.3), (1.05, 2.3), (-1.05, 2.3))]; q.z += 1; q.poly(P_, (.008, .006, .010), ch=C.al(.76))
    # llegada: un solo dibujo que crece de verdad hasta el tamano exacto del primer cuadro
    p0 = A[0]; g = L.group(); X, Y = S(p0[0], 0, p0[1]); cen = C.punto(X, Y, [C.g, g_, g]); q = C.ink(1, z=zc).sub(gr=g); sombra(q, p0); C.n += estampa(q, 'derrape', 'lejos', X0, Y0, clases=cl, orden=True, amin=.1); luces(q, p0); zA = 34.0; F = zA / p0[1]; xa, ya = S(-1.9, 0, zA); T.scale(max(.06, t0 - .3), g, cen, F, F, 0, div=True); T.move(max(.06, t0 - .3), g, xa - X, ya - Y, 0)
    from via import fit
    F_, r_ = fit(zA, p0[1]); T.scale(t0 + .02, g, cen, F, F, TA - .03, 2, r_); T.move(t0 + .02, g, X - xa, Y - ya, TA - .03, 2, r_); T.toggle(ts, g, False)
    # el juego cuenta los objetos de cada cuadro de 100x100 al cargar y, con mas de 4000 en uno, te saca del nivel: dos de cada tres dibujos esperan mas arriba y bajan a su sitio, todavia ocultos, justo antes de la toma
    G = [L.group() for _ in range(n)]; ALTO = {1: (L.group(), 300), 2: (L.group(), 600)}; [T.move(max(.06, t0 - .27), gb, 0, -dy, 0) for gb, dy in ALTO.values()]
    for i, g in enumerate(G):
        i0 = len(L.new); t = ts + i / FPS; p = A[i]; q = C.ink(1, z=zc).sub(gr=g); sombra(q, p); C.n += estampa(q, 'derrape', f'f{i:02d}', X0, Y0, clases=cl, orden=True, amin=.12); luces(q, p); T.toggle(max(.05, t0 - .3), g, False) if i else T.toggle(max(.05, t0 - .3), g, False); T.toggle(t, g, True)
        if i + 1 < n: b = A[i + 1]; u, v = S(p[0], 0, p[1]), S(b[0], 0, b[1]); c = C.punto(*u, [C.g, g_, g]); T.move(t, g, v[0] - u[0], v[1] - u[1], 1 / FPS); T.scale(t, g, c, p[1] / b[1], p[1] / b[1], 1 / FPS); T.toggle(t + 1 / FPS, g, False)
        if i % 3:
            gb, dy = ALTO[i % 3]
            for o in L.new[i0:]:
                if o['1'] not in TRIG: o['3'] = num(float(o['3']) + dy); o['57'] = o['57'] + f'.{gb}'
    C.k.z = zc + 480; C.capa('hojas'); som = L.group(); k = C.ink(0, z=zc - 1); k.box(-420, -200, 420, 200, (.012, .009, .014), gr=som); T.alpha(max(.05, t0 - .3), som, 0); T.alpha(tn - .24, som, 1, .18); [T.toggle(tn - .055, g, False) for p, g in C.G.items() if p not in (0, 1, 1.35)]       # la mole del coche tapa la luz de la calle
    T.color(tn - .055, pi_, red(.0), .05); T.shake(ts + .05, 1.6, .5); T.shake(ts + .55, 3.4, tn - ts - .50); C.pulsa([(55, (0,))], r=1.8); neg = L.group(); k = C.ink(0); k.z += 5; k.box(-420, -200, 420, 200, (0, 0, 0), gr=neg); T.alpha(max(.05, t0 - .3), neg, 0); T.alpha(tn - .030, neg, 1, .03); sh.rec['derrape'] = tn + .02; return C
