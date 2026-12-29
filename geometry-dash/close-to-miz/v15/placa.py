"""placa.py: las capas recortadas y convertidas en piezas (motor pinta) puestas en el nivel. Cada capa vive a su distancia: el jugador avanza y ella lo sigue una parte k del camino
(Move amarrado al avance del jugador: si el jugador se detiene, la capa tambien). D = lo que ha avanzado la camara desde T0. Un pixel q de la foto se ve en q - A(k) * (D - D0)."""
from calle import *
import numpy as np
E_, XC, YS = 1.65, 682.5, 515.0                                                # pixeles de foto por unidad, centro de la foto y renglon del piso
RS, ANCHO, FIN = 795.0, 1365.0, 2345.0                                         # altura del piso; lo que se ve a lo ancho; avance al terminar
AL = lambda k: E_ * (1 - k)
_P = {}
def piezas(n):
    """(piezas, escalon de cada una)."""
    if n not in _P: z = np.load(HERE + f'/placas/{n}.npz'); _P[n] = z['P'].astype(np.float64), z['N'].astype(int)
    return _P[n]
def enc3(c):
    """color final -> HSV del canal rojo, con tres cifras: en lo oscuro dos no alcanzan."""
    c = tuple(max(0, min(1, float(v))) for v in c); h, s, v = colorsys.rgb_to_hsv(*c); h = (h * 360 + 180) % 360 - 180; return f"{int(round(h))}a{num(round(s, 3))}a{num(round(min(2, v / M), 3))}a0a0"
OBJ = {0: (SOLID, 15.), 2: (DISC, 15.), 3: (GLOW, 30.), 4: (LIN, 15.)}
def canal(C, c, x):
    """los letreros laten con la cancion y las ventanas apenas: cada pieza de luz de la foto va al canal que le toca segun su color."""
    if not hasattr(C, 'v1'): return None
    h, s, v = colorsys.rgb_to_hsv(*[max(0, min(1, float(q))) for q in c]); h *= 360
    if s > .52 and v > .52 and (h > 335 or h < 11): return (C.v1, C.v2)[int(x // 110) % 2]
    if s > .36 and v > .46 and 170 < h < 330: return C.v3
    return C.lz.c if 18 < h < 58 and v > .66 and .20 < s < .85 else None
def pinta_piezas(la, P, N, z0, X, Y, e=1 / E_, gr=None, sel=None, ch=None, tono=None, hd=None, paso=1, vent=None):
    """P (pixeles) -> objetos. X(q), Y(y): donde cae cada pixel en la capa. hd: mascara de las que se quitan con Poco detalle."""
    n = 0; kg = dict(gr=gr) if gr else {}
    for i in (range(len(P)) if sel is None else np.flatnonzero(sel)):
        p = P[i]; t = int(p[0]); c = p[7:10] if tono is None else tono(p[7:10]); kw = dict(zo=int(z0 + N[i] * paso), **kg)
        if ch is not None: kw['ch'] = ch
        elif la.vivo is not None: q_ = la.vivo(c, p) if callable(la.vivo) else canal(la.vivo, c, p[1]); kw.update(ch=q_) if q_ else None
        if vent and i in vent: kw['gr'] = list(kw.get('gr', [])) + [vent[i]]
        if hd is not None and hd[i]: kw['hd'] = True
        if t == 1:
            Q = [(X(p[j]), Y(p[j + 1])) for j in (1, 3, 5)]; L_ = [math.dist(Q[(k + 1) % 3], Q[(k + 2) % 3]) for k in range(3)]; s = max(range(3), key=lambda k: L_[k]); A, B, C = Q[(s + 2) % 3], Q[s], Q[(s + 1) % 3]
            ax, ay, bx, by = B[0] - A[0], B[1] - A[1], C[0] - B[0], C[1] - B[1]
            if abs(ax * by - ay * bx) < .012: continue
            o = la.aff(TRI, (A[0] + C[0]) / 2, (A[1] + C[1]) / 2, ax, ay, bx, by, None, **kw)
        else: i_, r = OBJ[t]; o = la.put(i_, X(p[1]), Y(p[2]), max(.011, p[3] * e / r), max(.011, p[4] * e / r), None, rot=round(math.degrees(p[5]), 2), **kw)
        if o is None: continue
        o['41'] = '1'; o['43'] = enc3(c); n += 1
    return n
def cajas(P):
    """x0, x1 de cada pieza (pixeles)."""
    t = P[:, 0]; X = P[:, [1, 3, 5]]; c, d = np.abs(np.cos(P[:, 5])), np.abs(np.sin(P[:, 5])); r = (t == 2) | (t == 3); ex = np.where(r, np.hypot(c * P[:, 3], d * P[:, 4]), c * P[:, 3] + d * P[:, 4]); T = t == 1
    return np.where(T, X.min(1), P[:, 1] - ex), np.where(T, X.max(1), P[:, 1] + ex), np.where(T, X.mean(1), P[:, 1])
class Plano:
    """una capa a distancia fija: k = cuanto sigue al jugador, D0 = avance de la camara con el que se ve igual que en la foto. Toda la capa se mueve con un solo trigger, asi que nunca se abren rendijas."""
    def __init__(s, C, k, D0, q0, q1, zl, hueco=None, mg=14, gr=()):
        s.C, s.k, s.D0, s.al, s.zl, s.hueco, s.mg = C, k, D0, AL(k), zl, hueco, mg; s.Da, s.Db = s.ventana(q0, q1); s.ok = s.Db > s.Da
        if not s.ok: return
        L, T = C.L, C.T; s.ta, s.tb = (T0 - .004 if s.Da <= 0 else T0 + s.Da / VX), T0 + s.Db / VX; s.g = L.group(); s.gr = [C.m, s.g] + list(gr)
        if abs(k) > 1e-6: T.lleva(s.ta, s.g, k, round(s.tb - s.ta + .02, 3))
        D = s.Da if s.Da > 0 else -.004 * VX; s.X = lambda q: C.cx0 + D + (q - s.al * (D - D0) - XC) / E_; s.Y = lambda y: RS + (YS - y) / E_; s.la = Lay(L, (0, 0), s.gr, zl=zl, ch=C.ch)
    def ventana(s, q0, q1):
        """entre que avances de la camara se ve el tramo q0..q1 de la foto (y solo por su hueco)."""
        Ds = np.arange(-4., FIN + 2, 1.); u0, u1 = q0 - s.al * (Ds - s.D0), q1 - s.al * (Ds - s.D0); v = (u1 > -s.mg) & (u0 < ANCHO + s.mg)
        if s.hueco is not None: g0, g1 = s.hueco(Ds); v &= (u1 > g0 - s.mg) & (u0 < g1 + s.mg) & (g1 > -s.mg) & (g0 < ANCHO + s.mg)
        w = np.flatnonzero(v); return (0., 0.) if not len(w) else (max(0., Ds[w[0]] - 1), min(FIN, Ds[w[-1]] + 2))
    def trozo(s, q0, q1):
        """grupo que se prende solo mientras el tramo q0..q1 se ve."""
        a, b = s.ventana(q0, q1)
        if b <= a: return None
        a, b = max(s.Da, 96. * (a // 96)), min(FIN, 96. * -(-b // 96)); T = s.C.T; g = s.C.L.group()      # de 96 en 96, como todo lo que se prende en la calle
        if a > 0: T.toggle(.05, g, False); T.toggle(T0 + a / VX + .006, g, True)
        if b < FIN: T.toggle(T0 + b / VX, g, False)
        s.C.capas.append((g, 2.)); return g
    def pronto(s):
        """grupo para lo que no va por trozos: escondido hasta que la capa empieza a seguir a la camara (antes estaria en un lugar que no es)."""
        if s.Da <= 0: return []
        if not hasattr(s, 'gp'): s.gp = s.C.L.group(); s.C.T.toggle(.05, s.gp, False); s.C.T.toggle(s.ta + .008, s.gp, True)
        return [s.gp]
    def t(s, q, x=ANCHO / 2):
        """cuando pasa el pixel q de la foto por la columna x de la pantalla."""
        return T0 + (s.D0 + (q - x) / s.al) / VX
    def tinta(s, z, gr=None, q0=None, q1=None):
        """tintero en coordenadas del nivel; con X() y Y() se pasa de la foto a el."""
        g = s.trozo(q0, q1) if q0 is not None else None; k = Tinta(s.la, z); k.gr = ([g] if g else []) + (gr or []); k.Z, k.g, k.t = 2, s.g, (s.ta, s.tb); return k
def placa(C, n, k, D0, zl, z0, hueco=None, ancho=230, dentro=None, gr=(), mg=14, **q):
    """pone una capa entera, repartida en trozos a lo ancho que se prenden al verse. dentro: (q0, q1) solo esa parte."""
    P, N = piezas(n); x0, x1, xc = cajas(P); w = np.ones(len(P), bool) if not dentro else (xc >= dentro[0]) & (xc < dentro[1]); pl = Plano(C, k, D0, x0[w].min(), x1[w].max(), zl, hueco, mg=mg, gr=gr)
    if pl.ok: pega(pl, n, zl, z0, dentro, ancho, **q)
    else: print('  placa', n, 'no se ve')
    return pl
def cuartos(C, P, parte, semilla):
    """ventanas de la foto que se prenden y se apagan: pieza -> grupo."""
    r = random.Random(semilla); o = {}
    for i, p in enumerate(P):
        h, s, v = colorsys.rgb_to_hsv(*[max(0, min(1, float(q))) for q in p[7:10]])
        if p[0] == 0 and 2.2 < p[3] < 11 and 2.2 < p[4] < 13 and v > .50 and 15 < h * 360 < 62 and s > .15 and r.random() < parte: o[i] = C.vent[r.randrange(5)]
    return o
def pega(pl, n, zl, z0, dentro=None, ancho=230, poco=.45, tono=None, ch=None, dq=0., gr=None, vent=0., quita=None):
    """las piezas de una capa n sobre el plano pl (se mueven con el). poco: que parte de las piezas, las que menos se notan, se quita con Poco detalle. dq: corrimiento en pixeles."""
    C = pl.C; P, N = piezas(n); P = P.copy() if dq else P
    if dq: P[:, 1] += dq; t = P[:, 0] == 1; P[t, 3] += dq; P[t, 5] += dq
    x0, x1, xc = cajas(P); sel = np.ones(len(P), bool) if not dentro else (xc >= dentro[0]) & (xc < dentro[1]); sel &= ~quita(xc, np.where(P[:, 0] == 1, (P[:, 2] + P[:, 4] + P[:, 6]) / 3, P[:, 2])) if quita else True; la = Lay(C.L, (0, 0), pl.gr, zl=zl, ch=C.ch); o = np.argsort(P[:, 12]); hd = np.zeros(len(P), bool); hd[o[:int(len(o) * poco)]] = True; la.vivo = C; V = cuartos(C, P, vent, n) if vent else None; a, b = xc[sel].min(), xc[sel].max() + 1e-3; m = max(1, round((b - a) / ancho)) if ancho else 1; n_ = 0
    for i in range(m):
        w = sel & (xc >= a + (b - a) * i / m) & (xc < a + (b - a) * (i + 1) / m)
        if not w.any(): continue
        g = pl.trozo(x0[w].min(), x1[w].max()) if ancho else 0; pr = [] if ancho else pl.pronto()
        if g is not None: n_ += pinta_piezas(la, P, N, z0, pl.X, pl.Y, gr=([g] if g else pr) + (gr or []), sel=w, hd=hd, tono=tono, ch=ch, vent=V)
    pl.z1 = z0 + N[sel].max(); C.cuenta.append((n, n_, m, zl, z0, pl.z1, round(pl.ta, 2), round(pl.tb, 2))); return n_
Lay.vivo = None
class Foto:
    """tintero que recibe pixeles de la foto del plano pl."""
    def __init__(s, pl, zl, z, gr=None, tramo=None):
        g = pl.trozo(*tramo) if tramo else None; s.pl, s.C, s.vive = pl, pl.C, not tramo or g is not None; s.k = Tinta(Lay(pl.C.L, (0, 0), pl.gr + ([g] if g else [] if tramo else pl.pronto()), zl=zl, ch=pl.C.ch), z); s.k.gr = list(gr or []); s.k.Z, s.k.g, s.k.t = 2, pl.g, (pl.ta, pl.tb)
    def sub(s, gr=None, z=None, ch=None, hd=None): q = Foto.__new__(Foto); q.pl, q.C, q.vive = s.pl, s.C, s.vive; q.k = s.k.sub(gr=gr, ch=ch, z=z, hd=hd); return q
    def p(s, q, y): return s.pl.X(q), s.pl.Y(y)
    def ve(s, v): return s.C.ve(v)
    def box(s, a, b, c, d, col, **k): X, Y = s.pl.X, s.pl.Y; return s.k.box(X(a), Y(d), X(c), Y(b), col, **k)
    def quad(s, A, B, C, D, col, **k): return s.k.quad(*[s.p(*q) for q in (A, B, C, D)], col, **k)
    def tri(s, A, B, C, col, **k): return s.k.tri(*[s.p(*q) for q in (A, B, C)], col, **k)
    def poly(s, P, col, **k): return s.k.poly([s.p(*q) for q in P], col, **k)
    def line(s, a, b, c, d, w, col, **k): return s.k.line(*s.p(a, b), *s.p(c, d), w / E_, col, **k)
    def path(s, P, w, col, **k): return s.k.path([s.p(*q) for q in P], w / E_, col, **k)
    def disc(s, q, y, r, col, ry=None, **k): return s.k.disc(*s.p(q, y), r / E_, col, ry=None if ry is None else ry / E_, **k)
    def glow(s, q, y, rx, ry, col, v=.42, **k): return s.k.glow(*s.p(q, y), rx / E_, ry / E_, col, ch=s.C.ve(v), **k)
    def lin(s, A, B, D, col, v=.42, **k): return s.k.lin(*[s.p(*q) for q in (A, B, D)], col, ch=s.C.ve(v), **k)
def noria14(C, k, per, n, zl, hace, y=0):
    """tira sin fin: n tramos iguales de per pixeles; cuando uno sale por la izquierda brinca al frente (fuera de la vista). hace(plano, i) dibuja el tramo con su esquina izquierda en q = 0."""
    al = AL(k); T, L = C.T, C.L
    for i in range(n):
        q0 = (i - 1) * per; pl = Plano(C, k, 0, -9e4, 9e4, zl); C.capas.append((pl.g, 'fija')); X = pl.X; pl.X = lambda q, X=X, q0=q0: X(q + q0); hace(pl, i); j = 0
        while True:
            D = (q0 + per * (1 + j * n) + 26) / al
            if D > FIN: break
            T.move(T0 + D / VX, pl.g, n * per / E_, 0, 0); j += 1
