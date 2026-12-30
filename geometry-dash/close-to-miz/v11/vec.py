"""Motor de dibujo nitido: poligonos de borde duro (triangulos y paralelogramos), camara 3D y pintor de atras hacia delante."""
from shot import *
def V(*a): return tuple(float(x) for x in a)
def vsub(a, b): return tuple(x - y for x, y in zip(a, b))
def vadd(a, b): return tuple(x + y for x, y in zip(a, b))
def vmul(a, k): return tuple(x * k for x in a)
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def unit(a):
    d = math.sqrt(dot(a, a)) or 1; return tuple(x / d for x in a)
def lerp(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def enc(c):
    """color final (0..1) -> HSV relativo a un canal rojo en reposo (M): queda margen de brillo para los golpes."""
    c = tuple(max(0, min(1, v)) for v in c); h, s, v = rgb2hsv(c); h = (h + 180) % 360 - 180
    return f"{int(round(h))}a{num(round(s, 2))}a{num(round(min(2, v / M), 2))}a0a0"
def area2(P): return sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
def grow_poly(P, d):
    """engorda un poligono d unidades (bisectriz limitada)."""
    if area2(P) < 0: P = P[::-1]
    n = len(P); out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u, v = unit(vsub(b, a)), unit(vsub(c, b)); n1, n2 = (u[1], -u[0]), (v[1], -v[0]); m = (n1[0] + n2[0], n1[1] + n2[1]); q = m[0] ** 2 + m[1] ** 2
        k = 0 if q < 1e-9 else min(2.2, 2 / q) * d; out.append((b[0] + m[0] * k, b[1] + m[1] * k))
    return out
def clean(P, e=.02):
    out = []
    for p in P:
        if not out or math.dist(p, out[-1]) > e: out.append(p)
    while len(out) > 2 and math.dist(out[0], out[-1]) <= e: out.pop()
    q = []; n = len(out)
    for i in range(n):
        a, b, c = out[i - 1], out[i], out[(i + 1) % n]; cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if abs(cr) > 1e-4 * (1 + math.dist(a, b) * math.dist(b, c)): q.append(b)
    return q
def bez(p0, p1, p2, p3, n=8): return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3)) for t in [i / n for i in range(1, n + 1)]]
def curve(P, n=6, closed=True):
    """curva suave (Catmull-Rom) que pasa por los puntos; un punto con tercer valor 1 es esquina viva."""
    N = len(P); out = []; R = range(N) if closed else range(N - 1); g = lambda i: P[i % N] if closed else P[max(0, min(N - 1, i))]
    for i in R:
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); t1 = (0, 0) if len(b) > 2 and b[2] else ((c[0] - a[0]) / 2, (c[1] - a[1]) / 2); t2 = (0, 0) if len(c) > 2 and c[2] else ((d[0] - b[0]) / 2, (d[1] - b[1]) / 2); out.append((b[0], b[1]))
        if len(b) > 2 and b[2] and len(c) > 2 and c[2]: continue
        for j in range(1, n): t = j / n; h1, h2, h3, h4 = 2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t; out.append((h1 * b[0] + h2 * t1[0] + h3 * c[0] + h4 * t2[0], h1 * b[1] + h2 * t1[1] + h3 * c[1] + h4 * t2[1]))
    if not closed: out.append(P[-1][:2])
    return out
def simp(P, e=.35):
    """quita vertices que casi no cambian la forma (Douglas-Peucker en poligono cerrado)."""
    if len(P) < 5: return P
    def dp(a, b):
        if b - a < 2: return []
        A, B = Q[a], Q[b]; L_ = math.dist(A, B); m, k = 0, None
        for i in range(a + 1, b):
            p = Q[i]; d = abs((B[0] - A[0]) * (A[1] - p[1]) - (A[0] - p[0]) * (B[1] - A[1])) / L_ if L_ > 1e-9 else math.dist(A, p)
            if d > m: m, k = d, i
        return dp(a, k) + [k] + dp(k, b) if m > e else []
    i0 = max(range(len(P)), key=lambda i: math.dist(P[i], P[0])); Q = list(P) + [P[0]]; K = [0] + dp(0, i0) + [i0] + dp(i0, len(P)); return [Q[i] for i in K]
class Ink:
    """pintor sobre una capa Lay. Cada forma queda por encima de la anterior (z sube sola). gr: grupos extra; ch: canal."""
    lim = None                                                                # medio ancho y medio alto que se llegan a ver: lo que se sale mucho se recorta (el juego no dibuja una pieza cuyo centro queda lejos de la pantalla)
    def __init__(s, la, z=-900, seam=.22): s.la, s.z, s.seam, s.gr, s.ch, s.hd = la, z, seam, [], None, None
    def sub(s, gr=None, ch=None, z=None, la=None, hd=None):
        q = Ink(la or s.la, s.z if z is None else z, s.seam); q.gr = s.gr + (gr if isinstance(gr, list) else [gr] if gr else []); q.ch = ch if ch is not None else s.ch; q.hd = hd if hd is not None else s.hd; return q
    def _kw(s, k):
        kw = dict(zo=k.pop('zo', s.z)); g = s.gr + (k['gr'] if isinstance(k.get('gr'), list) else [k['gr']] if k.get('gr') else []); k.pop('gr', None)
        if g: kw['gr'] = g
        c = k.pop('ch', s.ch)
        if c is not None: kw['ch'] = c
        h = k.pop('hd', s.hd)
        if h is not None: kw['hd'] = h
        kw.update(k); return kw
    def _c(s, o, c):
        if o is not None and c is not None: o['41'] = '1'; o['43'] = enc(c)
        return o
    def aff(s, i, cx, cy, ax, ay, bx, by, c, w=30, h=30, **k): return s._c(s.la.aff(i, cx, cy, ax, ay, bx, by, None, w, h, **s._kw(k)), c)
    def _tri(s, A, B, C, c, kw, inn=(0, 0, 0)):
        """triangulo con el angulo recto de la textura en B; el lado blando es A-C. inn: que lados (AB,BC,CA) dan a otra pieza del mismo color: se pasan un poco para que no quede rendija."""
        if any(inn):
            e = s.seam + .10 * max(math.dist(A, B), math.dist(B, C)) / 30; A, B, C = push((A, B, C), [e if q else 0 for q in inn])
        ax, ay, bx, by = B[0] - A[0], B[1] - A[1], C[0] - B[0], C[1] - B[1]; la, lb = math.hypot(ax, ay), math.hypot(bx, by)
        if la < .05 or lb < .05 or abs(ax * by - ay * bx) < .02: return None
        return s.aff(TRI, (A[0] + C[0]) / 2, (A[1] + C[1]) / 2, ax, ay, bx, by, c, **dict(kw))
    def tri(s, A, B, C, c, soft=None, **k):
        """soft: indice del vertice opuesto al lado que da a otro triangulo (0 A,1 B,2 C)."""
        P = [A, B, C]
        if s.lim and any(abs(p[0]) > s.lim[0] * 1.02 or abs(p[1]) > s.lim[1] * 1.02 for p in P):
            R = clean(recorta_caja(P, *s.lim))
            if len(R) < 3: return None
            if len(R) > 3: W = cuna(P, soft, R, *s.lim) if soft is not None else None
            if len(R) > 3 and W is None: s.poly(R, c, step=0, **k); return None
            P, soft = R if len(R) == 3 else W, None
        if soft is None: L_ = [math.dist(P[(i + 1) % 3], P[(i + 2) % 3]) for i in range(3)]; soft = max(range(3), key=lambda i: L_[i])
        s.z += 0; return s._tri(P[(soft + 2) % 3], P[soft], P[(soft + 1) % 3], c, k)
    def quad(s, A, B, C, D, c, **k):
        """cuadrilatero convexo: un paralelogramo si lo es; si no, el paralelogramo mayor que cabe mas un triangulo."""
        e = s.seam; ax, ay, bx, by = B[0] - A[0], B[1] - A[1], D[0] - A[0], D[1] - A[1]; miss = math.hypot(C[0] - B[0] - bx, C[1] - B[1] - by)
        if miss < .35: return s.aff(SOLID, A[0] + (ax + bx) / 2, A[1] + (ay + by) / 2, ax, ay, bx, by, c, **k)
        P = [A, B, C, D]                                              # dos lados paralelos: trapecio
        for r in range(2):
            a, b, q, d = P[r:] + P[:r]; u, v = vsub(b, a), vsub(q, d); lu, lv = math.hypot(*u), math.hypot(*v)
            if lu > .1 and lv > .1 and abs(u[0] * v[1] - u[1] * v[0]) < .012 * lu * lv and u[0] * v[0] + u[1] * v[1] > 0:
                if lu > lv: a, b, q, d, u, v = d, q, b, a, v, u        # ahora a-b es el corto y d-q el largo
                w = vsub(d, a); s.aff(SOLID, a[0] + (u[0] + w[0]) / 2, a[1] + (u[1] + w[1]) / 2, *u, *w, c, **dict(k)); m = vadd(d, u); lu = math.hypot(*u)
                if math.dist(m, q) < .15: return None
                h = min(lu * .5, 2.2 * e + .2 * math.dist(b, q) / 30); m = vsub(m, vmul(u, h / lu)) if lu > .05 else m; return s._tri(b, q, m, c, k)
        s._tri(C, B, A, c, k, (0, 0, 1)); return s._tri(A, D, C, c, k, (0, 0, 1))
    def poly(s, P, c, e=.0, step=1, **k):
        """poligono cualquiera; vuelve con los objetos por encima de lo anterior."""
        P = clean(simp(P, e) if e else P); s.z += step
        if len(P) < 3: return
        if len(P) == 3: s.tri(*P, c, **k); return
        if area2(P) < 0: P = P[::-1]
        if len(P) == 4 and convex(P): s.quad(*P, c, **k); return
        for A, B, C, q in tris(P): s._tri(A, B, C, c, k, q)
    def rect(s, x, y, w, h, c, rot=0, step=1, **k): s.z += step; return s._c(s.la.rect(x, y, w, h, None, rot=rot, **s._kw(k)), c)
    def box(s, x0, y0, x1, y1, c, **k): return s.rect((x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0), abs(y1 - y0), c, **k)
    def disc(s, x, y, r, c, ry=None, rot=0, step=1, **k): s.z += step; return s._c(s.la.put(DISC, x, y, r / 15, (ry or r) / 15, None, rot=rot, **s._kw(k)), c)
    def edisc(s, cx, cy, ax, ay, bx, by, c, step=1, **k):
        """elipse con semiejes a y b cualesquiera (rueda en perspectiva)."""
        s.z += step; return s.aff(DISC, cx, cy, 2 * ax, 2 * ay, 2 * bx, 2 * by, c, **k)
    def line(s, x0, y0, x1, y1, w, c, step=1, **k): s.z += step; return s._c(s.la.line(x0, y0, x1, y1, w, None, **s._kw(k)), c)
    def path(s, P, w, c, closed=False, step=1, **k):
        s.z += step
        for a, b in zip(P, P[1:] + (P[:1] if closed else [])): s.line(*a, *b, w, c, step=0, **dict(k))
    def glow(s, x, y, rx, ry, c, rot=0, step=1, **k): s.z += step; return s._c(s.la.glow(x, y, rx, ry, None, rot=rot, **s._kw(k)), c)
    def lin(s, A, B, D, c, step=1, **k):
        """degradado en paralelogramo: fuerte en el lado A-B y se apaga hacia D (A + (D-A))."""
        s.z += step; ux, uy, vx, vy = B[0] - A[0], B[1] - A[1], D[0] - A[0], D[1] - A[1]; return s.aff(LIN, A[0] + (ux + vx) / 2, A[1] + (uy + vy) / 2, ux, uy, vx, vy, c, **k)
    def dib(s, name, x=0, y=0, k=1.0, col=None, ch=None, gr=None, flipx=False, skip=(), only=None, gain=1.0, ky=1.0, hd=None, amin=0, vmin=0, chico=None):
        """estampa un dibujo trazado (arte/*.json). col: {tag: rampa o color o funcion(tono)}; ch/gr: canal o grupo por tag. chico: (area, grupo, otro) manda las piezas pequenas a un grupo y las demas a otro, para no escalar las que ya no se ven cuando el dibujo se aleja."""
        col, ch, gr = {**PAL, **(col or {})}, ch or {}, gr or {}; n0 = s.la.n; f = -k if flipx else k; k = k * ky
        for q in dibujo(name):
            t = q['tag']
            if t in skip or (only and t not in only): continue
            if vmin and q['v'] < vmin and t not in ('base', 'silueta'): continue                                 # tonos casi negros sobre la silueta negra: no se distinguen
            if amin and 'T' in q and k * k * sum(abs((a[2] - a[0]) * (a[5] - a[1]) - (a[4] - a[0]) * (a[3] - a[1])) for a in q['T']) / 2 < amin: continue
            c = col.get(t, col['*']); c = c(q['v']) if callable(c) else ramp(q['v'], c) if isinstance(c, str) else c; kw = {}
            if gain != 1: c = tuple(v * gain for v in c)
            if hd is not None: kw['hd'] = hd
            if t in ch: kw['ch'] = ch[t]
            if t in gr: kw['gr'] = gr[t]
            s.z += 1
            g_ = kw.get('gr'); g_ = g_ if isinstance(g_, list) else [g_] if g_ else []
            for ax, ay, bx, by, cx, cy, m in q.get('T', ()):
                if chico: kw = {**kw, 'gr': g_ + ([chico[1] if abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) * k * k / 2 < chico[0] else chico[2]])}
                s._tri((x + ax * f, y + ay * k), (x + bx * f, y + by * k), (x + cx * f, y + cy * k), c, kw, (m & 1, m & 2, m & 4))
            if 'P' in q: P = [(x + a * f, y + b * k) for a, b in q['P']]; s.path(P, q['w'] * abs(k), c, step=0, **kw)
        return s.la.n - n0
_DIB = {}
def dibujo(n):
    if n not in _DIB: import json; _DIB[n] = json.load(open(HERE + '/arte/' + n + '.json'))
    return _DIB[n]
PAL = {'*': 'gris', 'chapa': 'azul', 'cristal': 'gris', 'negro': 'gris', 'llanta': 'gris', 'interior': 'gris', 'base': (.002, .004, .012), 'matricula': (.62, .78, 1), 'faro': (.62, .82, 1), 'drl': (1, 1, 1), 'piloto': (1, .10, .36), 'silueta': (.004, .006, .020), 'piel': 'piel', 'pelo': 'pelo', 'ojos': (.02, .015, .06), 'labios': (.86, .16, .32), 'gorra': 'rosa', 'ropa': 'azul', 'pantalon': 'tela', 'zapato': 'gris', 'objeto': (.86, .95, 1)}
def convex(P):
    n = len(P); sg = [(P[(i + 1) % n][0] - P[i][0]) * (P[(i + 2) % n][1] - P[(i + 1) % n][1]) - (P[(i + 1) % n][1] - P[i][1]) * (P[(i + 2) % n][0] - P[(i + 1) % n][0]) for i in range(n)]; return all(v > -1e-6 for v in sg) or all(v < 1e-6 for v in sg)
def push(T, E, lim=1.5):
    """mueve hacia fuera los lados AB, BC, CA la distancia E[i] (los demas quedan en su recta)."""
    sg = 1 if area2(T) > 0 else -1; L_ = []
    for i in range(3): a, b = T[i], T[(i + 1) % 3]; u = unit(vsub(b, a)); n = (u[1] * sg, -u[0] * sg); L_.append((a[0] + n[0] * E[i], a[1] + n[1] * E[i], u))
    out = []
    for i in range(3):
        (x1, y1, u), (x2, y2, v) = L_[i - 1], L_[i]; d = u[0] * v[1] - u[1] * v[0]; p = T[i]
        if abs(d) < .02: out.append(p); continue
        t = ((x2 - x1) * v[1] - (y2 - y1) * v[0]) / d; q = (x1 + u[0] * t, y1 + u[1] * t); m = math.dist(p, q); k = lim * max(E) / m if m > lim * max(E) else 1; out.append(lerp(p, q, k))
    return out
def ears(P):
    """triangulacion por orejas eligiendo siempre el triangulo mas gordo (evita astillas)."""
    P = list(P)
    if area2(P) < 0: P.reverse()
    idx = list(range(len(P))); out = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); mem = {}
    def q(i, j, k):
        if (i, j, k) in mem: return mem[i, j, k]
        A, B, C = P[i], P[j], P[k]; ar = cr(A, B, C)
        if ar <= 1e-9: v = -1
        else: v = ar / (math.dist(A, B) ** 2 + math.dist(B, C) ** 2 + math.dist(A, C) ** 2)
        mem[i, j, k] = v; return v
    while len(idx) > 3:
        n = len(idx); cand = sorted(((q(idx[m - 1], idx[m], idx[(m + 1) % n]), m) for m in range(n)), reverse=True); done = False
        for v, m in cand:
            if v <= 0: break
            i, j, k = idx[m - 1], idx[m], idx[(m + 1) % n]
            if any(cr(P[i], P[j], P[o]) >= -1e-9 and cr(P[j], P[k], P[o]) >= -1e-9 and cr(P[k], P[i], P[o]) >= -1e-9 for o in idx if o not in (i, j, k)): continue
            out.append((P[i], P[j], P[k])); idx.pop(m); done = True; break
        if not done: break
    if len(idx) == 3: out.append(tuple(P[i] for i in idx))
    return out
def recorta_caja(P, W, H):
    """parte de un poligono convexo que cae dentro de la caja centrada de medio ancho W y medio alto H."""
    for i, v, sg in ((0, W, 1), (0, W, -1), (1, H, 1), (1, H, -1)):
        Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            da, db = v - sg * a[i], v - sg * b[i]
            if da >= 0: Q.append(tuple(a[:2]))
            if (da > 0 > db) or (da < 0 < db): t = da / (da - db); Q.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        P = Q
        if not P: break
    return P
def cuna(P, i, R, W, H):
    """cuna que sale del vertice i: el mismo angulo con la base mas cerca, lo justo para tapar R, y el centro de la pieza (mitad del lado largo) lo mas cerca posible de la pantalla. Asi no hace falta partirla."""
    v, a, b = P[i], P[(i + 1) % 3], P[(i + 2) % 3]; best = None
    for q in range(180):
        n = (math.cos(math.radians(2 * q)), math.sin(math.radians(2 * q))); d = max(n[0] * p[0] + n[1] * p[1] for p in R) - n[0] * v[0] - n[1] * v[1]; da, db = (n[0] * (p[0] - v[0]) + n[1] * (p[1] - v[1]) for p in (a, b))
        if da <= 1e-6 or db <= 1e-6 or d > da * 1.0001 or d > db * 1.0001: continue
        T = [v] + [tuple(v[k] + (p[k] - v[k]) * d / e for k in (0, 1)) for p, e in ((a, da), (b, db))]; L_ = [math.dist(T[(k + 1) % 3], T[(k + 2) % 3]) for k in range(3)]; s = max(range(3), key=lambda k: L_[k]); m = [(T[(s + 1) % 3][k] + T[(s + 2) % 3][k]) / 2 for k in (0, 1)]; f = max(0, abs(m[0]) - W, abs(m[1]) - H) * 10 + max(L_) * .1
        if best is None or f < best[0]: best = (f, T)
    return best and best[1]
def tris(P):
    """triangula: (A,B,C, lados interiores AB,BC,CA); el lado blando A-C es interior siempre que se puede."""
    n = len(P); idx = {tuple(p): i for i, p in enumerate(P)}; out = []
    for T in ears(P):
        I = [idx[tuple(p)] for p in T]; inn = [(I[k] - I[(k + 1) % 3]) % n not in (1, n - 1) for k in range(3)]; ln = [math.dist(T[k], T[(k + 1) % 3]) for k in range(3)]; k = max(range(3), key=lambda k: (inn[k], ln[k] if inn[k] else -ln[k])); A, C, B = T[k], T[(k + 1) % 3], T[(k + 2) % 3]; out.append((A, B, C, (inn[(k + 2) % 3], inn[(k + 1) % 3], inn[k])))
    return out
class Cam3:
    """camara sin cabeceo por defecto: (cx,cy) es el punto de fuga en pantalla. Mundo: x derecha, y arriba, z hacia delante."""
    def __init__(s, pos=(0, 1.2, 0), yaw=0, pitch=0, roll=0, f=300, cx=0, cy=0): s.p, s.f, s.cx, s.cy = pos, f, cx, cy; a, b, r = map(math.radians, (yaw, pitch, roll)); fw = (math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)); rt = (math.cos(a), 0, -math.sin(a)); up = cross(fw, rt); cr, sr = math.cos(r), math.sin(r); s.r, s.u, s.d = tuple(rt[i] * cr + up[i] * sr for i in range(3)), tuple(up[i] * cr - rt[i] * sr for i in range(3)), fw
    def view(s, P): q = vsub(P, s.p); return (dot(q, s.r), dot(q, s.u), dot(q, s.d))
    def __call__(s, P): x, y, z = s.view(P); z = max(z, .02); return (s.cx + s.f * x / z, s.cy + s.f * y / z)
    def depth(s, P): return s.view(P)[2]
    def clip(s, Ps, near=.12):
        """poligono 3D -> 2D recortado por delante de la camara."""
        Q = [s.view(p) for p in Ps]; out = []
        for i, a in enumerate(Q):
            b = Q[(i + 1) % len(Q)]
            if a[2] >= near: out.append(a)
            if (a[2] >= near) != (b[2] >= near): k = (near - a[2]) / (b[2] - a[2]); out.append(lerp(a, b, k))
        return [(s.cx + s.f * x / z, s.cy + s.f * y / z) for x, y, z in out]
RAMP = {'azul': ((0, (.002, .005, .018)), (.18, (.006, .018, .085)), (.42, (.018, .085, .40)), (.62, (.05, .23, .86)), (.80, (.26, .55, 1)), (1, (.86, .95, 1))),
        'rosa': ((0, (.012, .002, .016)), (.18, (.075, .008, .060)), (.42, (.36, .022, .19)), (.62, (.86, .08, .36)), (.80, (1, .38, .60)), (1, (1, .90, .95))),
        'gris': ((0, (.004, .006, .016)), (.18, (.016, .024, .062)), (.42, (.07, .11, .24)), (.62, (.22, .33, .58)), (.80, (.50, .66, .92)), (1, (.92, .97, 1)))}
RAMP['piel'] = ((0, (.03, .010, .035)), (.18, (.16, .055, .13)), (.42, (.48, .20, .27)), (.62, (.84, .46, .44)), (.80, (1, .72, .62)), (1, (1, .94, .90)))
RAMP['pelo'] = ((0, (.010, .004, .022)), (.18, (.040, .016, .085)), (.42, (.14, .06, .28)), (.62, (.36, .18, .62)), (.80, (.62, .46, .95)), (1, (.92, .86, 1)))
RAMP['tela'] = ((0, (.004, .006, .016)), (.18, (.012, .018, .050)), (.42, (.045, .072, .17)), (.62, (.14, .21, .42)), (.80, (.36, .50, .80)), (1, (.80, .90, 1)))
def ramp(v, n='azul'):
    R = RAMP[n] if isinstance(n, str) else n; v = max(0, min(1, v))
    for (a, c), (b, d) in zip(R, R[1:]):
        if v <= b: return mix(c, d, (v - a) / (b - a))
    return R[-1][1]
