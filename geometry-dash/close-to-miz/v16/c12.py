"""c12.py: el campo inundado -> piezas. Cada cosa lleva su reflejo en el agua: la misma imagen volteada, con olas, borrosa y teñida."""
from c11 import *
def agua(T, px, sem=1, k=.74, tinte=(.075, .070, .050), fuerza=1., prof=180.):
    """T: lo que esta arriba del agua (su ultima fila es la orilla del agua). Devuelve su reflejo."""
    H, W = T.shape[:2]; R = T[::-1].copy(); R[..., :3] *= R[..., 3:]; d = np.arange(H, dtype=np.float32)[:, None] / px; Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.zeros((H, W), np.float32); g = np.random.default_rng(sem)
    for esc, am in ((34, 1.), (15, .55), (7, .3)):                                  # olas alargadas: mas finas junto a la orilla del agua
        lin = g.random((160, max(4, int(W / px / esc) + 3))).astype(np.float32) - .5; v = np.log1p(d / 5) * 26 * 34 / esc / 2.2; mx = X / px / esc; a += am * cv2.remap(cv2.GaussianBlur(lin, (3, 3), .8), np.clip(mx + 1, 0, lin.shape[1] - 1), np.broadcast_to(v % 158, (H, W)).astype(np.float32), cv2.INTER_CUBIC)
    amp = fuerza * (.9 + 7.5 * np.clip(d / 120, 0, 1.4)) * px; m = cv2.remap(R, X + a * amp * .9, np.clip(Y + a * amp * 1.5, 0, H - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    for lo in (30, 90): s = lo / 40 * px * .8; b = cv2.GaussianBlur(m, (0, 0), sigmaX=s * .45, sigmaY=s); w = np.clip((d - lo * .4) / lo, 0, 1)[..., None]; m = m * (1 - w) + b * w
    al = m[..., 3:]; c = m[..., :3] / np.maximum(al, 1e-3); f = (k * (1 - .34 * np.clip(d / prof, 0, 1)))[..., None]; g_ = (c @ np.array([.3, .59, .11], np.float32))[..., None]; c = (g_ + (c - g_) * .86) * f + np.array(tinte, np.float32) * (1 - f) * 1.2; return np.dstack([np.clip(c, 0, 1), np.clip((al[..., 0] - .40) / .20, 0, 1)]).astype(np.float32)
def luz(L, k=1.10, con=1.12, cal=(1.05, 1., .90)): c = L[..., :3]; c = np.clip((c - .40) * con + .38, 0, 1) * np.array(cal, np.float32); return sat(np.dstack([np.clip(c, 0, 1), L[..., 3]]).astype(np.float32), k)
def verdes(L): c = L[..., :3].copy(); g = np.clip((c[..., 1] - c[..., 2]) * 5, 0, 1) * np.clip((c[..., 1] - .90 * c[..., 0]) * 10, 0, 1); c[..., 0] *= 1 - .34 * g; c[..., 2] *= 1 + .25 * g; c *= (1 - .08 * g)[..., None]; return np.dstack([c, L[..., 3]]).astype(np.float32)
def golpes(L, px, wy, n=8, ancho=.80, sube=.94):
    """franjas del golpe (x0, x1, y0, y1) desde la fila wy hacia arriba, un poco mas chicas que el dibujo."""
    m = L[:wy, :, 3] > .55; W = m.shape[1]; ys = np.flatnonzero(m.sum(1) > 3); y0, y1 = ys[0], ys[-1] + 1; r = []
    for i in range(n):
        a, b = int(y0 + (y1 - y0) * i / n), int(y0 + (y1 - y0) * (i + 1) / n); w = [np.flatnonzero(f) for f in m[a:b] if f.any()]
        if w: q = np.concatenate(w); l, h = np.percentile(q, (6, 94)); c, e = (l + h) / 2, (h - l) / 2 * ancho; r.append([round((c - e - W / 2) / px, 1), round((c + e - W / 2) / px, 1), round((wy - b) / px * sube, 1), round((wy - a) / px * sube, 1)])
    return r
PIE = dict(k_pacas=(210, 2.6), k_molino=(120, 2.8), k_caseta=(200, 2.6), k_espanta=(170, 3.), k_tractor=(230, 2.8), k_tocon=(130, 2.8), k_girasol=(180, 3.), k_cerca=(110, 3.2))        # paradas en el agua: con reflejo
CU = dict(k_sauce1=(110, 2.4), k_sauce2=(110, 2.4), k_columpio=(110, 2.6), k_canasta=(110, 2.6), k_gancho=(110, 2.6), k_panal=(130, 2.6))                      # colgadas: el reflejo va aparte
def cielo_campo():
    """tarde con cumulos: el sol en (250, 100). Va de 0 (horizonte) a 215 de alto, y abajo su reflejo."""
    px = 1.3; W, H = int(1000 * px), int(212 * px); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); x, y = X / px - 500, 212 - Y / px; t = np.clip(y / 212, 0, 1)
    G = [(0, (1., .70, .40)), (.10, (.98, .74, .50)), (.28, (.84, .72, .60)), (.55, (.56, .61, .62)), (1, (.31, .42, .52))]; F = np.dstack([np.interp(t, [a for a, _ in G], [c[i] for _, c in G]) for i in range(3)]).astype(np.float32); dS = np.hypot(x - 250, (y - 100) * 1.1)
    F += (np.exp(-dS / 120) * .30)[..., None] * np.array([1, .62, .28], np.float32) + (np.exp(-(dS / 44) ** 1.5) * .55)[..., None] * np.array([1, .80, .50], np.float32)
    def nubes(sem, base, alto, cob, esc, ax=1.):                                    # cumulos: base plana, copa de coliflor
        n = fb(H, W, sem, esc, 7, .56, ax); g = fb(H, W, sem + 50, esc * .35, 3, .5, ax); v = np.clip((y - base) / alto, -1, 1.4); per = np.where(v < 0, 1 + v * 9, 1 - np.clip(v, 0, 2) ** 1.6); return n * .62 + g * .75 - .69 + cob - (1 - per) * .34
    for sem, base, alto, cob, esc, ax, op, lej in ((21, 128, 70, .10, 7, 1.5, .9, .35), (22, 74, 74, .13, 6, 1.25, 1., .15), (24, 30, 40, .10, 11, 1.8, .85, .5)):
        n = nubes(sem, base, alto, cob, esc, ax) - .22 * np.exp(-(dS / 58) ** 2); a = np.clip(n / .055, 0, 1); a = a * a * (3 - 2 * a) * op; dx, dy = 9 * px, 4 * px; n2 = cv2.remap(n, np.clip(X + np.sign(250 - x) * dx, 0, W - 1), np.clip(Y - dy, 0, H - 1), cv2.INTER_LINEAR); l = np.clip(.52 + (n - n2) * 5.2, 0, 1); v = np.clip((y - base) / alto * 1.2 + .1, 0, 1); l = np.clip(l * .7 + v * .42, 0, 1)[..., None]
        som, luz_ = np.array([.52, .44, .44], np.float32), np.array([1.02, .90, .74], np.float32); c = som * (1 - l) + luz_ * l; c = c + (np.exp(-dS / 90) * .30)[..., None] * np.array([1, .58, .25], np.float32); c = c * (1 - lej) + F * lej; F = F * (1 - a[..., None]) + c * a[..., None]
    F = np.clip(F, 0, None); F = F / (1 + .16 * F) * 1.04; T = np.dstack([F, np.ones((H, W), np.float32)]).astype(np.float32); R = agua(T, px, 9, .80); R[..., 3] = 1; I = np.vstack([T, R]); cv2.imwrite(B3 + '/r/k_cielo.png', (I[..., :3][..., ::-1] * 255).clip(0, 255).astype(np.uint8)); return hace('k_cielo', I, 460, px, its=90, cand=36, lama=.40, mx=280, opaca=True)
def uno(k):
    if k == 'k_cielo': return cielo_campo()
    if k in PIE:
        n, px = PIE[k]; L = luz(lee(k)); wy = L.shape[0] - int(8 * px); h = golpes(L, px, wy); T = L[:wy]; I = np.vstack([T, agua(T, px, len(k) + ord(k[2]))]); return hace(k, I, n, px, its=80, cand=32, lama=.26, mx=130, hit=h)
    if k in CU:
        n, px = CU[k]; L = luz(lee(k)); wy = L.shape[0] - int(4 * px); h = golpes(L, px, wy); h = [[a, b, (c / .94) + 3, (d / .94) + 3] for a, b, c, d in h]; T = L[:wy]; hace(k, T, n, px, its=80, cand=32, lama=.26, mx=130, hit=h); return hace(k + '_r', agua(T, px, ord(k[2])), int(n * .6), px, its=70, cand=28, lama=.30, mx=150)
    if k == 'k_medio': px = 1.7; L = luz(lee(k), 1.08); wy = L.shape[0] - int(7.7 * px); T = L[:wy]; bru = np.array([.92, .74, .56], np.float32); T = np.dstack([T[..., :3] * .70 + bru * .30, T[..., 3]]).astype(np.float32); return hace(k, np.vstack([T, agua(T, px, 3)]), 640, px, its=90, cand=36, lama=.28, mx=200)
    if k == 'k_lejos': px = 1.5; L = luz(lee(k), 1.0); wy = L.shape[0] - int(10.5 * px); T = L[:wy]; t = np.linspace(.62, .34, wy, dtype=np.float32)[:, None, None]; T = np.dstack([T[..., :3] * (1 - t) + np.array([.96, .70, .47], np.float32) * t, T[..., 3]]).astype(np.float32); return hace(k, np.vstack([T, agua(T, px, 4)]), 330, px, its=90, cand=36, lama=.30, mx=240)
    if k == 'k_orilla': px = 2.2; L = luz(lee(k), 1.05); wy = L.shape[0] - int(4 * px); T = L[:wy]; return hace(k, np.vstack([T, agua(T, px, 5)]), 330, px, its=90, cand=32, lama=.26, mx=150)
    if k == 'k_mapa': return hace(k, verdes(luz(lee(k), .92, 1.1, (1., 1., .97))), 460, 1.5, its=90, cand=36, lama=.28, mx=240, opaca=True)
    if k == 'k_mapa2':                                                              # el centro: la orilla se funde con el mapa grande
        L = verdes(luz(lee(k), .92, 1.1, (1., 1., .97))); return hace(k, L, 560, 2., its=90, cand=36, lama=.28, mx=240, opaca=True)
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as E: list(E.map(uno, sys.argv[1:] or ['k_cielo', 'k_medio', 'k_lejos', 'k_orilla', 'k_mapa', 'k_mapa2'] + list(PIE) + list(CU)))
