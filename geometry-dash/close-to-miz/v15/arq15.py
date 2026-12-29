"""arq15.py: edificios de verdad. Cada casa es una caja: frente paralelo a la pantalla, muro de lado que se va hacia el fondo, cornisas, balcones y ventanas metidas, todo con su propia
distancia. La camara solo se desliza de lado, asi que un punto (X, h, a) se ve en   q = V + (X - D) * 1.65 * a ,  y = hz + (hc - h) * a   y su altura en la pantalla nunca cambia.
X: lugar a lo largo de la calle (unidades del juego, D = avance de la camara); h: altura sobre el piso (pixeles vistos en a = 1); a = 1 - k: tamano con que se ve (.69 los edificios de cerca).
Un muro de lado son tiras: cada una vive a la distancia de su orilla lejana y la siguiente, mas cercana, le tapa lo que sobra; por eso el muro se abre y se cierra solo al pasar."""
from placa import *
import copy; from collections import defaultdict
class Vista:
    def __init__(s, V, hz, hc): s.V, s.hz, s.hc = V, hz, hc
    def q(s, X, a): return s.V + X * E_ * a
    def y(s, h, a): return s.hz + (s.hc - h) * a
    def X(s, q, a, D=0): return D + (q - s.V) / (E_ * a)
    def h(s, y, a): return s.hc - (y - s.hz) / a
VA, VC = Vista(652.5, 424., 91.), Vista(640., 390., 140.3)                       # la calle (cruce y callejon) y el muelle; en a = .69 las dos tienen el piso a la misma altura
mul = lambda c, k: tuple(min(1., max(0., v * k)) for v in c)
suma = lambda c, d, k=1.: tuple(min(1., max(0., u + v * k)) for u, v in zip(c, d))
class Hoja(Plano):
    """un plano a tamano a que se ve mientras la camara va de Da a Db. Se escribe con columnas de cuando D = 0."""
    def __init__(s, C, a, zl, Da=0., Db=FIN, gr=(), velo=None):
        s.C, s.a, s.k, s.D0, s.al, s.zl, s.hueco, s.mg = C, a, round(1 - a, 2), 0., AL(round(1 - a, 2)), zl, None, 14; s.Da, s.Db = max(0., Da), min(FIN, Db); s.ok = s.Db > s.Da; s.vl = velo
        if not s.ok: return
        L, T = C.L, C.T; s.ta, s.tb = (T0 - .004 if s.Da <= 0 else T0 + s.Da / VX), T0 + s.Db / VX; s.g = L.group(); s.gr = [C.m, s.g] + list(gr)
        if abs(s.k) > 1e-6: T.lleva(s.ta, s.g, s.k, round(s.tb - s.ta + .02, 3))
        D = s.Da if s.Da > 0 else -.004 * VX; s.X = lambda q: C.cx0 + D + (q - s.al * D - XC) / E_; s.Y = lambda y: RS + (YS - y) / E_; s.la = Lay(L, (0, 0), s.gr, zl=zl, ch=C.ch)
    def pronto(s): return [s.vl] if s.vl else [] if s.vl is False else Plano.pronto(s)
    def pronto0(s):
        """escondido hasta que el plano empieza a seguir a la camara: un solo grupo para todos los que empiezan a la vez."""
        if s.Da <= 0: return []
        R = s.C.__dict__.setdefault('prontos', {})
        if s.Da not in R: g = R[s.Da] = s.C.L.group(); s.C.T.toggle(.05, g, False); s.C.T.toggle(s.ta + .008, g, True)
        return [R[s.Da]]
def hoja(C, zona, a, zl, vl=None):
    """la capa de tamano a de un lugar de la calle: una sola por distancia, que comparten el piso, los muros, los faroles y todo lo que este ahi (un solo trigger las mueve juntas). vl: grupo que prende lo que se le ponga."""
    R = C.__dict__.setdefault('hojas', {}); a = round(a, 2); Da, Db = ZONAS[zona]
    if (zona, a) not in R: R[zona, a] = Hoja(C, a, zl, Da, Db, velo=False if Da <= 0 else None)
    h = copy.copy(R[zona, a]); h.zl = zl; h.la = Lay(C.L, (0, 0), h.gr, zl=zl, ch=C.ch); h.vl = vl if vl is not None else (False if Da <= 0 else None)
    if h.vl is None: h.pronto = R[zona, a].pronto0
    return h
ZONAS = dict(cruce=(0., 1190.), calle=(0., FIN), callejon=(200., 2030.), muelle=(1150., FIN))
def donde(C, a, Da, Db):
    """la zona de la calle que cubre de Da a Db; si ya hay una capa a esa distancia, esa (para no gastar un grupo por cada pieza)."""
    Z = [z for z, (i, j) in ZONAS.items() if i <= Da and j >= Db]; return next((z for z in Z if (z, a) in C.__dict__.get('hojas', {})), min(Z, key=lambda z: ZONAS[z][1] - ZONAS[z][0]) if len(Z) > 1 else Z[0])
def tras(a, X0, X1, L=(1445., 1789.), S=1.65 * .69):
    """avances de la camara entre los que algo a tamano a queda tapado por la casa que va de L[0] a L[1]."""
    A = 1.65 * a; return (L[0] * S - X0 * A) / (S - A), (L[1] * S - X1 * A) / (S - A)
REJA, PASO = 48., 96.                                                          # los velos se prenden y se apagan en avances multiplos de PASO: asi muchos edificios comparten grupo y las piezas entran juntas (REJA: los que recortan contra una esquina)
def entero(Da, Db, paso=PASO): return max(0., math.floor(Da / paso) * paso), min(FIN, math.ceil(Db / paso) * paso)      # los avances redondeados hacia afuera
def velo(C, Da, Db, justo=False, paso=PASO):
    """grupo que se prende entre dos avances de la camara (uno solo para todo lo que entra y sale a la vez). justo: ni antes ni despues."""
    Da, Db = (max(0., Da), min(FIN, Db)) if justo else entero(Da, Db, paso)
    if Da <= 0 and Db >= FIN: return None
    R = C.__dict__.setdefault('velos', {}); K = (round(Da), round(Db))
    if K in R: return R[K]
    g = R[K] = C.L.group(); T = C.T; C.capas.append((g, 'fija'))               # todo lo del grupo entra completo a la pantalla (enlace de vista), por ancho que sea
    if Da > 0: T.toggle(.05, g, False); T.toggle(T0 + Da / VX + .006, g, True)
    if Db < FIN: T.toggle(T0 + Db / VX + (.006 if justo else 0.), g, False)      # las vistas seguidas cambian en el mismo instante
    return g
def mirada(C, D0, D1):
    """grupo prendido solo mientras la camara va de D0 a D1. Lo comparte todo lo que se dibuja por tramos: muros, letras, toldos."""
    if D0 <= 0 and D1 >= FIN: return None
    H, K, T = C.__dict__.setdefault('vistas_', {}), (max(0., D0), min(FIN, D1)), C.T
    if K not in H:
        g = H[K] = C.L.group()
        if K[0] > 0: T.toggle(.05, g, False); T.toggle(T0 + K[0] / VX + .006, g, True)
        if K[1] < FIN: T.toggle(T0 + K[1] / VX + .006, g, False)
    return H[K]
TRAMO = 192.
def miradas(F, x0, x1, a):
    """tramos del camino desde los que se ve lo que hay en el frente F entre x0 y x1: [(avance medio, grupo)]."""
    z, X0, X1 = ZONAS[F.zona] if F.zona else (0., FIN), F.X0 + x0 / E_, F.X0 + x1 / E_; Da, Db = max(z[0], F.Da, X0 - (ANCHO + 30 - F.W.V) / (E_ * a)), min(z[1], F.Db, X1 + (F.W.V + 30) / (E_ * a))
    return [((max(Da, TRAMO * i) + min(Db, TRAMO * (i + 1))) / 2, mirada(F.C, TRAMO * i, TRAMO * (i + 1))) for i in range(int(Da // TRAMO), math.ceil(Db / TRAMO))] if Db > Da else []
class Lado:
    """muro de lado en X, de a0 (cerca) a a1 (lejos). mira = 1: da hacia la derecha (se ve cuando la camara ya lo paso); -1: da hacia la izquierda (se ve antes de llegar).
    vuelo: cuanto antes (o despues) de quedar de canto sigue prendido, para que las escaleras y letreros que sobresalen no aparezcan de golpe: para entonces ya los tapa el frente de la casa."""
    def __init__(s, C, W, X, a0, a1, mira, zl, z0, paso=12, Da=0., Db=FIN, des=.62, A=None, zona=None, vuelo=0.):
        s.zona = zona; s.des = des; s.tope = (Da, Db); s.C, s.W, s.X, s.m, s.zl, s.z0, s.paso = C, W, X, mira, zl, z0, paso; s.A = A or [round(a0 - .01 * i, 2) for i in range(int(round((a0 - a1) * 100)) + 1)]; s.n = len(s.A) - 1
        fuera = lambda a: (W.V + 12) / (E_ * a) if mira > 0 else (ANCHO + 12 - W.V) / (E_ * a)      # a que distancia del muro sale de la pantalla esa columna
        if mira > 0: Da, Db = max(Da, X - 3), min(Db, X + fuera(a1))
        else: Da, Db = max(Da, X - fuera(a1)), min(Db, X + 3)
        s.Da, s.Db = max(0., Da), min(FIN, Db); s.ok = s.Db > s.Da + 1; s.Va, s.Vb = entero(s.Da - vuelo if mira > 0 else s.Da, s.Db + vuelo if mira < 0 else s.Db); s.v = velo(C, s.Va, s.Vb) if s.ok else None; s.T = []; s.V = s.vistas(fuera(a1)) if s.ok else []
        for i in range(s.n - 1, -1, -1) if s.ok else ():                       # del fondo hacia aca
            a = s.A[i + 1]; lejos = min(max(abs(s.Da - X), abs(s.Db - X)), fuera(a)); s.T.append(Tira(s, i, a, lejos, lejos * des))
    def vistas(s, tope, r=.70):
        """[(abertura, grupo)]: el muro visto cada vez mas abierto o mas cerrado. Lo que va contra el cielo (la cornisa) se dibuja una vez por vista, con la inclinacion justa, y solo una esta prendida."""
        ab = lambda D: abs(D - s.X); o1, o0 = min(tope, max(ab(s.Da), ab(s.Db))), max(42., 7. / (E_ * (s.A[0] - s.A[-1])), min(ab(s.Da), ab(s.Db))); n = max(1, math.ceil(math.log(o0 / o1) / math.log(r))); q = (o0 / o1) ** (1 / n); R = []
        for i in range(n):
            a, b = o1 * q ** i, o1 * q ** (i + 1); u, w = i == 0, i == n - 1                 # la 0 es la mas abierta
            D0, D1 = (0. if u else s.X - a, FIN if w else s.X - b) if s.m < 0 else (0. if w else s.X + b, FIN if u else s.X + a)      # en las puntas manda el velo del muro
            reja = lambda v, o: v if v in (0., FIN) else min(FIN, max(0., round(v / o) * o)); paso = lambda o: 24. if o < 130 else 48. if o < 330 else 96.      # mientras mas abierto, menos se nota: asi muchos muros comparten grupo
            D0, D1 = (reja(D0, paso(a)), reja(D1, paso(b))) if s.m < 0 else (reja(D0, paso(b)), reja(D1, paso(a)))
            if D1 <= D0: continue
            R.append((math.sqrt(a * b), mirada(s.C, D0, D1)))
        return R
    def __iter__(s): return iter(s.T)
class Tira:
    """tira i del muro: u = 0 en su orilla lejana (tamano a), u = 1 en la cercana (a + .01) con la camara a media distancia; u llega hasta s.e."""
    def __init__(s, M, i, a, lejos, dis):
        C, W = M.C, M.W; s.M, s.i, s.a = M, i, a; s.d = round(M.A[i] - a, 2); s.w = dis * E_ * s.d; s.e = lejos / dis + .5 / s.w; s.pl = hoja(C, M.zona, a, M.zl, M.v) if M.zona else Hoja(C, a, M.zl, M.Va, M.Vb, velo=M.v); s.z = M.z0 + (M.n - 1 - i) * M.paso; s.f = Foto(s.pl, M.zl, s.z); s.q0 = W.q(M.X, a); s.r = random.Random(int(M.X) * 100 + i)
    def foto(s, q):
        """donde se dibuja algo que llega hasta la columna q. Si vuela tanto que asoma por la esquina cuando el muro aun esta (o ya esta) tapado, va con su propio velo, mas largo."""
        M, C, W = s.M, s.M.C, s.M.W; k = E_ * (M.A[0] - s.a); d = M.m * (q - s.q0) - 1.2
        if k <= 0 or d <= 0: return s.f
        D = M.X - M.m * d / k; fin = M.X - M.m * ((ANCHO - W.V) if M.m > 0 else W.V) / (E_ * M.A[0])      # D: desde (o hasta) donde asoma; fin: cuando la esquina entra (o sale) de la pantalla
        if M.m > 0: Da, Db = max(D, fin, M.tope[0]), M.Vb
        else: Da, Db = M.Va, min(D, fin, M.tope[1])
        if Da >= M.Va and Db <= M.Vb: return s.f
        v = velo(C, Da, Db); R = s.__dict__.setdefault('fx', {})
        if v not in R: R[v] = Foto(hoja(C, M.zona or donde(C, s.a, *entero(Da, Db)), s.a, M.zl, v), M.zl, s.z)
        return R[v]
    def q(s, u, sal=0.): return s.q0 - s.M.m * s.w * u + s.M.m * sal * (s.a + s.d * u)      # sal: cuanto sobresale del muro hacia la calle (pixeles en a = 1)
    def y(s, h, u=0.): return s.M.W.y(h, s.a + s.d * u)
    def pon(s, P, c, dz=0, **k):
        """paralelogramo por tres esquinas A, B, D (la cuarta sale sola). A-B: a lo ancho."""
        f = s.foto((max if s.M.m > 0 else min)([p[0] for p in P] + [P[1][0] + P[2][0] - P[0][0]])); f.k.z = s.z + dz; A, B, D = [f.p(*p) for p in P]; hd = k.pop('hd', None); q = f.k if hd is None else f.k.sub(hd=hd); q.z = s.z + dz; return q.aff(SOLID, (B[0] + D[0]) / 2, (B[1] + D[1]) / 2, B[0] - A[0], B[1] - A[1], D[0] - A[0], D[1] - A[1], c, **k)
    def banda(s, h0, h1, c, dz=0, u0=0., u1=None, sal=0., liso=None, **k):
        """franja del muro entre dos alturas; sigue la fuga con la inclinacion de su media altura (liso: la de esa altura)."""
        u1 = s.e if u1 is None else u1; hm = (h0 + h1) / 2 if liso is None else liso; W = s.M.W; dy = (W.hc - hm) * s.d * (u1 - u0); a = s.a + s.d * u0; t, b = W.hz + (W.hc - h1) * a, W.hz + (W.hc - h0) * a
        if liso is None: d = (h1 - h0) / 2 * s.d * (u1 - u0) / 2; t -= d; b += d
        return s.pon(((s.q(u0, sal), b), (s.q(u1, sal), b + dy), (s.q(u0, sal), t)), c, dz, **k)
    def filo(s, h0, h1, c, dz=0, sal=0., **k):
        """como banda, pero con la inclinacion exacta en cada tramo del camino: para lo que se recorta contra el cielo."""
        w, e = s.w, s.e
        for o, g in s.M.V: s.w = o * E_ * s.d; s.e = 1.22 + .5 / s.w; s.banda(h0, h1, c, dz, sal=sal, **({'gr': [g]} if g else {}), **k)
        s.w, s.e = w, e
    def repisa(s, h, s0, s1, c, dz=0, u0=0., u1=None, **k):
        """superficie plana a la altura h que sobresale de s0 a s1 (el asiento de una cornisa, el piso de un balcon)."""
        u1 = s.e if u1 is None else u1; return s.pon(((s.q(u0, s0), s.y(h, u0)), (s.q(u0, s1), s.y(h, u0)), (s.q(u1, s0), s.y(h, u1))), c, dz, **k)
    def cara(s, h0, h1, s0, s1, c, dz=0, u=0., **k):
        """cara que mira a la camara (canto de algo que sobresale o se mete) en la orilla u."""
        a, b, y0, y1 = s.q(u, s0), s.q(u, s1), s.y(h0, u), s.y(h1, u); return s.pon(((a, y0), (b, y0), (a, y1)), c, dz, **k)
def tramos(h0, h1, fn, tol=.022, paso=9.):
    """parte una altura en franjas de color casi parejo: [(h0, h1, color)]."""
    n = max(1, int(round((h1 - h0) / paso))); H = [h0 + (h1 - h0) * i / n for i in range(n + 1)]; K = [fn((a + b) / 2) for a, b in zip(H, H[1:])]; R, i = [], 0
    while i < n:
        j = i + 1; lo, hi = list(K[i]), list(K[i])
        while j < n:
            l2, h2 = [min(a, b) for a, b in zip(lo, K[j])], [max(a, b) for a, b in zip(hi, K[j])]
            if max(b - a for a, b in zip(l2, h2)) > tol: break
            lo, hi = l2, h2; j += 1
        m = K[i:j]; R.append((H[i], H[j], tuple(sum(c[q] for c in m) / len(m) for q in range(3)))); i = j
    return R
class Frente:
    """frente de una casa entre X0 y X1, a distancia a. Se dibuja en su propia medida: x = pixeles desde la orilla izquierda, h = altura. Cada cosa va en su plano (da: mas cerca que el muro, -da: metida),
    y las orillas de lo que sobresale o se mete se ven solas al pasar porque cada plano corre distinto."""
    def __init__(s, C, W, X0, X1, a, zl, z0, sal=.03, zona=None, hasta=FIN, desde=0.):
        s.zona = zona
        s.C, s.W, s.X0, s.X1, s.a, s.zl, s.z0 = C, W, X0, X1, a, zl, z0; s.L = (X1 - X0) * E_; s.P = {}; s.S = {}
        b = round(a - .01, 2); s.Da, s.Db = max(0., desde, X0 - (ANCHO + 14 - W.V) / (E_ * b)), min(FIN, hasta, X1 + (W.V + 14) / (E_ * b)); s.ok = s.Db > s.Da; s.v = velo(C, s.Da, s.Db)      # b: el plano mas lejano es el que entra antes y sale despues
    def pl(s, da=0., v=None):
        a = round(s.a + da, 2); v = s.v if v is None else v; K = a if v == s.v else (a, v)
        if K not in s.P:
            if s.zona: H = hoja(s.C, s.zona, a, s.zl, v)
            else:                                                              # un plano por distancia; cada velo solo prende lo suyo
                if a not in s.S: s.S[a] = Hoja(s.C, a, s.zl, *entero(s.Da, s.Db), velo=False)
                H = copy.copy(s.S[a]); H.vl = v or False
            s.P[K] = Foto(H, s.zl, s.z0)
        return s.P[K], a
    def esquinas(s, x0, x1, da):
        """[Dmin, Dmax]: avances desde los que el pedazo x0..x1 de un plano metido no rebasa las esquinas de su casa. None: nunca las rebasa."""
        a, b = s.a, round(s.a + da, 2); k = E_ * (a - b); lo, hi = s.X0 - x0 * b / k, s.X0 + (s.L * a - x1 * b) / k; A, B = lo > s.Da + 30, hi < s.Db - 30      # 30 de avance son medio pixel: no se nota
        return (math.ceil(lo / REJA) * REJA if A else 0., math.floor(hi / REJA) * REJA if B else FIN) if A or B else None
    def dentro(s, x0, x1, da, paso=8.):
        """un pedazo metido, en tajadas: cada una se apaga al llegar a la esquina. Si no, visto desde el otro lado se asomaria encima del muro que da la vuelta."""
        a, b = s.a, round(s.a + da, 2); k = E_ * (a - b); i0, i1 = (s.X0 - s.Da) * k / b, (s.L * a - (s.Db - s.X0) * k) / b; U = [x0]
        while U[-1] < x1 - .01: u = U[-1]; U.append(min(x1, u + paso if u < i0 or u >= i1 else max(u + paso, i1)))
        return [(u, w + (.4 if w < x1 else 0), s.esquinas(u, w, da)) for u, w in zip(U, U[1:])]
    def r(s, x0, x1, h0, h1, c, da=0., z=0, rot=0, hd=None, i=SOLID, v=None, **k):
        """rectangulo."""
        if da < 0 and v is None and s.esquinas(x0, x1, da):
            for u, w, V in s.dentro(x0, x1, da):
                if V is None: s.r(u, w, h0, h1, c, da, z, rot, hd, i, v=s.v or False, **k)
                elif V[1] > V[0]: s.r(u, w, h0, h1, c, da, z, rot, hd, i, v=velo(s.C, *V, paso=REJA) or False, **k)
            return
        f, a = s.pl(da, v); q = f.k if hd is None else f.k.sub(hd=hd); q.z = s.z0 + z + s.hondo(da); X, Y, W = f.pl.X, f.pl.Y, s.W; u0, u1 = X(W.q(s.X0 + x0 / E_, a)), X(W.q(s.X0 + x1 / E_, a)); return q.box(u0, Y(W.y(h0, a)), u1, Y(W.y(h1, a)), c, **k)
    def hondo(s, da): return int(round(da * 1500)) if da < 0 else 0            # lo metido va detras del muro, que deja huecos de verdad
    def p(s, x, h, da=0.): f, a = s.pl(da); return f.p(s.W.q(s.X0 + x / E_, a), s.W.y(h, a))
    def linea(s, P, w, c, da=0., z=0, **k):
        f, a = s.pl(da); f.k.z = s.z0 + z + s.hondo(da)
        for A, B in zip(P, P[1:]): f.k.line(*s.p(*A, da), *s.p(*B, da), w * a / E_, c, **k)
    def cuad(s, A, B, C, D, c, da=0., z=0, **k): f, a = s.pl(da); f.k.z = s.z0 + z + s.hondo(da); return f.k.quad(*[s.p(*q, da) for q in (A, B, C, D)], c, **k)
    def disco(s, x, h, r, c, da=0., z=0, rh=None, **k):
        V = s.esquinas(x - r, x + r, da) if da < 0 else None
        if V and V[1] <= V[0]: return
        f, a = s.pl(da, (velo(s.C, *V, paso=REJA) or False) if V else None); f.k.z = s.z0 + z + s.hondo(da); return f.k.disc(*s.p(x, h, da), r * a / E_, c, ry=None if rh is None else rh * a / E_, **k)
    def brillo(s, x, h, rx, rh, c, v=.4, da=0., z=0, **k): f, a = s.pl(da); f.k.z = s.z0 + z + s.hondo(da); return f.k.glow(*s.p(x, h, da), rx * a / E_, rh * a / E_, c, ch=s.C.ve(v), **k)
    def velar(s, x0, x1, h0, h1, c, v=.4, da=0., z=0, hacia='abajo', **k):
        """degradado: fuerte del lado que se dice y nada del otro."""
        f, a = s.pl(da); f.k.z = s.z0 + z + s.hondo(da); A, B, D = {'abajo': ((x0, h0), (x1, h0), (x0, h1)), 'arriba': ((x1, h1), (x0, h1), (x1, h0)), 'izq': ((x0, h1), (x0, h0), (x1, h1)), 'der': ((x1, h0), (x1, h1), (x0, h0))}[hacia]; return f.k.lin(s.p(*A, da), s.p(*B, da), s.p(*D, da), c, ch=s.C.ve(v), **k)
    def caja(s, x0, x1, h0, h1, frente, lado, abajo=None, da=.01, z=0, encima=None):
        """algo que sobresale del muro da: su cara de enfrente y, un plano atras, el canto de los lados, el de abajo y el de encima."""
        n = max(1, int(round(da * 100)))
        for i in range(n):
            e = i * .01; s.r(x0, x1, h0, h1, lado, e, z + 3 * i)
            if abajo and h0 > s.W.hc: d = (h0 - s.W.hc) * .012 / s.a + 1; s.r(x0, x1, h0, h0 + d, abajo, e, z + 3 * i + 1)
            if encima and h1 < s.W.hc: d = (s.W.hc - h1) * .012 / s.a + 1; s.r(x0, x1, h1 - d, h1, encima, e, z + 3 * i + 1)
        s.r(x0, x1, h0, h1, frente, da, z + 3 * n)
def huecos(L, vanos):
    """parte una franja 0..L en los pedazos que dejan libres los vanos [(x0, x1)]."""
    R, x = [], 0.
    for a, b in sorted(vanos):
        if a > x + .1: R.append((x, a))
        x = max(x, b)
    return R + ([(x, L)] if x < L - .1 else [])
def junta_planos(C, lam=40.):
    """un plano por distancia y por lugar gasta un grupo y un trigger cada uno. Dos lugares que tienen la misma distancia comparten plano si por eso no se mueven muchas piezas de mas (lam: piezas por cuadro que vale un grupo)."""
    H = C.__dict__.get('hojas', {}); L = C.L; n = defaultdict(list); P = {h.g for h in H.values()}; tot = 0
    for o in L.new:
        for g in groups(o):
            if g in P: n[g].append(o)
    mv = {int(o['51']): o for o in L.new if o['1'] == '901' and o.get('58') == '1' and int(o['51']) in P}; por = defaultdict(list); [por[a].append(h) for (z, a), h in H.items()]
    d0 = lambda h: h.Da if h.Da > 0 else -.004 * VX; fuera = set()
    for a, v in por.items():
        v.sort(key=lambda h: h.Da); v = [h for h in v if h.ok]
        while len(v) > 1:
            q = []
            for i in range(len(v)):
                for j in range(i + 1, len(v)): A, B = v[i], v[j]; w = max(A.Db, B.Db) - min(A.Da, B.Da); q.append(((len(n[A.g]) * (w - A.Db + A.Da) + len(n[B.g]) * (w - B.Db + B.Da)) / FIN, i, j))
            c, i, j = min(q)
            if c > lam: break
            A, B = v[i], v[j]; d = A.k * (d0(B) - d0(A))                       # el que empieza antes se queda con las piezas del otro, corridas a donde estarian desde entonces
            for o in n[B.g]: o['2'] = num(f(o, 2) - d); o['57'] = '.'.join(str(A.g if g == B.g else g) for g in groups(o))
            n[A.g] += n[B.g]; A.Db = max(A.Db, B.Db); A.tb = T0 + A.Db / VX; fuera.add(B.g); v.pop(j); tot += 1
            if A.g in mv: mv[A.g]['10'] = num(round(A.tb - A.ta + .02, 3))
    L.new[:] = [o for o in L.new if not (o['1'] == '901' and o.get('58') == '1' and int(o['51']) in fuera)]; print('  calle: planos', len(P), 'juntados', tot)
