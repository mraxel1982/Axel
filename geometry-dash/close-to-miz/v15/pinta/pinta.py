"""pinta.py: puente entre numpy y el motor pinta. ajusta(img, n, ...) -> (piezas, cuadro). img: HxWx3 0..1 (o x4 con silueta). piezas: [t, p0..p5, r, g, b, a, ia, cuanto importa]."""
import numpy as np, subprocess, os, tempfile
AQ = os.path.dirname(os.path.abspath(__file__))
def peso(img, m=None, k=.10, tope=3.):
    """los detalles oscuros cuentan casi tanto como los claros, como los ve el ojo."""
    import cv2
    l = img[..., :3] @ np.array([.3, .59, .11], np.float32); l = cv2.GaussianBlur(l.astype(np.float32), (0, 0), 4); w = np.clip((k + .16) / (l + k), .35, tope)
    return w.astype(np.float32)
def ajusta(img, n, fondo=(0, 0, 0), w=None, args=(), nom=None, quieto=False):
    img = np.asarray(img, np.float32); H, W = img.shape[:2]; m = img[..., 3] if img.shape[2] == 4 else None; w = peso(img) if w is None else np.asarray(w, np.float32)
    d = tempfile.mkdtemp(dir=os.environ.get('TMPDIR', AQ)); a, b, c = d + '/i', d + '/o', d + '/v'
    with open(a, 'wb') as f:
        np.array([W, H, m is not None, 0], np.int32).tofile(f); np.array(fondo, np.float32).tofile(f); [np.ascontiguousarray(img[..., k]).tofile(f) for k in range(3)]; w.tofile(f)
        if m is not None: np.ascontiguousarray(m).tofile(f)
    r = subprocess.run([AQ + '/pinta', '-i', a, '-o', b, '-v', c, '-n', str(n)] + [str(x) for x in args], capture_output=True, text=True)
    if r.returncode or not quieto: print((nom or '') + '\n' + r.stderr[-900:])
    P = np.fromfile(b, np.float32, offset=4).reshape(-1, 13); v = np.fromfile(c, np.float32); v = v.reshape(-1, H, W); [os.remove(x) for x in (a, b, c)]; os.rmdir(d)
    return P, np.moveaxis(v, 0, 2)
