"""El plato de la cinematica: un solo escenario en metros (la recta de salida, de noche) que se filma desde varias camaras.
Cada cosa se dibuja a su distancia real z. Al mover la camara (x, altura) el plano z se corre f * d / z, lo pintado en el suelo se estira en vertical y los muros giran hacia el
punto de fuga: es la perspectiva exacta con unos cuantos triggers, y el mismo decorado sirve para muchas tomas sin repetir ni un objeto.
El origen (0, 0) de los dibujos es el punto de fuga; el suelo de la distancia z esta en y = -f * H / z."""
from cine import *
import calle as ca, calle_vida as cv, calle_suelo as cs, calle_lejos as cl
from calle import Tinta, sc, FAR, FAC, FRI, NEO, NEB, rot_, mov_, esc_, alf_, ver_, texto, ancho, muro
from noche import tq
import numpy as np
class Vida:
    """lo que se mueve solo (viento, neones, gente, agua): bucles que corren solo mientras se ve el decorado. Tiene lo mismo que la calle, asi sirven sus arboles, faroles y letreros."""
    def __init__(s, sh, runs, lz=None):
        L = sh.L; s.sh, s.L, s.T, s.runs, s.lz = sh, L, sh.T, runs, lz or Noche(L); s.v1, s.v2, s.v3 = (L.channel(red(1)) for _ in range(3)); s.rizos, s.fl, s.vent = ([L.group() for _ in range(n)] for n in (3, 3, 5)); s.gente = [L.group() for _ in range(2)]; s.bal, s.copas, s.rnd = L.group(), [], random.Random(12); s.run, s.ms = L.group(), []
    def ve(s, v): return veladura(s.sh, v)
    def luz(s, k, x, y, rx, ry, c, v=.42, **q): return k.glow(x, y, rx, ry, c, ch=s.ve(v), **q)
    def punto(s, k, x, y, *gr): c = s.L.group(); o = k.la.put(GLOWS, x, y, .05, .05, (0, 0, 0), gr=k.gr + [g for g in gr if g] + [c]); o['135'] = '1'; return c
    def comp(s, nom, n=1, ch=None):
        """grupos (o canales) con nombre: los usan todos los decorados que comparten esta vida, asi un solo bucle mueve las cosas de los dos."""
        q = s.__dict__.setdefault('_comp', {})
        if nom not in q: q[nom] = [s.L.group() if ch is None else s.L.channel(red(ch)) for _ in range(n)]
        return q[nom]
    def una(s, nom):
        """True solo la primera vez que se pide ese nombre."""
        q = s.__dict__.setdefault('_una', set()); r = nom not in q; q.add(nom); return r
    def bucle(s, per, acts, t0=None, t1=None):
        """acts: [(retardo, id, {claves})]. Cada vuelta termina donde empezo. Todos los bucles del decorado se encienden y se apagan juntos (ver arranca)."""
        hace = lambda m: [s.sh.spawned(m, i, dly=round(d, 3), **kv) for d, i, kv in acts]
        if t0 is not None: return s.sh.loop(t0 + .01, t1, hace, per)
        m = s.L.group(); hace(m); o = s.sh.spawned(m, 1268, k51=m, k63=per); o['57'] += f'.{s.run}'; s.sh.loops.append(m); s.ms.append(m); return m
    def arranca(s):
        """un solo grupo apaga la vuelta de todos los bucles (cada uno acaba la que lleva, asi nada se queda a medio camino) y una sola macro los vuelve a encender en cada ventana."""
        ini = s.L.group(); [s.sh.spawned(ini, 1268, k51=m) for m in s.ms]
        for i, (a, b) in enumerate(s.runs): (s.T.toggle(a - .10, s.run, True) if i else None); s.sh.fire(a + .01, ini); s.T.toggle(b - .02, s.run, False)
class Capa(Lay):
    """capa que recuerda de que pieza es cada objeto; el orden de pintado se decide al final (de lejos a cerca, sin mezclar piezas)."""
    def sub(s, **k):
        q = Capa.__new__(Capa); q.__dict__.update(s.__dict__)
        for a, v in k.items(): (q.__setattr__('gr', s.gr + (v if isinstance(v, list) else [v])) if a == 'add' else setattr(q, a, v))
        return q
    def put(s, *a, **k):
        o = Lay.put(s, *a, **k)
        if o is not None: s.pl.obs.append((o, s.pid))
        return o
class Plato:
    ZS = (1.3, 1.8, 2.5, 3.4, 4.6, 6.2, 8.2, 11, 14.5, 19, 26, 35, 48, 70, 110, 300)
    def __init__(s, sh, t0, vp=(0, -77), zl=-5, f=330, H=1.5, seed=7, runs=(), vida=None):
        L = sh.L; s.sh, s.L, s.T, s.f, s.H, s.zl = sh, L, sh.T, f, H, zl; s.g = L.group(); _, cx, cy, _, _ = L.cam(t0 - antes(t0)); s.pos = [cx + vp[0], cy + vp[1]]; s.base = Capa(L, tuple(s.pos), [s.g], zl=zl, ch=L.channel(red(1))); s.base.pl, s.base.pid = s, 0
        s.obs, s.piezas, s.D, s.S, s.W, s.R, s.sub_, s.mov = [], [], {}, {}, {}, {}, {}, {}; s.v = vida or Vida(sh, list(runs)); s.lz, s.rnd, s.fin, s.fo, s.off, s.n, s.puros = s.v.lz, random.Random(seed), None, None, None, 0, set(); s.sue, s.hs, s.extra = L.group(), H, []; s.cam = [L.group(), 0.0, H, 0.0, []]; s.base.sub(gr=[s.cam[0]]).put(GLOWS, 0, 0, .05, .05, (0, 0, 0))['135'] = '1'; q = s.tinta(); s.vp = s.v.punto(q, 0, 0); s.k = q
    # ---- donde cae cada cosa
    def P(s, x, y, z): return s.f * x / z, s.f * (y - s.H) / z
    def u(s, z): return s.f / z
    def prof(s, z, exacto=False):
        z = z if exacto else min(s.ZS, key=lambda q: abs(math.log(q / z)))
        if z not in s.D: s.D[z] = [s.L.group(), 0.0, 0.0]
        return s.D[z][0]
    def tinta(s, z=None, banda=2, gr=(), exacto=False, orden=None):
        """pintor de una pieza nueva a z metros (None: el cielo). banda: 0 cielo y ciudad, 1 suelo, 2 lo de afuera de la pista, 3 muros, 4 lo que esta en la pista, 5 lo que pasa por delante."""
        pid = len(s.piezas); s.piezas.append((banda, -(orden or z or 1e9), pid)); la = s.base.sub(pid=pid); q = Tinta(la, 0); q.gr = ([] if z is None else [s.prof(z, exacto)]) + list(gr) + s.extra; return q
    def piso(s, z, orden=None, gr=()):
        """pintor de algo pintado en el suelo a z metros."""
        zq = min(s.ZS, key=lambda q: abs(math.log(q / z)))
        if zq not in s.S: s.S[zq] = [s.L.group(), 0.0]
        q = s.tinta(None, 1, [s.sue, s.S[zq][0]] + list(gr), orden=orden or 1000 + z); return q
    def pared(s, X, orden=None, gr=(), banda=3):
        """pintor de lo que esta en el plano x = X (un muro que corre hacia el fondo)."""
        X = min(s.W, key=lambda q: abs(q - X), default=X) if any(abs(q - X) < .3 for q in s.W) else X                                     # la malla va pegada a su muro
        if X not in s.W: s.W[X] = [s.L.group(), 0.0, s.H, np.eye(2)]
        return s.tinta(None, banda, [s.W[X][0]] + list(gr), orden=orden or 10)
    def raya(s, X, orden=6000, gr=()):
        """pintor de una raya del suelo que corre hacia el fondo en x = X."""
        if X not in s.R: s.R[X] = [s.L.group(), 0.0]
        return s.tinta(None, 1, [s.sue, s.R[X][0]] + list(gr), orden=orden)
    def parte(s, n):
        """grupo con nombre que se puede esconder en algunas tomas."""
        if n not in s.sub_: s.sub_[n] = [s.L.group(), True]
        return s.sub_[n][0]
    def movil(s, n):
        """grupo con nombre que se puede correr entre toma y toma (la luna)."""
        if n not in s.mov: s.mov[n] = [s.L.group(), 0.0, 0.0]
        return s.mov[n][0]
    def cierra(s, arranca=True):
        """reparte el orden de pintado: piezas de lejos a cerca, cada una con sus niveles seguidos."""
        Z = {}
        for o, p in s.obs: Z.setdefault(p, set()).add(int(o['25']))
        r = 0; M_ = {}; s.v.arranca() if arranca else None
        for b, z, p in sorted(s.piezas):
            if p in Z: M_[p] = {v: r + i for i, v in enumerate(sorted(Z[p]))}; r += len(Z[p])
        for o, p in s.obs:
            if '43' in o and p not in s.puros:                                  # las piezas de la calle eran gris azulado: aqui la noche tira a violeta
                h, sa, v, *_ = o['43'].split('a'); h = float(h) % 360
                if 175 < h < 258 and float(sa) < .66: o['43'] = f"{int(round((h + 44 * min(1, (258 - h) / 40)) if h > 214 else h + 44)) - 360 * (((h + 44) if h <= 214 else h + 44 * min(1, (258 - h) / 40)) > 180)}a{num(round(float(sa) * .74, 2))}a{v}a0a0"
        for o, p in s.obs: q = M_[p][int(o['25'])]; o['24'] = str(s.zl + 2 * (q // 2400)); o['25'] = str(q % 2400 - 990)
        s.niveles = r; s.n = sum(o.get('135') != '1' for o, _ in s.obs); return s
    # ---- la camara
    def filma(s, t0, t1, K, zoom=True, sin=(), corre={}):
        """una toma. K: [(t, x, altura, zoom, vx, vy[, suavizado, fuerza])]: lugar de la camara en metros y donde queda el punto de fuga en la pantalla. sin: partes escondidas; corre: {pieza: (dx, dy)}."""
        L, T, sh, f_ = s.L, s.T, s.sh, s.f; K = [tuple(q) + ((0, 2) if len(q) == 6 else (2,) if len(q) == 7 else ()) for q in K]; a = K[0]; te = t0 - antes(t0); _, cx, cy, _, _ = L.cam(te); pega = s.fin is not None and abs(t0 - s.fin[0]) < .03; tp = t0 - .02 if pega else max(.06, t0 - .24)
        if pega: L.new.remove(s.off); s.fo['10'] = num(f(s.fo, 10) + t1 - t0); ox, oy = s.fin[1]; m = (a[4] - ox, a[5] - oy)
        else:
            m = (cx + a[4] - s.pos[0], cy + a[5] - s.pos[1]); s.fo = T.follow(te, s.g, 1, 1, t1 - t0 + .06); T.toggle(t0 - .02, s.g, True)
            if s.fin is None: T.toggle(.05, s.g, False)
        if abs(m[0]) + abs(m[1]) > .05: T.move(tp, s.g, *m, 0)
        s.off = T.toggle(t1 - .02, s.g, False); ce = 'recta' not in sin; s.sigue(t0, t1); s.a_(tp, a[1], a[2], 0, 0, 2, ce, not pega)
        for n, q in s.mov.items():
            x, y = corre.get(n, (0, 0))
            if abs(x - q[1]) + abs(y - q[2]) > .05: T.move(tp, q[0], x - q[1], y - q[2], 0); q[1:] = [x, y]
        for n, q in s.sub_.items():
            on = n not in sin
            if on != q[1]: T.toggle(tp, q[0], on); q[1] = on
        if zoom: T.zoom(t0 - .02, a[3], 0)
        for p, b in zip(K, K[1:]):
            t, d, e, r = p[0] + .02, b[0] - p[0] - .04, b[6], b[7]
            if abs(b[4] - p[4]) + abs(b[5] - p[5]) > .05: T.move(t, s.g, b[4] - p[4], b[5] - p[5], d, e, r)
            s.a_(t, b[1], b[2], d, e, r, ce)
            if zoom and abs(p[3] - b[3]) > .001: T.zoom(t, b[3], d, e, r)
            if zoom: sh.zooms.append((p[0], b[0], p[3], b[3], e, r))
        if zoom and len(K) == 1: sh.zooms.append((t0, t0 + .1, a[3], a[3], 0, 2))
        b = K[-1]; _, cx, cy, _, _ = L.cam(t1 + .06 - antes(t0)); s.fin = (t1, (b[4], b[5])); s.pos = [cx + b[4], cy + b[5]]; return s
    def sigue(s, t0, t1):
        """cada plano sigue a la camara: el cercano mucho, el lejano casi nada. Un solo trigger por plano para todas las tomas seguidas."""
        c = s.cam
        if c[4] and t0 - c[3] < 10:
            for o, a in c[4]: o['10'] = num(t1 - a + .06)
        else: a = max(.05, t0 - .30); c[4] = [(s.T.at(1347, a, k51=q[0], k71=c[0], k10=t1 - a + .06, k72=f'{1.3 / z:.5f}', k73=f'{1.3 / z:.5f}' if D is s.D else 0), a) for D in (s.D, s.S) for z, q in sorted(D.items())]
        c[3] = t1
    def ajusta(s, X, M, x, h, n):
        """la estirada y el giro que mejor llevan un muro (deformado por M) a su perspectiva desde (x, h). Devuelve (kx, ky, giro, M nueva, error)."""
        G = np.array([[(X - x) / X, 0], [-(h - s.H) / X, 1]]); P = np.array([[s.f * X / z, s.f * (y - s.H) / z] for z in ((2.4, 3.5, 5, 8, 14, 26) if abs(X) < 8 else (7.3, 9, 12, 16)) for y in (0, 1.1, 2.3)]).T; B = G @ P; w = np.where(np.abs(B[0]) < 420, 1, .02)
        def anda(v):
            A = M
            for i in range(n): u0, u1 = i / n, (i + 1) / n; a = -v[2] / n; R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); A = R @ np.diag([(1 + (v[0] - 1) * u1) / (1 + (v[0] - 1) * u0), (1 + (v[1] - 1) * u1) / (1 + (v[1] - 1) * u0)]) @ A
            return A
        v = np.array([G[0, 0] / M[0, 0], 1.0, 0.0]); e = lambda v: ((anda(v) @ P - B) * w).ravel()
        for _ in range(8): r = e(v); J = np.array([(e(v + d) - r) / 1e-4 for d in np.eye(3) * 1e-4]).T; v = v - np.linalg.lstsq(J, r, rcond=None)[0]
        v = [round(float(v[0]), 3), round(float(v[1]), 3), round(math.degrees(v[2]), 3)]; A = anda((v[0], v[1], math.radians(v[2]))); return v[0], v[1], v[2], A, float(np.abs((A @ P - B) * w).max()), float(np.abs((M @ P - B) * w).max())
    def muro_(s, t, X, q, x, h, d, e, r, oculto):
        """un muro en perspectiva: de lado se estira hacia el punto de fuga y, si la camara sube o baja, se inclina. Mientras esta escondido se pone exacto (giro, estirada y giro)."""
        T = s.T; kx, ky, g, A, err, antes_ = s.ajusta(X, q[3], x, h, 1 if d == 0 else 24)
        if antes_ < .35: return
        if d == 0 and oculto and err > .8:
            G = np.array([[(X - x) / X, 0], [-(h - s.H) / X, 1]]); U, S_, V = np.linalg.svd(G @ np.linalg.inv(q[3]))
            if np.linalg.det(U) < 0: U = U @ np.diag([1, -1]); V = np.diag([1, -1]) @ V
            b, a = (-math.degrees(math.atan2(m[1, 0], m[0, 0])) for m in (V, U)); T.rot(t, q[0], s.vp, b, 0); T.scale(t + .05, q[0], s.vp, float(S_[0]), float(S_[1]), 0); T.rot(t + .10, q[0], s.vp, a, 0); q[1:] = [x, h, G]; return
        if abs(kx - 1) + abs(ky - 1) > .0015: T.scale(t, q[0], s.vp, kx, ky, d, e, r)
        if abs(g) > .02: T.rot(t, q[0], s.vp, g, d, e, r)
        q[1:] = [x, h, A]
    def a_(s, t, x, h, d, e, r, cerca=True, oculto=False):
        """lleva la camara a (x, h) metros en d segundos. cerca: False si en la toma solo se ve lo lejano."""
        T, f_ = s.T, s.f; Q = (d, e, r)
        KC = s.f / 1.3; c = s.cam; du, dv = -(x - c[1]) * KC, -(h - c[2]) * KC
        if abs(du) + abs(dv) > .3: T.move(t, c[0], du, dv, *Q); c[1:3] = [x, h]
        if not cerca: return
        if s.S and abs(h - s.hs) > .004: k = h / s.hs; T.scale(t, s.sue, s.vp, 1, k if k > 1 else 1 / k, *Q, div=k < 1); s.hs = h
        for X, q in s.R.items():
            k = (X - x) / (X - q[1])
            if abs(k - 1) > .001: T.scale(t, q[0], s.vp, k if k > 1 else 1 / k, 1, *Q, div=k < 1); q[1] = x
        for X, q in s.W.items(): s.muro_(t, X, q, x, h, d, e, r, oculto)
    # ---- luz en lo mojado
    def espejo(s, x, z, y, w, c, v=.42, n=5, gr=(), y0=0):
        """una luz a (x, y, z) reflejada en el asfalto mojado: mancha larga y rayitas que tiemblan. w: ancho en metros."""
        k = s.tinta(z, 1, gr, orden=z); X, a = s.P(x, y0, z); e = s.u(z); b = max(-s.f * (y + s.H) / z, -175); h = a - b; W = max(2.2, w * e); s.v.luz(k, X, a - h * .46, W, h * .60, c, v * .72); s.v.luz(k, X, a - h * .40, W * .42, h * .46, mix(c, (1, 1, 1), .25), v * .60); k.z += 1; rnd = s.rnd
        for i in range(n): u = (i + rnd.random() * .8) / n; k.sub(gr=s.v.rizos[i % 3]).disc(X + rnd.uniform(-.25, .25) * W, a - h * (.04 + .92 * u), W * rnd.uniform(.40, .85) * (1 - .3 * u), mix(c, (1, 1, 1), .30), ry=max(.32, rnd.uniform(.018, .030) * e * (.6 + u)), ch=s.v.ve(v * (1.05 - .55 * u)), step=0)
        return k
