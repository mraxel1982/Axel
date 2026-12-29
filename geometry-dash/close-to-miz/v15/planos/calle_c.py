"""muelle (r4): PLAZA, puente del tren, tiendas, muelle, torres, orilla, agua y puente colgante."""
from base import *
from borde import pega_borde
I4 = I['r4']; S4 = sin_lluvia(I4, 5); p = pal
def linea(P, x): xs, ys = zip(*sorted(P)); return np.interp(x, xs, ys)
def sobre(a, b): m = b[..., 3:4]; k = m + a[..., 3:4] * (1 - m); return np.concatenate([(b[..., :3] * m + a[..., :3] * a[..., 3:4] * (1 - m)) / np.maximum(k, 1e-4), k], 2)
# ---- cerca
A = I4.copy(); h = 28; q = cv2.resize(A[438 - h:438, 0:180], (180, 474 - 438 + h), interpolation=cv2.INTER_CUBIC); A[438 - h:474, 0:180] = q; z = q[-5:].mean(0, keepdims=True) * .3 + np.array((.08, .068, .07)); A[474:490, 0:180] = z * (1 - .3 * np.linspace(0, 1, 16)[:, None, None]); A[490:] = A[489]
L = lienzo(); pone(L, A, [(0, 184), (154, 227), (154, 233), (143, 233), (143, 490), (0, 490)]); pone(L, A, [(151, 300), (171, 298), (172, 362), (152, 364)]); pone(L, A, [(152, 490), (153, 240), (156, 214), (166, 198), (182, 188), (212, 187), (224, 200), (218, 205), (178, 203), (168, 208), (163, 224), (163, 490)])
L[:, :OX] = 0; guarda('cerca_c', L)
# ---- puente del tren y tren
top = [(-90, 128), (0, 162), (150, 216), (306, 270), (430, 303), (560, 335), (672, 374)]; bot = [(672, 392), (560, 372), (470, 344), (390, 318), (190, 262), (0, 192), (-90, 160)]
B = S4.copy(); cal = np.clip((B[..., 0] - B[..., 2]) * 4, 0, 1) * pol(caja(120, 170, 575, 380), soft=6); g = B.mean(2, keepdims=True) * np.array((.98, 1, 1.06)); B = B * (1 - cal[..., None]) + np.minimum(g, .42) * cal[..., None]
V = lienzo(); pone(V, B, top + bot)
for x, w, y in ((186, 34, 262), (398, 20, 322), (520, 14, 362)): c = np.array((.165, .165, .180)); yy = np.zeros((H, W, 3), np.float32) + c * np.linspace(1.15, .8, W)[None, :, None]; pone(V, yy, [(x - w * .75, y - 4), (x + w * 1.35, y + 6), (x + w, y + 16), (x + w, 440), (x, 440), (x, y + 12)]) if False else None
bruma(V, 300, 400, (.225, .245, .290), .35); guarda('via_c', V)
R = lienzo(); TR = [(-1, 116), (120, 169), (299, 247), (306, 262), (305, 273), (150, 219), (0, 166)]; pone(R, S4, TR)
# el farol de la foto tapa un vagon con su luz: ese tramo se repone con el vagon de atras, siguiendo la pendiente y la altura del tren
A_ = R[..., 3] > .5; top = np.array([np.argmax(A_[:, x]) if A_[:, x].any() else -1 for x in range(R.shape[1])]); alt = A_.sum(0)
for x in range(80 + 146, 80 + 262):
    y = x - 138 if x < 80 + 238 else x - 176
    if top[x] < 0 or top[y] < 0: continue
    v = np.clip(np.linspace(top[y], top[y] + alt[y] - 1, alt[x]).round().astype(int), 0, R.shape[0] - 1); R[top[x]:top[x] + alt[x], x, :3] = R[v, y, :3] * .97
guarda('tren_c', R)
# ---- tiendas, muelle
C = S4.copy(); C = clona(C, 214, 436, 300, 476, 300, 436, soft=3); C = clona(C, 136, 436, 222, 476, 300, 436, soft=3); C = clona(C, 138, 318, 176, 440, 176, 318, soft=1, fx=True); M = lienzo()
for k in ('c_tienda4', 'c_tienda3', 'c_tienda2', 'c_tienda1'): pone(M, C, p(k))
pone(M, C, [(141, 440), (230, 436), (300, 426), (390, 422), (464, 418), (500, 412), (512, 392), (546, 392), (562, 404), (590, 408), (623, 424), (624, 438), (560, 447), (480, 457), (400, 470), (141, 470)])
for P in ([(293, 440), (294, 310), (300, 290), (310, 280), (330, 280), (345, 288), (330, 292), (312, 290), (302, 300), (300, 320), (300, 440)], [(425, 436), (426, 350), (432, 336), (440, 330), (455, 333), (446, 337), (436, 340), (430, 352), (429, 436)], [(498, 420), (498, 366), (504, 357), (518, 358), (506, 361), (501, 368), (501, 420)], [(408, 430), (408, 268), (413, 262), (418, 268), (418, 430)]): pone(M, I4, P)
M[470:, :, 3] = 0; guarda('medio_c', M)
# ---- torres
F = lienzo(); T4 = S4
for k, yb, per in (('c_q8', 345, 14), ('c_q7', 330, 12), ('c_q6', 320, 24), ('c_q5', 262, 18), ('c_q4', 290, 40), ('c_q3', 240, 60), ('c_q2', 180, 30), ('c_q1', 118, 40)): P = {'c_q1': [(52, 72), (66, 69), (66, 52), (122, 49), (142, 62), (157, 89), (157, 200), (52, 200)], 'c_q2': [(189, 143), (233, 140), (259, 154), (259, 230), (189, 230)]}.get(k) or p(k); pone(F, sigue_abajo(T4, P, yb, per), baja(P, 420))
pone(F, S4, oscuro(I4, 118, 22, 128, 50, d=.02)); pone(F, S4, oscuro(I4, 350, 56, 358, 82, d=.02)); bruma(F, 260, 420, (.250, .285, .345), .60); F[420:, :, 3] = 0
E0 = np.load('c_lejos_a.npy').astype(np.float32)
np.save('t_c.npy', F)
# ---- orilla de enfrente
Q = S4.copy(); m = ((I4.min(2) > .36) & (I4.max(2) - I4.min(2) < .12)).astype(np.float32) + ((I4[..., 0] - I4[..., 2] > .12) & (I4[..., 0] - I4[..., 1] > .10)); m = np.clip(cv2.dilate(m.astype(np.float32), np.ones((5, 5))), 0, 1) * pol(caja(780, 330, 1116, 400)); Q = pega(Q, inp(Q, m, 4), cv2.GaussianBlur(m, (0, 0), .8)); Q = clona(Q, 985, 330, 1064, 414, 900, 330, soft=3); Q = clona(Q, 1048, 366, 1108, 414, 862, 366, soft=3); Q = clona(Q, 826, 372, 900, 400, 900, 372, soft=3)
Q[394:414, 858:906] = Q[394:414, 922:970]; Q[330:414, 834:1112] = np.where((np.arange(330, 414)[:, None] < (344 - (np.arange(834, 1112) - 899) * .098 + 3)[None])[..., None], Q[330:414, 834:1112][:1] * 0 + np.array((.30, .335, .395)), Q[330:414, 834:1112]); tr = Q[330:414, 834:1112].copy(); u = Q.copy(); wm = np.zeros((H, W), np.float32); wm[352:414, 834:1112] = (tr.min(2) > .44)[22:]; wm = cv2.dilate(wm, np.ones((5, 5))); u = inp(u, wm, 4); tr = u[330:414, 834:1112]; tr = np.hstack([tr, tr[:, ::-1]]); O = lienzo(); t = np.tile(tr, (1, 4, 1))[:, 250:250 + WW]; O[330:414, :, :3] = t; sk = cv2.GaussianBlur(np.clip((.325 - t.mean(2)) * 26, 0, 1), (0, 0), .6); y = np.arange(330, 414); sk[:16] = 0; O[330:414, :, 3] = np.clip(sk + np.clip((y - 352) / 22, 0, 1)[:, None], 0, 1); np.save('orilla0.npy', O)
# ---- agua
w = I4[414:460, 640:762]; w = np.vstack([w, cv2.resize(w[::-1], (122, 60))]); w = np.hstack([w, w[:, ::-1]]); G = lienzo(); G[412:512, :, :3] = np.tile(w, (1, 7, 1))[:100, 30:30 + WW]; G[412:512, :, 3] = 1; X = np.arange(WW) - OX; Y = np.arange(412, 512); lu = np.exp(-((X[None] - 633) / (34 + (Y[:, None] - 412) * .75)) ** 2) * .22; r = np.random.RandomState(4); lu = lu * np.clip(cv2.GaussianBlur(r.rand(100, WW).astype(np.float32), (0, 0), sigmaX=6, sigmaY=.9) * 9 - 3.9, 0, 1.6); G[412:512, :, :3] += lu[..., None] * np.array((.85, .95, 1.05)); guarda('agua_c', G)
# ---- puente colgante
top = [(640, 392), (680, 374), (740, 357), (801, 344), (851, 329), (949, 310), (999, 302), (1119, 279), (1151, 273), (1229, 259), (1344, 240), (1430, 224)]; bot = [(1430, 264), (1344, 282), (1231, 303), (1151, 312), (1117, 316), (999, 331), (899, 344), (826, 356), (740, 376), (680, 390), (640, 400)]
B = S4.copy()
def roja(a, x0, y0, x1, y1, d=5): q = np.zeros((H, W), np.float32); q[y0:y1, x0:x1] = ((a[..., 0] - a[..., 1:].max(2) > .10) & (a[..., 0] > .32))[y0:y1, x0:x1]; return cv2.dilate(q, np.ones((d, d)))
def banda(a, top, bot, x0, x1, n=6):
    o = a.copy(); X = np.arange(x0, x1); v = np.linspace(-.05, 1.05, 200); c = []
    for q in (range(x0 - n, x0), range(x1, x1 + n)): c.append(np.mean([[a[int(round(np.clip(linea(top, x) + t * (linea(bot, x) - linea(top, x)), 0, H - 1))), x] for t in v] for x in q], 0))
    for x in X: k = (x - x0) / (x1 - x0); t0, t1 = linea(top, x), linea(bot, x); ys = np.arange(int(t0) - 1, int(t1) + 3); u = (ys - t0) / (t1 - t0); col = c[0] * (1 - k) + c[1] * k; o[ys, x] = np.stack([np.interp(u, v, col[:, j]) for j in range(3)], -1)
    return o
B = banda(B, top, bot, 994, 1066); m = roja(B, 1140, 300, 1344, 425, 7); B = pega(B, inp(B, m, 5), cv2.GaussianBlur(m, (0, 0), 1)); B = banda(B, top, bot, 1238, 1306); B = clona(B, 786, 396, 828, 420, 764, 372, soft=2)
U = lienzo(); T1 = [(763, 270), (770, 266), (828, 272), (828, 277), (825, 279), (826, 418), (761, 418), (763, 345)]; T2 = [(1118, 153), (1125, 145), (1141, 143), (1228, 152), (1229, 158), (1226, 162), (1228, 300), (1230, 420), (1113, 420), (1115, 300), (1121, 280), (1121, 160)]
ar = lambda x0, x1, ya, y0, y1: [(x0, y1), (x0, y0), ((x0 + x1) / 2 - .5, ya), (x1, y0), (x1, y1)]
hue = lambda P, *H_: np.clip(pol(P) - pol(*H_), 0, 1); pone(U, B, hue(T1, ar(779, 792, 296, 304, 350), ar(803, 814, 298, 306, 346))); pone(U, B, hue(T2, ar(1152, 1170, 186, 202, 282), ar(1187, 1202, 189, 205, 276)))
D = lienzo(); Bx = np.hstack([B, B[:, ::-1]]);
D2 = B.copy(); pone(D, B, [q for q in top if q[0] <= 1344] + [q for q in bot if q[0] <= 1344]); D[:, OX + W:, :] = 0
dy = lambda x: linea(top, x); 
for x in range(1344, 1424): sx = 1343 - (x - 1343) % 60; d = int(round(linea(top, x) - linea(top, sx))); col = D[:, OX + sx].copy(); D[:, OX + x] = np.roll(col, d, 0)
base = pol(caja(1112, 298, 1231, 420), caja(758, 350, 828, 420)); N = lienzo(); m0 = D[..., 3:4]; mu = U[..., 3:4]
# delante del tablero va la pila izquierda; el tablero pasa entre las pilas
S = sobre(U, D); pil = pol(caja(1112, 140, 1152, 300), caja(761, 262, 779, 352)); pone(S, B, pil * hue(T2) + pil * hue(T1)); bruma(S, 330, 430, (.23, .26, .315), .5); S[420:, :, 3] = 0; guarda('puente_c', S)

# ---- lo de lejos: ciudad baja en la bruma y torres
E = np.load('t_c.npy'); O = np.load('orilla0.npy'); Z = sobre(O, E); Z[414:, :, 3] = 0; guarda('lejos_c', Z)
