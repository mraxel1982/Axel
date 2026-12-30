"""arte.py: cielos, luna, nubes y otras imagenes hechas con cuentas (numpy). Todo en 0..1, HxWx3 o x4, en la misma escala de los renders."""
import numpy as np, cv2, math
def ruido(h, w, e, o=5, seed=1, ay=1., g=.5):
    """ruido fractal suave 0..1; e: tamano de la mancha mas grande en pixeles; ay: aplastado vertical."""
    r = np.random.default_rng(seed); S = np.zeros((h, w), np.float32); a = 1.; T = 0
    for i in range(o):
        q = max(2., e / 2 ** i); n = r.random((int(h / (q / ay)) + 4, int(w / q) + 4)).astype(np.float32); X, Y = np.meshgrid(np.arange(w, dtype=np.float32) / q + .5, np.arange(h, dtype=np.float32) * ay / q + .5); S += a * cv2.remap(n, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); T += a; a *= g
    S /= T; return np.clip((S - S.min()) / (S.max() - S.min()), 0, 1)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def grad(h, w, P):
    """de arriba (0) a abajo (1): [(v, color)]."""
    v = np.linspace(0, 1, h); C = np.stack([np.interp(v, [p[0] for p in P], [p[1][k] for p in P]) for k in range(3)], 1); return np.repeat(C[:, None], w, 1).astype(np.float32)
def luna(R, luz=(1., .965, .90), fase=0., seed=4):
    """la luna llena de verdad: mares, crateres con rayos y relieve. Devuelve RGBA de 2R+8 px."""
    n = int(2 * R + 8); c = n / 2; Y, X = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (X - c + .5) / R, -(Y - c + .5) / R; r = np.hypot(x, y); z = np.sqrt(np.clip(1 - r * r, 0, 1)); al = .80 + .10 * ruido(n, n, R * .5, 6, seed)
    M = [(-.32, .50, .30, .24, .30), (.22, .46, .17, .16, .30), (.36, .16, .21, .17, .32), (.72, .28, .10, .085, .30), (.62, -.08, .13, .19, .24), (.42, -.26, .10, .10, .24), (-.62, .12, .26, .42, .27), (-.46, -.40, .115, .11, .26), (-.18, -.34, .22, .14, .24), (-.05, .12, .14, .12, .14), (-.05, .80, .45, .05, .16), (-.28, -.05, .24, .16, .18)]
    w = ruido(n, n, R * .22, 5, seed + 1) - .5; w2 = ruido(n, n, R * .22, 5, seed + 2) - .5; m = np.zeros((n, n), np.float32)
    for a, b, p, q, k in M: d = np.hypot((x + w * .30 - a) / p, (y + w2 * .30 - b) / q); m = np.maximum(m, k * .95 * sm(1.45, .45, d))
    al = al * (1 - m * 1.12)
    for a, b, p, k, L in ((-.12, -.68, .045, .20, .95), (-.33, .16, .034, .16, .34), (-.59, .14, .02, .15, .24), (.36, -.05, .012, .1, .1), (-.75, .40, .018, .22, .12)):
        d = np.hypot(x - a, y - b); t = np.arctan2(y - b, x - a); ra = np.clip(np.cos(t * 7 + a * 9) * .5 + np.cos(t * 13 + 2) * .35 + .25, 0, 1) * np.exp(-d / (L * .45)); al += k * ra * .55 + k * np.exp(-(d / p) ** 2) - .25 * k * np.exp(-((d - p * 1.0) / (p * .35)) ** 2)
    g = np.random.default_rng(seed + 9)
    for _ in range(90): a, b = g.uniform(-.85, .85, 2); p = g.uniform(.012, .04); d = np.hypot(x - a, y - b); s = np.clip((x - a) * -.7 + (y - b) * .7, -p, p) / p; al += (np.exp(-((d - p) / (p * .4)) ** 2) * .07 * s) * (1 if b < 0 else .5)
    al = al * (.80 + .20 * z ** .5); al = np.clip(al, 0, 1) ** 1.25
    return np.dstack([np.stack([al * k for k in luz], 2), np.clip((1 - r) * R + .5, 0, 1)]).astype(np.float32)
def pega(F, L, cx, cy):
    """pone la imagen RGBA L centrada en (cx, cy) sobre F (RGB)."""
    h, w = L.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2)); a, b, c, d = max(0, x0), max(0, y0), min(F.shape[1], x0 + w), min(F.shape[0], y0 + h); q = L[b - y0:d - y0, a - x0:c - x0]; F[b:d, a:c, :3] = F[b:d, a:c, :3] * (1 - q[..., 3:]) + q[..., :3] * q[..., 3:]; return F
def nubes(h, w, e, cob, luz, somb, hacia=(-.6, -.8), seed=3, ay=2.6, suave=.16, alt=None, o=6):
    """banco de nubes RGBA: cob cuanto cubre (0..1); luz y somb colores; hacia: de donde viene la luz (x, y de imagen)."""
    n = ruido(h, w, e, o, seed, ay, .55); u = 1 - cob
    if alt is not None: n = n + alt
    a = sm(u - suave * .5, u + suave * .8, n); d = cv2.GaussianBlur(n, (0, 0), max(1.5, e * .02)); k = e * .06; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); q = cv2.remap(d, X + hacia[0] * k, Y + hacia[1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    l = np.clip(.42 + (d - q) * 5.5 - (d - u) * .55, 0, 1)[..., None]; C = np.array(somb, np.float32) * (1 - l) + np.array(luz, np.float32) * l; return np.dstack([C, a]).astype(np.float32)
def estrellas(F, n, seed=5, y1=.6, k=.8):
    g = np.random.default_rng(seed); H, W = F.shape[:2]
    for _ in range(n): x, y = g.uniform(0, W), g.uniform(0, H * y1); b = g.uniform(.25, 1) ** 2 * k; r = g.choice((.8, 1.1, 1.5), p=(.6, .3, .1)); c = np.array(((1, .95, .88), (.88, .93, 1), (1, 1, 1))[g.integers(3)]); i, j = int(x), int(y); a = np.mgrid[max(0, j - 4):min(H, j + 5), max(0, i - 4):min(W, i + 5)]; v = np.exp(-((a[1] - x) ** 2 + (a[0] - y) ** 2) / r ** 2) * b; F[a[0], a[1], :3] = np.clip(F[a[0], a[1], :3] + v[..., None] * c, 0, 1)
    return F
def sobre(F, L):
    a = L[..., 3:]; F[..., :3] = F[..., :3] * (1 - a) + L[..., :3] * a; return F
def bruma(L, c, k):
    """aire de por medio: mezcla el color con el de la bruma."""
    L = L.copy(); L[..., :3] = L[..., :3] * (1 - k) + np.array(c, np.float32) * k; return L
