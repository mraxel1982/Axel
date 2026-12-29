"""puente del tren del cruce y su tren suelto: r6 lo ensena entero (r3 donde r6 lo tapa con el cubo)."""
from base import *
from borde import pega_borde, traza
I3, I6 = I['r3'], I['r6']; a = I6.copy()
a = pega(a, I3, pol(caja(606, 285, 690, 372), soft=2)); a = pega(a, I3, pol([(560, 332), (640, 332), (640, 372), (560, 372)], soft=2))
top = [(-90, 109), (0, 140), (50, 157), (100, 174), (150, 193), (200, 209), (250, 226), (300, 243), (350, 256), (400, 270), (450, 284), (500, 297), (550, 307), (600, 317), (650, 326), (700, 333), (750, 341), (800, 348), (850, 353), (900, 359), (1010, 370)]
bot = [(1010, 388), (940, 382), (900, 379), (850, 375), (800, 371), (750, 366), (700, 361), (650, 353), (600, 344), (550, 335), (500, 326), (450, 320), (400, 320), (350, 314), (300, 307), (254, 293), (230, 262), (90, 262), (0, 243), (-90, 222)]
PI = [[(92, 268), (92, 293), (136, 311), (136, 470), (206, 470), (206, 311), (254, 288), (254, 266), (230, 262)], [(393, 318), (393, 336), (419, 350), (419, 470), (463, 470), (463, 350), (490, 335), (490, 320)], [(558, 334), (558, 358), (577, 370), (577, 470), (607, 470), (607, 370), (625, 358), (625, 340)],
      [(678, 355), (678, 372), (694, 382), (694, 470), (719, 470), (719, 382), (736, 372), (736, 360)], [(787, 366), (787, 378), (801, 386), (801, 470), (822, 470), (822, 386), (835, 379), (835, 370)], [(882, 374), (882, 385), (896, 392), (896, 470), (912, 470), (912, 392), (925, 385), (925, 378)]]
PI = [pega_borde(a, p, 3, libre=(3, len(p) - 1)) for p in PI]
def linea(P, x): xs, ys = zip(*sorted(P)); return np.interp(x, xs, ys)
def banda(a, top, bot, x0, x1, n=6):
    """rehace el tablero entre las columnas x0 y x1 con lo que hay a los dos lados, a la misma altura relativa."""
    o = a.copy(); X = np.arange(x0, x1); v = np.linspace(-.05, 1.05, 200); c = []
    for q in (range(x0 - n, x0), range(x1, x1 + n)): c.append(np.mean([[a[int(round(np.clip(linea(top, x) + t * (linea(bot, x) - linea(top, x)), 0, H - 1))), x] for t in v] for x in q], 0))
    for x in X:
        k = (x - x0) / (x1 - x0); t0, t1 = linea(top, x), linea(bot, x); ys = np.arange(int(t0) - 1, int(t1) + 3); u = (ys - t0) / (t1 - t0); col = c[0] * (1 - k) + c[1] * k; o[ys, x] = np.stack([np.interp(u, v, col[:, j]) for j in range(3)], -1)
    return o
b = sin_lluvia(a, 5); b = banda(b, top, bot, 258, 376); b = banda(b, top, bot, 548, 706); b = pega(b, inp(b, pol(caja(434, 402, 462, 446)), 4), pol(caja(432, 400, 463, 448)))
L = lienzo(); [pone(L, b, p) for i, p in enumerate(PI) if i != 2]
P4 = [((x - 706.5) * 1.18 + 592, (y - 372) * 1.1 + 358) for x, y in PI[3]]; T = np.float32([[1.18, 0, 592 - 706.5 * 1.18], [0, 1.1, 358 - 372 * 1.1]]); pone(L, cv2.warpAffine(b, T, (W, H), borderMode=cv2.BORDER_REPLICATE), P4)
bruma(L, 330, 440, (.215, .270, .330), .55); D = lienzo(); pone(D, b, top + bot)
k = np.clip((np.arange(WW) - OX - 380) / 560, 0, 1)[None, :, None] * .34; D[..., :3] = D[..., :3] * (1 - k) + np.array((.20, .25, .31)) * k
m = D[..., 3:4]; O = lienzo(); A = m + L[..., 3:4] * (1 - m); O[..., :3] = (D[..., :3] * m + L[..., :3] * L[..., 3:4] * (1 - m)) / np.maximum(A, 1e-4); O[..., 3] = A[..., 0]; O[446:, :, 3] = 0; guarda('via_a', O)
# tren
TR = pega_borde(I3, [(384, 262), (385, 243), (391, 237), (406, 238), (425, 243), (480, 257), (540, 277), (598, 296), (598, 313), (540, 301), (480, 285), (425, 270), (402, 265)], 2, libre=(12, 11)); R = lienzo(); pone(R, sin_lluvia(I3, 3), TR); np.save('c_tren.npy', R.astype(np.float16)); ver(np.vstack([R[225:325, 440:700], ]), '../sal/c_tren.png', .6, e=3)
