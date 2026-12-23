"""escena.py : separa una imagen en capas de profundidad, rellena lo que tapan las capas cercanas y convierte cada capa en malla de triangulos."""
import sys, json, time
from geo import *
from concurrent.futures import ThreadPoolExecutor
GG = .62
def poli(sh, P, v=1):
    m = np.zeros(sh, np.uint8)
    for q in P: cv2.fillPoly(m, [np.round(np.array(q, np.float32) * 16).astype(np.int32)], int(v), 8, 4)
    return m > 0
def caja(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def elip(x, y, a, b=None, n=28): b = b or a; return [(x + a * np.cos(t), y + b * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
def rellena(I, known, need, esc=4, cerca=False):
    """rellena 'need' a partir de 'known' (difusion en baja resolucion: basta para lo que casi siempre queda tapado)."""
    H, W = I.shape[:2]; h, w = H // esc, W // esc; a = cv2.resize(I * known[..., None], (w, h), interpolation=cv2.INTER_AREA); b = cv2.resize(known.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); ok = b > .35; J = np.where(ok[..., None], a / np.maximum(b, 1e-3)[..., None], 0); J8 = (np.clip(J, 0, 1) ** GG * 255).astype(np.uint8); mk, rd = (~ok).astype(np.uint8), 5
    if cerca: nd = cv2.resize(need.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA) > 0; mk &= cv2.dilate(nd.astype(np.uint8), np.ones((3, 3))); rd = 7        # solo junto a lo que hace falta
    R = (cv2.inpaint(J8, mk, rd, cv2.INPAINT_TELEA).astype(np.float32) / 255) ** (1 / GG); R = cv2.resize(cv2.GaussianBlur(R, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_LINEAR); O = I.copy(); k = need & ~known; O[k] = R[k]; return O
def quita(I, P, crece=3, esc=2):
    """borra objetos sueltos (se animan aparte)."""
    m = poli(I.shape[:2], P); m = cv2.dilate(m.astype(np.uint8), np.ones((2 * crece + 1,) * 2)) > 0; return rellena(I, ~m, m, esc)
def suaviza(I, sp=7, sr=12):
    """zonas planas con bordes nitidos: los triangulos siguen los bordes de verdad y no el grano de la pintura."""
    if not sp: return I
    J = (np.clip(I, 0, 1) ** GG * 255).astype(np.uint8); return (cv2.pyrMeanShiftFiltering(J[..., ::-1].copy(), sp, sr, maxLevel=1)[..., ::-1].astype(np.float32) / 255) ** (1 / GG)
def amplia(I, k):
    J = np.clip(cv2.resize(I ** GG, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4), 0, 1); B = cv2.GaussianBlur(J, (0, 0), 1.6); return np.clip(J + .45 * (J - B), 0, 1) ** (1 / GG)
def afina(I, P, banda=10, it=4):
    """silueta exacta de un objeto a partir de un poligono aproximado (GrabCut en una banda alrededor del borde)."""
    H, W = I.shape[:2]; m = poli((H, W), P).astype(np.uint8); e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * banda + 1,) * 2); d, r = cv2.dilate(m, e), cv2.erode(m, e); g = np.where(r > 0, cv2.GC_FGD, np.where(d == 0, cv2.GC_BGD, np.where(m > 0, cv2.GC_PR_FGD, cv2.GC_PR_BGD))).astype(np.uint8); J = (np.clip(I, 0, 1) ** GG * 255).astype(np.uint8)[..., ::-1].copy(); ys, xs = np.where(d > 0); a, b, c, f = max(0, xs.min() - 30), max(0, ys.min() - 30), min(W, xs.max() + 31), min(H, ys.max() + 31); g2 = g[b:f, a:c].copy(); cv2.grabCut(J[b:f, a:c].copy(), g2, None, np.zeros((1, 65)), np.zeros((1, 65)), it, cv2.GC_INIT_WITH_MASK); o = np.zeros((H, W), np.uint8); o[b:f, a:c] = np.isin(g2, (cv2.GC_FGD, cv2.GC_PR_FGD)); o = cv2.morphologyEx(o, cv2.MORPH_OPEN, np.ones((5, 5))); o = cv2.morphologyEx(o, cv2.MORPH_CLOSE, np.ones((5, 5))); n, lb, st, _ = cv2.connectedComponentsWithStats(o); return lb == 1 + np.argmax(st[1:, 4]) if n > 1 else o > 0
def luz(C):
    """clase de luz de cada triangulo: 1 roja, 2 calida, 3 blanca, 0 nada."""
    r, g, b = C[:, 0], C[:, 1], C[:, 2]; mx = C.max(1); mn = C.min(1); s = (mx - mn) / np.maximum(mx, 1e-3); o = np.zeros(len(C), np.int8); o[(mx > .50) & (s < .35)] = 3; o[(r > .33) & (r > b * 1.30) & (g > b * 1.05) & (g > r * .40) & (s > .22)] = 2; o[(r > .24) & (r > g * 2.1) & (r > b * 1.45)] = 1; return o
def escena(nombre, I, capas, u, cx, cy, N=5500, ext=36, hmin=1.7, lam=.01, peso=None, quitar=(), barridos=14, salida='../malla/', filtro=(7, 12), oculto=.08, cerca=False):
    """capas de lejos a cerca: [(id, [poligonos] | mascara | None si es el fondo, opciones)]. u: unidades por pixel; (cx,cy): pixel que cae en el centro de pantalla."""
    t0 = time.time(); H, W = I.shape[:2]; I = quita(I, quitar) if len(quitar) else I; I = suaviza(I, *filtro) if filtro else I; lab = np.zeros((H, W), np.int32)
    for i, (n, P, *o) in enumerate(capas):
        if P is not None: lab[P if isinstance(P, np.ndarray) else poli((H, W), P)] = i
    ps = np.ones((H, W), np.float32) if peso is None else peso; J = []
    g = cv2.GaussianBlur(np.clip(I, 0, 1) ** GA, (0, 0), 1.0); d = np.sqrt(sum(cv2.Sobel(g[..., c], cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(g[..., c], cv2.CV_32F, 0, 1) ** 2 for c in range(3))); d = (d * ps) ** .75
    fijo = sum(o[0].get('N', 0) for _, _, *o in capas if o); tot = sum(d[lab == i].sum() * (capas[i][2].get('n', 1) if len(capas[i]) > 2 else 1) for i in range(len(capas)) if not (len(capas[i]) > 2 and capas[i][2].get('N')))
    for i, (n, P, *o) in enumerate(capas):
        o = o[0] if o else {}; core = lab == i; e = o.get('ext', ext); m = core | ((cv2.dilate(core.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1,) * 2)) > 0) & (lab > i)) if e else core
        if o.get('todo'): m = np.ones((H, W), bool)                         # capa completa: lo tapado se rellena entero
        K = rellena(I, core, m, cerca=cerca) if (m & ~core).any() else I; w = np.where(core, ps * o.get('peso', 1), oculto).astype(np.float32); ys, xs = np.where(m); a, b, c, f = max(0, xs.min() - 4), max(0, ys.min() - 4), min(W, xs.max() + 5), min(H, ys.max() + 5); nt = o.get('N') or max(40, int((N - fijo) * d[core].sum() * o.get('n', 1) / tot)); J.append((n, K[b:f, a:c], m[b:f, a:c], w[b:f, a:c], nt, a, b, o))
    def uno(q):
        n, K, m, w, nt, a, b, o = q; full = m.all(); fr = m.mean(); V, T, C, E, s = malla(K, int(nt * (1.0 if full else 1.08 + .10 * (1 - fr))), mask=None if full else m, peso=w, hmin=o.get('hmin', hmin), barridos=barridos, lam=lam); return n, V + (a, b), T, C, s
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(uno, J))
    out = {}
    for n, V, T, C, s in R:
        X = np.stack([(V[:, 0] - cx) * u, (cy - V[:, 1]) * u], -1); Q = X[T]; ar = np.abs((Q[:, 1, 0] - Q[:, 0, 0]) * (Q[:, 2, 1] - Q[:, 0, 1]) - (Q[:, 1, 1] - Q[:, 0, 1]) * (Q[:, 2, 0] - Q[:, 0, 0])) / 2; k = ar > .15; out[n] = (Q[k], C[k], luz(C[k])); print(f'  {nombre}.{n}: {k.sum()} triangulos ({s})')
    os.makedirs(salida, exist_ok=True); np.savez_compressed(f'{salida}{nombre}.npz', **{f'{n}_{q}': v.astype(np.float32 if q != 'l' else np.int8) for n, (a, b, c) in out.items() for q, v in (('t', a), ('c', b), ('l', c))}); print(nombre, 'total', sum(len(v[0]) for v in out.values()), '%.1fs' % (time.time() - t0)); return out
def vista(out, orden=None, k=2.4, W=711, H=320, mov={}, fondo=(0, 0, 0), z=1.0, cam=(0, 0), par={}):
    """compone las capas como se veran. mov: desplazamiento por capa; cam: punto que mira la camara, par: paralaje de cada capa."""
    k = k * z; w, h = int(W * k / z), int(H * k / z); im = np.zeros((h, w, 3), np.float32) + np.array(fondo, np.float32)
    for n in orden or out:
        Q, C, l = out[n]; dx, dy = mov.get(n, (0, 0)); p = par.get(n, 1); dx -= cam[0] * p; dy -= cam[1] * p
        for q, c in zip(Q, C): cv2.fillConvexPoly(im, np.round(np.stack([(q[:, 0] + dx) * k + w / 2, h / 2 - (q[:, 1] + dy) * k], -1) * 16).astype(np.int32), [float(v) for v in c], cv2.LINE_AA, 4)
    return im
def carga(n, d='../malla/'): z = np.load(d + n + '.npz'); return {k[:-2]: (z[k[:-2] + '_t'], z[k[:-2] + '_c'], z[k[:-2] + '_l']) for k in z.files if k.endswith('_t')}
def pesos(H, W, L):
    p = np.ones((H, W), np.float32)
    for P, v in L: p[poli((H, W), [P])] = v
    return p
