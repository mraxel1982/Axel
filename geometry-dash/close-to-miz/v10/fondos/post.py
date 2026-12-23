"""De los pases lineales de Blender a imagenes de pantalla: niebla por distancia, resplandor, color y separacion de luces."""
import numpy as np
from scipy.ndimage import gaussian_filter, minimum_filter, median_filter
from tm import tm
def bloom(L, k=.12, s=(4, 14, 46), th=.6):
    """resplandor: parte de lo muy brillante se derrama alrededor"""
    b = np.maximum(0, L - th); m = b.max(-1, keepdims=True); b = b * np.minimum(1, 14 / (m + 1e-6)); o = L.copy()
    for i, q in enumerate(s): o += k / (i + 1) * np.stack([gaussian_filter(b[..., c], q) for c in range(3)], -1)
    return o
def tint(L, k, c):
    """acerca el color a una familia: mezcla con su luminancia teñida"""
    Y = (L * (.25, .55, .20)).sum(-1, keepdims=True); return L * (1 - k) + Y * np.array(c, np.float32) * k
class Shot:
    def __init__(s, path, fog=None, fogc=(.012, .035, .11), blm=.12, blur=.0, clean=30):
        z = np.load(path); s.z = z['Depth.Z'] if 'Depth.Z' in z.files else None; s.g = {}
        for k in z.files:
            if k in ('Combined', 'Depth.Z', 'Noisy Image') or '#' in k or z[k].ndim != 3: continue
            s.g[k] = np.minimum(np.nan_to_num(z[k]), clean).astype(np.float32)
        s.h, s.w = next(iter(s.g.values())).shape[:2]
        T = None
        if fog and s.z is not None: d = np.minimum(s.z, 5000); T = gaussian_filter(median_filter(median_filter(np.exp(-d / fog), 9), 13), 1.6)[..., None].astype(np.float32)
        for k in s.g:
            L = s.g[k]
            if T is not None: L = L * T
            s.g[k] = bloom(L, blm) if blm else L
        s.haze = (1 - T) * np.array(fogc, np.float32) if T is not None else 0
    def mixg(s, W): return sum(s.g[k] * v for k, v in W.items()) + s.haze
    def split(s, base, lights, k=1.0, f=None, sat=1.0):
        """base: {grupo: peso}; lights: {nombre: {grupo: peso}}. Devuelve imagen base y el resto de cada luz (en pantalla)."""
        f = f or (lambda L: L); B0 = s.mixg(base); B = tm(f(B0), k, sat=sat); R = {}
        for n, W in lights.items(): R[n] = np.maximum(0, tm(f(B0 + sum(s.g[g] * v for g, v in W.items())), k, sat=sat) - B)
        return B, R
    def bins(s, n, near=None, far=None):
        """capas de profundidad (0 = lejos ... n-1 = cerca) repartidas en 1/z, que es como se mueve la camara"""
        z = median_filter(np.minimum(s.z, 1e5), 7); q = 1 / np.maximum(z, 1e-3); a = 1 / (far or np.percentile(z, 97)); b = 1 / (near or np.percentile(z, 3)); return np.clip(np.floor((q - a) / (b - a) * n), 0, n - 1).astype(np.float32)
def save(a, p): np.ascontiguousarray(a, np.float32).tofile(p)
