"""Justo antes de la cinematica (83.90-91.40 s): el cubo corre de noche por la calle mojada. Cuatro lugares, uno por compas, y en cada cambio de compas un anillo
rojo que lo pasa al siguiente. Fondos: mallas de triangulos (juego, cara, torre, corona). Plataformas, pinchos, sierras y anillos: piezas geometricas propias."""
from cine import *
from carrera import copa, arbol
import json
YT, YB = 825, 742                                                              # techo de las plataformas y borde de la calle
T0, TF = 83.90, 91.40
PLAT = ((31740, 32023), (32237, 32442), (32453, 32627), (32852, 33073), (33082, 33190), (33613, 33813), (33825, 33961))
PINCHOS = (32425.8, 32611.3, 33056.3, 33797.3, 33945.6)
SIERRAS = ((32328.0, 902.7), (32959.1, 876.2), (33701.0, 910.7))
FIL, FIB = (1, .15, .27), (.96, .88, .90)                                      # filos: rojo neon y blanco
def cortes(L): return (T0, tq(45), tq(46), tq(47), TF)
class Lugar:
    """un sitio de fondo: capas de malla con profundidad. par[capa] = cuanto sigue a la camara (1 = lejisimos)."""
    def __init__(s, sh, nom, t0, t1, par, e=1.05, dy=0, seed=3, fondo=(.030, .026, .042)):
        L, T = sh.L, sh.T; s.dy = dy; s.sh, s.L, s.T, s.nom, s.t0, s.t1, s.par, s.e = sh, L, T, nom, t0, t1, par, e; s.g = L.group(); T.toggle(.05, s.g, False); T.toggle(t0, s.g, True); T.toggle(t1, s.g, False); s.dx = L.x(t1) - L.x(t0); s.la = Lay(L, L.cam(t0 - .04)[1:3], [s.g], zl=-5, ch=L.channel(red(1))); s.k = Ink(s.la, -990); s.G = {}; s.rnd = random.Random(seed); s.lz = Noche(L); s.n = 0; s.k.rect(0, 0, 1000, 460, fondo, gr=s.grupo(1.0))
    def grupo(s, k):
        k = round(k, 3)
        if k not in s.G: g = s.G[k] = s.L.group(); s.T.follow(s.t0 - .04, g, k, 1, s.t1 - s.t0 + .06)
        return s.G[k]
    def off(s, k): return (1 - k) * s.dx / 2                                    # a mitad del lugar cada capa esta en su sitio
    def ink(s, k, **q): return s.k.sub(gr=s.grupo(k), **q)
    def al(s, v): return veladura(s.sh, v)
    def luz(s, q, x, y, rx, ry, c, v=.42, gr=None): return q.glow(x, y, rx, ry, c, ch=s.al(v), **({'gr': gr} if gr else {}))
    def vent(s, k): w = 420 + abs(1 - k) * s.dx / 2 + 6; return (-w, -196, w, 196)
    def capa(s, nom, k=None, gr=None, lz=None, mov=(0, 0), e=None, de=None, **q):
        k = s.par[nom] if k is None else k; i = s.k.sub(gr=[s.grupo(k)] + (gr if isinstance(gr, list) else [gr] if gr else [])); x, y = s.off(k) + mov[0], s.dy + mov[1]; e = e or s.e; q.setdefault('amin', .5); n = estampa(i, de or s.nom, nom, x, y, e, lz=lz or s.lz, vent=s.vent(k), **q); s.k.z = i.z; s.n += n + s.filo(i, de or s.nom, nom, x, y, e, k, q.get('sel')); return n
    def filo(s, i, nom, capa, x, y, e, k, sel=None):
        """la imagen de referencia es mas angosta que la pantalla: cada capa se prolonga por los lados con el color de su borde."""
        B = malla_(nom)['cielo'][0][..., 0]; t, c, l = malla_(nom)[capa]; n = 0
        if sel is not None: return 0
        for sg, b in ((-1, float(B.min())), (1, float(B.max()))):
            w = 417 - (abs(b) * e - s.off(k))
            if w <= 0: continue
            if k < .88:                                                        # capas cercanas: una masa de hojas oscuras en vez de franjas
                if any(abs(p[0] - b) < .7 for q in t for p in q): xb = b * e + x; D = sorted(tuple(map(float, u)) for u in c if max(u) < .09) or [(.03, .025, .03)]; o = D[len(D) // 3]; i.box(min(xb + sg * 8, xb + sg * (w + 30)), -200, max(xb + sg * 8, xb + sg * (w + 30)), 200, o); [copa(i, xb + sg * s.rnd.uniform(-2, 14), v, s.rnd.uniform(26, 38), s.rnd, sc(o, s.rnd.uniform(.8, 1.5)), sc(o, 2.2), n=7, sg=-sg) for v in range(-190, 200, 38)]; n += 1
                continue
            for q, col, li in zip(t, c, l):
                E = [p for p in q if abs(p[0] - b) < .7]
                if len(E) != 2: continue
                y0, y1 = sorted(float(p[1]) * e + y for p in E); xb = b * e + x; a = None; col = (.030, .024, .034) if int(li) else col            # las luces no se prolongan: quedarian barritas sueltas en la orilla
                if y1 > -200 and y0 < 200 and y1 - y0 > .4: i.box(min(xb, xb + sg * (w + 2)), y0 - .3, max(xb, xb + sg * (w + 2)), y1 + .3, tuple(map(float, col)), **({'ch': a} if a else {})); n += 1
        return n
    def pt(s, capa, X, Y): a, b = px(s.nom, X, Y); return a * s.e + s.off(s.par[capa]), b * s.e + s.dy
    def halos(s, nom, r=3.2, v=.34, cl=(2,), rmax=46, amin=3.0, lum=.72, ry=.85, cal=CAL, gr=None):
        k = s.par[nom]; q = s.ink(k); V = s.vent(k)
        for x, y, a, l in focos(s.nom, nom, cl, lum, amin=amin):
            x = x * s.e + s.off(k); y = y * s.e + s.dy
            if V[0] - 20 < x < V[2] + 20 and -200 < y < 200: R = min(rmax, r * math.sqrt(a) * s.e + 7); s.luz(q, x, y, R, R * ry, {1: ROJ, 2: cal, 3: BLA}[l], v, gr)
        s.k.z = max(s.k.z, q.z)
    def pulsa(s, bars, r=1.5, c=1.15, b=1.12, fo=.34, extra=()):
        m = s.sh.macro([('pulse', ch, v, .04, fo) for ch, v in ((s.lz.r, r), (s.lz.c, c), (s.lz.b, b)) if v] + list(extra)); [s.sh.fire(tq(bar, q) + .01, m) for bar, Q in bars for q in Q if s.t0 < tq(bar, q) < s.t1]; return m
# ---------------------------------------------------------------- piezas del juego (en coordenadas del nivel)
def faceta(k, x0, y0, x1, y1, c, rnd, n=3, m=2, d=.22, ch=None):
    """pared en facetas: cuadricula un poco torcida, cada celda en dos triangulos de tono parecido."""
    k.z += 1; P = [[(x0 + (x1 - x0) * i / n + (rnd.uniform(-.28, .28) * (x1 - x0) / n if 0 < i < n else 0), y0 + (y1 - y0) * j / m + (rnd.uniform(-.28, .28) * (y1 - y0) / m if 0 < j < m else 0)) for i in range(n + 1)] for j in range(m + 1)]
    for j in range(m):
        for i in range(n):
            a, b, e, g = P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]; u = rnd.uniform(1 - d, 1 + d)
            for q in (((a, b, e), (e, g, a)) if rnd.random() < .5 else ((b, e, g), (g, a, b))): k._tri(*q, sc(c, u * rnd.uniform(1 - d * .6, 1 + d * .6)), k._kw({} if ch is None else {'ch': ch}), (1, 1, 1))
def galones(k, x, y, h, n, c, ch, w=.62, sep=.92):
    """>> de letrero: cada galon son dos paralelogramos."""
    k.z += 1
    for i in range(n):
        a = x + (i - (n - 1) / 2) * h * sep - h * .32; u = h * .40
        for s_ in (1, -1): k.quad((a, y + s_ * h / 2), (a + u, y + s_ * h / 2), (a + u + h * w * .72, y), (a + h * w * .72, y), c, ch=ch[i % len(ch)] if isinstance(ch, list) else ch)
def reflejo(sh, k, x, w, c, v=.30, y=YB, h=30, blanco=False):
    """luz que se estira en el asfalto mojado."""
    k.z += 1; k.glow(x, y - h * .62, w * 1.5, h, c, ch=veladura(sh, v)); k.quad((x - w * .34, y), (x + w * .34, y), (x + w * .5, y - h * .95), (x - w * .5, y - h * .95), mix(c, (1, .8, .8), .35), ch=veladura(sh, v * .7))
def plataforma(sh, k, x0, x1, rnd, tipo, lz, corre):
    """bloque de muro sobre la calle: cuerpo negro en facetas, losa con filo de neon, luz vertical en la esquina y su reflejo en el asfalto."""
    w = x1 - x0; cu, lo = (.034, .029, .041), (.088, .074, .098); ve = lambda v: veladura(sh, v)
    k.z += 1; k.quad((x0 - 5, YB), (x1 + 5, YB), (x1 - 4, YB - 46), (x0 + 4, YB - 46), (.012, .010, .016), ch=ve(.58)); k.quad((x0 - 9, YB + 2), (x1 + 9, YB + 2), (x1 + 3, YB - 9), (x0 - 3, YB - 9), (.006, .005, .009), ch=ve(.76))
    if tipo == 'mesa':                                                      # losa sobre dos pilares: se ve la calle por debajo
        p = min(34, w * .26); [faceta(k, a, YB, a + p, YT - 14, cu, rnd, 1, 2) for a in (x0 + 7, x1 - 7 - p)]; faceta(k, x0 + 7 + p, YT - 30, x1 - 7 - p, YT - 14, sc(cu, .8), rnd, max(2, int(w / 60)), 1)
    else:
        faceta(k, x0 + 3, YB, x1 - 3, YT - 9, cu, rnd, max(2, int(w / 38)), 3); k.z += 1; ju = (.072, .060, .080)
        for j, y in enumerate((YT - 28, YT - 49, YT - 70)):                       # juntas de ladrillo
            k.quad((x0 + 4, y), (x1 - 4, y), (x1 - 4, y + .9), (x0 + 4, y + .9), ju)
            for a in np.arange(x0 + 14 + 17 * (j % 2), x1 - 10, 35): k.quad((a, y), (a + .9, y), (a + .9, y + 20.4), (a, y + 20.4), ju)
    faceta(k, x0, YT - 10, x1, YT - 1, lo, rnd, max(2, int(w / 30)), 1, d=.16); k.z += 1; k.glow((x0 + x1) / 2, YT + 1, w * .56, 13, FIL, ch=ve(.20)); a = rnd.uniform(.50, .66)
    for u, v, c, ch in ((0, a, FIL, lz.r), (a, 1, FIB, lz.b)): k.quad((x0 - 1 + (w + 2) * u, YT - 1.6), (x0 - 1 + (w + 2) * v, YT - 1.6), (x0 - 1 + (w + 2) * v, YT + .9), (x0 - 1 + (w + 2) * u, YT + .9), c, ch=ch)
    xb = x0 + 6.5; k.glow(xb, YT - 34, 17, 44, FIL, ch=ve(.30)); k.quad((xb - 1.9, YT - 60), (xb + 1.9, YT - 60), (xb + 1.9, YT - 12), (xb - 1.9, YT - 12), FIL, ch=lz.r); reflejo(sh, k, xb + 2, 9, FIL, .42)
    if tipo == 'signo': k.z += 1; X = (x0 + x1) / 2 + 6; k.quad((X - 40, YT - 57), (X + 40, YT - 57), (X + 40, YT - 24), (X - 40, YT - 24), (.016, .012, .019)); galones(k, X, YT - 40.5, 22, 3, FIL, corre); k.glow(X, YT - 40, 48, 26, FIL, ch=ve(.12)); reflejo(sh, k, X, 24, FIL, .20)
    reflejo(sh, k, x1 - 16, 8, FIB, .20)
def pincho(sh, k, x, lz, h=27, rojo=False):
    """pincho de linea, como en los GIF: triangulo hueco con brillo suave."""
    c, ch = (FIL, lz.r) if rojo else (FIB, lz.b); w = h * .56; k.z += 1; k.glow(x, YT + h * .40, h * .85, h * .75, c, ch=veladura(sh, .20)); k.tri((x - w, YT), (x, YT + h), (x + w, YT), c, ch=ch); k.z += 1; k.tri((x - w + 4.3, YT + 2.4), (x, YT + h - 5.4), (x + w - 4.3, YT + 2.4), (.024, .019, .029))
def sierra(sh, k, x, y, lz, t0, t1, R=23):
    """estrella roja de ocho puntas que gira sin parar."""
    L, T = sh.L, sh.T; g, c = L.group(), L.group(); k.z += 1; k.glow(x, y, R * 1.9, R * 1.9, FIL, ch=veladura(sh, .20)); q = k.sub(gr=g); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=k.gr + [g, c]); o['135'] = '1'; P = lambda r, a: (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))
    for r, ri, col, ch in ((R, R * .62, FIL, lz.r), (R - 5.2, R * .50, (.062, .034, .050), None)):
        q.z += 1; q.disc(x, y, ri * 1.02, col, **({'ch': ch} if ch else {}))
        for i in range(8): q._tri(P(ri, 45 * i - 22.5), P(r, 45 * i), P(ri, 45 * i + 22.5), col if ch else sc(col, (.8, 1.35)[i % 2]), q._kw({'ch': ch} if ch else {}), (0, 0, 1))
    q.disc(x, y, R * .36, FIL, ch=lz.r); q.disc(x, y, R * .27, (.020, .015, .024)); q.quad(P(R * .13, 45), P(R * .13, 135), P(R * .13, 225), P(R * .13, 315), (.30, .09, .14)); k.z = q.z + 1; T.rot(t0, g, c, 300 * (t1 - t0), t1 - t0)
def lados(a, b, n):
    """angulos de una elipse para que n cuerdas se separen todas lo mismo de la curva: el paso va con la raiz de la velocidad."""
    m = 720; W = [0.]
    for i in range(m): u = 2 * math.pi * (i + .5) / m; W.append(W[-1] + math.hypot(a * math.sin(u), b * math.cos(u)) ** -.5)
    R, j = [], 0
    for i in range(n + 1):
        w = W[-1] * i / n
        while j < m - 1 and W[j + 1] < w: j += 1
        R.append(2 * math.pi * (j + (w - W[j]) / (W[j + 1] - W[j])) / m)
    return R
def anillo(sh, x, y, t, lz, rnd, ta, rx=19, ry=52, blanco=False):
    """portal: aro al rojo blanco delante, llanta oscura detras y pedacitos flotando. El cubo pasa por en medio: media pieza va detras de el y media delante."""
    L, T = sh.L, sh.T; g, fr, on, ra, ce = (L.group() for _ in range(5)); ve = lambda v: veladura(sh, v); ch = L.channel(red(1)); T.toggle(.05, g, False); T.toggle(ta, g, True); T.toggle(t - .024 if blanco else t + .60, g, False); la = Lay(L, (x, y), [g], zl=1, ch=lz.n); A = Ink(la, 700); B = Ink(la.sub(zl=5), 100); o = la.put(GLOWS, 0, 0, .05, .05, (0, 0, 0), gr=[fr, on, ra, ce]); o['135'] = '1'; N = 22; E = lambda a, b, u, dx=0: (dx + a * math.cos(u), b * math.sin(u))
    NE = (.62, .60, .72) if blanco else FIL; T3 = ((-1.5, 4.2, (.52, .50, .62), 0), (-2.2, 2.2, (.86, .85, .94), 1), (-1.3, 1.1, (1, 1, 1), 2)) if blanco else ((-1.5, 4.2, (.98, .10, .22), 0), (-2.2, 2.2, (1, .42, .50), 1), (-1.3, 1.1, (1, .93, .93), 2)); P2 = ((.95, .94, 1), (.40, .38, .48)) if blanco else ((1, .16, .28), (.42, .05, .12))
    A.glow(0, 0, rx * 2.9, ry * 1.75, NE, ch=ve(.30)); A.disc(15, 0, rx + 3, (.020, .016, .024), ry=ry + 3); [A.disc(d, 0, rx - 1, (.013 + .004 * i, .010, .016), ry=ry - 1) for i, d in enumerate((11, 5))]; A.disc(0, 0, rx - 1, (.050, .046, .062) if blanco else (.060, .012, .024), ry=ry - 1, ch=ve(.76)); A.glow(-2, 0, rx * .9, ry * .8, NE, ch=ve(.30))
    for i in range(N):                                                         # llanta: tacos por fuera, y el aro en tres tonos
        u, v = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N; m = (u + v) / 2; q = B if math.cos(m) > 0 else A
        if math.cos(m) > -.25:
            q.z = max(q.z, 100 if q is B else 0); p = [E(rx + 1, ry + 1, u, 3), E(rx + 1, ry + 1, v, 3), E(rx + 3, ry + 3, v, 17), E(rx + 3, ry + 3, u, 17)]; q.quad(*p, (.050, .040, .054) if i % 2 else (.098, .080, .104)); a, b = u + .05, v - .05; q.quad(E(rx + 3, ry + 3, a, 16), E(rx + 3, ry + 3, b, 16), E(rx + 8, ry + 8, b, 15), E(rx + 8, ry + 8, a, 15), (.075, .060, .080)) if i % 2 else None
    V = lados(rx, ry, 34)
    for r0, r1, c, z in T3:
        for u, v in zip(V, V[1:]): v += (v - u) * .04; q = B if math.cos((u + v) / 2) > 0 else A; q.z = (400 if q is B else 760) + z; q.quad(E(rx + r0, ry + r0 * 1.5, u), E(rx + r0, ry + r0 * 1.5, v), E(rx + r1, ry + r1 * 1.5, v), E(rx + r1, ry + r1 * 1.5, u), c, ch=ch)
    B.z = 410; [B.disc(*E(rx + 5, ry + 6, u, 13), 2.6, P2[0] if blanco else (1, .34, .44), ch=ch) for u in (1.05, .30, -.42, -1.1)]; q = A.sub(gr=fr, z=770)
    for i in range(15): a = rnd.uniform(.35, 1.65) * math.pi if i < 11 else rnd.uniform(-.4, .4) * math.pi; d = rnd.uniform(1.22, 1.95); s_ = rnd.uniform(1.5, 4.0) * (1.25 - .3 * d); X, Y = rx * 1.2 * d * math.cos(a), ry * (.82 + .22 * d) * math.sin(a); q.rect(X, Y, 2 * s_, 2 * s_, mix(*P2, rnd.random()), rot=rnd.choice((0, 0, 14, 30)), ch=ch)
    # se acerca: los pedacitos giran despacio; al cruzar: estallan, sale una onda y barridos de luz
    T.rot(ta, fr, ce, 70, t - ta + .5); T.color(t - .20, ch, red(1.5), .20); T.scale(t, fr, ce, 2.5, 2.5, .50, 3, 2.4); T.alpha(t + .08, g, 0, .22); q = Ink(la.sub(zl=5), 500).sub(gr=on); q.z += 1
    q._c(q.la.put(3636, 0, 0, rx / 25, ry / 25, None, **q._kw(dict(ch=ve(.58)))), (.94, .93, 1) if blanco else (1, .62, .68))
    T.toggle(.05, on, False); T.toggle(t, on, True); T.scale(t, on, ce, 4.6, 3.8, .46, 3, 2.2); q = Ink(la.sub(zl=5), 520).sub(gr=ra); T.toggle(.05, ra, False); T.toggle(t - .02, ra, True); T.scale(max(.06, t - .5), ra, ce, .22, 1, 0)
    for i in range(9): Y = rnd.uniform(-.92, .92) * ry; w = rnd.uniform(.4, 1) * 250 * (1.15 - abs(Y) / ry * .6); h = rnd.uniform(.7, 2.2); X = rnd.uniform(-40, 60); q.z += 1; q.quad((X - w, Y), (X, Y - h), (X + w, Y), (X, Y + h), (1, .90, .90) if blanco or not i % 3 else (1, .30, .40), ch=ve(.58 if i % 3 else .42))
    T.scale(t - .02, ra, ce, 4.6, 1, .16, 3, 2); return ch
class LuzJuego(Noche):
    def __init__(s, L): super().__init__(L); s.n = L.channel(red(1))
def frente(s, rnd, tonos=((.020, .017, .022), (.15, .085, .055)), n=9):
    """matas y piedras en primer plano: pasan mas rapido que el suelo, muy oscuras, siempre por debajo de las plataformas."""
    k0 = -.38; g = s.L.group(); s.T.follow(s.t0 - .04, g, k0, 1, s.t1 - s.t0 + .06); la = Lay(s.L, (s.la.bx, s.la.by), [s.g, g], zl=5, ch=s.la.ch); k = Ink(la, -400); W = s.dx * (1 - k0) + 860; x = -440
    while x < W - 400:
        w = rnd.uniform(42, 74); y = -204 + rnd.uniform(-6, 10)
        for j in range(rnd.choice((3, 4))): copa(k, x + (j - 1.4) * w * .52 + rnd.uniform(-6, 6), y + rnd.uniform(0, 16), w * rnd.uniform(.40, .62), rnd, sc(tonos[0], rnd.uniform(.7, 1.3)), tonos[1], n=6, alto=.80)
        x += w * rnd.uniform(1.9, 3.6)
def lluvia(s, rnd, n=16, v=.20, per=.52, cs=3):
    """lluvia fina: tandas de rayitas que caen sin parar."""
    L, T, sh = s.L, s.T, s.sh; dx, dy = -58, -430
    for c in range(cs):
        g = L.group(); q = s.ink(1.0).sub(gr=g); q.la = q.la.sub(zl=-1); q.z = 40 + c
        for _ in range(n): x, y = rnd.uniform(-430, 480), rnd.uniform(-20, 420); l = rnd.uniform(16, 36) * (1 - .22 * c); q.line(x, y, x + dx / dy * -l * -1, y - l, .75 - .12 * c, (.62, .56, .66), ch=s.al(v), step=0)
        sh.loop(s.t0 + .01 + per * c / cs, s.t1, lambda m: (sh.spawned(m, 901, k51=g, k28=dx, k29=dy, k10=per - .02), sh.spawned(m, 901, dly=round(per - .01, 3), k51=g, k28=-dx, k29=-dy, k10=0)), per)
def engrane(s, k, x, y, R, giro, n=10, c=(.052, .043, .058), borde=(.17, .09, .12), gr=None):
    """engrane que gira: cuerpo oscuro con el canto iluminado."""
    L, T = s.L, s.T; g, ce = L.group(), L.group(); q = s.ink(k).sub(gr=[g] + ([gr] if gr else [])); o = s.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=[s.grupo(k), g, ce]); o['135'] = '1'; P = lambda r, a: (x + r * math.cos(a), y + r * math.sin(a))
    for d, col in ((1.6, borde), (0, c)):
        q.z += 1; [q.quad(P(R * .74, a - .23), P(R * .74, a + .23), P(R + d, a + .13 + d * .003), P(R + d, a - .13 - d * .003), col) for a in (2 * math.pi * i / n for i in range(n))]; q.disc(x, y, R * .80 + d, col)
    q.disc(x, y, R * .44, sc(borde, .8)); q.disc(x, y, R * .40, (.018, .014, .022)); q.z += 1; [q.quad(P(R * .46, a - .13), P(R * .46, a + .13), P(R * .46, a + math.pi - .13), P(R * .46, a + math.pi + .13), c) for a in (0, math.pi / 3, 2 * math.pi / 3)]; q.disc(x, y, R * .15, sc(borde, 1.2)); s.k.z = max(s.k.z, q.z); T.rot(s.t0, g, ce, giro, s.t1 - s.t0)
def bruma(s, P_, c, k=.86, op=.42, d=34):
    """bancos de niebla a ras de suelo que se deslizan."""
    ch = veladura(s.sh, op)
    for i, (x, y, rx, ry) in enumerate(P_): g = s.L.group(); q = s.ink(k); q.sub(gr=g).glow(x + s.off(k), y, rx, ry, c, ch=ch); s.T.move(s.t0, g, d if i % 2 else -d, 0, s.t1 - s.t0); s.k.z = max(s.k.z, q.z + 1)
def hojarasca(s, P_, c=(.30, .19, .10), k=.72):
    """hojas sueltas que caen girando. P_: [(x, y, dx, dy, giro)]."""
    L, T = s.L, s.T; d = s.t1 - s.t0
    for x, y, dx, dy, a in P_: g, ce = L.group(), L.group(); q = s.ink(k).sub(gr=g); X = x + s.off(k); o = s.la.put(GLOWS, X, y, .05, .05, (0, 0, 0), gr=[s.grupo(k), g, ce]); o['135'] = '1'; q.quad((X - 3.4, y), (X, y + 1.9), (X + 3.4, y), (X, y - 1.9), c); q.z += 1; q.tri((X - 3.4, y), (X, y + 1.9), (X + 3.4, y), sc(c, 1.8)); T.move(s.t0, g, dx, dy, d); T.rot(s.t0, g, ce, a, d); s.k.z = max(s.k.z, q.z)
def letrero(s, k, x, y, w, h, corre=None, t=None, inc=.0):
    """cartel negro con marco y >> rojos; se enciende con un golpe de la cancion."""
    q = s.ink(k); x += s.off(k); q.z += 1; I = lambda u, v: (x + u, y + v + u * inc); q.quad(I(-w - 2, -h - 2), I(w + 2, -h - 2), I(w + 2, h + 2), I(-w - 2, h + 2), (.125, .040, .060)); q.quad(I(-w, -h), I(w, -h), I(w, h), I(-w, h), (.030, .018, .026)); s.k.z = q.z + 1; g = None
    if t: g = s.L.group(); s.T.toggle(.05, g, False); s.T.toggle(t, g, True)
    u = q.sub(gr=g) if g else q; u.z += 1; u.glow(x, y, w * 1.35, h * 1.7, FIL, ch=s.al(.30)); galones(u, x, y, h * 1.15, 2, FIL, s.lz.r); s.k.z = max(s.k.z, u.z) + 1
def reflector(s, k, x, y, ang, giro, largo=330, w=58, per=.95):
    """foco que barre el cielo o la calle: va y viene."""
    L, T = s.L, s.T; g, ce = L.group(), L.group(); X = x + s.off(k); q = s.ink(k).sub(gr=g); o = s.la.put(GLOWS, X, y, .05, .05, (0, 0, 0), gr=[s.grupo(k), g, ce]); o['135'] = '1'; a = math.radians(ang); d = (math.cos(a), math.sin(a)); n = (-d[1], d[0]); ch = s.al(.12); q.z += 1
    for i in range(6): u = (i + 1.8) / 6.8; W = w * u * (1 - .09 * (i % 2)); L_ = largo * u; q._tri((X + d[0] * L_ + n[0] * W, y + d[1] * L_ + n[1] * W), (X, y), (X + d[0] * L_ - n[0] * W, y + d[1] * L_ - n[1] * W), (.80, .77, .90), q._kw({'ch': ch}))
    s.k.z = max(s.k.z, q.z); p = s.ink(k); p.z += 1; s.luz(p, X, y, 26, 22, (.90, .88, .98), .42); p.z += 1; p.disc(X, y, 3.2, (1, .98, .95), ch=s.lz.b); s.k.z = p.z; t, sg = s.t0, 1
    while t < s.t1 - .05: d_ = min(per, s.t1 - t); T.rot(t, g, ce, sg * giro, per, 13); t += per; sg = -sg
def coche_pasa(s, nom, t, x0, x1, y, e, dur):
    """un coche de la carrera cruza la calle mojada hacia la salida: llantas girando, faros y estela roja."""
    L, T, sh = s.L, s.T, s.sh; J = json.load(open(HERE + '/malla/derrape.json'))['ruedas'][nom]; g = L.group(); T.toggle(.05, g, False); T.toggle(t, g, True); la = Lay(L, (s.la.bx, s.la.by), [s.g, s.grupo(1.0), g], zl=5, ch=s.la.ch); k = Ink(la, -900); C = type('C', (), dict(lz=s.lz, n=0))(); yp = y + min(-(c[1] - c[2]) for c in J) * -e; yb = y + (J[0][1] - J[0][2]) * e
    q = k.sub(); w = 122 * e * (1.35 if nom == 'rojo' else 1); q.quad((-w, yb + 1), (w, yb + 1), (w * 1.02, yb - 34), (-w * 1.02, yb - 34), (.030, .025, .034), ch=s.al(.42)); q.z += 1; q.poly([(-w, yb - 1), (-w * .8, yb + 3), (w * .8, yb + 3), (w, yb - 1), (w * .7, yb - 5), (-w * .7, yb - 5)], (.010, .008, .012)); estampa(q, 'r2', nom, 0, y, e, clases={1: s.lz.r, 4: s.lz.b, 5: s.lz.b}, orden=True, amin=.35); k.z = q.z
    for cx, cy, R in J:
        r_, ce = L.group(), L.group(); X, Y, R = cx * e, y + cy * e, R * e; q = k.sub(gr=r_); q.z += 1; o = la.put(GLOWS, X, Y, .05, .05, (0, 0, 0), gr=[ce, r_]); o['135'] = '1'
        for i in range(5): a = 2 * math.pi * i / 5; u = lambda r, w_: (X + r * math.cos(a) - w_ * math.sin(a), Y + r * math.sin(a) + w_ * math.cos(a)); q.quad(u(R * .16, -R * .10), u(R * .92, -R * .13), u(R * .92, R * .13), u(R * .16, R * .10), (.34, .315, .35))
        k.z = q.z + 1; T.rot(t, r_, ce, 1500, dur)
    M = malla_('r2')[nom]; q = k.sub(); q.z += 1; xt = float(M[0][M[2] == 1].reshape(-1, 2)[:, 0].mean()) * e; yt = y + 7 * e; X_ = M[0][M[2] == 5].reshape(-1, 2); xf, yf = float(X_[:, 0].max()) * e, y + float(X_[:, 1].mean()) * e; s.luz(q, xt, yt, 26 * e + 6, 15, ROJ, .42); s.luz(q, xt - 8, yb - 14, 12, 26, ROJ, .30)
    for a, h, ln, v in ((0, 2.6, 120, .42), (1, 1.3, 210, .58)): q.quad((xt, yt + a - h), (xt, yt + a + h), (xt - ln, yt + a + h * .2), (xt - ln, yt + a - h * .2), (1, .16, .26), ch=s.al(v))
    s.luz(q, xf - 4, yf, 28, 15, BLA, .42); [q.quad((xf - 4, yf), (xf + ln * .62, yf - h), (xf + ln, yf - h * .55), (xf + ln * .55, yf + h * .3), (.92, .87, .88), ch=s.al(v)) for ln, h, v in ((120, 13, .20), (250, 24, .12))]; T.move(max(.06, t - .4), g, x0, 0, 0); T.move(t, g, x1 - x0, 0, dur)
def fugaz(s, t, x, y, dx, dy, dur=.42):
    """estrella fugaz."""
    L, T = s.L, s.T; g = L.group(); q = s.ink(.985).sub(gr=g); x += s.off(.985); T.toggle(.05, g, False); T.toggle(t, g, True); T.toggle(t + dur, g, False); d = math.hypot(dx, dy); u = (dx / d, dy / d); n = (-u[1], u[0]); q.z += 1; q._tri((x + n[0] * 1.3, y + n[1] * 1.3), (x - u[0] * 46, y - u[1] * 46), (x - n[0] * 1.3, y - n[1] * 1.3), (.96, .94, 1), q._kw({'ch': s.al(.76)})); q.disc(x, y, 1.7, (1, 1, 1)); s.k.z = max(s.k.z, q.z); T.move(t, g, dx, dy, dur, 3, 1.6)
# ---------------------------------------------------------------- los cuatro lugares
def l_juego(sh, t0, t1):
    """compas 44: el portico con los tres letreros, bajo la lluvia."""
    s = Lugar(sh, 'juego', t0, t1, dict(cielo=.985, lejos=.965, port=.94, piso=.90, plat=.90, borde=.88, arbol=.80, frente=.80), e=1.04, dy=-12); s.capa('cielo', mov=(0, -14)); s.capa('lejos'); s.halos('lejos', v=.26, amin=4); s.capa('port'); s.halos('port', v=.34); s.capa('piso'); W = lambda Q, c, l: (lambda x: (x > px('juego', 284, 0)[0] * s.e + s.off(.9)) & (x < px('juego', 1126, 0)[0] * s.e + s.off(.9)))(Q.mean(1)[:, 0]); s.capa('plat', sel=W); s.capa('borde'); s.capa('arbol'); hojarasca(s, [(-300, 120, 120, -150, 620), (-210, 150, 90, -170, -540)]); lluvia(s, s.rnd); frente(s, s.rnd); s.pulsa([(44, (1, 4, 8, 11, 14))]); return s
def l_cara(sh, t0, t1):
    """compas 45: el muro con la carita (parpadea con la cancion), el puente y la luna."""
    s = Lugar(sh, 'cara', t0, t1, dict(cielo=.985, lejos=.97, puente=.945, piso=.90, edif=.925, lado=.925, arbol=.80), e=.97, dy=34); s.capa('cielo', mov=(0, -46)); s.capa('lejos'); s.halos('lejos', v=.20, amin=4); s.capa('puente'); s.halos('puente', v=.30); s.capa('piso'); s.capa('edif'); s.halos('edif', v=.30); letrero(s, .93, 176, 60, 34, 17, t=tq(45, 4), inc=.10); s.capa('lado'); s.halos('lado', v=.42); g = s.L.group(); q = s.ink(.925).sub(gr=g); s.T.toggle(.05, g, False)
    for x0, y0, x1, y1 in ((101, 135, 117, 151), (125, 139, 141, 155)): A, B = [s.pt('lado', (x - 3) * 3, (y - 4) * 3) for x, y in ((x0, y0), (x1, y1))]; q.z += 1; q.box(A[0], B[1], B[0], A[1], (.030, .024, .034)); q.z += 1; m = (A[1] + B[1]) / 2; q.box(A[0] + 1, m - 1.6, B[0] - 1, m + 1.6, (.62, .52, .56))
    s.k.z = max(s.k.z, q.z); [(s.T.toggle(tq(45, a), g, True), s.T.toggle(tq(45, a) + .11, g, False)) for a in (2, 8, 11)]
    s.capa('arbol', mov=(0, -10)); q = s.ink(.80); [copa(q, x + s.off(.80) + s.rnd.uniform(-7, 7), y + s.rnd.uniform(-7, 7), s.rnd.uniform(10, 17), s.rnd, sc((.085, .052, .034), s.rnd.uniform(.5, 1.5)), (.80, .46, .17), n=6, sg=-1) for x, y in ((-300, 172), (-280, 152), (-262, 178), (-250, 158), (-232, 174), (-226, 150), (-208, 166), (-196, 182), (-186, 154), (-168, 172), (-156, 184), (-272, 134), (-246, 136), (-140, 176))]; s.k.z = q.z; hojarasca(s, [(-280, 110, 150, -160, 560), (-170, 140, 110, -190, -600), (-60, 160, 90, -150, 480)], c=(.42, .24, .09)); frente(s, s.rnd); s.pulsa([(45, (2, 4, 8, 11, 14))]); return s
def l_torre(sh, t0, t1):
    """compas 46: la torre roja, el letrero y los engranes entre la niebla."""
    s = Lugar(sh, 'torre', t0, t1, dict(cielo=.985, bosque=.965, torre=.955, cartel=.94, base=.90, der=.80, izq=.70, piso=.90)); s.capa('cielo'); s.capa('bosque', mov=(0, 16)); s.capa('torre', mov=(0, 8)); engrane(s, .955, -34, -58, 50, 200); s.capa('cartel', mov=(0, 14)); q = s.ink(.90); q.z += 1; q.box(-520, -120, 560, -84, (.040, .030, .042)); q.z += 1; q.box(-520, -85.6, 560, -84, (.52, .10, .17), ch=s.lz.r); s.k.z = q.z + 1; s.capa('piso', de='corona', mov=(0, 44)); bruma(s, [(-250, -92, 190, 30), (30, -84, 230, 34), (300, -94, 200, 28)], (.30, .12, .19), op=.30); engrane(s, .92, 322, -62, 42, -240, n=9); s.capa('der'); s.capa('izq', mov=(0, 16)); s.dy += 16; s.halos('izq', cl=(1,), lum=.6, v=.30, r=2.4, amin=6); s.dy -= 16; frente(s, s.rnd, tonos=((.020, .015, .022), (.16, .040, .062))); s.pulsa([(46, (4, 6, 8, 11, 14))]); return s
def l_corona(sh, t0, t1):
    """compas 47: la entrada de la carrera, con los reflectores barriendo y los dos coches que ya van a la salida."""
    s = Lugar(sh, 'corona', t0, t1, dict(cielo=.985, lejos=.97, casas=.955, port=.94, piso=.90, der=.88, izq=.90, arbol=.80), e=.95); s.capa('cielo', mov=(0, -26)); fugaz(s, tq(47, 4), -150, 150, 190, -62); s.capa('lejos', mov=(0, 30)); s.capa('casas', mov=(0, 20)); reflector(s, .955, -136, 74, -62, 26); s.capa('port'); reflector(s, .94, 240, 46, -112, -30, per=.80); s.capa('piso', mov=(0, 44)); q = s.ink(.90); q.z += 1; q.box(-520, -240, 560, -165.5, (.014, .012, .018)); s.k.z = q.z; s.capa('der', mov=(0, 30)); s.dy += 30; s.halos('der', v=.34); s.dy -= 30; s.capa('izq', mov=(0, 44)); bruma(s, [(-260, -96, 180, 26), (60, -90, 240, 30), (330, -98, 170, 26)], (.24, .20, .27), op=.30); s.capa('arbol'); frente(s, s.rnd); coche_pasa(s, 'negro', tq(47, 7), -560, 640, -118, .62, .74); coche_pasa(s, 'rojo', tq(47, 9), -620, 700, -122, .52, .72); s.pulsa([(47, (4, 6, 8, 13))]); return s
def juego(sh):
    """plataformas, pinchos, sierras y anillos."""
    L, T = sh.L, sh.T; rnd = random.Random(44); lz = LuzJuego(L); g = L.group(); T.toggle(.05, g, False); T.toggle(T0, g, True); T.toggle(TF, g, False); k = Ink(Lay(L, (0, 0), [g], zl=1, ch=lz.n), -200); corre = [L.channel(red(.32)) for _ in range(3)]
    for (a, b), t in zip(PLAT, ('muro', 'signo', 'mesa', 'muro', 'mesa', 'signo', 'muro')): plataforma(sh, k, a, b, rnd, t, lz, corre)
    for i, x in enumerate(PINCHOS): pincho(sh, k, x, lz, rojo=i % 2 == 1)
    for x, y in SIERRAS: sierra(sh, k, x, y, lz, max(T0, L.t(x - 560)), L.t(x + 420))
    C = cortes(L); [anillo(sh, L.x(t), y, t, lz, rnd, max(82.0, a), blanco=t == TF) for t, y, a in ((T0, 877, 82.0), (C[1], 877, T0), (C[2], 877, T0 + .1), (C[3], 877, C[1] + .1), (TF, 903, C[2] + .1))]
    m = sh.macro([('pulse', lz.r, 1.7, .04, .34), ('pulse', lz.b, 1.3, .04, .34)]); [sh.fire(tq(b, q) + .01, m) for b, Q in ((44, (4, 8, 11, 14)), (45, (0, 2, 4, 8, 11, 14)), (46, (0, 4, 6, 8, 11, 14)), (47, (0, 4, 6, 8, 13))) for q in Q]
    sh.loop(T0, TF, lambda m: [sh.spawned(m, 1006, dly=round(.119 * i, 3), k51=c, k45=.02, k46=.05, k47=.22, k7=int(red(1.6)[0] * 255), k8=0, k9=0) for i, c in enumerate(corre)], round(BEAT, 3))
# ---------------------------------------------------------------- fuera el planeta
PLANETA = {3328, 3329, 3331, 3332, 3333, 3336, 3337, 3422, 6294, 6295, 6296, 6297, 6298, 6299, 6300, 6301, 6302, 6303, 6304, 3717, 3879, 3881} | set(range(3618, 3705))
ORILLAS, BORDES = {6591, 6610, 6523}, {6405, 6428, 6430, 6433, 6525, 6528, 6530, 6532}      # luces azules de los lados de la pantalla: pulsos y piezas
def planeta_fuera(sh):
    """al cruzar el primer anillo el planeta desaparece de verdad: una sola orden lo apaga y se quitan todos los triggers que lo seguian moviendo a escondidas."""
    L, T = sh.L, sh.T; xa, xb = L.x(T0 - .005), L.x(TF + .06); TG = lambda o: o['1'] in TRIG or (o['1'].isdigit() and 2904 <= int(o['1']) <= 2925); gi = lambda o, k: int(f(o, k))
    P = [o for o in L.objs + L.new if not TG(o) and PLANETA & set(groups(o))]; ids = {id(o) for o in P}; U, C, M = {}, {}, {}
    for o in L.objs + L.new:
        if TG(o):
            for g in groups(o): M.setdefault(g, []).append(o)
            if o['1'] != '2903': continue
        k = id(o) in ids or o['1'] == '2903'
        if not TG(o): [U.setdefault(g, set()).add(k) for g in groups(o)]
        for q in ('21', '22'):
            if q in o: C.setdefault(gi(o, q), set()).add(k)
    def nada(o, h=0):
        i = o['1']
        if i in ('901', '1346', '2067', '1347', '1007', '1049') or (i == '1006' and o.get('52') == '1'): return U.get(gi(o, 51)) == {True}
        if i == '1006': return C.get(gi(o, 51)) == {True}
        if i == '899': return C.get(gi(o, 23)) == {True} or gi(o, 23) == 435
        if i == '1268' and gi(o, 51) in ORILLAS: return True
        if i == '1268': return h < 6 and gi(o, 51) in M and all(nada(q, h + 1) for q in M[gi(o, 51)])
        return False
    g = L.group(); T.toggle(T0, g, False); B7 = tq(56)
    L.objs[:] = [o for o in L.objs if not (o['1'] == '1049' and o.get('62') != '1' and gi(o, 51) in BORDES and T0 < L.t(f(o, 2)) < B7)]; [T.toggle(T0, q, False) for q in (6405, 6430)]; T.toggle(B7 + .02, 6405, True)      # apagadas durante toda la noche
    for o in P:
        G = groups(o); assert len(G) < 10, o; o['57'] = '.'.join(map(str, G + [g]))
    ini = {gi(o, 209): f(o, 2) for o in L.objs if o['1'] == '2903' and o.get('208') != '1'}; fin, n, m = set(), 0, 0
    for o in L.objs + L.new:
        if not TG(o) or o.get('62') == '1' or o.get('11') == '1': continue
        x = f(o, 2); d = max(f(o, 10), f(o, 45) + f(o, 46) + f(o, 47))
        if o['1'] == '2903' and x >= xa - 400 and gi(o, 209) in ini and (xa <= x < xb if o.get('208') == '1' else xa <= x < xb):
            if o.get('208') == '1' and ini[gi(o, 209)] < xa: o['2'] = num(xa); m += 1
            else: fin.add(id(o)); n += 1
            continue
        if xa <= x < xb and nada(o): fin.add(id(o)); n += 1
        elif L.x(70) < x < xa and L.t(x) + d > T0 + .06 and o['1'] in ('901', '1346', '1347', '2067') and nada(o):
            k = (T0 + .03 - L.t(x)) / d
            if o['1'] == '1347' or '30' not in o:                          # movimientos parejos: se cortan en el anillo sin que cambie nada de lo que se ve
                o['10'] = num(round(d * k, 3)); m += 1
                for q in ('28', '29', '68'):
                    if q in o and o['1'] != '1347': o[q] = num(round(f(o, q) * k, 3))
    L.objs[:] = [o for o in L.objs if id(o) not in fin]; L.new[:] = [o for o in L.new if id(o) not in fin]; print('planeta fuera: objetos', len(P), 'triggers quitados', n, 'cortados', m)
def camara(sh):
    """camara nivelada que respira con el bombo y al final empuja hacia el ultimo anillo. Fuera la despedida del planeta: alejarse, bajar y girar."""
    L, T = sh.L, sh.T; fin, dy = set(), 0
    for o in L.objs:
        t = L.t(f(o, 2)) if o['1'] in ('901', '1913', '2015') else 0
        if o['1'] == '901' and o.get('51') == '21' and 90.20 < t < 91.30: fin.add(id(o)); dy += f(o, 29)
        elif (o['1'] == '1913' and 90.20 < t < 90.30) or (o['1'] == '2015' and 83.70 < t < 91.50): fin.add(id(o))
    L.objs[:] = [o for o in L.objs if id(o) not in fin]; T.move(tq(48) + .10, 21, 0, dy, 0); T.at(2015, T0, k68=0, k10=0); T.zoom(90.26, .97, 1.10, 2, 1.5); print('camara: quitados', len(fin), 'bajada', round(dy, 1))
ORBES = set(range(3783, 3799)) | set(range(3851, 3871)) | set(range(6154, 6159)) | {3879, 3880, 3881, 3882}      # adornos de los orbes viejos, su polvo y el anillo azul de la entrada
CALLE = ('calle_lejos.cielo', 'calle_lejos.ciudad', 'calle_lejos.viaducto', 'calle_lejos.puente', 'calle_lejos.tren', 'calle_casas.avenida', 'calle_casas.callejon', 'calle_suelo.muelle', 'calle_casas.casa_a', 'calle_casas.casa_b', 'calle_casas.casa_c', 'calle_suelo.suelo', 'calle_suelo.marcas', 'calle_suelo.reflejos',
         'calle_vida.arboles', 'calle_vida.faroles', 'calle_vida.trafico', 'calle_vida.mascota', 'calle_vida.peatones', 'calle_vida.lluvia', 'calle_vida.gotas', 'calle_vida.vapor', 'calle_vida.aves', 'calle_vida.papel', 'calle_frente.matas', 'calle_frente.portico', 'calle_frente.metro', 'calle_frente.semaforos', 'calle_juego.juego', 'calle_bucles.todos')
def tintes(sh):
    """fuera los adornos del juego viejo; quedan dos golpes de luz calida: al cruzar el primer anillo y al cruzar el ultimo."""
    L, T = sh.L, sh.T; xa, xb = L.x(T0) - 60, L.x(TF) + 60; n = len(L.objs)
    L.objs[:] = [o for o in L.objs if not (int(f(o, 51)) in ORBES if o['1'] in TRIG else xa < f(o, 2) < xb and ORBES & set(groups(o)))]
    L.objs[:] = [o for o in L.objs if not (o['1'] == '899' and int(f(o, 23)) == 21 and T0 - .02 < L.t(f(o, 2)) < 91.3)]
    for t in (T0, TF): z = t == TF; T.color(t - (.024 if z else .012), 21, (1, .84, .78) if z else (1, .50, .46), 0, .40 if z else .20); T.color(t + (.030 if z else .012), 21, (.60, .16, .13) if z else (.55, .10, .12), .20 if z else .18, 0)
    print('tintes: piezas viejas fuera', n - len(L.objs))
def previa(sh):
    """la calle entera, entre la escena del planeta y la cinematica (calle.py y sus hermanos)."""
    import importlib; from calle import Calle; from calle_juego import quita_viejo
    planeta_fuera(sh); camara(sh); tintes(sh); L = sh.L; quita_viejo(L); C = Calle(sh)
    for q in CALLE: m, fn = q.split('.'); n0 = len(L.new); getattr(importlib.import_module(m), fn)(C); A = L.new[n0:]; print(f'  {q:24} objetos {sum(o["1"] not in TRIG for o in A):5} triggers {sum(o["1"] in TRIG for o in A):4}')
    C.enlaza()
