"""callejon (r2): pared izquierda con arbol, pared derecha con escaleras, casa, cerca, contenedores y torres."""
from base import *
from borde import pega_borde
I2 = I['r2']; A = I2.copy(); p = lambda k: pal(k)
dim = lambda t, k: t * np.array(k, np.float32)
# ---- limpiar juego: orbes, cubo, estela, plataformas, portal
A = clona(A, 806, 276, 862, 332, 806, 190, soft=5) if False else A
def roja(a, x0, y0, x1, y1, d=5): q = np.zeros((H, W), np.float32); q[y0:y1, x0:x1] = ((a[..., 0] - a[..., 1:].max(2) > .10) & (a[..., 0] > .32))[y0:y1, x0:x1]; return cv2.dilate(q, np.ones((d, d)))
def azulejo(a, x0, y0, x1, y1, sx, sy, sw, sh, k=(1, 1), soft=2, src=None):
    """rellena la caja repitiendo una muestra limpia (sx, sy, sw, sh), en espejo alterno; k: brillo arriba y abajo."""
    s = (a if src is None else src)[sy:sy + sh, sx:sx + sw]; t = np.vstack([np.hstack([s, s[:, ::-1]]), np.hstack([s, s[:, ::-1]])]); ny, nx = (y1 - y0) // t.shape[0] + 1, (x1 - x0) // t.shape[1] + 1; q = a.copy(); q[y0:y1, x0:x1] = np.tile(t, (ny, nx, 1))[:y1 - y0, :x1 - x0] * np.linspace(k[0], k[1], y1 - y0)[:, None, None]; return pega(a, q, pol(caja(x0, y0, x1, y1), soft=soft) if soft else pol(caja(x0, y0, x1, y1)))
# pared derecha: puerta metalica entera, ladrillo hasta el piso
puerta = A[352:486, 1116:1174].copy(); A = azulejo(A, 1112, 440, 1174, 492, 1116, 372, 56, 50, (1, .8), 1, I2)
for x0 in (1174, 1232, 1290): A = azulejo(A, x0, 330, min(W, x0 + 58), 492, x0, 330, 1, 1) if False else pega(A, np.roll(A, 58, 1), pol(caja(x0, 330, min(W, x0 + 58), 492)))
A = azulejo(A, 1244, 280, 1344, 331, 1112, 288, 60, 42, (1, 1), 2, I2); A = pega(A, I2, pol(caja(1254, 190, 1344, 236), soft=1)); A[236:492, 1331:1339] = I2[232:236, 1331:1339].mean(0) * np.linspace(1, .5, 256)[:, None, None]
A = azulejo(A, 996, 374, 1112, 492, 996, 346, 100, 26, (.95, .62), 1, I2); A = azulejo(A, 936, 346, 996, 492, 936, 300, 44, 44, (.95, .62), 1, I2); A = azulejo(A, 912, 414, 938, 492, 914, 356, 22, 40, (.95, .6), 1, I2); gf = pol(caja(998, 366, 1098, 424), soft=2); A = pega(A, I2, gf * np.clip((I2.mean(2) - A.mean(2)) * 6 + .3, 0, 1)); A[292:492, 980:989] = I2[280:292, 980:989].mean(0) * np.linspace(1, .6, 200)[:, None, None]
# orbes delante de la escalera y de la casa chica
A = clona(A, 872, 244, 920, 292, 866, 118, soft=4, src=I2); A = clona(A, 806, 276, 862, 334, 806, 334, soft=4, src=I2) if False else pega(A, inp(A, pol([(832 + 24 * np.cos(t), 304 + 24 * np.sin(t)) for t in np.linspace(0, 6.28, 40)]), 5), pol(caja(804, 276, 860, 332), soft=2))
# pared izquierda: ladrillo donde estaban la plataforma y los pinchos
A = azulejo(A, 0, 292, 196, 492, 224, 206, 26, 82, (.95, .6), 3, I2); A = azulejo(A, 186, 428, 254, 492, 224, 206, 26, 82, (.8, .6), 3, I2); A = azulejo(A, 262, 424, 290, 492, 264, 330, 24, 80, (.9, .6), 2, I2); u0 = cv2.GaussianBlur(A[270:290, 0:196].mean(0, keepdims=True), (0, 0), 14); u1 = cv2.GaussianBlur(A[294:330, 0:196].mean(0, keepdims=True), (0, 0), 14); f = np.clip(u0 / (u1 + .01), .35, 1.2); f = f + (1 - f) * np.linspace(0, .45, 198)[:, None, None]; mz = pol(caja(0, 294, 190, 492), soft=1); A = pega(A, A * np.vstack([np.ones((294, W, 3)), np.hstack([f, np.ones((198, W - 196, 3))]), np.ones((H - 492, W, 3))]).astype(np.float32), mz); po = I2[230:290, 154:164]; A[290:492, 154:164] = po[-8:].mean(0) * np.linspace(1, .55, 202)[:, None, None]
tr = pol([(28, 140), (62, 140), (58, 200), (46, 260), (44, 300), (22, 350), (12, 400), (22, 450), (46, 492), (20, 492), (4, 450), (0, 410), (0, 360), (6, 330), (14, 290), (20, 230), (14, 190)], soft=.7) * (np.arange(H) > 282)[:, None]; A = pega(A, (np.array((.014, .012, .013)) + .012 * (np.random.RandomState(2).rand(H, W, 1) - .5)).astype(np.float32), tr)
z = pol(caja(990, 420, 1114, 492)); A[..., 0] = np.where(z > .5, np.minimum(A[..., 0], A[..., 1] * 1.55 + .02), A[..., 0])
np.save('calle0.npy', A)
# ================= cerca: izquierda y derecha
B = I2.copy(); B = clona(B, 446, 396, 554, 476, 750, 404, soft=3, src=I2); B = azulejo(B, 366, 394, 448, 478, 386, 368, 44, 26, (1, .62), 2, I2); B = clona(B, 284, 402, 372, 478, 756, 404, fx=True, soft=3, src=I2); B = azulejo(B, 860, 384, 944, 478, 866, 368, 38, 30, (1, .6), 2, I2); u = np.array((.120, .112, .118)) * (.9 + .5 * np.random.RandomState(5).rand(H, W, 1) ** 3); z = pol(caja(284, 467, 574, 492), caja(684, 471, 1010, 492), soft=1.2); B = pega(B, u.astype(np.float32), z); B0 = B.copy()
A = pega(A, B0, pol(caja(288, 354, 390, 492), soft=1))
lz = lambda P, x0, x1: [q for q in P if x0 <= q[0] <= x1]
L = lienzo(); pone(L, A, [(0, 0), (357, 0), (368, 28), (388, 64), (386, 77), (384, 490), (0, 490)])
hoja = oscuro(I2, 330, 0, 402, 126, d=.05, s=40); hoja = np.maximum(hoja, np.clip((I2[..., 0] - I2[..., 2] - .03) * 14, 0, 1) * pol(caja(330, 0, 402, 126))); hoja[:, :340] = 0; pone(L, I2, hoja)
D = lienzo(); esc = oscuro(sin_lluvia(I2, 7), 846, 0, 934, 330, d=.045, s=46); esc[244:318, 846:934] = 0; Q = pega_borde(I2, [(930, 0), (930, 210), (916, 258), (912, 300), (880, 322), (880, 490), (1344, 490), (1344, 0)], 3, libre=(3, 4, 5, 6, 7)); pone(D, A, [(928, 0), (928, 200), (914, 262), (912, 306), (884, 322), (912, 345), (912, 490), (1344, 490), (1344, 0)])
pone(D, A, np.clip(esc * 1.3, 0, 1)); pone(D, A * .55, [(853, 284), (878, 262), (928, 262), (928, 304), (880, 316), (853, 308)], a=.9); pone(D, A, [(909, 316), (934, 316), (934, 354), (909, 354)]); N = L.copy(); N[:, OX + 800:] = D[:, OX + 800:]
for y0, y1 in ((0, 490),): N[y0:y1, OX + W:, :] = N[y0:y1, W - 0:OX + W, :][:, ::-1]
N[:, :OX, 3] = 0; N[:, OX + W:, 3] = 0; guarda('cerca_b', N)
# ================= medio: casa, casa chica con tanque, cerca y contenedores
B = azulejo(B, 385, 118, 508, 228, 388, 232, 108, 98, (.8, 1), 2, I2); B = pega(B, I2, pol([(424, 96), (446, 96), (446, 128), (424, 128)], [(470, 108), (490, 108), (490, 128), (470, 128)]))
B = pega(B, A, pol(caja(802, 272, 864, 336), soft=1.5)); z = pol(caja(790, 262, 880, 350), soft=3); B[..., 0] = B[..., 0] * (1 - z) + np.minimum(B[..., 0], B[..., 1] * 1.16 + .01) * z
# lo que tapan las paredes: la casa sigue a la izquierda y la cerca a la derecha
B = azulejo(B, 250, 118, 386, 364, 388, 232, 108, 98, (.8, 1), 2, I2); B = azulejo(B, 250, 362, 290, 478, 386, 368, 44, 26, (1, .62), 2, I2); B = azulejo(B, 936, 362, 1010, 478, 866, 368, 38, 30, (1, .6), 2, I2); B = azulejo(B, 876, 262, 1010, 356, 804, 330, 60, 24, (.9, .9), 2)
M = lienzo(); casa = [(250, 119), (424, 119), (424, 97), (446, 97), (446, 119), (470, 119), (470, 109), (490, 109), (490, 119), (500, 120), (509, 132), (509, 470), (250, 470)]; chica = [(777, 285), (800, 254), (806, 258), (1010, 258), (1010, 470), (781, 470), (781, 290)]
pone(M, B, caja(505, 392, 790, 478)); pone(M, B, casa); pone(M, B, p('b_tanque')); pone(M, B, chica); pone(M, B, [(250, 362), (474, 362), (474, 380), (568, 380), (568, 404), (604, 404), (604, 478), (250, 478)]); pone(M, B, [(684, 380), (744, 380), (744, 362), (1010, 362), (1010, 478), (684, 478)]); M[478:, :, 3] = 0; guarda('medio_b', M)
# ================= lejos
F = lienzo(); S = lienzo(); sk = [(590, 440), (590, 306), (597, 305), (597, 291), (614, 291), (624, 296), (624, 312), (653, 312), (655, 296), (685, 295), (690, 302), (727, 302), (727, 360), (740, 360), (740, 440)]; pone(S, I2, sk); pone(S, sigue_abajo(I2, p('b_t1'), 336, 30), baja(p('b_t1'), 440)); pone(S, I2, [(536, 440), (536, 345), (590, 345), (590, 440)])
E = np.load('c_lejos_a.npy').astype(np.float32)
def corre(L, dx, fx=False): q = L[:, ::-1] if fx else L; return cv2.warpAffine(q, np.float32([[1, 0, dx], [0, 1, 0]]), (WW, HH))
def sobre(a, b): m = b[..., 3:4]; k = m + a[..., 3:4] * (1 - m); return np.concatenate([(b[..., :3] * m + a[..., :3] * a[..., 3:4] * (1 - m)) / np.maximum(k, 1e-4), k], 2)
def solo(L, x0, x1): q = L.copy(); q[:, :OX + x0, 3] = 0; q[:, OX + x1:, 3] = 0; return q
F = sobre(corre(solo(S, 520, 745), -330), corre(solo(S, 585, 745), 330)); F = sobre(F, corre(solo(S, 585, 745), -470)); F = sobre(F, corre(solo(S, 520, 745), 480)); F = sobre(F, corre(solo(E, 320, 456), -72)); F = sobre(F, corre(solo(E, 730, 793), 200)); F = sobre(F, corre(solo(E, 806, 902), 210)); F = sobre(F, corre(solo(E, 1174, 1300), 24)); F[..., :3] *= np.array((1.04, .95, .92), np.float32); F = sobre(F, S)
bruma(F, 250, 430, (.20, .21, .25), .62); F[440:, :, 3] = 0; guarda('lejos_b', F)
