"""ajusta17.py nombre=piezas ... : capas rendidas (b3/r/<nombre>.png, o la receta de compone.py) -> piezas del juego en pz/<nombre>.npz, en pixeles de la imagen."""
import sys, os, json, time, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); V15 = os.environ.get('V15', os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path[:0] = [AQ, AQ + '/pinta', V15 + '/v15/planos']
import cv2
from pinta import ajusta
from niveles import niveles
B3 = os.environ.get('B3', AQ + '/b3'); os.makedirs(AQ + '/pz', exist_ok=True); MG = 40
def sat(L, k): g = (L[..., :3] @ np.array([.3, .59, .11], np.float32))[..., None]; return np.dstack([np.clip(g + (L[..., :3] - g) * k, 0, 1), L[..., 3]]).astype(np.float32)
def lee(n): a = cv2.imread(f'{B3}/r/{n}.png', -1).astype(np.float32) / 65535; return np.dstack([a[..., 2::-1], a[..., 3] if a.shape[2] == 4 else np.ones(a.shape[:2], np.float32)])
def hace(nom, img, n, px, tipos='rtem', mx=110, lama=.35, cand=36, its=100, extra=(), w=None, opaca=False, corta=0, **otros):
    """img HxWx4 (0..1). opaca: sin silueta (los bordes se alargan)."""
    if corta: q = np.pad(img, ((0, 0), (corta, corta), (0, 0)), mode='edge'); img = np.pad(q, ((MG, MG), (MG, MG), (0, 0))); H0, W0 = img.shape[:2]          # con silueta aunque llene la imagen, y se encima un poco con la de junto
    t = time.time(); H, W = img.shape[:2]; m = img[..., 3]
    if opaca or (not corta and m.min() > .995): x0 = y0 = -MG; C = np.pad(img[..., :3], ((MG, MG), (MG, MG), (0, 0)), mode='edge')
    else: ys, xs = np.where(m > .02); x0, x1, y0, y1 = xs.min() - MG, xs.max() + MG + 1, ys.min() - MG, ys.max() + MG + 1; C = np.pad(img, ((MG, MG), (MG, MG), (0, 0)))[y0 + MG:y1 + MG, x0 + MG:x1 + MG]
    P, v = ajusta(np.clip(C, 0, 1), n, args=['-cand', cand, '-its', its, '-lama', lama, '-mx', mx, '-tipos', tipos] + list(extra), quieto=True, w=w); P = P.copy(); t2 = P[:, 0] == 1
    for j in (1, 2): P[:, j] += (x0, y0)[j - 1]
    for j in (3, 4, 5, 6): P[t2, j] += (x0, y0)[(j - 1) % 2]
    N = niveles(P.astype(np.float64)); np.savez_compressed(f'{AQ}/pz/{nom}.npz', P=P.astype(np.float32), N=N.astype(np.int16), M=json.dumps(dict(px=px, w=W, h=H, **otros))); mm = C[..., 3] if C.shape[2] == 4 else np.ones(C.shape[:2]); e = ((v[..., :3] - C[..., :3]) ** 2).mean(2)[mm > .9].mean()
    print(f'{nom:12s} {len(P):5d} piezas  {W}x{H}  psnr {-10 * np.log10(e):.1f}  escalones {N.max()}  tipos {np.bincount(P[:, 0].astype(int), minlength=5)}  {time.time() - t:.1f}s', flush=True); return P, v
