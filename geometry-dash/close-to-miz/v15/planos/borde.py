"""borde.py: pega un poligono dibujado a ojo a los bordes de verdad de la imagen. Cada lado recto busca, unos pixeles a cada lado, donde el color cambia mas; las esquinas son los cruces."""
import numpy as np, cv2, itertools
def _toma(G, X, Y): return np.stack([cv2.remap(G[..., k], X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for k in range(G.shape[2])], -1)
def pega_borde(I, P, r=4, libre=(), fijo=(), d=1.4, castigo=.0035):
    """P: vertices. libre: lados (indices) que no se tocan. Devuelve los vertices corregidos."""
    G = cv2.GaussianBlur(I, (0, 0), .7) ** .6; P = np.array(P, float); n = len(P); L = []
    for i in range(n):
        A, B = P[i], P[(i + 1) % n]; v = B - A; l = np.hypot(*v)
        if i in libre or l < 9: L.append((A, B)); continue
        u = v / l; m = np.array([-u[1], u[0]]); k = max(6, int(l)); s = np.linspace(.08, .92, k); q = np.arange(-r, r + .01, .5); a, b = np.meshgrid(q, q, indexing='ij'); a, b = a.ravel(), b.ravel(); o = a[:, None] * (1 - s) + b[:, None] * s
        X = A[0] + v[0] * s + m[0] * o; Y = A[1] + v[1] * s + m[1] * o; g = _toma(G, X + m[0] * d, Y + m[1] * d) - _toma(G, X - m[0] * d, Y - m[1] * d); w = np.abs(g.mean(1)).sum(-1) * .75 + np.abs(g).sum(-1).mean(1) * .25 - castigo * (np.abs(a) + np.abs(b)); j = int(np.argmax(w)); L.append((A + m * a[j], B + m * b[j]))
    Q = []
    for i in range(n):
        (a, b), (c, e) = L[i - 1], L[i]; u, v = b - a, e - c; x = u[0] * v[1] - u[1] * v[0]
        if abs(x) < .08 * np.hypot(*u) * np.hypot(*v) + 1e-9: Q.append((b + c) / 2); continue
        t = ((c[0] - a[0]) * v[1] - (c[1] - a[1]) * v[0]) / x; p = a + u * t; Q.append(p if np.hypot(*(p - P[i])) < r * 2.2 else (b + c) / 2)
    return [tuple(q) for q in Q]
def traza(I, Ps, f, caja=None, e=2., g=.7):
    a = (np.clip(I, 0, 1) ** g * 255).astype(np.uint8); a = cv2.cvtColor(a, cv2.COLOR_RGB2BGR); x0, y0, x1, y1 = caja or (0, 0, I.shape[1], I.shape[0]); a = cv2.resize(a[y0:y1, x0:x1], None, fx=e, fy=e, interpolation=cv2.INTER_CUBIC)
    for i, P in enumerate(Ps):
        c = [(0, 255, 0), (0, 255, 255), (255, 160, 0), (255, 0, 255), (0, 140, 255)][i % 5]; Q = np.int32([((x - x0) * e, (y - y0) * e) for x, y in P]); cv2.polylines(a, [Q], True, c, 1, cv2.LINE_AA)
        for j, q in enumerate(Q): cv2.putText(a, str(j), tuple(int(v) for v in q + 2), 0, .35, c, 1)
    cv2.imwrite(f, a)
