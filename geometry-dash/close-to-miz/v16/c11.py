"""c11.py: el espacio -> piezas."""
from ajusta17 import *
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, B3); from arte import *
def fb(H, W, s, e, o=6, r=.52, ax=1.):
    """ruido suave por octavas, 0..1."""
    g = np.random.default_rng(s); v = np.zeros((H, W), np.float32); a = 1.
    for i in range(o): n = e * 2 ** i; q = g.random((max(3, int(H / W * n) + 3), max(3, int(n / ax) + 3))).astype(np.float32); v += a * (cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC) - .5); a *= r
    return np.clip(v / 1.5 + .5, 0, 1)
def cielo():
    """nebulosa de verdad: oro cerca del corazon, rosa viejo y humo verdoso, con franjas de polvo oscuro. El corazon va en (196, 66)."""
    px = 1.3; W, H = int(980 * px), int(440 * px); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); x, y = X / px - 490, 220 - Y / px; wx, wy = (fb(H, W, 5, 3) - .5) * 190, (fb(H, W, 6, 3) - .5) * 150; u, v = x + wx, y + wy
    F = np.zeros((H, W, 3), np.float32) + np.array([.018, .015, .022], np.float32); d = np.hypot((u - 196) / 1.3, v - 66); t = fb(H, W, 7, 4, 7, .56); q = fb(H, W, 8, 6, 7, .58); lom = np.abs(fb(H, W, 9, 5, 6) - .5) * 2; fil = np.exp(-(lom / .10) ** 2)
    banda = np.exp(-((v + .34 * u - 14) / 92) ** 2)
    for c, m in (((.30, .115, .105), banda * (.35 + 1.0 * t)), ((.62, .33, .155), np.exp(-(d / 150) ** 1.5) * (.35 + t)), ((.98, .62, .34), np.exp(-(d / 66) ** 1.4) * .8), ((.050, .150, .145), np.exp(-(np.hypot((u + 230) / 1.5, v - 62) / 125) ** 2) * (.2 + 1.3 * q)), ((.22, .085, .13), np.exp(-(np.hypot((u + 60) / 1.6, v + 80) / 110) ** 2) * (.2 + 1.1 * q)), ((.55, .27, .15), fil * banda * .42), ((.10, .22, .20), fil * np.exp(-(np.hypot((u + 230) / 1.5, v - 62) / 140) ** 2) * .6)): F += np.array(c, np.float32) * m[..., None]
    polvo = np.clip((fb(H, W, 11, 5, 6, .55) - .50) / .13, 0, 1) * np.exp(-((v + .30 * u - 2) / 64) ** 2) * np.clip(d / 90 - .35, 0, 1); F *= (1 - .86 * polvo)[..., None]; F = np.clip(F, 0, None); F = F / (1 + .42 * F); g = (F @ np.array([.3, .59, .11], np.float32))[..., None]; F = np.clip((g + (F - g) * .74) * .74, 0, None); hace('e_cielo', np.dstack([F, np.ones((H, W), np.float32)]).astype(np.float32), 330, px, its=90, cand=36, lama=.45, mx=300, opaca=True); cv2.imwrite(B3 + '/r/e_cielo.png', (np.clip(F, 0, 1)[..., ::-1] * 65535).astype('uint16'))
def lava(L):
    """la lava sale palida del render: se le devuelve su naranja."""
    c = L[..., :3]; h = np.clip((c[..., 0] - .52) / .40, 0, 1) * np.clip((c[..., 0] - c[..., 2] - .12) / .2, 0, 1); k = np.clip((c.mean(2) - .35) / .45, 0, 1)[..., None]; q = np.array([.98, .27, .03], np.float32) * (1 - k) + np.array([1., .74, .26], np.float32) * k; return np.dstack([c * (1 - h[..., None]) + q * h[..., None], L[..., 3]]).astype(np.float32)
C = dict(e_roca1=(100, 2.6), e_roca2=(100, 2.6), e_roca3=(100, 2.6), e_roca4=(100, 2.6), e_lava1=(125, 2.8), e_lava2=(125, 2.8), e_lava3=(125, 2.8), e_satelite=(110, 2.8), e_astro=(80, 3.4), e_estacion=(330, 2.), e_luna=(130, 2.), e_anillo=(330, 1.5), e_tierra=(430, 2.2), e_mini1=(13, 2.6), e_mini2=(13, 2.6), e_mini3=(13, 2.6), e_mini4=(13, 2.6), e_med1=(34, 2.6), e_med2=(34, 2.6), e_med3=(34, 2.6), e_med4=(34, 2.6), e_piso1=(190, 2.2), e_piso2=(190, 2.2))
def uno(k):
    if k == 'e_cielo': return cielo()
    n, px = C[k]; L = lee(k.replace('mini', 'roca').replace('med', 'roca'))
    if 'mini' in k or 'med' in k: return hace(k, sat(L, 1.0), n, px, its=60, cand=32, lama=.30, mx=300)
    if 'lava' in k: L = lava(L)
    if 'roca' in k or 'lava' in k or 'sate' in k:                                  # golpe: seis franjas un poco mas chicas que el dibujo
        m = L[..., 3] > .5; H, W = m.shape; ys = np.flatnonzero(m.any(1)); y0, y1 = ys[0], ys[-1] + 1; hit = []
        for i in range(6): a, b = int(y0 + (y1 - y0) * i / 6), int(y0 + (y1 - y0) * (i + 1) / 6); w = [np.flatnonzero(f) for f in m[a:b] if f.any()]; l, r = np.mean([f[0] for f in w]), np.mean([f[-1] for f in w]); c, h = (l + r) / 2, (r - l) / 2 * .86; hit.append([round((c - h - W / 2) / px, 1), round((c + h - W / 2) / px, 1), round((H / 2 - b) / px * .92, 1), round((H / 2 - a) / px * .92, 1)])
        return hace(k, sat(L, 1.05), n, px, its=90, cand=32, lama=.26, mx=130, hit=hit)
    if 'piso' in k: return hace(k, L, n, px, its=80, cand=28, lama=.26, mx=130, corta=6)
    hace(k, sat(L, 1.12 if k in ('e_tierra', 'e_anillo') else 1.05), n, px, its=90, cand=32, lama=.26, mx=130)
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as E: list(E.map(uno, sys.argv[1:] or ['e_cielo'] + list(C)))
