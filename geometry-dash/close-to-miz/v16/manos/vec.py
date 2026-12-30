"""vec.py [prueba]: las manos de la portada -> piezas. Por parte: relleno (ajuste de imagen suavizada), trazos finos (esqueleto -> lineas) y grano. Sale manos.npz (en pixeles de la imagen original)."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/..']
import cv2, numpy as np, json, time
from partes import *
from skimage.morphology import skeletonize, remove_small_objects
a = leer()[..., ::-1].astype(np.float32) / 255; M = mapa(); V = a.max(2); G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
# ---- suavizada: sin grano, con los colores vivos
B = cv2.bilateralFilter(G(a, .9), 0, .16, 2.2); B = np.clip(B * 1.12, 0, 1)
# ---- trazos finos
def trazos():
    s = G(V, .9); loc = s - G(V, 6.5); b = (loc > .085) & (s > .30); b = remove_small_objects(b, max_size=12); d = cv2.distanceTransform(b.astype(np.uint8), cv2.DIST_L2, 5); b &= ~cv2.dilate((d > 4.2).astype(np.uint8), np.ones((9, 9))).astype(bool); sk = skeletonize(b); H, W = sk.shape; S = {tuple(p) for p in np.argwhere(sk)}; N8 = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
    ve = lambda p: [(p[0] + i, p[1] + j) for i, j in N8 if (p[0] + i, p[1] + j) in S]; gr = {p: len(ve(p)) for p in S}; vis = set(); L = []
    def anda(p, q):
        R = [p, q]; vis.add(q)
        while True:
            c = [r for r in ve(R[-1]) if r not in vis and r != R[-2]]
            if not c or gr[R[-1]] > 3: return R
            c.sort(key=lambda r: abs((r[0] - R[-1][0]) - (R[-1][0] - R[-2][0])) + abs((r[1] - R[-1][1]) - (R[-1][1] - R[-2][1]))); vis.add(c[0]); R.append(c[0])
    for p in sorted(S, key=lambda p: gr[p]):
        if p in vis: continue
        vis.add(p)
        for q in ve(p):
            if q not in vis:
                R = anda(p, q)
                if len(R) >= 5: L.append(R)
    return L, d, s
if __name__ == '__main__':
    t = time.time(); L, d, s = trazos(); C = G(a, .8); O = np.zeros((2160, 2160, 3), np.float32); n = 0; Z = []
    for R in L:
        P = np.array(R, float)[:, ::-1]; Q = cv2.approxPolyDP(P.astype(np.float32)[:, None], 1.0, False)[:, 0]; w = 2 * np.mean([d[y, x] for y, x in R]) * .85 + .3
        for p, q in zip(Q, Q[1:]):
            m = [C[int(round(p[1] + (q[1] - p[1]) * f)), int(round(p[0] + (q[0] - p[0]) * f))] for f in (.15, .5, .85)]; c = np.mean(m, 0); c = np.clip(c / max(.3, c.max()) * min(1, c.max() * 1.35), 0, 1); Z.append((*p, *q, w, *c)); n += 1; cv2.line(O, tuple(int(v) for v in np.round((p + .5) * 32)), tuple(int(v) for v in np.round((q + .5) * 32)), tuple(float(v) for v in c), max(1, int(round(w * 2))), cv2.LINE_AA, 4)
    print(len(L), 'trazos', n, 'lineas', round(time.time() - t, 1), 's'); np.save('lineas.npy', np.array(Z, np.float32)); k = lambda x: (np.clip(cv2.resize(x[180:900, 40:1040] if x.shape[0] == 1080 else x[360:1800, 80:2080], (1400, 1008)), 0, 1)[..., ::-1] * 255).astype(np.uint8); cv2.imwrite('vec.jpg', np.vstack([k(O), k(B)]))
