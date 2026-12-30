"""c10.py: la calle del autobus: de capas a piezas."""
from c08 import *
C10 = dict(u_puerta=(30, 3., 2), u_rueda=(34, 3., 2), u_parada=(110, 2.2, 4), u_cajas=(75, 2.4, 4), u_conten=(110, 2.2, 4), u_reja=(60, 2.4, 4), u_bus=(560, 2.0, 4))
def uno10(k):
    if k[:7] == 'u_calle': return hace(k, sat(lee(k), 1.12) * np.array((.80, .82, .86, 1)), 900, 1.5, its=70, cand=28, lama=.20, mx=170, corta=5)
    if k[:6] == 'u_refl':                                                        # lo mismo de cabeza, corrido hacia abajo por el agua y mas oscuro
        L = lee('u_calle_' + k[-1]).copy(); px = 1.5; y0 = int(round((216 + 46) * px)); A = L[y0 - int(144 * px):y0 + 1][::-1]; F = A[..., :3] * A[..., 3:] + np.array((.045, .052, .070)) * (1 - A[..., 3:]); s = cv2.GaussianBlur(F, (0, 0), sigmaX=1.6, sigmaY=9.); h = np.linspace(0, 1, len(s))[:, None, None]; F = s * (.62 - .16 * h) + np.array((.012, .013, .016)); n_ = cv2.resize(np.random.default_rng(4).random((len(s) // 5, s.shape[1] // 60)).astype(np.float32), (s.shape[1], len(s)), interpolation=cv2.INTER_CUBIC)[..., None]; F = F * (.72 + .5 * n_); return hace(k, np.dstack([np.clip(F, 0, 1), np.ones(F.shape[:2])]).astype(np.float32), 260, px, its=60, cand=24, lama=.10, mx=230, corta=5)
    if k == 'u_busr': L = lee('u_bus')[::-1].copy(); L[..., :3] = cv2.GaussianBlur(L[..., :3], (0, 0), sigmaX=1.4, sigmaY=6.) * .40; L = cv2.resize(L, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA); return hace(k, L, 110, 1.2, its=60, cand=24, lama=.14, mx=160)
    if k == 'u_piso': L = lee(k); return hace(k, L[:int(1.9 * (6 + 17))], 60, 1.9, its=60, cand=24, lama=.2, mx=130, abajo=17 + MG / 1.9, corta=5)
    n, px, ab = C10[k]; return hace(k, lee(k), n, px, its=70, cand=28, lama=.22, mx=150, abajo=ab)
if __name__ == '__main__':
    with ThreadPoolExecutor(1) as E: list(E.map(uno10, sys.argv[1:]))
