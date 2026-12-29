"""La calle de noche (83.90-91.40 s): un solo sitio con profundidad de verdad. Cada cosa vive en un plano a distancia Z: la camara avanza y ese plano se mueve 1/Z
(sigue a la camara 1 - 1/Z). p = lugar en el plano (unidades de pantalla en T0), q = altura sobre el horizonte. El suelo del plano Z esta en q = -42 / Z."""
from noche import *
T0, TF, VX = 83.90, 91.40, 311.58
YH, H0, MED, INF = 837.0, 42.0, 421.0, 1e9
sc = lambda c, k: tuple(min(1, v * k) for v in c)
FAR, FAC, FRI = (1, .70, .36), (1, .86, .60), (.80, .88, 1)                      # luz de farola, de ventana y de luna
NEO, NEB = (1, .15, .27), (.95, .94, .96)                                      # neon rojo y blanco
class Tinta(Ink):
    """el pintor de siempre, pero cada cuadrilatero y cada triangulo tambien queda encima de lo anterior."""
    def sub(s, gr=None, ch=None, z=None, la=None, hd=None): q = Ink.sub(s, gr, ch, z, la, hd); q.__class__ = Tinta; return q
    def junta(s, hace):
        """todo lo que pinte hace() es una sola figura (el plato no la reparte entre planos distintos)."""
        pl = getattr(s.la, 'pl', None)
        if pl is None or pl.dentro: return hace()
        pl.dentro = 1; pl.forma += 1; r = hace(); pl.dentro = 0; return r
    def quad(s, A, B, C, D, c, step=1, **k): s.z += step; return s.junta(lambda: Ink.quad(s, A, B, C, D, c, **k))
    def tri(s, A, B, C, c, soft=None, step=1, **k): s.z += step; return s.junta(lambda: Ink.tri(s, A, B, C, c, soft, **k))
    def poly(s, P, c, e=.0, step=1, **k): return s.junta(lambda: s.poly_(P, c, e, step, **k))
    def poly_(s, P, c, e=.0, step=1, **k):
        P = clean(simp(P, e) if e else P); s.z += step
        if len(P) == 3: return Ink.tri(s, *P, c, **k)
        if len(P) < 3: return
        if area2(P) < 0: P = P[::-1]
        if len(P) == 4 and convex(P): return Ink.quad(s, *P, c, **k)
        for A, B, C, q in tris(P): s._tri(A, B, C, c, k, q)
class Calle:
    def __init__(s, sh, seed=12):
        L, T = sh.L, sh.T; s.sh, s.L, s.T = sh, L, T; _, s.cx0, s.cy0, _, _ = L.cam(T0); s.m = L.group(); T.toggle(.05, s.m, False); T.toggle(T0 - .004, s.m, True); T.toggle(tq(48) - .02, s.m, False)
        s.ch, s.lz, s.rnd, s.n = L.channel(red(1)), Noche(L), random.Random(seed), {}; s.vent = [L.group() for _ in range(5)]      # ventanas que se prenden y se apagan
        s.v1, s.v2, s.v3 = (L.channel(red(1)) for _ in range(3)); s.fl = [L.group() for _ in range(3)]; s.rizos, s.agua = [L.group() for _ in range(3)], L.group(); s.aspas, s.cola, s.ojos = [], None, None; s.gente = [L.group() for _ in range(2)]; s.bal = L.group(); s.capas = []             # neones con su parpadeo, faldones de los toldos, ventiladores, el gato
    def ve(s, v): return veladura(s.sh, v)
    def cuando(s, Z, x, p): return T0 + (p - x) * Z / VX                       # cuando el punto p pasa por el lugar x de la pantalla
    def pega(s, t, g, k, dur):
        """lleva la capa g con la camara (k: cuanto la sigue). En la calle la camara avanza siempre igual de rapido y casi no sube, asi que basta un Move recto: el juego lo hace una vez por cuadro dibujado, y un Follow lo haria en cada uno de los 240 pasos de fisica del segundo."""
        dur = round(dur, 3); return s.T.move(t, g, '%.3f' % (k * VX * dur), 0, dur)
    def ink(s, Z, p0, p1, zl, z=-900, gr=(), a=None, b=None, ky=None, va=True):
        """tintero de un trozo del plano Z (de p0 a p1): se coloca donde toca cuando entra en pantalla y desde ahi sigue a la camara."""
        t0, t1 = (T0 - .04, TF + .03) if Z == INF else (max(T0 - .04, s.cuando(Z, MED + 10, p0)), min(TF + .03, s.cuando(Z, -MED - 10, p1)))
        if a is not None: t0 = max(t0, a)
        if b is not None: t1 = min(t1, b)
        if t1 <= t0: t0, t1 = T0 - .04, T0
        g = s.L.group(); k = 1 - 1 / Z; _, cx, cy, _, _ = s.L.cam(t0)
        ky = k if ky is None else ky
        if va and abs(k) > 1e-6: s.pega(t0, g, k, t1 - t0 + .03)
        q = Tinta(Lay(s.L, (cx - (cx - s.cx0) / Z, cy - (cy - s.cy0) * (1 - ky) + YH - s.cy0), [s.m, g] + list(gr), zl=zl, ch=s.ch), z); q.Z, q.g, q.t = Z, g, (t0, t1); s.capas.append((g, Z)); return q
    def enlaza(s, menos=5, ancho=760):
        """cada casa, arbol o coche entra completo a la pantalla (trigger 3662, enlace de vista): si asoma una pieza de la capa, el juego enciende todas de una vez. Sin esto entran de una en una y cada una obliga a reacomodar las que se pintan despues de ella."""
        L, D, n = s.L, {}, 0; s.bucles_()
        if s.__dict__.get('hojas'): from arq15 import junta_planos; junta_planos(s)
        for o in L.new:
            if o['1'] not in TRIG and o.get('135') != '1':
                for g in o.get('57', '').split('.'): D.setdefault(g, []).append((f(o, 2), f(o, 128, 1) * 15))
        for g, Z in s.capas:
            v = D.get(str(g), [])
            if len(v) >= menos and (Z == 'fija' or max(x + w for x, w in v) - min(x - w for x, w in v) <= ancho): L.new.append({'1': '3662', '2': num(L.x(T0) + 20 * (n % 40)), '3': num(YH + 700 + 30 * (n // 40)), '51': str(g), '36': '1', '20': '4'}); n += 1
        print('  calle: capas que entran completas', n)
    def movil(s, ta, tb, x0, x1, zl, z=-900, gr=(), ky=0., e=0):
        """tintero de algo que cruza la pantalla por su cuenta: de x0 a x1 (unidades de pantalla) entre ta y tb. Se dibuja con x = 0 en su propio centro."""
        ta, tb = max(ta, T0 - .03), min(tb, TF + .03); g = s.L.group(); q = s.ink(INF, -421, 421, zl, z, [g] + list(gr), ta, tb, ky); q.la.bx += x0; s.T.move(ta, g, x1 - x0, 0, tb - ta, e); s.T.toggle(.05, g, False); s.T.toggle(ta, g, True); s.T.toggle(tb, g, False); q.gm = g; return q
    def punto(s, k, x, y, *gr):
        """centro de giro o de escala, invisible."""
        c = s.L.group(); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=k.gr + [g for g in gr if g] + [c]); o['135'] = '1'; return c
    def luz(s, k, x, y, rx, ry, c, v=.42, **q): return k.glow(x, y, rx, ry, c, ch=s.ve(v), **q)
    def bucle(s, per, acts, t0=T0, t1=TF):
        """acts: [(retardo, id, {claves})]. Grupo de triggers que se vuelve a llamar solo. Los que duran lo mismo comparten vuelta y retardos (se arman al final, en bucles_)."""
        s.__dict__.setdefault('vueltas', {}).setdefault((round(per, 3), t0, t1), []).extend(acts)
    def compas(s, acts, veces=1, puerta=None):
        """acts: [(semicorchea, id, {claves})]. Lo que se repite en la calle va todo en una sola vuelta de un compas, en las semicorcheas de la cancion: gasta 16 grupos en vez de uno por cada cosa y cada retardo, y todo se mueve a tiempo.
        veces: cuantas veces por compas. puerta (t0, t1): corre solo entonces (sus triggers estan ademas en un grupo que se prende y se apaga; t0 en un cambio de tiempo)."""
        Q = s.__dict__.setdefault('compas_', {})
        for j in range(veces):
            for m, i, kv in acts: assert m == int(m); Q.setdefault((j * 16 // veces + int(m)) % 16, []).append((i, kv, puerta))
    def vuelta_(s):
        Q = s.__dict__.pop('compas_', {}); L, T, sh = s.L, s.T, s.sh; P = {}
        if not Q: return
        g = L.group(); t1 = tq(44, 1)                                          # la primera semicorchea ya dentro de la calle; lo que toca en el primer tiempo suena al entrar
        for m in sorted(Q):
            d = (m - 1) % 16; u = L.group() if d else g
            if d: sh.spawned(g, 1268, k51=u, k63=round(d * BAR / 16, 4))
            for i, kv, p in Q[m]:
                o = sh.spawned(u, i, **kv)
                if p and p not in P: h = P[p] = L.group(); T.toggle(.05, h, False); T.toggle(max(T0 - .01, p[0] - .02), h, True); (T.toggle(p[1], h, False) if p[1] < TF else None)
                if p: o['57'] = f'{u}.{P[p]}'
            if m == 0: sh.fire(T0 + .004, u)
        sh.spawned(g, 1268, k51=g, k63=round(BAR, 4)); sh.fire(t1, g); T.toggle(TF, g, False); sh.loops.append(g); print('  calle: compas de', len(Q), 'semicorcheas,', sum(map(len, Q.values())), 'triggers y', len(P), 'puertas')
    def bucles_(s):
        s.vuelta_(); V = s.__dict__.pop('vueltas', {})
        for (per, t0, t1), A in V.items(): s.sh.loop(t0 + .01, t1, lambda m: [s.sh.spawned(m, i, dly=round(round(d * 60) / 60, 3), **kv) for d, i, kv in A], per)
        print('  calle: bucles', len(V))
def rot_(g, c, a, d, e=13): return dict(k51=g, **({'k71': c} if c else {}), k68=round(a, 2), k10=round(d, 3), **({'k30': e, 'k85': 2} if e else {}))
def mov_(g, dx, dy, d, e=13): return dict(k51=g, k28=round(dx, 3), k29=round(dy, 3), k10=round(d, 3), **({'k30': e, 'k85': 2} if e else {}))
def esc_(g, c, sx, sy, d, e=13, div=False): return dict(k51=g, **({'k71': c} if c else {}), k150=round(sx, 4), k151=round(sy, 4), k10=round(d, 3), **({'k30': e, 'k85': 2} if e else {}), **({'k153': 1, 'k154': 1} if div else {}))
def alf_(g, a, d): return dict(k51=g, k35=round(a, 2), k10=round(d, 3))
def ver_(g, on): return dict(k51=g, k56=1 if on else 0)
# ---------------------------------------------------------------- letras de neon
LET = {'A': [(0, 0), (0, 3), (1, 4), (2, 3), (2, 0), None, (0, 1.6), (2, 1.6)], 'B': [(0, 0), (0, 4), (1.7, 4), (1.7, 2.1), (0, 2.1), None, (1.7, 2.1), (2, 1.8), (2, 0), (0, 0)], 'C': [(2, 4), (0, 4), (0, 0), (2, 0)], 'D': [(0, 0), (0, 4), (1.4, 4), (2, 3.3), (2, .7), (1.4, 0), (0, 0)], 'E': [(2, 4), (0, 4), (0, 0), (2, 0), None, (0, 2), (1.6, 2)], 'F': [(2, 4), (0, 4), (0, 0), None, (0, 2.1), (1.6, 2.1)], 'G': [(2, 4), (0, 4), (0, 0), (2, 0), (2, 1.9), (1.1, 1.9)], 'H': [(0, 0), (0, 4), None, (2, 0), (2, 4), None, (0, 2), (2, 2)], 'I': [(0, 0), (0, 4)], 'K': [(0, 0), (0, 4), None, (2, 4), (0, 1.9), (2, 0)], 'L': [(0, 4), (0, 0), (1.9, 0)], 'M': [(0, 0), (0, 4), (1.2, 1.8), (2.4, 4), (2.4, 0)], 'N': [(0, 0), (0, 4), (2, 0), (2, 4)], 'O': [(0, 0), (0, 4), (2, 4), (2, 0), (0, 0)], 'P': [(0, 0), (0, 4), (2, 4), (2, 1.9), (0, 1.9)], 'R': [(0, 0), (0, 4), (2, 4), (2, 2), (0, 2), None, (1, 2), (2, 0)], 'S': [(2, 4), (0, 4), (0, 2), (2, 2), (2, 0), (0, 0)], 'T': [(0, 4), (2, 4), None, (1, 4), (1, 0)], 'U': [(0, 4), (0, 0), (2, 0), (2, 4)], 'V': [(0, 4), (1, 0), (2, 4)], 'W': [(0, 4), (.6, 0), (1.2, 2.4), (1.8, 0), (2.4, 4)], 'X': [(0, 0), (2, 4), None, (0, 4), (2, 0)], 'Y': [(0, 4), (1, 2), (2, 4), None, (1, 2), (1, 0)], 'Z': [(0, 4), (2, 4), (0, 0), (2, 0)], '2': [(0, 4), (2, 4), (2, 2), (0, 2), (0, 0), (2, 0)], '4': [(0, 4), (0, 1.8), (2, 1.8), None, (2, 4), (2, 0)], '7': [(0, 4), (2, 4), (.8, 0)], ' ': []}
def ancho(t, h, sp=.9): e = h / 4; return sum((0 if q == 'I' else 2.4 if q in 'MW' else 2) + sp for q in t) * e - sp * e
def texto(k, t, x, y, h, w, c, sp=.9, vert=False, borde=None, **q):
    """palabra centrada en (x, y), altura h, trazo w. vert: letras una bajo otra. borde: (color, canal, cuanto sobra) resplandor pegado a la letra."""
    e = h / 4; X = x - ancho(t, h, sp) / 2; Y = y - h / 2 + (len(t) - 1) * h * .66 if vert else y - h / 2; S = []
    for l in t:
        an = 0 if l == 'I' else 2.4 if l in 'MW' else 2; ox = x - an * e / 2 if vert else X; P = LET[l]
        for a, b in zip(P, P[1:]):
            if a and b: S.append((ox + a[0] * e, Y + a[1] * e, ox + b[0] * e, Y + b[1] * e))
        if vert: Y -= h * 1.32
        else: X += (an + sp) * e
    for co, ch, d in (((borde[0], borde[1], borde[2]),) if borde else ()) + ((c, q.pop('ch', None), 0),):
        k.z += 1
        for a, b, u, v in S: L_ = math.hypot(u - a, v - b) or 1; f = (w * .45 + d) / L_; k.line(a - (u - a) * f, b - (v - b) * f, u + (u - a) * f, v + (v - b) * f, w + 2 * d, co, step=0, **({'ch': ch} if ch else {}), **q)
    return S
# ---------------------------------------------------------------- superficies
def muro(k, x0, y0, x1, y1, c, rnd, paso=6.2, sueltos=.12, raya=.62, claro=1.5, oscuro=.62, arriba=None, evita=()):
    """pared de ladrillo: hiladas finas y ladrillos sueltos mas claros y mas oscuros. evita: huecos (ventanas) donde no se ponen."""
    k.box(x0, y0, x1, y1, c); k.z += 1; n = int((y1 - y0) / paso)
    for i in range(1, n + 1):
        y = y0 + i * paso
        if y < y1 - .5: k.box(x0, y - raya / 2, x1, y + raya / 2, sc(c, oscuro), step=0)
    k.z += 1; W = paso * 2.1; m = int((x1 - x0) / W * n * sueltos)
    for _ in range(m):
        j, i = rnd.randrange(n), rnd.randrange(int((x1 - x0) / W)); a = x0 + (i + .5 * (j % 2)) * W + .3; y = y0 + j * paso + raya / 2
        if a + W > x1 or any(a + W > e[0] and a < e[2] and y + paso > e[1] and y < e[3] for e in evita): continue
        k.box(a, y, a + W - .7, y + paso - raya, sc(c, rnd.choice((oscuro * 1.12, .80, 1.22, claro))), step=0)
