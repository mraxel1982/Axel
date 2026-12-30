"""geo.py : imagen (con o sin mascara) -> triangulos de color plano para Geometry Dash. Los vertices siguen los bordes de la imagen."""
import numpy as np, subprocess, os, tempfile, cv2, json
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); GA = .72
def abre(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255
def malla(I, N, mask=None, peso=None, hmin=2.0, barridos=14, semilla=1, ga=GA, kb=.6, suave=.0, lam=0.0):
    """I: HxWx3 0..1. mask: HxW 0..1 (lo de fuera no se dibuja). Devuelve (V[n,2] px, T[m,3], C[m,3] 0..1, E[m] error)."""
    H, W = I.shape[:2]; J = cv2.GaussianBlur(I, (0, 0), suave) if suave else I; A = np.clip(J, 0, 1) ** ga; ch = [A[..., i] for i in range(3)]; w = np.ones((H, W), np.float32) if peso is None else peso.astype(np.float32)
    if mask is not None: m = mask.astype(np.float32); ch = [c * (m > .5) for c in ch] + [m * kb]
    X = np.stack(ch, -1).astype(np.float32); d = tempfile.mkdtemp(); a, b = d + '/a', d + '/b'
    with open(a, 'wb') as f: np.array([W, H, X.shape[2]], np.int32).tofile(f); X.tofile(f); w.tofile(f)
    r = subprocess.run([HERE + '/tri', a, b, str(N), str(hmin), str(barridos), str(semilla), str(lam)], stderr=subprocess.PIPE, text=True); assert r.returncode == 0, r.stderr
    with open(b, 'rb') as f: nv, nt = np.fromfile(f, np.int32, 2); V = np.fromfile(f, np.float32, nv * 2).reshape(-1, 2); T = np.fromfile(f, np.int32, nt * 3).reshape(-1, 3); Q = np.fromfile(f, np.float32, nt * 9).reshape(-1, 9)
    os.remove(a); os.remove(b); os.rmdir(d); C = Q[:, :3]
    if mask is not None: k = Q[:, 3] > .5 * kb; C = C[k] / np.maximum(Q[k, 3:4] / kb, .5); T = T[k]; Q = Q[k]
    return V, T, np.clip(C, 0, 1) ** (1 / ga), Q[:, 8], r.stderr.strip()
def pinta(V, T, C, W, H, k=1.0, fondo=None, aa=True):
    """vista rapida de la malla."""
    S = 4; im = np.zeros((int(H * k), int(W * k), 3), np.float32) if fondo is None else fondo.copy()
    for t, c in zip(T, C): cv2.fillConvexPoly(im, np.round(V[t] * k * 16).astype(np.int32), [float(q) for q in c], cv2.LINE_AA if aa else 8, 4)
    return im
def guarda(p, im): Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(p)
