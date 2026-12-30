"""c08.py: avion, globos, paracaidas y bosque -> piezas."""
from ajusta17 import *
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, B3); from arte import *
def op(F): return np.dstack([np.clip(F, 0, 1), np.ones(F.shape[:2], np.float32)]).astype(np.float32)
def niebla(L, c, k0, k1, a=0., b=1.):
    """neblina: k0 arriba, k1 abajo."""
    H = L.shape[0]; k = (k0 + (k1 - k0) * sm(a, b, np.linspace(0, 1, H)))[:, None, None]; return np.dstack([L[..., :3] * (1 - k) + np.array(c, np.float32) * k, L[..., 3]]).astype(np.float32)
def cielo():
    """atardecer visto desde arriba de las nubes."""
    px = 1.; W, H = int(1500 * px), int(700 * px); F = grad(H, W, [(0, (.16, .26, .46)), (.26, (.34, .46, .64)), (.44, (.74, .66, .62)), (.55, (1., .74, .46)), (.62, (.98, .62, .36)), (1, (.72, .46, .40))]); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); sx, sy = W * .66, H * .53
    g = np.exp(-(((X - sx) / (.34 * W)) ** 2 + ((Y - sy) / (.26 * H)) ** 2) * 2.2)[..., None]; F = F * (1 - g * .8) + np.array((1., .86, .56), np.float32) * g * .8; s = sm(33, 28, np.hypot(X - sx, Y - sy))[..., None]; F = F * (1 - s) + np.array((1., .98, .86), np.float32) * s
    N = nubes(H, W, 420, .40, (1., .80, .60), (.62, .50, .56), (.5, .7), 41, 5., .18); N[..., 3] *= .8 * sm(.52, .30, np.linspace(0, 1, H))[:, None]; F = sobre(F, N); hace('p_cielo', op(F), 330, px, its=80, cand=32, lama=.45, mx=300, opaca=True)
def mar(nom, W, H, px, sem, c1, c2, n, esc=230):
    """banco de nubes: copos redondos con luz de lado, con orilla de arriba recortada."""
    w, h = int(W * px), int(H * px); r = np.random.default_rng(sem); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); C = np.zeros((h, w, 4), np.float32)
    for j in range(5):
        base = h * (.20 + .17 * j); m = int(W / esc * 5)
        for i in range(m):
            x = (i + r.uniform(-.4, .4)) * w / m; R = px * esc * r.uniform(.16, .34) * (.75 + .16 * j); y = base + r.uniform(-.05, .06) * h + R * .4; d = np.hypot((X - x) / 1.35, Y - y) / R; a = sm(1., .88, d)[..., None]; k = np.clip(.62 + .5 * (((X - x) * .55 - (Y - y) * .95) / R), 0, 1)[..., None] * (1 - .07 * j); q = np.array(c2, np.float32) * (1 - k) + np.array(c1, np.float32) * k; C[..., :3] = C[..., :3] * (1 - a) + q * a; C[..., 3:] = C[..., 3:] + (1 - C[..., 3:]) * a
    C[int(h * .62):, :, 3] = 1.; hace(nom, C, n, px, its=80, cand=32, lama=.32, mx=200)
def sierra():
    """montanas con bosque, en tres planos con neblina."""
    px = 1.3; w, h = int(1100 * px), int(300 * px); C = np.zeros((h, w, 4), np.float32); X = np.arange(w)
    for j, (b, a, c, l) in enumerate(((.18, .22, (.56, .50, .56), (.86, .66, .56)), (.36, .17, (.30, .34, .34), (.62, .56, .40)), (.56, .12, (.10, .17, .10), (.30, .36, .14)))):
        f = ruido(4, w, int(210 / (j * .6 + 1)), 60 + j, 5)[1]; f = (f - f.min()) / (f.max() - f.min()); y = h * (b + a * (1 - f)); Y = np.arange(h)[:, None]; m = np.clip(Y - y[None], 0, 1)[..., None]; s = np.gradient(cv2.GaussianBlur(y[None].astype(np.float32), (0, 0), 5)[0]); T_ = ruido(h, w, 26 if j < 2 else 14, 80 + j, 4); k = np.clip(.42 - s[None] * .75 + (T_ - .5) * .9, 0, 1)[..., None]; q = np.array(c, np.float32) * (1 - k) + np.array(l, np.float32) * k; fg = sm(0, .55, (Y - y[None]) / h)[..., None] * .5; q = q * (1 - fg) + np.array((.84, .66, .52), np.float32) * fg; C[..., :3] = C[..., :3] * (1 - m) + q * m; C[..., 3:] = np.maximum(C[..., 3:], m)
    hace('g_sierra', C, 420, px, its=80, cand=32, lama=.30, mx=200)
C = dict(p_piso=(40, 2.4, 5), p_carro=(60, 2.4, 5), p_fila2=(60, 2.4, 5), p_fila3=(84, 2.4, 5), g_globo1=(200, 1.8, 6), g_globo2=(200, 1.8, 6), g_para=(70, 2.4, 12), f_suelo=(150, 1.9, 114), f_suelo2=(180, 1.9, 114), f_tronco=(120, 1.9, 36), f_piedra1=(130, 2.4, 6), f_piedra2=(170, 2.4, 6), f_hongo=(70, 2.4, 6), f_hongo2=(44, 2.4, 6), f_zarza=(64, 2.4, 5), f_zarza2=(50, 2.4, 5), f_trampa=(54, 2.4, 5), f_rama=(260, 1.9, 110), f_helecho=(90, 2.4, 5))
FO = (.80, .84, .60)
def uno(k):
    if k == 'p_cielo': return cielo()
    if k == 'p_mar1': return mar(k, 1500, 190, .9, 3, (1., .84, .66), (.66, .52, .58), 260, 170)
    if k == 'p_mar2': return mar(k, 1500, 230, .9, 8, (1., .90, .78), (.70, .56, .60), 300, 300)
    if k == 'g_sierra': return hace(k, niebla(lee(k), (.94, .72, .60), .52, .20), 460, 1.3, its=80, cand=32, lama=.24, mx=160)
    if k == 'p_avion': return hace(k, lee(k), 760, 1.3, its=80, cand=28, lama=.24, mx=200)
    if k == 'p_avionc': L = cv2.resize(lee('p_avion'), None, fx=.4, fy=.4, interpolation=cv2.INTER_AREA); return hace(k, L, 150, 1.3 * .4, its=80, cand=28, lama=.24, mx=200)
    if k == 'p_cabina': return hace(k, lee('m_p_cabina'), 130, 2.4, its=80, cand=28, lama=.26, mx=130, abajo=0)
    if k == 'f_lejos': return hace(k, niebla(sat(lee(k), .8), FO, .74, .50), 420, 1.5, its=70, cand=28, lama=.24, mx=150)
    if k == 'f_medio': return hace(k, niebla(sat(lee(k), .9), FO, .40, .16), 500, 1.7, its=70, cand=28, lama=.22, mx=150)
    if k == 'f_cerca': return hace(k, niebla(sat(lee(k), .9), FO, .10, .0), 320, 1.9, its=70, cand=28, lama=.20, mx=130)
    n, px, ab = C[k]; L = lee(k if k[:2] == 'g_' else 'm_' + k); L = sat(L, .88) if k[0] == 'f' else L; kw = dict(corta=5) if k in ('f_suelo', 'f_suelo2', 'p_piso') else {}; hace(k, L, n, px, its=90, cand=32, lama=.26, mx=130, abajo=ab + (MG / px if kw else 0), **kw)
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as E: list(E.map(uno, sys.argv[1:] or ['p_avion', 'f_lejos', 'f_medio', 'f_cerca', 'p_cielo', 'p_mar1', 'p_mar2', 'g_sierra', 'p_avionc', 'p_cabina'] + list(C)))
