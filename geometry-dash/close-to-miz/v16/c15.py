"""c15.py [nombres]: el final. Pinta el cielo de la bahia (luna, nubes y su reflejo) y pasa a piezas los planos de b3/s15.py."""
from c12 import *
import c01, json
MX, MY, MR = 45, 98, 37                                                         # la luna: en el hueco de la ciudad, detras de los dos
def noche(L, k=1., con=1.18, cal=(1.03, .95, .86), pi=.36): c = np.clip((L[..., :3] - .40) * con + pi, 0, 1) * k * np.array(cal, np.float32); return sat(np.dstack([np.clip(c, 0, 1), L[..., 3]]).astype(np.float32), 1.06)
def cielo_final():
    """la luna se pega al final: en el agua solo queda su camino de luz, no un disco entero."""
    px = 1.4; W, H = int(1000 * px), int(214 * px); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); x, y = X / px - 500, 214 - Y / px; t = np.clip(y / 214, 0, 1)
    G = [(0, (.215, .150, .115)), (.10, (.165, .118, .100)), (.28, (.092, .074, .076)), (.55, (.050, .046, .058)), (1, (.020, .021, .032))]; F = np.dstack([np.interp(t, [a for a, _ in G], [c[i] for _, c in G]) for i in range(3)]).astype(np.float32); d = np.hypot(x - MX, y - MY)
    F += (np.exp(-((x + 180) / 190) ** 2 - (y / 60) ** 2) * .5 + np.exp(-((x - 380) / 130) ** 2 - (y / 50) ** 2) * .4)[..., None] * np.array((.17, .100, .055), np.float32)
    c01.estrellas(F, 300, 8, .42, .80); F += (np.exp(-d / 40) * .24 + np.exp(-d / 130) * .10)[..., None] * np.array((1, .93, .82), np.float32); lu_ = c01.luna(MR * px); LUN = (lu_, (MX + 500) * px, (214 - MY) * px)
    def nubes(sem, base, alto, cob, esc, ax=1.):
        n = fb(H, W, sem, esc, 7, .56, ax); g = fb(H, W, sem + 50, esc * .35, 3, .5, ax); v = np.clip((y - base) / alto, -1, 1.4); per = np.where(v < 0, 1 + v * 9, 1 - np.clip(v, 0, 2) ** 1.6); return n * .62 + g * .75 - .69 + cob - (1 - per) * .34
    for sem, base, alto, cob, esc, ax, op, lej in ((31, 132, 66, .12, 7, 1.6, .92, .25), (32, 60, 66, .12, 6, 1.35, .95, .12), (34, 22, 34, .10, 11, 1.9, .8, .45)):
        n = nubes(sem, base, alto, cob, esc, ax) - .34 * np.exp(-(d / 52) ** 2); a = np.clip(n / .06, 0, 1); a = a * a * (3 - 2 * a) * op; ux, uy = (MX - x), (MY - y); nn = np.hypot(ux, uy) + 1e-3; n2 = cv2.remap(n, np.clip(X + ux / nn * 9 * px, 0, W - 1), np.clip(Y - uy / nn * 9 * px, 0, H - 1), cv2.INTER_LINEAR); l = np.clip(.40 + (n - n2) * 5.4, 0, 1)      # la orilla que mira a la luna brilla
        ce = .30 + .95 * np.exp(-d / 150); som, luz_ = np.array([.066, .058, .066], np.float32), np.array([.60, .55, .50], np.float32); c = som * (1 - l[..., None]) + luz_ * (l * ce)[..., None]; c = c + np.exp(-y / 40)[..., None] * np.array([.10, .062, .038], np.float32) * (1 - l[..., None] * .5); c = c * (1 - lej) + F * lej; F = F * (1 - a[..., None]) + c * a[..., None]
    F = np.clip(F, 0, 1); T = np.dstack([F, np.ones((H, W), np.float32)]).astype(np.float32); R = agua(T, px, 9, .74, (.030, .026, .026)); R[..., 3] = 1; F = F.copy(); c01.pega(F, *LUN); T[..., :3] = np.clip(F, 0, 1)
    yy = np.arange(R.shape[0], dtype=np.float32)[:, None] / px; g = np.random.default_rng(5); w = 7 + yy * .22; rz = cv2.GaussianBlur(g.random((R.shape[0], R.shape[1] // 14 + 2)).astype(np.float32), (3, 3), .7); rz = cv2.resize(rz, (R.shape[1], R.shape[0]), interpolation=cv2.INTER_CUBIC); ca = np.exp(-(np.abs(x[:R.shape[0]] - MX) / w) ** 2) * np.clip((rz - .36) * 5, 0, 1) * np.clip(1.05 - yy / 230, .25, 1); R[..., :3] = R[..., :3] * .82 + ca[..., None] * np.array((.62, .56, .47), np.float32)
    I = np.vstack([T, R]).clip(0, 1); cv2.imwrite(B3 + '/r/f_cielo.png', (I[..., :3][..., ::-1] * 255).astype(np.uint8)); return hace('f_cielo', I, 640, px, its=90, cand=36, lama=.34, mx=280, opaca=True)
F = dict(f_piso=(170, 2.4, .86), f_bita=(64, 3., 1.25), f_astillas=(84, 3.2, 1.36), f_erizos=(130, 3.2, 3.0), f_nasas=(100, 3., 1.05), f_caja=(76, 3., 1.05), f_cajas2=(120, 2.8, 1.05), f_barril=(60, 3., 1.1), f_gancho=(90, 3., 1.15), f_bote=(240, 2.6, 1.0))
def desat(L, k): c = L[..., :3]; g = (c @ np.array([.3, .59, .11], np.float32))[..., None]; return np.dstack([np.clip(g + (c - g) * k, 0, 1), L[..., 3]]).astype(np.float32)
def antenas(L, px):
    """puntas de las antenas con luz: punto claro con cielo libre arriba."""
    m = ((L[..., :3].max(2) > .62) & (L[..., 3] > .5)).astype(np.uint8); n, _, st, ce = cv2.connectedComponentsWithStats(m); H, W = m.shape; r = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 60 and w < 9 and h < 9 and y > 6 and L[max(0, y - 40):y - 2, max(0, x - 3):x + w + 3, 3].max() < .1: r.append([round((x + w / 2 - W / 2) / px, 1), round((H - y - h / 2) / px, 1)])
    return r
def dos(k):
    if k == 'f_luna':
        px = 5.; R = 37; H = int(2 * (R + 3) * px); I = np.zeros((H, H, 4), np.float32); lu_ = c01.luna(R * px); B_ = np.zeros((H, H, 3), np.float32); c01.pega(B_, lu_, H / 2, H / 2); Y, X = np.mgrid[0:H, 0:H]; d = np.hypot(X - H / 2 + .5, Y - H / 2 + .5) / px; I[..., :3] = np.clip(B_ * np.array((1.04, 1., .93), np.float32), 0, 1); I[..., 3] = np.clip((R - .3 - d) * px, 0, 1); return hace(k, I, 230, px, tipos='rtem', its=110, cand=44, lama=.16, mx=150)
    if k == 'f_cielo': return cielo_final()
    if k in F: n, px, v = F[k]; L = noche(lee(k), v); L = desat(L, 1.25 if k == 'f_erizos' else .74); return hace(k, L, n, px, its=80, cand=32, lama=.26, mx=120)
    if k == 'f_velero': return hace(k, noche(lee(k), .62), 80, 1., its=80, cand=30, lama=.26, mx=300, tipos='rtm')
    if k == 'f_faro': return hace(k, noche(lee(k), .66), 130, 1.4, its=80, cand=32, lama=.26, mx=200)
    if k == 'f_ciudad':
        px = 1.6; L = lee(k); a = L[..., 3]; wy = np.flatnonzero((a > .5).sum(1) > a.shape[1] * .3).max() - int(4 * px); T = L[:wy].copy(); c = T[..., :3]; v_ = np.clip((c.max(2, keepdims=True) - .5) * 3, 0, 1); c = c * (1.04 - .20 * v_) * (1 - v_ + v_ * np.array((1, .93, .80), np.float32)); json.dump(antenas(L[:wy], px), open('pz/f_ciudad.json', 'w')); aire = np.array((.105, .080, .072), np.float32); c = c * .86 + aire * .14; c = np.clip(c * 1.02 + np.linspace(.0, .035, wy, dtype=np.float32)[:, None, None] * np.array((1, .72, .52), np.float32), 0, 1); T = np.dstack([c, T[..., 3]]).astype(np.float32); print('ciudad: la orilla queda a', round((L.shape[0] / 2 - wy) / px, 1), 'del centro'); hace(k, T, 1700, px, tipos='rt', its=90, cand=32, lama=.24, mx=200)
        return hace('f_ciudad_r', cv2.GaussianBlur(agua(T, px, 12, .80, (.030, .024, .022), 1.5)[:int(56 * px)], (0, 0), sigmaX=.8, sigmaY=1.3), 460, px, tipos='rtem', its=100, cand=36, lama=.26, mx=200)
    if k == 'f_muelle':
        px = 2.1; L = desat(noche(lee(k), .60, 1.12, (1.04, .95, .86)), .78); hace(k, L, 900, px, tipos='rte', its=90, cand=32, lama=.24, mx=230)
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as E: list(E.map(dos, sys.argv[1:] or ['f_cielo', 'f_luna', 'f_muelle', 'f_ciudad', 'f_velero', 'f_faro'] + list(F)))
