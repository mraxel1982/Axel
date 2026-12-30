"""c01.py: inicio. Arma las capas finales (bruma, cielo, reflejos) y las convierte en piezas."""
from ajusta17 import *
import sys; sys.path.insert(0, B3)
from arte import *
from concurrent.futures import ThreadPoolExecutor
PX = 1.6; q = sys.argv[1:]; T = lambda n: not q or n in q
HZ = (.150, .118, .100)                                                        # color del aire cerca de la ciudad
def cielo():
    W, H = int(960 * PX), int(432 * PX); hz = H * (216 - 5) / 432 / H
    F = grad(H, W, [(0, (.016, .018, .030)), (.14, (.026, .027, .041)), (.30, (.055, .050, .062)), (.42, (.092, .078, .078)), (hz, (.140, .110, .095)), (1, (.140, .110, .095))]); estrellas(F, 230, 5, .38, .75)
    X, Y = np.meshgrid(np.linspace(-480, 480, W), np.linspace(216, -216, H)); mx, my, R = 236, 128, 27; d = np.hypot(X - mx, Y - my); F += (np.exp(-d / 34)[..., None] * .16 + np.exp(-d / 120)[..., None] * .075) * np.array((1, .93, .84), np.float32); F += np.exp(-((X + 60) / 260) ** 2 - ((Y - 6) / 62) ** 2)[..., None] * np.array((.050, .036, .024), np.float32)
    pega(F, luna(R * PX), (mx + 480) * PX, (216 - my) * PX)
    al = lambda c, s_: (np.exp(-((Y - c) / s_) ** 2) * .55 - .42).astype(np.float32); cer = np.exp(-d / 95)[..., None]
    for sd, cen, an, cob, ay in ((21, 108, 34, .50, 4.6), (8, 60, 22, .55, 7.)):
        N = nubes(H, W, 420, cob, (.150, .132, .135), (.050, .046, .060), (.7, -.7), sd, ay, .34, al(cen, an)); N[..., :3] += cer * np.array((.42, .39, .35), np.float32) * (N[..., :3].mean(2, keepdims=True) * 4); N[..., 3] *= .80; sobre(F, N)
    return np.dstack([np.clip(F, 0, 1), np.ones((H, W), np.float32)])
def ref_puente():
    m = lee('s01_rm')[..., :3].mean(2), lee('s01_rw')[..., :3].mean(2); a = np.clip(1 - m[0] / np.maximum(m[1], 1e-3), 0, 1); a[m[1] < .02] = 0; C = lee('s01_rp')[..., :3]; b = C.max(2); a = np.maximum(sm(.12, .6, a) * .9, sm(.05, .22, b)); a[:int(172 * PX)] = 0; a = cv2.GaussianBlur(a, (0, 0), .8); C = C / np.maximum(np.maximum(a, .25)[..., None], 1e-3) * .9; C = np.maximum(C, np.array((.035, .028, .026), np.float32)); return np.dstack([np.clip(C, 0, 1), a]).astype(np.float32)
def ref_ciudad():
    A = lee('s01_ra'); H = A.shape[0]; y0, y1 = int(173 * PX), int((216 + 130 - 14) * PX * 1.0); y0 = int((216 - 5 + 0) * PX) ; B = A.copy(); f = np.where((A[..., :3].mean(2) < .02).mean(1) > .5)[0]; y0 = f.max() + 1 if len(f) else y0; B[..., 3] = 0; e = min(H, y0 + int(128 * PX)); B[y0:e, :, 3] = 1
    h, W = e - y0, A.shape[1]; Y, X = np.mgrid[0:h, 0:W].astype(np.float32); p = Y / h; Q = A[y0:e, :, :3].copy(); ll = np.where(Q.max(2).max(1) > .02)[0].max() - 6; Q[ll:] = Q[ll - 40:ll].mean(0)[None]
    n2 = ruido(h, W, 26 * PX, 3, 2); n1 = ruido(h, W, 9 * PX, 3, 1); D = (np.sin(Y / (2.6 + 4. * p) * 1.6 + n2 * 8) * (2 + 8 * p) + (n1 - .5) * (8 + 20 * p)) * PX; Z = cv2.remap(cv2.GaussianBlur(Q, (0, 0), 3. * PX, sigmaY=5 * PX), X + D.astype(np.float32), Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    np.save(B3 + '/r/agua_ini.npy', Q); Z *= ((.80 + .30 * np.sin(Y / (2.4 + 4.2 * p) * 1.5 + n2 * 9)) * (1.05 - .55 * p))[..., None]; B[y0:e, :, :3] = Z; return B, y0
R = {}
if T('cielo'): R['i_cielo'] = (cielo(), 420, dict(tipos='rtemd', mx=170, opaca=True))
if T('c3'): R['i_c3'] = (bruma(lee('s01_c3'), HZ, .30), 620, dict())
if T('c2'): R['i_c2'] = (bruma(lee('s01_c2'), HZ, .15), 850, dict())
if T('c1'): R['i_c1'] = (bruma(lee('s01_c1'), HZ, .06), 650, dict())
if T('p'): R['i_p'] = (lee('s01_p'), 950, dict())
if T('ra'):
    B, y0 = ref_ciudad(); print('agua desde', y0 / PX); R['i_ra'] = (B, 420, dict(tipos='rtem'))
if T('rp'): R['i_rp'] = (ref_puente(), 240, dict(tipos='rtem'))
def uno(k): I, n, kw = R[k]; P, v = hace(k, I, n, PX, **kw); cv2.imwrite(f'{B3}/r/a_{k}.jpg', (np.clip(np.vstack([I[..., :3] * I[..., 3:] + .12 * (1 - I[..., 3:])]), 0, 1)[..., ::-1] * 255).astype(np.uint8)); return k
if __name__ == '__main__':
    with ThreadPoolExecutor(2) as E: list(E.map(uno, R))
