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
    def suelo(s, Z): return -H0 / Z
    def pant(s, Z, p, t): return p - (s.L.cam(t)[1] - s.cx0) / Z              # donde se ve en pantalla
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
    def enlaza(s, menos=12, ancho=760):
        """cada casa, arbol o coche entra completo a la pantalla (trigger 3662, enlace de vista): si asoma una pieza de la capa, el juego enciende todas de una vez. Sin esto entran de una en una y cada una obliga a reacomodar las que se pintan despues de ella."""
        L, D, n = s.L, {}, 0
        for o in L.new:
            if o['1'] not in TRIG and o.get('135') != '1':
                for g in o.get('57', '').split('.'): D.setdefault(g, []).append((f(o, 2), f(o, 128, 1) * 15))
        for g, Z in s.capas:
            v = D.get(str(g), [])
            if len(v) >= menos and max(x + w for x, w in v) - min(x - w for x, w in v) <= ancho: L.new.append({'1': '3662', '2': num(L.x(T0) + 20 * (n % 40)), '3': num(YH + 700 + 30 * (n // 40)), '51': str(g), '36': '1', '20': '4'}); n += 1
        print('  calle: capas que entran completas', n)
    def movil(s, ta, tb, x0, x1, zl, z=-900, gr=(), ky=0., e=0):
        """tintero de algo que cruza la pantalla por su cuenta: de x0 a x1 (unidades de pantalla) entre ta y tb. Se dibuja con x = 0 en su propio centro."""
        ta, tb = max(ta, T0 - .03), min(tb, TF + .03); g = s.L.group(); q = s.ink(INF, -421, 421, zl, z, [g] + list(gr), ta, tb, ky); q.la.bx += x0; s.T.move(ta, g, x1 - x0, 0, tb - ta, e); s.T.toggle(.05, g, False); s.T.toggle(ta, g, True); s.T.toggle(tb, g, False); q.gm = g; return q
    def punto(s, k, x, y, *gr):
        """centro de giro o de escala, invisible."""
        c = s.L.group(); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=k.gr + [g for g in gr if g] + [c]); o['135'] = '1'; return c
    def luz(s, k, x, y, rx, ry, c, v=.42, **q): return k.glow(x, y, rx, ry, c, ch=s.ve(v), **q)
    def bucle(s, per, acts, t0=T0, t1=TF):
        """acts: [(retardo, id, {claves})]. Un solo grupo de triggers que se vuelve a llamar solo."""
        s.sh.loop(t0 + .01, t1, lambda m: [s.sh.spawned(m, i, dly=round(d, 3), **kv) for d, i, kv in acts], per)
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
def sombra(k, x0, y0, x1, y1, ch, lado='abajo', c=(.012, .013, .018)):
    """degradado de sombra (o de luz) sobre un rectangulo: fuerte en el lado que se dice."""
    P = dict(abajo=((x0, y0), (x1, y0), (x0, y1)), arriba=((x1, y1), (x0, y1), (x1, y0)), izq=((x0, y1), (x0, y0), (x1, y1)), der=((x1, y0), (x1, y1), (x0, y0)))[lado]; k.lin(*P, c, ch=ch)
def ventana(s, k, x, y, w, h, rnd, luz=None, piedra=(.150, .135, .130), marco=(.040, .036, .038), dosel=True, gr=None, tipo=None):
    """ventana de guillotina con dintel, alfeizar, vidrio y cruceta. (x, y) = centro. luz: 0-1 encendida; None apagada."""
    u, v = w / 2, h / 2; k.z += 1
    if dosel: k.box(x - u - 1.6, y + v, x + u + 1.6, y + v + 2.8, piedra, step=0); k.box(x - u - 2.2, y - v - 2.2, x + u + 2.2, y - v, sc(piedra, 1.25), step=0)
    k.box(x - u - .5, y - v, x + u + .5, y + v, marco); a, b, c, d = x - u + .9, y - v + .9, x + u - .9, y + v - .9
    if luz is None:
        k.box(a, b, c, d, (.048, .058, .074)); t = rnd.uniform(.1, .5) * h; k.quad((a, b + t), (a, b + t + h * .30), (c, min(d, b + t + h * .30 + w * .7)), (c, min(d - 1, b + t + w * .7)), (.088, .106, .134))
    else:
        if gr: k.box(a, b, c, d, (.048, .058, .074))                          # apagada tambien se ve el vidrio
        e = k.sub(gr=gr) if gr else k; e.z = k.z; col = sc(rnd.choice(((.93, .72, .42), (.88, .66, .36), (.96, .80, .54), (.80, .64, .46))), .55 + .45 * luz); e.box(a, b, c, d, col, ch=s.lz.c); e.lin((a, b), (c, b), (a, d), sc((.50, .32, .16), 1), ch=s.ve(.58)); z = tipo if tipo is not None else rnd.randrange(6)
        if z in (0, 1): e.z += 1; [e.quad((p, d), (p + q_ * w * .30, d), (p + q_ * w * .12, b), (p, b), (.60, .42, .26), step=0) for p, q_ in ((a, 1), (c, -1))]                                         # cortinas
        elif z == 2: e.box(a, d - h * .34, c, d, (.55, .42, .30)); [e.box(a, d - h * .34 * j / 4 - .3, c, d - h * .34 * j / 4, (.30, .21, .14), step=0) for j in (1, 2, 3, 4)]              # persiana
        elif z == 3: X = x + rnd.uniform(-.15, .15) * w; p = e.sub(gr=s.gente[1]); p.z = e.z; p.disc(X, b + h * .40, w * .13, (.10, .07, .06)); p.box(X - w * .22, b, X + w * .22, b + h * .28, (.10, .07, .06)); p.disc(X, b + h * .28, w * .22, (.10, .07, .06), ry=w * .10); e.z = p.z          # alguien asomado
        elif z == 4: e.box(x + w * .10, b, x + w * .16, b + h * .22, (.22, .14, .08)); e.quad((x, b + h * .22), (x + w * .26, b + h * .22), (x + w * .20, b + h * .34), (x + w * .06, b + h * .34), (1, .92, .72))      # lampara
        k.z = max(k.z, e.z)
    k.z += 1; k.box(x - .45, b, x + .45, d, marco, step=0); k.box(a, y - .5, c, y + .6, marco, step=0)
def cornisa(k, x0, x1, y, h, c, paso=9.6):
    """remate con dentellones."""
    k.box(x0 - 3, y + h * .62, x1 + 3, y + h, sc(c, 1.5)); k.box(x0 - 3.6, y + h, x1 + 3.6, y + h + 1.2, sc(c, 2.6)); k.box(x0 - 1.5, y, x1 + 1.5, y + h * .62, c); k.z += 1; n = int((x1 - x0) / paso)
    for i in range(n): a = x0 + (i + .25) * (x1 - x0) / n; k.box(a, y + h * .16, a + paso * .5, y + h * .62, sc(c, 1.9), step=0)
    k.box(x0 - 1, y - 1.6, x1 + 1, y, sc(c, 1.4))
def escape(k, x0, x1, ys, h, c=(.028, .026, .030), cl=(.105, .098, .104), baja=True, esc=True):
    """escalera de incendios: un balcon por piso y tramos en diagonal."""
    w = x1 - x0
    for i, y in enumerate(ys):
        k.z += 1; k.box(x0, y - 1.5, x1, y, c, step=0); k.box(x0, y - .1, x1, y + .5, cl, step=0); k.box(x0, y + h - .7, x1, y + h, cl, step=0); n = int(w / 6.6)
        for j in range(n + 1): a = x0 + w * j / n; k.box(a - .28, y, a + .28, y + h, c if j % n else cl, step=0)
        for a in (x0 + 2, x1 - 2): k.line(a, y - 1.5, a + (4 if a < x1 - 5 else -4), y - 8, .7, c, step=0)
        if i and esc:
            a, b = (x0 + w * .22, x0 + w * .74) if i % 2 else (x0 + w * .78, x0 + w * .26); y0 = ys[i - 1]
            for d in (0, 5.2): k.line(a + d, y0, b + d, y - 1, .9, c, step=0)
            m = max(4, int((y - y0) / 6.4)); [k.box(a + (b - a) * j / m, y0 + (y - y0) * j / m - .3, a + (b - a) * j / m + 5.2, y0 + (y - y0) * j / m + .3, cl, step=0) for j in range(1, m)]
    if baja: y = ys[0]; [k.box(a - .35, y - 20, a + .35, y - 1, c, step=0) for a in (x0 + w * .2, x0 + w * .2 + 5)]; [k.box(x0 + w * .2, y - 3 - 3.4 * j, x0 + w * .2 + 5, y - 2.4 - 3.4 * j, cl, step=0) for j in range(5)]
def toldo(s, k, x0, x1, y, h, c1, c2, n, fl=None):
    """toldo a rayas con su faldon (que se mueve con el viento)."""
    k.z += 1; w = (x1 - x0) / n; k.box(x0 - 2, y + h - .6, x1 + 2, y + h + .8, (.06, .05, .05))
    k.quad((x0 - 3, y), (x1 + 3, y), (x1, y + h), (x0, y + h), c2); k.z += 1; u = lambda x: x0 - 3 + (x - x0) * (x1 - x0 + 6) / (x1 - x0); [k.quad((u(a), y), (u(a + w), y), (a + w, y + h), (a, y + h), c1, step=0) for a in [x0 + i * w for i in range(1, n, 2)]]
    sombra(k, x0 - 3, y, x1 + 3, y + h, s.ve(.42), 'arriba'); k.z += 1
    for i in range(n): a = x0 - 3 + i * (x1 - x0 + 6) / n; e = k.sub(gr=fl[i % len(fl)]) if fl else k; e.z = k.z; e.box(a, y - h * .30, a + (x1 - x0 + 6) / n + .15, y + .2, sc(c1 if i % 2 else c2, .78), step=0)
def escaparate(s, k, x0, x1, y0, y1, rnd, tipo, c=(.94, .70, .40)):
    """vitrina encendida, con lo que hay adentro."""
    m = (.050, .040, .036); k.box(x0 - 1.5, y0 - 1.5, x1 + 1.5, y1 + 1.5, m); k.box(x0, y0, x1, y1, sc(c, .84), ch=s.lz.c); k.lin((x0, y1), (x1, y1), (x0, y0), sc((1, .90, .66), 1), ch=s.ve(.42)); k.lin((x0, y0), (x1, y0), (x0, y0 + (y1 - y0) * .6), (.34, .20, .11), ch=s.ve(.58)); k.z += 1; w, h = x1 - x0, y1 - y0; O = (.17, .10, .07)
    if tipo == 'bar':                                                        # barra, botellas y gente sentada
        for j in (0, 1): k.box(x0 + 1, y0 + h * (.58 + .19 * j), x1 - 1, y0 + h * (.60 + .19 * j), O, step=0); [k.box(x0 + 2 + i * 4.8, y0 + h * (.60 + .19 * j), x0 + 4.4 + i * 4.8, y0 + h * (.60 + .19 * j) + rnd.uniform(3, 5.4), rnd.choice(((.55, .16, .12), (.24, .36, .20), (.62, .42, .14), (.34, .20, .12))), step=0) for i in range(int((w - 4) / 4.8))]
        k.box(x0, y0, x1, y0 + h * .24, (.20, .11, .07)); k.box(x0, y0 + h * .24, x1, y0 + h * .28, (.62, .40, .22))
    elif tipo == 'libros':
        for j in range(3): k.box(x0 + 1, y0 + h * (.10 + .27 * j), x1 - 1, y0 + h * (.13 + .27 * j), O, step=0); [k.box(x0 + 2 + i * 6.2, y0 + h * (.13 + .27 * j), x0 + 7.4 + i * 6.2, y0 + h * (.13 + .27 * j) + 4.6, rnd.choice(((.70, .18, .16), (.20, .26, .34), (.80, .66, .42), (.14, .10, .10), (.44, .20, .30))), step=0) for i in range(int((w - 4) / 6.2)) if rnd.random() < .86]
    elif tipo == 'cafe':
        for i in range(max(1, int(w / 22))):
            a = x0 + (i + .5) * w / max(1, int(w / 22)); k.line(a, y1, a, y1 - h * .20, .4, O, step=0); k.quad((a - 4, y1 - h * .30), (a + 4, y1 - h * .30), (a + 1.4, y1 - h * .19), (a - 1.4, y1 - h * .19), (.30, .10, .08)); k.glow(a, y1 - h * .32, 7, 5, (1, .95, .75), ch=s.ve(.58)); k.box(a - 6, y0 + h * .26, a + 6, y0 + h * .29, O); k.box(a - .5, y0, a + .5, y0 + h * .26, O)
            for g in ((-1, 1) if rnd.random() < .7 else (1,)): X = a + g * 7.4; p = k.sub(gr=s.gente[g > 0]); p.z = k.z; p.disc(X, y0 + h * .54, 2.4, (.15, .09, .07)); p.line(X - g * 1.5, y0 + h * .36, X - g * 5.4, y0 + h * .44, 1.3, (.15, .09, .07)); k.z = p.z; k.box(X - 2.8, y0, X + 2.8, y0 + h * .44, (.15, .09, .07))
    k.z += 1; n = max(1, round(w / 26)); [k.box(x0 + w * i / n - .7, y0, x0 + w * i / n + .7, y1, m, step=0) for i in range(1, n)]; k.box(x0, y1 - h * .18, x1, y1 - h * .18 + .9, m, step=0); k.quad((x0 + w * .08, y0), (x0 + w * .20, y0), (x0 + w * .20 + h * .5, y1), (x0 + w * .08 + h * .5, y1), (1, .95, .88), ch=s.ve(.07))
def puerta(s, k, x, y0, w, h, rnd, luz=True, c=(.10, .055, .045)):
    k.box(x - w / 2 - 1.2, y0, x + w / 2 + 1.2, y0 + h + 1.4, (.055, .045, .042)); k.box(x - w / 2, y0, x + w / 2, y0 + h, c); k.box(x - w * .32, y0 + h * .34, x + w * .32, y0 + h * .92, (.90, .68, .40) if luz else (.06, .07, .09), **({'ch': s.lz.c} if luz else {})); k.box(x + w * .30, y0 + h * .40, x + w * .40, y0 + h * .52, (.70, .58, .36))
def aire(s, k, x, y, w, h, vent=None):
    """aparato de aire acondicionado; con ventilador si es grande (vent = grupo que gira)."""
    k.box(x - w / 2, y - h / 2, x + w / 2, y + h / 2, (.180, .180, .186)); k.box(x - w / 2, y + h / 2 - .9, x + w / 2, y + h / 2, (.36, .36, .38)); k.box(x - w / 2 - .8, y - h / 2 - 1.4, x + w / 2 + .8, y - h / 2, (.050, .048, .052))
    if vent is None: k.z += 1; [k.box(x - w * .40, y - h * .30 + j * h * .17, x + w * .40, y - h * .30 + j * h * .17 + .5, (.080, .080, .086), step=0) for j in range(4)]; return
    r = h * .40; X = x - w * .14; k.disc(X, y, r, (.045, .045, .050)); g = s.L.group(); c = s.punto(k, X, y, g); q = k.sub(gr=g); q.z = k.z + 1
    for i in range(3): a = 2.0944 * i; q._tri((X + r * .92 * math.cos(a), y + r * .92 * math.sin(a)), (X, y), (X + r * .92 * math.cos(a + .72), y + r * .92 * math.sin(a + .72)), (.150, .150, .160), q._kw({}))
    k.z = q.z + 1; k.disc(X, y, r * .20, (.24, .24, .25)); [k.box(X - r, y + r * d - .2, X + r, y + r * d + .2, (.26, .26, .28), step=0) for d in (-.6, -.2, .2, .6)]; k.box(x + w * .28, y - h * .36, x + w * .44, y + h * .36, (.10, .10, .105)); vent.append((g, c))
