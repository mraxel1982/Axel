"""c07.py: aeropuerto -> piezas."""
from ajusta17 import *
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, B3); from arte import *
def cielo():
    px = 1.5; W, H = int(800 * px), int(350 * px); F = grad(H, W, [(0, (.26, .44, .66)), (.30, (.44, .60, .76)), (.55, (.72, .80, .85)), (.66, (.92, .86, .76)), (1, (.80, .78, .74))]); alt = (sm(.70, .12, np.linspace(0, 1, H))[:, None] - .5) * .24
    N = nubes(H, W, 380, .46, (1., .96, .90), (.60, .66, .74), (.4, -.8), 5, 2.4, .22, alt); N[..., 3] *= .92 * sm(.68, .48, np.linspace(0, 1, H))[:, None]; F = sobre(F, N); N = nubes(H, W, 180, .34, (1., .92, .82), (.72, .74, .78), (.4, -.7), 22, 5., .16); N[..., 3] *= .8 * np.exp(-((np.linspace(0, 1, H)[:, None] - .54) / .08) ** 2); F = sobre(F, N)
    F = np.dstack([np.clip(F, 0, 1), np.ones(F.shape[:2], np.float32)]).astype(np.float32); hace('a_cielo', F, 260, px, its=80, cand=32, lama=.45, mx=260, opaca=True)
C = dict(a_fondo=(1100, 1.8, None), a_sala=(1500, 1.9, None), a_piso=(220, 2., 60), a_sillas4=(190, 2.6, 5), a_sillas6=(260, 2.6, 5), a_pila=(150, 2.6, 5), a_maleta=(60, 2.6, 5), a_mojado=(24, 2.6, 5), a_banda=(90, 2.6, 5), a_carrito=(40, 2.6, 5), a_arco=(70, 2.6, 5), a_poste=(14, 2.6, 5))
def sobre_(L, c): a = L[..., 3:]; return np.dstack([L[..., :3] * a + np.array(c, np.float32) * (1 - a), np.ones(L.shape[:2], np.float32)]).astype(np.float32)
def uno(k):
    if k == 'a_techo': return hace(k, sobre_(lee('a_sala')[52:147], (.20, .13, .09)), 330, 1.9, its=80, cand=28, lama=.22, mx=170, corta=8)
    if k == 'a_zocalo': return hace(k, sat(sobre_(lee('a_sala')[478:627], (.3, .3, .3)), 1.15), 760, 1.9, its=80, cand=28, lama=.22, mx=170, corta=8)
    if k == 'a_col': return hace(k, np.vstack([q := sobre_(lee('a_sala')[300:478, 770:808], (.5, .5, .48)), q[:166][::-1]]), 46, 1.9, its=80, cand=28, lama=.22, mx=130, corta=1)
    if k == 'a_cielo': return cielo()
    n, px, ab = C[k]
    if k == 'a_piso': return hace(k, lee('m_' + k), n, px, its=80, cand=28, lama=.24, mx=130, corta=6, abajo=ab + 20)
    if ab is None: hace(k, lee(k), n, px, its=70, cand=28, lama=.24, mx=140, h0=330)
    else: hace(k, lee('m_' + k), n, px, its=90, cand=32, lama=.28, mx=130, abajo=ab)
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as E: list(E.map(uno, sys.argv[1:] or ['a_fondo', 'a_cielo'] + ['a_techo', 'a_zocalo', 'a_col'] + list(C)[2:]))
