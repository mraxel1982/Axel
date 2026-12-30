"""c06.py: vecindad -> piezas."""
from ajusta17 import *
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, B3); from arte import *
def cielo():
    px = 1.6; W, H = int(800 * px), int(370 * px); F = grad(H, W, [(0, (.33, .37, .46)), (.30, (.55, .52, .54)), (.50, (.86, .66, .50)), (.60, (.98, .72, .44)), (.68, (.95, .60, .36)), (1, (.60, .40, .30))]); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); sx, sy = W * .70, H * .565
    d = np.hypot((X - sx) / (.40 * W), (Y - sy) / (.34 * H)); g = np.exp(-d * d * 2.4)[..., None]; F = F * (1 - g * .75) + np.array((1., .86, .58), np.float32) * g * .75; d2 = np.hypot(X - sx, Y - sy); s = sm(30, 24, d2)[..., None]; F = F * (1 - s) + np.array((1., .96, .82), np.float32) * s
    alt = (sm(.62, .10, np.linspace(0, 1, H))[:, None] - .5) * .30; N = nubes(H, W, 430, .52, (1., .80, .58), (.50, .42, .46), (.6, .8), 12, 3.4, .20, alt); N[..., 3] *= .88 * sm(.60, .42, np.linspace(0, 1, H))[:, None]; F = sobre(F, N); N = nubes(H, W, 210, .36, (1., .74, .50), (.62, .46, .44), (.7, .5), 31, 5.5, .16); N[..., 3] *= .75 * np.exp(-((np.linspace(0, 1, H)[:, None] - .47) / .09) ** 2); F = sobre(F, N)
    F = np.dstack([np.clip(F, 0, 1), np.ones(F.shape[:2], np.float32)]).astype(np.float32); hace('v_cielo', F, 330, px, its=90, cand=32, lama=.45, mx=260, opaca=True)
N = dict(v_fila=(1500, 1.8), v_fila2=(1500, 1.8)); C = dict(v_azul=(300, 2., 126), v_rojo=(300, 2., 126), v_amar=(300, 2., 126), v_rosa=(240, 2., 126), v_piso=(300, 2., 106), v_nopal3=(150, 2.4, 5), v_nopal2=(110, 2.4, 5), v_vidrio3=(90, 2.4, 5), v_vidrio2=(66, 2.4, 5), v_tinaco=(56, 2.4, 5), v_cajas=(70, 2.4, 5), v_mata=(150, 2.4, 5), v_antena=(26, 2.4, 5), v_lavadero=(70, 2.4, 5), v_toldo=(60, 2.4, 40))
def uno(k):
    if k == 'v_cielo': return cielo()
    if k in N: L = lee(k); L = L[:int(395 * 1.8)]; return hace(k, L, N[k][0], N[k][1], its=70, cand=28, lama=.22, mx=130, h0=400)
    n, px, ab = C[k]; hace(k, lee('m_' + k), n, px, its=90, cand=32, lama=.28, mx=130, abajo=ab)
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as E: list(E.map(uno, sys.argv[1:] or ['v_fila', 'v_fila2', 'v_cielo'] + list(C)))
