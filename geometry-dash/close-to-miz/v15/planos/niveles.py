"""niveles.py [nombres]: calcula el escalon de pintado de cada pieza y deja las capas listas para el generador."""
import numpy as np, cv2, math, sys, os, glob
def caja_(P):
    """x0, y0, x1, y1 de cada pieza."""
    t = P[:, 0]; T = t == 1; B = np.zeros((len(P), 4)); X, Y = P[:, [1, 3, 5]], P[:, [2, 4, 6]]; c, d = np.abs(np.cos(P[:, 5])), np.abs(np.sin(P[:, 5])); r = (t == 2) | (t == 3)
    ex = np.where(r, np.hypot(c * P[:, 3], d * P[:, 4]), c * P[:, 3] + d * P[:, 4]); ey = np.where(r, np.hypot(d * P[:, 3], c * P[:, 4]), d * P[:, 3] + c * P[:, 4]); B[:] = np.stack([P[:, 1] - ex, P[:, 2] - ey, P[:, 1] + ex, P[:, 2] + ey], 1); B[T] = np.stack([X.min(1), Y.min(1), X.max(1), Y.max(1)], 1)[T]; return B
def niveles(P, B=None, e=1.0):
    """el menor escalon de pintado que respeta quien tapa a quien: dos piezas que no se tocan pueden compartir escalon."""
    B = caja_(P) if B is None else B; x0, y0 = np.floor(B[:, :2].min(0)).astype(int) - 3; x1, y1 = np.ceil(B[:, 2:].max(0)).astype(int) + 3; M = np.zeros((int((y1 - y0) * e) + 3, int((x1 - x0) * e) + 3), np.int32); N = np.zeros(len(P), int)
    for i, p in enumerate(P):
        if p[0] == 1: Q = p[1:7].reshape(3, 2)
        elif p[0] in (2, 3): a = np.arange(12) * math.pi / 6; u, v = p[3] * np.cos(a), p[4] * np.sin(a); c, s = math.cos(p[5]), math.sin(p[5]); Q = np.stack([p[1] + u * c - v * s, p[2] + u * s + v * c], 1)
        else: c, s = math.cos(p[5]), math.sin(p[5]); Q = np.array([[p[1] + u * p[3] * c - v * p[4] * s, p[2] + u * p[3] * s + v * p[4] * c] for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        a, b = max(0, int((B[i, 0] - x0) * e) - 1), max(0, int((B[i, 1] - y0) * e) - 1); c, d = min(M.shape[1], int((B[i, 2] - x0) * e) + 3), min(M.shape[0], int((B[i, 3] - y0) * e) + 3)
        m = np.zeros((d - b, c - a), np.uint8); q = np.round((Q - (x0, y0)) * e - (a, b)).astype(np.int32); cv2.fillPoly(m, [q], 1); cv2.polylines(m, [q], True, 1); s = M[b:d, a:c]; w = m > 0
        if not w.any(): continue
        N[i] = s[w].max() + 1; s[w] = N[i]
    return N

if __name__ == '__main__':
    A = os.path.dirname(os.path.abspath(__file__)); Q = sys.argv[1:] or [os.path.basename(f)[3:-4] for f in sorted(glob.glob(A + '/pz_*.npz'))]
    for n in Q: P = np.load(f'{A}/pz_{n}.npz')['P'].astype(np.float64); N = niveles(P); np.savez(f'{A}/../placas/{n}.npz', P=P.astype(np.float32), N=N.astype(np.int16)); print(f'{n:9s} {len(P):5d} piezas {N.max():4d} escalones')
