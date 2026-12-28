"""Arte geometrico de noche: estampa las mallas de triangulos (malla/*.npz, hechas con geo/) y las piezas suaves que las acompanan (halos, conos, lluvia, vapor)."""
from ciudad import *
import numpy as np
_tq0, DESF = tq, [0]
def tq(bar, s=0): return _tq0(bar, s + DESF[0])                                # DESF: corre una toma entera unas semicorcheas (ver cinema.TOMAS)
CAL, ROJ, BLA = (1, .72, .42), (1, .13, .24), (.96, .92, .94)      # luz de farola, neon rojo, luz de luna
NEG, SOM, GRI = (.012, .010, .016), (.030, .024, .040), (.20, .18, .24)
_M = {}
def malla_(n):
    if n not in _M: z = np.load(HERE + '/malla/' + n + '.npz'); _M[n] = {k[:-2]: (z[k[:-2] + '_t'], z[k[:-2] + '_c'], z[k[:-2] + '_l']) for k in z.files if k.endswith('_t')}
    return _M[n]
class Noche:
    """canales de luz de una toma: rojo (neon y pilotos), calido (farolas y ventanas), blanco (luna, focos)."""
    def __init__(s, L): s.r, s.c, s.b = (L.channel(red(1)) for _ in range(3)); s.L = L
    def pulso(s, sh, r=1.5, c=1.2, b=1.2, ho=.04, fo=.30): return sh.macro([('pulse', ch, v, ho, fo) for ch, v in ((s.r, r), (s.c, c), (s.b, b)) if v])
def parte(P, V, n=0):
    """los triangulos grandes del borde se parten hasta que su centro quede cerca de lo que se ve: el juego deja de dibujar una pieza cuyo centro esta lejos de la pantalla."""
    L_ = [math.dist(P[(i + 1) % 3], P[(i + 2) % 3]) for i in range(3)]; s = max(range(3), key=lambda i: L_[i]); A, B, D = P[s], P[(s + 1) % 3], P[(s + 2) % 3]; M = ((B[0] + D[0]) / 2, (B[1] + D[1]) / 2)
    if n > 4 or L_[s] < 90 or (V[0] - 30 < M[0] < V[2] + 30 and V[1] - 30 < M[1] < V[3] + 30): return [P]
    return [r for T in ((A, B, M), (A, M, D)) if max(p[0] for p in T) > V[0] and min(p[0] for p in T) < V[2] and max(p[1] for p in T) > V[1] and min(p[1] for p in T) < V[3] for r in parte(T, V, n + 1)]
def estampa(k, nom, capa, x=0, y=0, e=1.0, lz=None, gr=None, vent=None, flipx=False, gan=1.0, amin=.25, step=1, ch=None, sel=None, tono=None, clases=None, orden=False, flipy=False):
    """dibuja una capa de malla: un objeto por triangulo. vent: (x0,y0,x1,y1) fuera de la cual no se pone nada. ch: canal unico. sel(t,c,l)->mascara. tono(c)->c."""
    t, c, l = malla_(nom)[capa]; f = -e if flipx else e; Q = np.stack([t[..., 0] * f + x, t[..., 1] * (-e if flipy else e) + y], -1); ar = np.abs((Q[:, 1, 0] - Q[:, 0, 0]) * (Q[:, 2, 1] - Q[:, 0, 1]) - (Q[:, 1, 1] - Q[:, 0, 1]) * (Q[:, 2, 0] - Q[:, 0, 0])) / 2; m = ar > amin
    if vent: a, b = Q.min(1), Q.max(1); m &= (b[:, 0] > vent[0]) & (a[:, 0] < vent[2]) & (b[:, 1] > vent[1]) & (a[:, 1] < vent[3])
    if sel is not None: m &= sel(Q, c, l)
    k.z += step; C = {**({} if lz is None else {1: lz.r, 2: lz.c, 3: lz.b}), **(clases or {})}; n = 0
    for P, col, li in ((P, col, li) for q, col, li in zip(Q[m], c[m], l[m]) for P in (parte([tuple(map(float, p)) for p in q], vent) if vent else [[tuple(map(float, p)) for p in q]])):
        L_ = [math.dist(P[(i + 1) % 3], P[(i + 2) % 3]) for i in range(3)]; s = max(range(3), key=lambda i: L_[i]); kw = {}
        cc = ch if ch is not None else C.get(int(li))
        if cc is not None: kw['ch'] = cc
        if gr: kw['gr'] = gr
        if orden: k.z += 1
        col = tuple(min(1, float(v) * gan) for v in col); col = tono(col) if tono else col
        if k._tri(P[(s + 2) % 3], P[s], P[(s + 1) % 3], col, kw, (1, 1, 1)) is not None: n += 1
    return n
def halo(k, x, y, r, c, ch, v=.5, ry=None): k.z += 1; return k._c(k.la.glow(x, y, r, ry or r, None, **k._kw(dict(ch=ch, zo=k.z))), sc(c, v))
# ---------------------------------------------------------------- cámara y luces de las tomas
META = dict(calle=(.455, 836, 470), mujer=(.68, 860, 233), tras=(.64, 836, 707), pista=(.455, 836, 470), pistad=(.455, 836, 470), salida=(.44, 836, 340), cabina=(.44, 835, 358), rueda=(.44, 836, 358), frente=(.455, 836, 470), juego=(.50, 836, 452), cara=(1.6 / 3, 802.5, 468), torre=(1.6 / 3, 807, 438), corona=(1.6 / 3, 807, 462))
def px(nom, x, y): u, cx, cy = META[nom]; return (x - cx) * u, (cy - y) * u          # pixel de la imagen de referencia -> unidades de la malla
def focos(nom, capa, cl=(2,), lum=.72, junta=5.0, amin=3.0):
    """lamparas de una capa: grupos de triangulos muy claros y vecinos -> [(x, y, area, clase)]."""
    t, c, l = malla_(nom)[capa]; Q = t.mean(1); ar = np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])) / 2; I = [i for i in range(len(t)) if l[i] in cl and c[i].max() > lum]; P = list(range(len(I)))
    def r(a):
        while P[a] != a: a = P[a]
        return a
    for a in range(len(I)):
        for b in range(a):
            if min(math.dist(p, q) for p in t[I[a]] for q in t[I[b]]) < junta: P[r(a)] = r(b)
    G = {}
    for a in range(len(I)): G.setdefault(r(a), []).append(I[a])
    out = []
    for g in G.values():
        A_ = ar[g].sum()
        if A_ >= amin: m = (Q[g] * ar[g][:, None]).sum(0) / A_; out.append((float(m[0]), float(m[1]), float(A_), int(np.bincount(l[g]).argmax())))
    return out
class Camara:
    """una toma: capas de malla con profundidad y una camara (x, y, zoom) que se mueve. K: [(t, x, y, z, suavizado, fuerza), ...]. par: cuanto se mueve cada capa (1 = plano del suelo cercano)."""
    ALTO = 146
    def __init__(s, sh, nom, t0, t1, K, par, fondo=(.030, .026, .042), seed=7):
        L, T = sh.L, sh.T; s.sh, s.L, s.T, s.nom, s.t0, s.t1, s.par = sh, L, T, nom, t0, t1, par; s.K = [tuple(q) + (0, 2)[len(q) - 4:] if len(q) < 6 else tuple(q) for q in K]; s.g = L.group(); sh.planos[s.g] = (t0, t1, 1, 1); T.follow(t0 - antes(t0), s.g, 1, 1, t1 - t0 + .06); T.toggle(.05, s.g, False); T.toggle(t0 - .02, s.g, True); T.toggle(t1 - .02, s.g, False); px_, cx, cy, z_, r_ = L.cam(t0 - antes(t0)); s.la = Lay(L, (cx, cy), [s.g], zl=-5, ch=L.channel(red(1))); s.k = Ink(s.la, -990); s.k.rect(0, 0, 900, 460, fondo); s.lz = Noche(L); s.G = {}; s.rnd = random.Random(seed); s.n = 0
        T.zoom(t0 - .02, s.K[0][3], 0)
        for a, b in zip(s.K, s.K[1:]):
            if abs(a[3] - b[3]) > .001: T.zoom(a[0] + .02, b[3], b[0] - a[0] - .04, b[4], b[5]); sh.zooms.append((a[0], b[0], a[3], b[3], b[4], b[5]))
        if len(s.K) == 1 or not any(z[0] == t0 for z in sh.zooms): sh.zooms.append((t0, t0 + .1, s.K[0][3], s.K[0][3], 0, 2))
    def al(s, v): return veladura(s.sh, v)
    def luz(s, q, x, y, rx, ry, c, v=.42, gr=None):
        """resplandor suave (mezcla normal, asi respeta lo que tiene delante)."""
        return q.glow(x, y, rx, ry, c, ch=s.al(v), **({'gr': gr} if gr else {}))
    def grupo(s, p):
        """grupo de profundidad p, con sus movimientos de camara."""
        p = round(p, 3)
        if p in s.G: return s.G[p]
        g = s.G[p] = s.L.group()
        for a, b in zip(s.K, s.K[1:]):
            dx, dy = -(b[1] - a[1]) * p, -(b[2] - a[2]) * p
            if abs(dx) + abs(dy) > .15: s.T.move(a[0] + .02, g, dx, dy, b[0] - a[0] - .04, b[4], b[5])
        return g
    def vent(s, p, m=3):
        """parte de la capa que llega a verse en toda la toma (en coordenadas de pantalla al empezar)."""
        B = [1e9, 1e9, -1e9, -1e9]; _, x0, y0, *_ = s.K[0]
        for a, b in zip(s.K, s.K[1:] or s.K):
            for u in (0, .25, .5, .75, 1): x, y, z = (a[i] + (b[i] - a[i]) * u for i in (1, 2, 3)); w, h = 358 / z + m, s.ALTO / z + m; X, Y = (x - x0) * p, (y - y0) * p; B = [min(B[0], X - w), min(B[1], Y - h), max(B[2], X + w), max(B[3], Y + h)]
        return tuple(B)
    def off(s, p): return -s.K[0][1] * p, -s.K[0][2] * p
    def ink(s, p, **k): return s.k.sub(gr=s.grupo(p), **k)
    def capa(s, nom, gr=None, lz=None, mov=None, p=None, **k):
        """estampa una capa de la malla. gr: grupos extra; mov: (dx, dy) de colocacion."""
        p = s.par.get(nom, 1) if p is None else p; x, y = s.off(p); x += (mov or (0, 0))[0]; y += (mov or (0, 0))[1]; q = s.k.sub(gr=[s.grupo(p)] + (gr if isinstance(gr, list) else [gr] if gr else [])); n = estampa(q, s.nom, nom, x, y, lz=lz or s.lz, vent=s.vent(p), **k); s.k.z = q.z; s.n += n; return n
    def pt(s, capa, X, Y): p = s.par.get(capa, 1); a, b = px(s.nom, X, Y); x, y = s.off(p); return a + x, b + y
    def halos(s, nom, r=3.2, v=.34, cl=(2,), rmax=46, gr=None, amin=3.0, lum=.72, ry=.85, rojo=None, cal=CAL):
        """resplandor suave alrededor de cada lampara de la capa."""
        p = s.par.get(nom, 1); X, Y = s.off(p); q = s.ink(p); V = s.vent(p); n = 0
        for x, y, a, l in focos(s.nom, nom, cl, lum, amin=amin):
            x += X; y += Y
            if V[0] - 20 < x < V[2] + 20 and V[1] - 20 < y < V[3] + 20: R = min(rmax, r * math.sqrt(a) + 7); s.luz(q, x, y, R, R * ry, ROJ if rojo and rojo(x - X, y - Y) else {1: ROJ, 2: cal, 3: BLA}[l], v, gr); n += 1
        s.k.z = max(s.k.z, q.z); return n
    def punto(s, x, y, gr):
        """centro de giro o de escala, invisible."""
        c = s.L.group(); o = s.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=(gr if isinstance(gr, list) else [gr]) + [c]); o['135'] = '1'; return c
    def pulsa(s, bars, r=1.5, c=1.15, b=1.12, fo=.34, extra=()):
        m = s.sh.macro([('pulse', ch, v, .04, fo) for ch, v in ((s.lz.r, r), (s.lz.c, c), (s.lz.b, b)) if v] + list(extra)); [s.sh.fire(tq(bar, q) + .01, m) for bar, Q in bars for q in Q]; return m
def veladura(sh, v):
    """canal translucido compartido (mezcla normal) con la opacidad mas parecida a v."""
    o = min((.07, .12, .20, .30, .42, .58, .76), key=lambda q: abs(q - v)); M_ = sh.__dict__.setdefault('_vel', {})
    if o not in M_: M_[o] = sh.L.channel(red(1), op=o)
    return M_[o]
def bocanada(q, x, y, R, rnd, c=(.33, .29, .35), n=10, m=5, sq=.92, luz_=(-.42, .78, .46), step=1):
    """bola de humo en facetas: silueta irregular, luz arriba a la izquierda y sombra abajo. Unos n + 2m triangulos."""
    q.z += step; a0 = rnd.uniform(0, 6.28); O = [(R * rnd.uniform(.84, 1.10) * math.cos(a0 + 6.2832 * i / n), R * sq * rnd.uniform(.84, 1.10) * math.sin(a0 + 6.2832 * i / n)) for i in range(n)]; I_ = [(R * rnd.uniform(.44, .60) * math.cos(a0 + .3 + 6.2832 * i / m), R * sq * rnd.uniform(.44, .60) * math.sin(a0 + .3 + 6.2832 * i / m)) for i in range(m)]; K = (R * rnd.uniform(-.12, .06), R * rnd.uniform(-.02, .16)); T_ = []
    i = j = 0
    while i < n or j < m:                                           # banda entre la silueta y el anillo interior
        if j >= m or (i < n and (i + 1) / n <= (j + 1) / m): T_.append((O[i % n], O[(i + 1) % n], I_[j % m])); i += 1
        else: T_.append((I_[j % m], O[i % n], I_[(j + 1) % m])); j += 1
    T_ += [(I_[a], I_[(a + 1) % m], K) for a in range(m)]; ll = math.sqrt(sum(v * v for v in luz_))
    for A_, B_, D in T_:
        px_, py_ = (A_[0] + B_[0] + D[0]) / 3 / R, (A_[1] + B_[1] + D[1]) / 3 / R; nz = math.sqrt(max(0, 1 - px_ * px_ - py_ * py_)); s_ = max(0, (px_ * luz_[0] + py_ * luz_[1] + nz * luz_[2]) / ll) * .85 + .12; col = mix(sc(c, .34), sc(c, 1.45), min(1, s_ ** 1.25 * rnd.uniform(.86, 1.14))); P = [(x + v[0], y + v[1]) for v in (A_, B_, D)]; L_ = [math.dist(P[(k + 1) % 3], P[(k + 2) % 3]) for k in range(3)]; w = max(range(3), key=lambda k: L_[k]); q._tri(P[(w + 2) % 3], P[w], P[(w + 1) % 3], col, {}, (1, 1, 1))
def bocana(sh, k, g, cen, t, dx, dy, a, s0, dur, r, fin, tf, tp):
    """vida de una bocanada: aparece pequena, crece frenando, se va y se deshace. tf: fin de la toma; lo que pasaria despues no se calcula (tambien costaria)."""
    T = sh.T; d = dur if tf is None else min(dur, tf - t); p = 1 - (1 - d / dur) ** r if d < dur else 1; F = (s0 + (1 - s0) * p) / s0
    T.toggle(.05, g, False); T.scale(tp, g, cen, s0, s0, 0); T.toggle(t, g, True); T.scale(t, g, cen, F, F, d, 3, r); T.move(t, g, dx * p, dy * p, d, 3, 2); T.rot(t, g, cen, a * p, d, 3, 2)
    if t + dur * fin < t + d - .05: b = min(d, dur); T.alpha(t + dur * fin, g, max(0, 1 - (b - dur * fin) / (dur * (1 - fin))), b - dur * fin)
    if d >= dur: T.toggle(t + dur, g, False)
def nace(sh, i0, o, g, cen, t, dx, dy, dur, r=2.6, fin=.5, tf=None, giro=0, s0=.02, hasta=1.0, rm=2):
    """una bocanada nace de un punto: sus piezas (las creadas desde i0) se guardan diminutas alrededor de su centro o; en t crecen frenando, se van y se deshacen. No hay que esconderla ni encogerla antes: 3 o 4 triggers en vez de 8."""
    L, T = sh.L, sh.T; Q = [p for p in L.new[i0:] if p['1'] not in TRIG and p is not o]; m = min(min(abs(float(p.get('128', 1))), abs(float(p.get('129', 1)))) for p in Q); s0 = max(s0, .0105 / m); s0 = s0 if s0 < .05 else max(s0, .22); (aparta(T, L, i0, g, t) if s0 >= .05 else None); cx, cy = float(o['2']), float(o['3'])      # si tiene piezas tan chicas que no se pueden encoger, espera fuera de cuadro
    for p in Q:
        for a, c in (('2', cx), ('3', cy)): p[a] = f'{c + (float(p[a]) - c) * s0:.4f}'
        for a in ('128', '129'): p[a] = f'{float(p.get(a, 1)) * s0:.5f}'
    d = dur if tf is None else min(dur, tf - t); u = min(1, d / dur); p = 1 - (1 - u) ** r; F = (s0 + (hasta - s0) * p) / s0; T.scale(t, g, cen, F, F, d, 3, r)
    if abs(dx * p) + abs(dy * p) > 1.5: T.move(t, g, dx * p, dy * p, d, 3, rm)
    if abs(giro * p) > 12: T.rot(t, g, cen, giro * p, d, 3, 2)
    if dur * fin < d - .05: T.alpha(t + dur * fin, g, max(0, 1 - (d - dur * fin) / (dur * (1 - fin))), d - dur * fin)
def aparta(T, L, i0, g, t, alto=900):
    """lo dibujado desde i0 espera arriba, fuera de cuadro, y baja a su sitio en t: un movimiento en vez de apagarlo al inicio y prenderlo."""
    for o in L.new[i0:]:
        if o['1'] not in TRIG: o['3'] = num(float(o['3']) + alto)
    T.move(t, g, 0, -alto, 0)
def cinta(T, L, Q, ts):
    """tira de dibujos: Q[i] son las piezas del dibujo i y ts[i] cuando le toca. Cada dibujo espera arriba (a distintas alturas, para no amontonar piezas en un solo sitio) y un solo movimiento baja el que entra y se lleva el que sale."""
    for i in range(1, len(Q)):
        c, al = L.group(), 760 + 130 * (i % 7)
        for o in Q[i]: o['3'] = num(float(o['3']) + al)
        for o in Q[i] + Q[i - 1]: o['57'] = o['57'] + f'.{c}'
        T.move(ts[i], c, 0, -al, 0)
def golpes(T, s, k, g, A, B, F, t, d, ultimo=False, curva=None):
    """lleva un dibujo de A a B creciendo F veces (o (Fx, Fy)) en d segundos, a golpes de 1/60 s. Un Scale que dura hace que el juego toque cada pieza en los 240 pasos de fisica del segundo; asi son 60 (o 30) y se ve igual.
    Crecer alrededor del punto que no se mueve ya lleva de A a B: un solo trigger por golpe. El dibujo entra a su tamano exacto, por eso el ultimo golpe solo hace falta si no viene otro detras. curva: avance (0 a 1) segun el tiempo (0 a 1)."""
    n = max(1, round(d * 60)); m = n if ultimo else n - 1; dx, dy = B[0] - A[0], B[1] - A[1]; F = F if isinstance(F, tuple) else (F, F)
    if max(abs(q - 1) for q in F) < .004: return T.move(t, g, dx, dy, d) if abs(dx) + abs(dy) > .3 else None
    if m < 1: return None
    F = tuple(1.004 if abs(q - 1) < .004 else q for q in F); c = s.punto(k, *((b - q * a) / (1 - q) for a, b, q in zip(A, B, F)), g); S_ = lambda q, j: 1 + (q - 1) * curva(j / n) if curva else q ** (j / n)
    for j in range(1, m + 1): x, y = ('%.5f' % (S_(q, j) / S_(q, j - 1)) for q in F); T.at(2067, t + j * d / n, k51=g, k71=c, k150=x, k151=y, k10=0)
def vaho(sh, k, x, y, t0, dx, dy, r0, r1, dur, rnd, m=5, sp=.16, op=.30, c=(.25, .21, .26), gr=None, ab=.35, tf=None, suave=False):
    """vapor o escape: bocanadas suaves y translucidas que crecen, se van y se deshacen."""
    L, T = sh.L, sh.T; ch = veladura(sh, op); ch2 = veladura(sh, op * .7)
    for j in range(m):
        if tf is not None and t0 + j * sp > tf - .10: break
        i0 = len(L.new); g, cen = L.group(), L.group(); q = k.sub(gr=[g] + ([gr] if gr else []), z=k.z + (4 if suave else 2) * j, ch=ch); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=k.gr + [g, cen]); o['135'] = '1'; t = t0 + j * sp; s0 = r0 / r1; u = rnd.uniform(1 - ab, 1 + ab); (humo_(sh, q, x + rnd.uniform(-.2, .2) * r1, y + r1 * .24, r1 * .92, rnd, sc(c, 1.15), 1.0 if op > .35 else .72, .80) if suave else (q.glow(x, y + r1 * .2, r1 * 1.25, r1 * .95, sc(c, .8), ch=ch2), bocanada(q, x + rnd.uniform(-.2, .2) * r1, y + r1 * .24, r1 * .70, rnd, c, n=9, m=4, sq=.74)))
        (nace(sh, i0, o, g, cen, t, dx * u, dy * u, dur, 2.4, .34, tf) if suave else bocana(sh, k, g, cen, t, dx * u, dy * u, rnd.uniform(-40, 40), s0, dur, 2, .30, tf, max(.06, t0 - .35)))
    k.z += (4 if suave else 2) * m
ALFAS = (.07, .12, .20, .30, .42, .58, .76)
def humo_(sh, q, x, y, R, rnd, c, f=1.0, sq=.88, luz_=125, ligero=False, sombra=True):
    """bola de humo suave: base en sombra, cuerpo, copetes que agarran la luz de la luna y pliegues entre ellos; puros resplandores que se mezclan, sin aristas. f: que tan espeso. Unas 13 piezas; ligero: 8, para las bolas que tapan mucha pantalla o van muchas juntas."""
    V = lambda v: veladura(sh, min(ALFAS, key=lambda a: abs(a - v * f))); G_ = lambda a, d, w, col, v: q.glow(x + d * R * math.cos(math.radians(a)), y + d * math.sin(math.radians(a)) * R * sq, w * R, w * R * sq, col, ch=V(v), step=0); q.z += 1; sombra and G_(270, .16, 1.62, sc(c, .44), .58); q.z += 1
    for a, d, w, k in (((205, .46, 1.05, .66), (335, .46, 1.0, .58), (90, .22, 1.18, .84)) if not ligero else ((215, .40, 1.10, .62), (75, .26, 1.20, .84))): G_(a + rnd.uniform(-14, 14), d, w * rnd.uniform(.92, 1.08), sc(c, k), .42)
    q.z += 1; H_ = [a + rnd.uniform(-10, 10) for a in ((12, 52, 92, 132, 172) if not ligero else (28, 92, 156))]
    for a in H_: u = .5 + .5 * math.cos(math.radians(a - luz_)); G_(a, rnd.uniform(.60, .74), rnd.uniform(.50, .66), mix(sc(c, .85), mix(sc(c, 1.35), (.86, .82, .90), .22), u), .42 if u > .45 else .30)
    q.z += 1
    for a, b in zip(H_, H_[1:]): G_((a + b) / 2 + rnd.uniform(-6, 6), rnd.uniform(.32, .46), rnd.uniform(.26, .38), sc(c, .50), .20)
def humareda(sh, k, x, y, t0, dx, dy, r0, r1, dur, rnd, m=12, sp=.035, ab=60, op=.76, c=(.33, .29, .35), gr=None, fin=.5, niebla=True, tf=None, suave=False, ligero=True):
    """humo de llanta en arte geometrico: bolas facetadas que brotan del suelo, ruedan y se quedan flotando, con un velo suave detras."""
    L, T = sh.L, sh.T; ch, ch2 = veladura(sh, op), veladura(sh, .30)
    for j in range(m):
        if tf is not None and t0 + j * sp > tf - .08: break
        i0 = len(L.new); g, cen = L.group(), L.group(); q = k.sub(gr=[g] + ([gr] if gr else []), z=k.z + 4 * j, ch=ch); w = ((j * 7) % m + .8) / m; R = r1 * rnd.uniform(.62, 1.12) * (1.08 - .35 * w); X, Y = x + rnd.uniform(-.25, .25) * r1, y + R * .72; o = k.la.put(GLOWS, X, Y, .05, .05, (0, 0, 0), gr=k.gr + [g, cen]); o['135'] = '1'; t = t0 + j * sp; s0 = r0 / r1; v = rnd.uniform(.80, 1.14)
        if niebla and not suave: q.glow(X, Y, R * 1.9, R * 1.6, sc(c, .8 * v), ch=ch2)
        humo_(sh, q, X, Y, R * 1.1, rnd, sc(c, v), ligero=ligero, sombra=j % 2 == 0 or not ligero) if suave else bocanada(q, X, Y, R, rnd, sc(c, v), n=11 if R > 26 else 8, m=5 if R > 26 else 4)
        mx = dx * w + rnd.uniform(-.5, .5) * ab; my = dy * (1.15 - w) * rnd.uniform(.5, 1.2) + R * (1 - s0) * .1
        nace(sh, i0, o, g, cen, t, mx, my, dur, 2.8, fin, tf, -mx * .55 if R > 30 else 0) if suave else bocana(sh, k, g, cen, t, mx, my, -mx * .55, s0, dur, 2.2, fin, tf, max(.06, t0 - .35))
    k.z += 4 * m
