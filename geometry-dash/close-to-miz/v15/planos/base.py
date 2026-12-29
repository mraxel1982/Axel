"""base.py: placas limpias de las 6 imagenes (sin cubo, estela, pinchos, orbes, plataformas) y utiles de recorte. Todo en pixeles de la imagen (1344 x 756), color BGR->RGB float."""
import numpy as np, cv2, os
AQ = os.path.dirname(os.path.abspath(__file__)); REF = AQ + '/../../entrada/ref14/'
N = dict(r1='r1_parque', r2='r2_callejon', r3='r3_metro', r4='r4_puente', r5='r5_cruce', r6='r6_viaducto')
I = {k: cv2.cvtColor(cv2.imread(REF + v + '.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255 for k, v in N.items()}
H, W = 756, 1344
def pol(*P, soft=0, h=H, w=W):
    """mascara 0..1 de un poligono (con borde suavizado de un pixel)."""
    e = 4; m = np.zeros((h * e, w * e), np.uint8); [cv2.fillPoly(m, [np.int32(np.round(np.array(p, np.float64) * e))], 255) for p in P]; m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), soft) if soft else m
def caja(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def pega(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]
def clona(a, x0, y0, x1, y1, sx, sy, fx=False, fy=False, soft=3, k=1., src=None):
    """copia en la caja (x0..y1) lo que hay en src desde (sx, sy), con borde difuminado."""
    s = a if src is None else src; w, h = x1 - x0, y1 - y0; q = s[sy:sy + h, sx:sx + w].copy()
    if fx: q = q[:, ::-1]
    if fy: q = q[::-1]
    m = np.zeros((h, w), np.float32); p = max(0, int(soft)); m[p:h - p or None, p:w - p or None] = 1; m = cv2.blur(m, (2 * p + 1, 2 * p + 1)) if p else np.ones((h, w), np.float32); o = a.copy(); o[y0:y1, x0:x1] = o[y0:y1, x0:x1] * (1 - m[..., None]) + q * k * m[..., None]; return o
def inp(a, m, r=4):
    """rellena lo marcado con lo de alrededor."""
    u = (np.clip(a, 0, 1) * 255).astype(np.uint8); q = cv2.inpaint(cv2.cvtColor(u, cv2.COLOR_RGB2BGR), (m > .02).astype(np.uint8) * 255, r, cv2.INPAINT_TELEA); q = cv2.cvtColor(q, cv2.COLOR_BGR2RGB).astype(np.float32) / 255; return pega(a, q, cv2.GaussianBlur(cv2.dilate((m > .02).astype(np.float32), np.ones((3, 3))), (0, 0), .8))
def grano(a, m, ref, k=1., seed=0):
    """da a la zona rellenada (m) la textura fina de otra parte (ref = (x, y, w, h))."""
    x, y, w, h = ref; t = a[y:y + h, x:x + w]; t = t - cv2.GaussianBlur(t, (0, 0), 6); T = np.tile(np.vstack([np.hstack([t, t[:, ::-1]]), np.hstack([t[::-1], t[::-1, ::-1]])]), (H // (2 * h) + 1, W // (2 * w) + 1, 1))[:H, :W]; return np.clip(a + T * k * m[..., None], 0, 1)
def ver(a, f, g=.7, m=None, e=1.):
    if a.shape[2] == 4: m, a = a[..., 3], a[..., :3]
    q = np.clip(a, 0, 1) ** g
    if m is not None: c = ((np.indices(q.shape[:2]).sum(0) // 12) % 2)[..., None] * .10 + .30; c = c * np.array([.6, 1, .7]); q = q * m[..., None] + c * (1 - m[..., None])
    q = cv2.resize(q, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_LINEAR); cv2.imwrite(f, (cv2.cvtColor(np.clip(q, 0, 1).astype(np.float32), cv2.COLOR_RGB2BGR) * 255).astype(np.uint8))
def sin_lluvia(a, n=7):
    """quita las rayas finas de lluvia: apertura horizontal y un filtro de mediana."""
    k = np.ones((1, n), np.uint8); b = cv2.morphologyEx(a, cv2.MORPH_OPEN, k); return np.minimum(a, cv2.GaussianBlur(b, (0, 0), .8) + .012)
# ---------------------------------------------------------------- placas: lienzo mas ancho que la imagen (OX pixeles de sobra a cada lado)
OX, WW, HH = 80, 1344 + 160, 520
import json
def lienzo(): return np.zeros((HH, WW, 4), np.float32)
def pone(L, im, P, dx=0, dy=0, soft=0, a=1.):
    """pega en el lienzo lo que im ensena dentro del poligono (o mascara) P, corrido (dx, dy)."""
    m = P if isinstance(P, np.ndarray) else pol(P, soft=soft); m = m * a; h = min(HH, m.shape[0]); M = np.zeros((HH, WW), np.float32); C = np.zeros((HH, WW, 3), np.float32); T = np.float32([[1, 0, OX + dx], [0, 1, dy]])
    M = cv2.warpAffine(m.astype(np.float32), T, (WW, HH)); C = cv2.warpAffine(im.astype(np.float32), T, (WW, HH), borderMode=cv2.BORDER_REPLICATE); A = M + L[..., 3] * (1 - M); L[..., :3] = np.where(A[..., None] > 1e-4, (C * M[..., None] + L[..., :3] * (L[..., 3] * (1 - M))[..., None]) / np.maximum(A, 1e-4)[..., None], 0); L[..., 3] = A; return L
def bruma(L, y0, y1, c, a1, a0=0., p=1.3): y = np.arange(HH, dtype=np.float32); k = (a0 + (a1 - a0) * np.clip((y - y0) / (y1 - y0), 0, 1) ** p)[:, None, None]; L[..., :3] = L[..., :3] * (1 - k) + np.array(c, np.float32) * k; return L
def sigue_abajo(im, P, yb, per):
    """torre que en la imagen queda tapada desde yb: se repiten sus pisos hacia abajo."""
    o = im.copy(); x0, x1 = int(min(p[0] for p in P)) - 2, int(max(p[0] for p in P)) + 3; x0 = max(0, x0); x1 = min(W, x1)
    for y in range(yb, min(H, 470)): o[y, x0:x1] = o[y - per, x0:x1]
    return o
def pal(k): return json.load(open(AQ + '/pol.json'))[k]
def baja(P, y): """el poligono, con su base llevada hasta y."""; b = max(p[1] for p in P); return [(p[0], y) if p[1] > b - 12 else tuple(p) for p in P]
def oscuro(im, x0, y0, x1, y1, d=.03, s=14, r=1):
    """mascara de lo que es mas oscuro que el cielo de su alrededor (gruas, antenas, barandas)."""
    g = im.mean(2); f = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((s, s))); f = cv2.GaussianBlur(f, (0, 0), s / 3); m = np.clip((f - g - d) / d, 0, 1); q = np.zeros_like(m); q[y0:y1, x0:x1] = m[y0:y1, x0:x1]; return q
def guarda(n, L): np.save(AQ + f'/c_{n}.npy', L.astype(np.float16)); ver(L[88:], f'{AQ}/../sal/c_{n}.png', .6)
def acera(L, x0, x1, y0, y1, c=(.235, .225, .235), luz=None, junta=46, seed=0):
    """acera mojada: franja de piso con juntas en perspectiva, luz calida bajo los escaparates y bordillo."""
    r = np.random.RandomState(seed); h = y1 - y0; X0, X1 = x0 + OX, x1 + OX; k = np.linspace(0, 1, h)[:, None, None]; C = np.array(c, np.float32)[None, None] * (.62 + .5 * k); n = cv2.GaussianBlur(r.rand(h, X1 - X0, 1).astype(np.float32), (0, 0), .9)[..., None]; C = C * (.82 + .7 * (n - .5) + .1); P = np.repeat(C, 1, 1)
    if luz is not None: g = cv2.GaussianBlur(luz[None, X0:X1].astype(np.float32), (0, 0), 7)[0]; P = P + g[None] * (1 - .75 * k) * .55
    j = (np.arange(X1 - X0) % junta < 1.2)[None, :, None] * .06; P = P - j; P[-3:] = np.array((.36, .36, .38)) * .8; P[-1:] = (.10, .11, .13); L[y0:y1, X0:X1, :3] = np.clip(P, 0, 1); L[y0:y1, X0:X1, 3] = 1; return L
def suelo_de(L, x0, x1, y, n=8): return np.clip(L[y - n:y, :, :3].mean(0) - .12, 0, 1) * np.array((1.25, 1.0, .8))
