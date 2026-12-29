"""piso.py: el suelo mojado. Reflejo calculado de cada capa (trazado simple: cada renglon del suelo mira el renglon del edificio que le toca, con rugosidad que crece y ondas del agua),
textura del asfalto sacada de las fotos, bordillo, banqueta y muros de adelante."""
from base import *
def ruido(h, w, lx, ly, seed, oct_=2):
    """ruido suave alargado: lx, ly = tamano de las manchas en pixeles. Vale mas o menos entre -1 y 1."""
    r = np.random.RandomState(seed); o = np.zeros((h, w), np.float32); a = 1.
    for k in range(oct_): q = cv2.GaussianBlur(r.randn(h + 120, w + 400).astype(np.float32), (0, 0), sigmaX=lx / 2 ** k, sigmaY=max(.5, ly / 2 ** k))[60:60 + h, 200:200 + w]; o += a * q / q.std(); a *= .55
    return np.clip(o / 1.9, -1.6, 1.6)
luz = lambda c: np.clip(c, 0, .985) ** 2.0 / (1.06 - np.clip(c, 0, .985) ** 1.3)   # de pantalla a energia: las lamparas valen mucho mas que una pared
pan = lambda e: (e * 1.03 / (1 + e)) ** .5
SECO = np.array((.036, .038, .046), np.float32)
def refleja(n, yc, s, y1=610, f0=.62, B=20., sig=(1.6, .16), seed=1, sobre=(.05, .055, .07), lado=2.):
    """capa n vista en el suelo: yc = renglon donde sus pies tocan el piso; s = cuantas filas del edificio caben en una del suelo."""
    L = np.load(AQ + f'/c_{n}.npy').astype(np.float32); a = L[..., 3]; E = luz(L[..., :3]) * a[..., None]; h = y1 - yc; w = L.shape[1]; v = np.arange(h, dtype=np.float32)
    P = [(E, a)] + [(cv2.GaussianBlur(E, (0, 0), sigmaX=lado, sigmaY=q), cv2.GaussianBlur(a, (0, 0), sigmaX=1., sigmaY=q)) for q in (3, 6, 12, 22)]; S = np.array([0, 3, 6, 12, 22.]); n1, n2 = ruido(h, w, 26, 1.5, seed), ruido(h, w, 60, 3.2, seed + 9)
    y = yc - 2 - s * v[:, None] - B * np.sqrt(v / h)[:, None] * n1; X = np.repeat(np.arange(w, dtype=np.float32)[None], h, 0) + 2.2 * n2; O = np.zeros((h, w, 3), np.float32); A = np.zeros((h, w), np.float32); g = np.clip(sig[0] + sig[1] * v * s * .55, 0, 22)
    for i in range(4):
        k = np.clip((g - S[i]) / (S[i + 1] - S[i]), 0, 1); u = np.where((g >= S[i]) & (g < S[i + 1]), 1., 0.) if i < 3 else np.where(g >= S[3], 1., 0.)
        for j, t in ((i, 1 - k), (i + 1, k)): m = (u * t)[:, None].astype(np.float32); O += m[..., None] * cv2.remap(P[j][0], X, y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); A += m * cv2.remap(P[j][1], X, y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    F = (f0 * (1 - .35 * v / h))[:, None] * (1 + .38 * n2); r = SECO ** 2 + O * F[..., None] + np.array(sobre, np.float32) ** 2 * .35; pie = np.clip(1 - v / 7, 0, 1)[:, None, None] * .72; R = np.zeros((h, w, 4), np.float32); R[..., :3] = pan(np.maximum(r, 0)) * (1 - pie); R[..., 3] = np.clip((A - .35) / .3, 0, 1); return R
def cuida(n, R, y0): """guarda el reflejo: lienzo HH2 x WW x 4 con su renglon de arriba en y0."""; np.savez_compressed(AQ + f'/s_{n}.npz', C=R.astype(np.float16), o=np.array([-OX, y0]))
def suave(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def asfalto(w, h, seed, seco=.52):
    """manchas de asfalto aspero (sin espejo) con grano y grietas: lo que no es mancha es charco y deja ver el reflejo."""
    n = ruido(h, w, 70, 4.2, seed, 3) + .35 * ruido(h, w, 14, 1.6, seed + 1); t = np.quantile(n, 1 - seco); m = suave(t - .05, t + .05, n); g = ruido(h, w, 3, 1.1, seed + 2, 1); y = np.linspace(0, 1, h)[:, None]
    c = np.array((.112, .111, .124), np.float32) * (1.08 - .25 * y)[..., None] * (1 + .30 * g)[..., None] * (1 + .25 * ruido(h, w, 40, 5, seed + 3))[..., None]; bo = np.clip(1 - np.abs(n - t) / .10, 0, 1) * (n > t); c = c + bo[..., None] * np.array((.075, .080, .095)); r = np.random.RandomState(seed)
    for _ in range(int(w / 230)):                                              # grietas
        x, y_ = r.uniform(0, w), r.uniform(8, h - 8); P = [(x, y_)]
        for _ in range(7): x += r.uniform(6, 26); y_ += r.uniform(-3.4, 3.4); P.append((x, y_))
        q = np.zeros((h, w), np.uint8); cv2.polylines(q, [np.int32(np.array(P) * 8)], False, 255, 1, cv2.LINE_AA, 3); q = (q / 255.)[..., None]; c = c * (1 - .8 * q); m = np.maximum(m, q[..., 0])
    return np.dstack([np.clip(c, 0, 1), m]).astype(np.float32)
def bordillo():
    """cuatro piedras del bordillo de la foto del cruce, con su raya roja."""
    a = sin_lluvia(I['r5'], 5)[603:641, 494:986].copy(); g = a.mean(1, keepdims=True); a[2:6] = np.maximum(a[2:6], g[2:6] * .9); m = (a[..., 0] > a[..., 2] * 1.35) & (a[..., 0] > .11); m = cv2.dilate(m.astype(np.uint8), np.ones((5, 9), np.uint8)) > 0; lim = np.median(np.where(m[..., None], np.nan, a)[:, 90:300].reshape(38, -1, 3), axis=1); lim = np.nan_to_num(np.nanmedian(np.where(m[..., None], np.nan, a), axis=1), nan=.07); a = np.where(m[..., None], lim[:, None], a).astype(np.float32); a = np.where(m[..., None], cv2.GaussianBlur(a, (0, 0), 2), a); return np.dstack([a, np.ones(a.shape[:2], np.float32)])
def banqueta(w=492, h=66, seed=4):
    y = np.linspace(0, 1, h)[:, None]; n, g = ruido(h, w, 46, 4, seed, 3), ruido(h, w, 3, 1.3, seed + 1, 1); n = n * np.minimum(1, np.minimum(np.arange(w), w - 1 - np.arange(w)) / 40.)[None]; c = (np.array((.040, .045, .053)) * (1 - y)[..., None] + np.array((.105, .122, .138)) * y[..., None]) * (1 + .28 * n + .13 * g)[..., None]; ch = suave(.35, .6, n); c = c + ch[..., None] * np.array((.050, .062, .076)); X = np.arange(w)[None] + (y * 14)
    for x0 in (3, 126, 249, 372): c = c * (1 - .72 * np.clip(1.4 - np.abs(X - x0), 0, 1))[..., None] + (np.clip(1.2 - np.abs(X - x0 - 2.2), 0, 1) * .05)[..., None]
    return np.dstack([np.clip(c, 0, 1), np.ones((h, w))]).astype(np.float32)
def luna():
    """la luna en el agua, tal como en la foto del cruce: solo los brillos."""
    a = sin_lluvia(I['r5'], 5); o = {}
    for k, (x0, y0, x1, y1) in dict(luna1=(540, 517, 790, 603), luna2=(560, 640, 770, 684)).items():
        c = a[y0:y1, x0:x1].copy(); l = c @ np.array([.3, .59, .11], np.float32); b = cv2.GaussianBlur(l, (0, 0), sigmaX=40, sigmaY=9); X = (np.arange(x1 - x0) + x0 - 652) / 70.; e = np.exp(-X ** 2)[None]; az = np.clip((c[..., 2] - c[..., 0]) / .04, 0, 1); m = suave(.02, .09, (l - .24) * e) * np.clip(az, .0, 1); m = cv2.GaussianBlur(m, (0, 0), .6); o[k] = (np.dstack([np.clip(c * 1.06, 0, 1), m]).astype(np.float32), (x0, y0))
    return o
if __name__ == '__main__':
    J = dict(cerca_a=(489, 2.6, 607, .56, 3), cerca_b=(489, 2.6, 607, .92, 5), cerca_c=(489, 2.6, 607, .80, 7), medio_a=(467, 2.15, 607, .58, 11), medio_b=(467, 2.15, 607, .80, 13), medio_c=(467, 2.15, 607, .78, 15), metro=(503, 2.6, 607, .40, 17))
    V = []
    for n, (yc, s, y1, f, sd) in J.items(): R = refleja(n, yc, s, y1, f, B=26., seed=sd); cuida('r_' + n, R, yc); T = np.zeros((150, WW, 4), np.float32); T[yc - 457:yc - 457 + len(R)] = R; V.append(T)
    for i in (1, 2): R = asfalto(1400, 90, 20 + i); np.savez_compressed(AQ + f'/s_asf{i}.npz', C=R.astype(np.float16), o=np.array([0, 517])); T = np.zeros((96, WW, 4), np.float32); T[:90, :1400] = R; V.append(T)
    T = np.zeros((110, WW, 4), np.float32); R = bordillo(); np.savez_compressed(AQ + '/s_bordillo.npz', C=R.astype(np.float16), o=np.array([0, 603])); T[:38, :492] = R; R = banqueta(); np.savez_compressed(AQ + '/s_banqueta.npz', C=R.astype(np.float16), o=np.array([0, 640])); T[38:104, :492] = R
    for i, (k, (R, o)) in enumerate(luna().items()): np.savez_compressed(AQ + f'/s_{k}.npz', C=R.astype(np.float16), o=np.array(o)); T[4:4 + R.shape[0], 520 + 300 * i:520 + 300 * i + R.shape[1]] = R
    V.append(T); ver(np.vstack(V), AQ + '/../sal/reflejos.png', .62)
