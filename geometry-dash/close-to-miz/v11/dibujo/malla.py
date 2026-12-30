"""Mallas y camara para los modelos 3D propios (metros; x derecha, y arriba, z adelante) y su G-buffer."""
import numpy as np, ctypes, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); _l = ctypes.CDLL(HERE + '/ras.so')
A = np.asarray
def tab(T):
    """interpolacion suave monotona (Fritsch-Carlson) de una tabla (z, valor), vectorial."""
    T = sorted(T); x, y = A([t[0] for t in T], float), A([t[1] for t in T], float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1): m[i] = 0 if d[i - 1] * d[i] <= 0 else 3 * (h[i] + h[i - 1]) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i])
    def g(z):
        z = np.clip(np.asarray(z, float), x[0], x[-1]); i = np.clip(np.searchsorted(x, z, 'right') - 1, 0, len(h) - 1); t = (z - x[i]) / h[i]; return (2 * t ** 3 - 3 * t * t + 1) * y[i] + (t ** 3 - 2 * t * t + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t * t) * y[i + 1] + (t ** 3 - t * t) * h[i] * m[i + 1]
    return g
class Mesh:
    def __init__(s): s.V, s.N, s.T, s.M, s.n = [], [], [], [], 0
    def add(s, V, T, m, N=None):
        """m: numero de material o array por triangulo. N: normales por vertice (si no, suavizadas)."""
        V = A(V, float); T = A(T, int)
        if N is None:
            fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
            for k in range(3): np.add.at(N, T[:, k], fn)
        N = A(N, float); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); s.V.append(V); s.N.append(N); s.T.append(T + s.n); s.M.append(np.broadcast_to(A(m, np.uint8), (len(T),)).copy()); s.n += len(V); return s
    def grid(s, P, m, flip=False, keep=None):
        """P: (a,b,3) rejilla de puntos. m: material o funcion(centros)->materiales; keep: funcion(centros)->bool"""
        a, b = P.shape[:2]; I = np.arange(a * b).reshape(a, b); q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
        if flip: q = q[:, ::-1]
        T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); V = P.reshape(-1, 3); c = V[T].mean(1); du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = np.cross(du, dv).reshape(-1, 3) * (-1 if flip else 1); bad = np.linalg.norm(N, axis=1) < 1e-12; N[bad] = (0, 1, 0)
        if keep is not None: k = keep(c); T, c = T[k], c[k]
        return s.add(V, T, m(c) if callable(m) else m, N)
    def box(s, c, d, m, R=None):
        c, d = A(c, float), A(d, float) / 2
        for ax in range(3):
            for sg in (-1, 1):
                u, v = (ax + 1) % 3, (ax + 2) % 3; Q = np.zeros((4, 3)); Q[:, ax] = sg * d[ax]; Q[:, u] = A([-1, 1, 1, -1]) * d[u] * sg; Q[:, v] = A([-1, -1, 1, 1]) * d[v]; n = np.zeros((4, 3)); n[:, ax] = sg
                if R is not None: Q, n = Q @ R.T, n @ R.T
                s.add(Q + c, [[0, 1, 2], [0, 2, 3]], m, n)
        return s
    def cyl(s, p, q, r, m, r2=None, n=40, caps=True, mc=None):
        p, q = A(p, float), A(q, float); d = q - p; L = np.linalg.norm(d); z = d / L; x = np.cross(z, [0, 1, 0] if abs(z[1]) < .9 else [1, 0, 0]); x /= np.linalg.norm(x); y = np.cross(z, x); r2 = r if r2 is None else r2; a = np.linspace(0, 2 * np.pi, n + 1); C = np.outer(np.cos(a), x) + np.outer(np.sin(a), y); s.add(np.concatenate([p + C * r, q + C * r2]), [[i, i + 1, n + 2 + i] for i in range(n)] + [[i, n + 2 + i, n + 1 + i] for i in range(n)], m, np.concatenate([C, C]))
        if caps:
            for o, R, sg in ((p, r, -1), (q, r2, 1)): s.add(np.concatenate([[o], o + C * R]), [[0, i + 1, i + 2] for i in range(n)], m if mc is None else mc, np.tile(z * sg, (n + 2, 1)))
        return s
    def ell(s, c, r, m, R=None, n=28):
        u = np.linspace(0, np.pi, n // 2 + 1); v = np.linspace(0, 2 * np.pi, n + 1); U, W = np.meshgrid(u, v, indexing='ij'); D = np.stack([np.sin(U) * np.cos(W), np.cos(U), np.sin(U) * np.sin(W)], -1); r = A(r, float) * np.ones(3); P = D * r; N = D / r
        if R is not None: P, N = P @ R.T, N @ R.T
        a, b = P.shape[:2]; I = np.arange(a * b).reshape(a, b); q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); return s.add(P.reshape(-1, 3) + A(c), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), m, N.reshape(-1, 3))
    def join(s): return np.concatenate(s.V), np.concatenate(s.N), np.concatenate(s.T), np.concatenate(s.M)
    def moved(s, yaw=0, pos=(0, 0, 0), k=1.0, roll=0, pitch=0, mat=0):
        R = rot(yaw, pitch, roll); o = Mesh(); V, N, T, M = s.join(); o.add(V @ R.T * k + A(pos), T, M + mat, N @ R.T); return o
    def merge(s, o): V, N, T, M = o.join(); return s.add(V, T, M, N)
def rot(yaw=0, pitch=0, roll=0):
    a, b, c = map(math.radians, (yaw, pitch, roll)); Y = A([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); X = A([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]]); Z = A([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Y @ X @ Z
class Cam:
    """f en unidades de pantalla por (metro/metro); (cx,cy) punto principal en unidades respecto al centro. ortho: f = unidades por metro."""
    def __init__(s, pos, look=None, yaw=0, pitch=0, roll=0, f=300, cx=0, cy=0, ortho=False):
        s.p = A(pos, float)
        if look is not None: d = A(look, float) - s.p; yaw = math.degrees(math.atan2(d[0], d[2])); pitch = math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
        a, b, r = map(math.radians, (yaw, pitch, roll)); s.d = A([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]); rt = A([math.cos(a), 0, -math.sin(a)]); up = np.cross(s.d, rt); s.r, s.u = rt * math.cos(r) + up * math.sin(r), up * math.cos(r) - rt * math.sin(r); s.f, s.cx, s.cy, s.ortho = f, cx, cy, ortho
    def __call__(s, P):
        q = A(P, float) - s.p; x, y, z = q @ s.r, q @ s.u, q @ s.d; k = s.f if s.ortho else s.f / np.maximum(z, .02); return np.stack([s.cx + x * k, s.cy + y * k], -1)
class GBuf:
    """ventana (x0,y0,x1,y1) en unidades de pantalla, res pixeles por unidad."""
    def __init__(s, mesh, cam, win, res=6, near=.05):
        V, N, T, M = mesh.join(); s.res, s.win, s.cam = res, win, cam; s.w, s.h = int(round((win[2] - win[0]) * res)), int(round((win[3] - win[1]) * res)); n = s.w * s.h
        s.z = np.full(n, 1e9, np.float32); s.n = np.zeros(n * 3, np.float32); s.p = np.zeros(n * 3, np.float32); s.m = np.zeros(n, np.uint8); s.id = np.full(n, -1, np.int32)
        c = np.concatenate([cam.p, cam.r, cam.u, cam.d, [cam.f * res, (cam.cx - win[0]) * res, (win[3] - cam.cy) * res, 1.0 if cam.ortho else 0]]).astype(np.float32); F = lambda a, t: np.ascontiguousarray(a, t).ctypes.data_as(ctypes.c_void_p); V, N, T = np.ascontiguousarray(V, np.float32), np.ascontiguousarray(N, np.float32), np.ascontiguousarray(T, np.int32); M = np.ascontiguousarray(M, np.uint8)
        _l.ras(len(V), V.ctypes.data_as(ctypes.c_void_p), N.ctypes.data_as(ctypes.c_void_p), len(T), T.ctypes.data_as(ctypes.c_void_p), M.ctypes.data_as(ctypes.c_void_p), c.ctypes.data_as(ctypes.c_void_p), s.w, s.h, ctypes.c_float(near), *(a.ctypes.data_as(ctypes.c_void_p) for a in (s.z, s.n, s.p, s.m, s.id)))
        sh = (s.h, s.w); s.z, s.m, s.id = s.z.reshape(sh), s.m.reshape(sh), s.id.reshape(sh); s.n, s.p = s.n.reshape(*sh, 3), s.p.reshape(*sh, 3); s.n /= np.maximum(np.linalg.norm(s.n, axis=2, keepdims=True), 1e-9)
        s.v = np.broadcast_to(-cam.d, s.p.shape).copy() if cam.ortho else cam.p - s.p; s.v /= np.maximum(np.linalg.norm(s.v, axis=2, keepdims=True), 1e-9); back = (s.n * s.v).sum(2) < 0; s.n[back] *= -1; s.nv = np.clip((s.n * s.v).sum(2), 0, 1); s.r = 2 * s.nv[..., None] * s.n - s.v
