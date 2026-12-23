"""coches de la carrera (tomas r1 persecucion, r2 lateral, r3 de frente) y los cuadros del derrape de 180 grados. Todo sale del coche de pocas caras."""
import time, json
from concurrent.futures import ProcessPoolExecutor
from lp import *
from shapely.geometry import box as caja_
NEGRO = dict(chapa=(.040, .037, .047), metal=.85, brillo=1.35, gris=.78, ruido=.03); ROJO = dict(chapa=(.215, .013, .025), metal=.70, brillo=1.12, gris=.55, ruido=.03)
CL = {6: 4, 12: 5, 7: 1, 5: 6, 2: 7}                                            # material -> clase de luz (4 faro, 5 linea, 1 piloto, 6 llanta, 7 cristal, 0 chapa)
def clase(m, faro_cerca=True): return np.array([CL.get(int(v), 0) for v in m], np.int8)
def recorta(t, c, m, B=(-420, -215, 420, 215), gordo=260):
    """parte lo que se sale mucho de la pantalla: ninguna pieza con el centro lejos de lo visible."""
    W = caja_(*B); T, C, M = [], [], []
    for q, w, k in zip(t, c, m):
        a, b = q.min(0), q.max(0)
        if b[0] < B[0] or a[0] > B[2] or b[1] < B[1] or a[1] > B[3]: continue
        if (b - a).max() < gordo and a[0] > B[0] - 60 and b[0] < B[2] + 60 and a[1] > B[1] - 60 and b[1] < B[3] + 60: T.append(q); C.append(w); M.append(k); continue
        p = Polygon(q).intersection(W)
        if p.is_empty or p.geom_type != 'Polygon': continue
        e = np.array(p.exterior.coords)[:-1]
        for i in range(1, len(e) - 1): T.append(np.array([e[0], e[i], e[i + 1]])); C.append(w); M.append(k)
    return (np.array(T) if T else np.zeros((0, 3, 2))), (np.array(C) if C else np.zeros((0, 3))), np.array(M)
def guarda_(nom, D): np.savez_compressed(f'../malla/{nom}.npz', **{f'{n}_{e}': w.astype(np.float32 if e != 'l' else np.int8) for n, (a, b, c) in D.items() for e, w in (('t', a), ('c', b), ('l', c))})
def coche(d, yaw, pos, cam, pint, steer=0, spin=.3, radios=10, refl=None, **k):
    T, m, g, s = coche_lp(d, spin=spin, steer=steer, radios=radios); q = pinta_lp(giro_y(T, yaw, pos), m, g, s, cam, **{**pint, **k}); return q
def espejo(d, yaw, pos, cam, pint, osc=.30, **k):
    """reflejo en el asfalto mojado: el mismo coche visto desde debajo del suelo y puesto boca abajo."""
    c2 = ml.Cam((cam.p[0], -cam.p[1], cam.p[2]), yaw=0, f=cam.f, cx=cam.cx, cy=cam.cy); t, c, m = coche(d, yaw, pos, c2, pint, **k); t = t.copy(); t[..., 1] = 2 * cam.cy - t[..., 1]; luz = np.isin(m, (6, 7, 12))[:, None]; return t, np.where(luz, c * .75, c * osc), m
# ---- derrape: trayectoria del centro del coche y giro
TA, TD, FPS = .34, 1.02, 40                                                       # s de acercamiento, s de derrape, cuadros por segundo
suave = lambda u: u * u * (3 - 2 * u)
from scipy.interpolate import PchipInterpolator
_U = [0, .12, .25, .38, .50, .62, .74, .85, .93, 1.0]                             # el coche se clava, se cruza de lado y la cola barre la pantalla hasta taparla
_Z = PchipInterpolator(_U, [11.0, 9.3, 7.9, 6.7, 5.8, 5.05, 4.35, 3.72, 3.26, 2.90]); _A = PchipInterpolator(_U, [183, 190, 208, 235, 263, 292, 318, 338, 350, 357]); _X = PchipInterpolator(_U, [-1.5, -1.02, -.48, .02, .42, .64, .66, .50, .32, .12])
def pista_(t):
    """t desde el inicio del plano -> (x, z, yaw). Primero viene recto; luego gira 180 grados y se cruza hasta tapar la camara."""
    if t < TA: u = t / TA; return -1.9 + .4 * u, 28 - 17 * u, math.radians(180 + 3 * u)
    u = min(1, (t - TA) / TD); return float(_X(u)), float(_Z(u)), math.radians(float(_A(u)))
CAMD = dict(pos=(0, .80, 0), f=300)
def cuadro(i):
    t = TA + i / FPS; x, z, a = pista_(t); cam = ml.Cam(CAMD['pos'], yaw=0, f=CAMD['f'], cx=0, cy=0); fr = suave(min(1, max(0, (t - TA) / .25))); t2, c, m = coche(0, a, (x, 0, z), cam, NEGRO, steer=-26 * fr, spin=.9 * i, radios=6, min_px=5 if z > 9 else 7, k=2.0, giro=-24, pilotos=1.0, faros=1.0)
    t2, c, m = recorta(t2, c, m); l = clase(m); v = min(1, max(.22, (z - 2.75) / .95)); c = np.where((l == 0)[:, None], np.minimum(c, .62) * v, c); return i, t2, c, l, (x, z, a)
if __name__ == '__main__' and 'derrape' not in sys.argv[1:]:
    t0 = time.time(); R = {}
    # r1: persecucion, camara detras a 1.35 m del suelo
    cam = ml.Cam((0, 1.35, 0), yaw=0, f=330, cx=0, cy=0); D = {}
    for n, x, z, p, y in (('rojo', 1.70, 7.0, ROJO, -.035), ('negro', -1.75, 6.2, NEGRO, .035)): t, c, m = coche(1, y, (x, 0, z), cam, p, min_px=4, giro=0); D[n] = (t, c, clase(m)); t, c, m = espejo(0, y, (x, 0, z), cam, p, min_px=10); D[n + '_r'] = (t, c, clase(m))
    guarda_('r1', D); R['r1'] = D
    # r2: lateral; van hacia la derecha. Las llantas van aparte para que giren
    cam = ml.Cam((0, .95, -7.4), yaw=0, f=470, cx=0, cy=0); D = {}
    for n, x, z, p in (('negro', 0, 2.7, NEGRO), ('rojo', 0, 0, ROJO)): t, c, m = coche(1, math.pi / 2, (x, 0, z), cam, p, min_px=4, giro=-60, radios=0); D[n] = (t, c, clase(m)); t, c, m = espejo(0, math.pi / 2, (x, 0, z), cam, p, min_px=10, giro=-60); D[n + '_r'] = (t, c, clase(m))
    ruedas = {n: [(float(cam(np.array([[c, WR, z - .93]]))[0, 0]), float(cam(np.array([[c, WR, z - .93]]))[0, 1]), 470 / (7.4 + z - .93) * .255) for c in (RW, FW)] for n, z in (('negro', 2.7), ('rojo', 0))}; guarda_('r2', D); R['r2'] = D
    # r3: camara baja delante de los coches, mirando hacia atras
    cam = ml.Cam((0, .62, 0), yaw=0, f=330, cx=0, cy=0); D = {}
    for n, x, z, p, y in (('rojo', 2.1, 8.2, ROJO, math.pi - .10), ('negro', -1.15, 5.4, NEGRO, math.pi + .12)): t, c, m = coche(1, y, (x, 0, z), cam, p, min_px=4, giro=-24); D[n] = (t, c, clase(m)); t, c, m = espejo(0, y, (x, 0, z), cam, p, min_px=10, giro=-24); D[n + '_r'] = (t, c, clase(m))
    guarda_('r3', D); R['r3'] = D
    print({k: {n: len(v[0]) for n, v in d.items()} for k, d in R.items()}, 'ruedas', ruedas, '%.1f' % (time.time() - t0))
    json.dump(ruedas, open('../malla/ruedas.json', 'w'))
if __name__ == '__main__':
    t0 = time.time(); ruedas = json.load(open('../malla/derrape.json'))['ruedas']; n = int(round(TD * FPS)); D, meta = {}, []; cam = ml.Cam(CAMD['pos'], yaw=0, f=CAMD['f'])
    x, z, a = pista_(TA); t, c, m = coche(0, a, (x, 0, z), cam, NEGRO, min_px=3, k=3, giro=-24); D['lejos'] = (t, c, clase(m))
    with ProcessPoolExecutor(4) as ex:
        for i, t, c, l, p in ex.map(cuadro, range(n)): D[f'f{i:02d}'] = (t, c, l); meta.append(p)
    guarda_('derrape', D); json.dump(dict(TA=TA, TD=TD, FPS=FPS, n=n, f=CAMD['f'], h=CAMD['pos'][1], pos=meta, ruedas=ruedas), open('../malla/derrape.json', 'w')); print('derrape', n, 'cuadros', sum(len(D[k][0]) for k in D), 'max', max(len(D[k][0]) for k in D), '%.1f' % (time.time() - t0))
    from geo import guarda
    T_ = [muestra(D[f'f{i:02d}'][0], D[f'f{i:02d}'][1], 740, 292, 1, cy=19) for i in (0, 4, 8, 12, 16, 20, 24, 28, 31, 34, 37, n - 1)]; guarda('../ver/carrera.png', np.vstack([np.hstack(T_[i:i + 3]) for i in range(0, 12, 3)]))
