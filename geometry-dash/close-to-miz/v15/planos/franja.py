"""franja.py: lo que hay entre los edificios de cerca y la calle, de punta a punta: banqueta mojada con sus losas y bordillo, paso peatonal del cruce, piso del callejon y tablas del muelle.
n = pixel del plano de cerca (el cruce empieza en 0, el callejon en 1344.6 y el puente en 2689.2)."""
from piso import *
N0, N1, Y0, Y1 = -100, 4180, 484, 519; YB = 458; W_, H_ = N1 - N0, Y1 - Y0; SC = {'cerca_a': 0., 'cerca_b': 1344.6, 'cerca_c': 2689.2}
def reflejo_cerca():
    """el reflejo de cada edificio de cerca, puesto en su sitio a lo largo de la calle."""
    C, A = np.zeros((H_, W_, 3), np.float32), np.zeros((H_, W_), np.float32)
    for n, d in SC.items():
        z = np.load(AQ + f'/s_r_{n}.npz'); R = z['C'].astype(np.float32); o = z['o']; x0 = int(round(o[0] + d - N0)); y0 = int(o[1]) - Y0
        for x in range(R.shape[1]):
            X = x0 + x
            if 0 <= X < W_: h = H_ - y0; m = R[:h, x, 3]; C[y0:, X] = C[y0:, X] * (1 - m[:, None]) + R[:h, x, :3] * m[:, None]; A[y0:, X] = np.maximum(A[y0:, X], m)
    C[:5] = C[5]; A[:5] = A[5]; return C, A
def luz_suelo(C, A):
    """color medio que cae de los escaparates al piso."""
    q = (luz(C) * A[..., None]).mean(0); return pan(cv2.GaussianBlur(q[None], (0, 0), sigmaX=24, sigmaY=.01)[0])
def pinta_franja():
    y = np.arange(Y0, Y1, dtype=np.float32)[:, None]; X = np.arange(N0, N1, dtype=np.float32)[None]; C, A = reflejo_cerca(); g, n1, n2 = ruido(H_, W_, 3, 1.1, 5, 1), ruido(H_, W_, 30, 2.4, 6, 3), ruido(H_, W_, 90, 5, 7, 2); L = luz_suelo(C, A)[None]
    asf = np.array((.105, .112, .130), np.float32) * (1 + .20 * n1 + .10 * g)[..., None]; asf = asf + np.clip(n2 - .25, 0, 1)[..., None] * np.array((.050, .060, .075))
    # banqueta: losa clara mojada que refleja la fachada; bordillo y cuneta
    los = np.array((.125, .117, .122), np.float32) * (1 + .13 * n1 + .10 * g)[..., None] + L * .30 + C * .50 * (.75 + .35 * n2)[..., None]
    for x0 in range(N0, N1, 62): u = np.abs(X - x0 - (y - Y0) * .55 * np.sign(660 - (x0 % 1344)) * min(1, abs(660 - x0 % 1344) / 500)); los *= (1 - .55 * np.clip(1.3 - u, 0, 1))[..., None]
    los *= (1 - .45 * np.clip(1.1 - np.abs(y - 494.5), 0, 1))[..., None]; B = los.copy(); fr = (y - 503) / 5
    B = np.where((y >= 503)[..., None], np.array((.090, .088, .098)) * (1 + .25 * n1)[..., None] + L * .10, B); j = np.abs(((X + 17) % 118) - 59); B = np.where(((y >= 502) & (y < 504))[..., None], (np.array((.34, .33, .35)) + L * .35) * (1 + .22 * n1)[..., None], B); B = np.where(((y >= 502) & (y < 508) & (j > 58.2))[..., None], .03, B)
    cu = asf * .62 + C * .55 + L * .05; B = np.where((y >= 508)[..., None], cu, B); B = np.where(((y >= 508) & (y < 510))[..., None], cu * .35, B)
    O = B
    def pone_(a, b, D, s=10): nonlocal O; m = (suave(a - s, a + s, X) * (1 - suave(b - s, b + s, X)))[..., None]; O = O * (1 - m) + D * m
    # la avenida queda transparente (se ve el reflejo de atras): solo paso peatonal, raya de alto y las esquinas de la banqueta en curva
    a1 = np.ones((H_, W_), np.float32); a1[:, 345 - N0:1160 - N0] = 0; r = np.random.RandomState(3); V, av = np.zeros_like(O), np.zeros((H_, W_), np.float32)
    def cubre(m, c): nonlocal V, av; V = V * (1 - m[..., None]) + c * m[..., None]; av = av + m * (1 - av)
    for lado, x0 in ((1, 345), (-1, 1160)): e = np.clip((503 - y) / 19, 0, 1); bx = x0 + lado * 66 * np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1)); d = (bx - X) * lado; en = (X - x0) * lado >= 0; cubre(np.clip(d, 0, 1) * (y < 504) * en, los); cubre(np.clip(1.7 - np.abs(d + 1), 0, 1) * (y < 505) * en, np.array((.30, .29, .31)) * (1 + .2 * n1)[..., None])
    q = slice(345 - N0, 1160 - N0); O[:, q] = V[:, q] / np.maximum(av[:, q, None], 1e-3); a1[:, q] = av[:, q]
    # el callejon: el piso mojado de la foto, solo los pedazos sin cubo ni pads (el fondo del callejon va aparte: callejon())
    im = sin_lluvia(I['r2'], 5); pz = [im[Y0:Y1, 322:498], im[Y0:Y1, 560:656]]; P = pz[0]
    for p in (pz[1], pz[1][:, ::-1], pz[0][:, ::-1], pz[0]): u = np.linspace(0, 1, 14)[None, :, None]; P = np.concatenate([P[:, :-14], P[:, -14:] * (1 - u) + p[:, :14] * u, p[:, 14:]], 1)
    a0 = 1716 - N0; K = O.copy(); w = min(P.shape[1], 2290 - 1716); K[:, a0:a0 + w] = P[:, :w]; pone_(1734, 2270, K, 14)
    # el muelle: tablones mojados con sus juntas, luz calida de los faroles y brillo frio del cielo
    M = np.array((.150, .150, .166), np.float32) * (1 + .20 * n1 + .10 * g)[..., None] * (.80 + .5 * (y - 496) / 22)[..., None]; M = M + np.clip(n2 - .1, 0, 1)[..., None] * np.array((.060, .075, .095)); 
    for x0 in (2889, 3014, 3300, 3560, 3900): M = M + np.exp(-((X - x0) / 60) ** 2)[..., None] * np.clip((y - 496) / 14, 0, 1)[..., None] * np.array((.16, .095, .04)) * (1 + .5 * n1)[..., None]
    for yy in (501.5, 506, 511.5): M = M * (1 - .42 * np.clip(1.1 - np.abs(y - yy), 0, 1))[..., None]
    for x0 in range(2831, N1, 46): u = np.abs(X - x0 - 9 * np.sin(x0 * 1.7) - (y - 496) * .5 * np.sin(x0 * .011)); M = M * (1 - .40 * np.clip(1.2 - u, 0, 1))[..., None]
    M = np.where(((y >= 496) & (y < 498))[..., None], np.array((.235, .230, .245)) * (1 + .2 * n1)[..., None], M); m = X >= 2831; O = np.where(m[..., None], M, O); a1 = np.where(m, np.where(y >= 496, 1., 0.), a1)
    return np.dstack([np.clip(O, 0, 1), a1]).astype(np.float32)
def callejon():
    """el piso del callejon hacia el fondo (renglones 456 a 486): asfalto con el cielo reflejado, mas claro al centro, y la sombra al pie de la reja."""
    im = sin_lluvia(I['r2'], 5); p = im[454:488, 528:660]; q = cv2.resize(im[462:486, 560:640], (112, 34)) * .82; T = [p, q, p[:, ::-1], q[:, ::-1], p * .9, p[:, ::-1]]; P = T[0]
    for k in T[1:]: u = np.linspace(0, 1, 22)[None, :, None]; P = np.concatenate([P[:, :-22], P[:, -22:] * (1 - u) + k[:, :22] * u, k[:, 22:]], 1)
    P = P[:, :556].copy(); y = np.linspace(0, 1, 34)[:, None, None]; P *= .55 + .5 * np.clip(y * 2.2, 0, 1); a = np.ones(P.shape[:2], np.float32); a[:3] = np.linspace(0, 1, 3)[:, None]; return np.dstack([np.clip(P, 0, 1), a]).astype(np.float32)
TR = dict(fr1=(-100, 430), fr2=(1080, 1734), fr3=(1716, 2290), fr4=(2262, 2834), fr5=(2831, 4180))
if __name__ == '__main__':
    F = pinta_franja(); C_ = callejon(); np.savez_compressed(AQ + '/s_fr6.npz', C=C_.astype(np.float16), o=np.array([1720, 454])); ver(cv2.resize(C_[..., :3], None, fx=3.4, fy=5), '../sal/callejon.png', .8)
    for k, (a, b) in TR.items(): q = F[:, a - N0:b - N0].copy(); np.savez_compressed(AQ + f'/s_{k}.npz', C=q.astype(np.float16), o=np.array([a, Y0]))
    o = []
    for i in range(4): q = F[:, i * 1070:(i + 1) * 1070]; q = q[..., :3] * q[..., 3:] + (1 - q[..., 3:]) * np.array((.3, .5, .35), np.float32); o += [cv2.resize(np.clip(q, 0, 1) ** .7, None, fx=1.85, fy=3.4, interpolation=cv2.INTER_CUBIC), np.zeros((8, int(1070 * 1.85), 3), np.float32)]
    w = min(q.shape[1] for q in o); ver(np.vstack([q[:, :w] for q in o]).astype(np.float32), '../sal/franja.png', 1.)
