"""heroe.py: separa la imagen del carro mejorado en capas: lo de atras (con lo que tapa el carro repuesto por perspectiva), el piso mojado y la carroceria.
Las ruedas, la pantalla, las banderas y las luces que laten se dibujan aparte. Lienzo: 80 px de margen por lado."""
import cv2, numpy as np
I = cv2.imread('../../entrada/ref14/carro.png')[..., ::-1].astype(np.float32) / 255; H, W = I.shape[:2]; OX, OY = 80, 60; WW, HH = W + 160, H + 120; VP = (849., 545.)
def msc(P, s=4, h=H, w=W): m = np.zeros((h * s, w * s), np.uint8); cv2.fillPoly(m, [np.round(np.float32(P) * s).astype(np.int32)], 255, cv2.LINE_AA); return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
CAR = [(405, 361), (445, 322), (480, 295), (510, 275), (550, 254), (590, 241), (630, 232), (655, 230), (675, 231), (730, 236), (830, 245), (960, 261), (1010, 270), (1055, 282), (1110, 307), (1180, 339), (1183, 334), (1210, 337), (1225, 347), (1226, 359), (1260, 365), (1310, 370), (1360, 374), (1390, 377), (1435, 387), (1485, 401), (1525, 417), (1555, 435), (1572, 452), (1595, 471), (1624, 497), (1630, 525), (1636, 560), (1639, 600), (1642, 630), (1641, 660), (1610, 687), (1590, 697), (1560, 717), (1460, 721), (1430, 712), (1340, 719), (1110, 719), (900, 725), (890, 700), (695, 672), (665, 667), (580, 657), (510, 645), (437, 629), (400, 640), (300, 640), (286, 555), (280, 550), (269, 530), (267, 497), (263, 475), (261, 455), (264, 425), (270, 402), (287, 386), (310, 375), (330, 369)]
ALA = [(274, 344), (280, 326), (290, 319), (299, 321), (301, 324), (447, 324), (427, 347), (386, 347), (386, 362), (366, 366), (365, 347), (300, 344), (276, 345)]
car, ala = msc(CAR), msc(ALA)
# ---------------------------------------------------------------- lo de atras
F = I.copy(); ok = np.maximum(car, ala) < .02; ok = cv2.erode(ok.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
ok[688:816, 760:1116] = False; ok[:20] = ok[820:] = False; ok[4:78, 1794:1868] = False; ok[540:760, 270:460] = False; ok[660:760, 680:920] = False; ok[598:, 262:1652] = False; ok[586:706, :270] = False
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
def copia(M, D, z=1.):
    """rellena la zona M con los pixeles que dice el mapa D = (x, y), solo donde ahi hay foto buena."""
    q = cv2.remap(F, D[0].astype(np.float32), D[1].astype(np.float32), cv2.INTER_LINEAR); b = cv2.remap(ok.astype(np.float32), D[0].astype(np.float32), D[1].astype(np.float32), cv2.INTER_LINEAR) > .98; m = M & ~ok & b; F[m] = q[m] * z; ok[m] = True
# vallas y rejas: el tramo que se ve, repetido mas chico hacia el punto de fuga. A la izquierda va el de la derecha volteado (el de la foto tiene humo encima)
for i in range(1, 13):
    s = .775 ** i; copia((X > 849 + s * 791 - 1) & (X < 849 + s * 1021 + 1) & (Y < 545 + s * 68) & (Y > 545 - s * 310), (849 + (X - 849) / s, 545 + (Y - 545) / s), .97 ** i)
for i in range(0, 12):
    s = .575 * .775 ** i; e = s * 1.10; copia((X < 849 - s * 791 + 1) & (X > 849 - s * 1021 - 1) & (Y < 545 + e * 62) & (Y > 545 - e * 300) & (Y > 340), (849 + (849 - X) / s, 545 + (Y - 545) / e), .97 ** i)
# debajo de la pantalla y al fondo: neblina, edificios apagados, y la viga con sus focos rojos de lado a lado
r = np.random.default_rng(8); v = np.clip((Y - 230) / 330, 0, 1)[..., None]; fondo = np.float32((.082, .064, .098)) * (1 - v) + np.float32((.205, .130, .180)) * v; x = 430
while x < 1330:
    w = int(r.integers(34, 88)); t = int(r.integers(262, 420) + 60 * np.exp(-((x - 849) / 150) ** 2)); c = np.float32((.066, .052, .078)) * r.uniform(.75, 1.35); fondo[t:565, x:x + w] = c + (fondo[t:565, x:x + w] - c) * np.linspace(.05, .8, 565 - t)[:, None, None]
    for yy in range(t + 8, 500, 13):
        for xx in range(x + 5, x + w - 6, 11):
            if r.random() < .22: fondo[yy:yy + 6, xx:xx + 5] = np.float32((.62, .42, .24)) * r.uniform(.5, 1.1)
    x += w + int(r.integers(-10, 16))
m = ~ok & (Y < 590) & (X > 420) & (X < 1340); q = cv2.GaussianBlur(fondo, (0, 0), .8); F[m] = q[m]; ok |= m
for i in range(1, 5): d = 180 * i; M = (X > 1060 - d) & (X <= 1240 - d) & (Y > 264) & (Y < 298); F[M] = cv2.remap(I, X + d, Y, cv2.INTER_LINEAR)[M]
u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
m = ((~ok) & (Y < 600)).astype(np.uint8); F[Y < 600] = (cv2.inpaint(u8(F), cv2.dilate(m, np.ones((3, 3), np.uint8)), 5, cv2.INPAINT_TELEA).astype(np.float32) / 255)[Y < 600]
# ---------------------------------------------------------------- piso: cada renglon sale de lo que si se ve en el, mas las columnas de luz que bajan de cada farol y cada neon
pis = np.zeros((H, W, 3), np.float32); rng = np.random.default_rng(4)
for y in range(575, H):
    q = I[min(y, 818)]; g = ok[min(y, 818)] & (np.arange(W) > 0); v = q[g] if g.sum() > 60 else I[min(y, 818), :200]; pis[y] = np.percentile(v, 32, axis=0)
u = np.clip((Y - 552) / 268, 0, 1)[..., None]; pis = np.float32((.118, .070, .098)) * (1 - u) ** 1.5 + np.float32((.040, .030, .046)) * (1 - (1 - u) ** 1.5)
lz_ = np.r_[0:200, 1660:1860]; fila = np.median(I[:, lz_] @ np.float32((.3, .59, .11)), axis=1); fila = cv2.GaussianBlur(fila[:, None], (0, 0), sigmaX=.01, sigmaY=1.2)[:, 0]; sua = cv2.GaussianBlur(fila[:, None], (0, 0), sigmaX=.01, sigmaY=26)[:, 0]; band = np.clip(fila / np.maximum(sua, .01), .30, 1.9); band[:700] = 1; band[815:] = 1
ond = np.random.default_rng(6); bl = [(588 + 236 * (j + ond.uniform(-.3, .3)) / 11., ond.uniform(3, 9), ond.uniform(-.5, .32), ond.uniform(0, W), ond.uniform(500, 1500)) for j in range(11)]; bm = np.ones((H, W), np.float32)
for y_, h_, a_, x_, l_ in bl: bm *= 1 + a_ * np.exp(-((Y - y_ - 3 * np.sin(X / 170. + y_)) / (h_ * (.5 + (y_ - 580) / 200))) ** 4) * np.clip(1.4 - np.abs(X - x_) / l_, 0, 1)
pis = pis * band[:, None, None] * bm[..., None]
def raya(x, w, c, y0, y1, f, tr=1.):
    """columna de luz en el agua, rota en renglones."""
    global pis
    r = np.random.default_rng(int(x)); jy = r.random(H // 5 + 2); jx = r.uniform(-1, 1, H // 5 + 2); k = np.clip((Y[:, 0] - y0) / 18, 0, 1) * np.clip((y1 - Y[:, 0]) / 60, 0, 1); b = (Y[:, 0] // 5).astype(int); a = k * (.45 + .55 * jy[b]); ww = np.maximum(w * .4, w * (1 + .008 * (Y[:, 0] - y0))); d = np.abs(X - (x + jx[b] * w * .28)[:, None]) / ww[:, None]; pis = pis + (np.exp(-d ** 2 * 1.3) * a[:, None] * f)[..., None] * np.float32(c)
R_, O_, B_ = (1, .10, .20), (1, .62, .28), (.95, .90, .98)
for x, w, c, y0, y1, f in ((100, 15, R_, 590, 830, .75), (180, 9, R_, 590, 760, .30), (265, 22, R_, 588, 830, .85), (463, 11, O_, 612, 830, .85), (560, 9, R_, 640, 800, .28), (640, 17, R_, 640, 830, .90), (820, 13, R_, 660, 820, .40), (1010, 12, R_, 680, 830, .42), (1100, 9, O_, 690, 790, .25), (1200, 13, O_, 690, 830, .75), (1320, 11, R_, 690, 830, .70), (1420, 10, R_, 640, 800, .35), (1535, 14, R_, 620, 820, .55), (1624, 20, R_, 600, 830, .80), (1716, 16, O_, 590, 830, .95), (1830, 12, R_, 600, 830, .62), (1766, 9, B_, 588, 700, .30), (60, 12, B_, 588, 660, .22), (930, 60, R_, 700, 830, .10), (1450, 60, (.8, .75, .9), 716, 830, .10)): raya(x, w, c, y0, y1, f)
# reflejo de verdad: cada columna se voltea en el pie de la valla que le toca; mas lejos del pie, mas borroso y mas roto
yb = 551 + .0625 * np.abs(X - 849); d = np.maximum(Y - yb, 0); nz = cv2.resize(np.random.default_rng(3).normal(size=(H // 3 + 1, 24)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
base_ = cv2.GaussianBlur(F, (0, 0), 1.); m1 = cv2.remap(base_, (X + nz * (1.2 + d * .06)).astype(np.float32), (yb - d * .96).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
m2 = cv2.GaussianBlur(m1, (0, 0), 1.2, sigmaY=7); m3 = cv2.GaussianBlur(m1, (0, 0), 3, sigmaY=20); w2 = np.clip(d / 60, 0, 1)[..., None]; w3 = np.clip((d - 60) / 120, 0, 1)[..., None]; rf = (m1 * (1 - w2) + m2 * w2) * (1 - w3) + m3 * w3
fr = (.34 + .46 * np.exp(-d / 70))[..., None]; pis += np.where((Y > yb)[..., None], np.maximum(rf - .035, 0) * fr, 0)
for _ in range(130):                                                          # renglones de brillo del agua
    y = 588 + 240 * rng.random() ** .8; x = rng.uniform(0, W); l = rng.uniform(50, 330) * (.4 + (y - 580) / 200); h = rng.uniform(.7, 1.9); a = rng.uniform(.05, .22); c = np.float32((.72, .60, .74) if rng.random() < .7 else (1, .28, .36)); d = np.exp(-((Y - y) / h) ** 2) * np.clip(1.2 - np.abs(X - x) / l, 0, 1) * a; pis += d[..., None] * c
g = np.clip((Y - np.minimum(586, 548 + .064 * np.abs(X - 849))) / 5, 0, 1)[..., None]; bueno = cv2.GaussianBlur((ok & (Y > 588) & (Y < 816)).astype(np.float32), (0, 0), 3)[..., None]; bueno = np.clip(bueno * 2 - 1, 0, 1); piso = pis * (1 - bueno) + I * bueno
F = F * (1 - g) + piso * g
# humo de la foto: fuera, el nuestro se mueve
F[540:720, :262] = np.minimum(F[540:720, :262], cv2.GaussianBlur(F, (0, 0), 1)[540:720, :262]) 
# pantalla apagada y sin banderas
F[44:246, 556:1174] = (.022, .010, .018); sc = I[80:200, 730:780].mean((0, 1)); F[44:246, 556:1174] = np.minimum(np.maximum(sc, .012), .03)
for a, b in ((236, 306), (1436, 1510)):
    M = np.zeros((H, W), np.uint8); M[209:360, a:b] = 1; F = cv2.inpaint(u8(F), M, 7, cv2.INPAINT_TELEA).astype(np.float32) / 255; F[209:360, a:b] = cv2.GaussianBlur(F, (0, 0), 6)[209:360, a:b]
F[:21] = F[21]; F[821:] = F[820]
def lienzo(Q, a=None):
    q = cv2.copyMakeBorder(np.float32(Q), OY, OY, OX, OX, cv2.BORDER_REPLICATE); al = np.ones(q.shape[:2], np.float32) if a is None else cv2.copyMakeBorder(a, OY, OY, OX, OX, cv2.BORDER_REPLICATE); return np.dstack([np.clip(q, 0, 1), al])
# ---------------------------------------------------------------- tres distancias: cielo y edificios de atras; lo de los lados, armazon y arbol; el piso
R_ = 545 - np.where(X > 849, .3085, .339) * np.abs(X - 849) - 24; suelo = 551 + .0625 * np.abs(X - 849)
ce = ((Y > R_) & (np.abs(X - 849) > 42)).astype(np.float32)
for P_ in ([(-1, -1), (112, -1), (238, 84), (238, 104), (228, 112), (228, 345), (320, 372), (320, 600), (-1, 600)], [(446, -1), (500, -1), (500, 30), (548, 30), (1182, 30), (1182, 258), (1236, 258), (1236, -1), (1290, -1), (1290, 375), (1236, 375), (1236, 300), (500, 300), (500, 375), (446, 375)],
           [(309, 372), (309, 146), (338, 118), (364, 114), (366, 104), (438, 104), (438, 134), (366, 134), (345, 133), (325, 150), (325, 372)], [(1302, 134), (1302, 104), (1372, 104), (1374, 114), (1404, 118), (1430, 146), (1430, 380), (1416, 380), (1416, 152), (1396, 132), (1368, 134)],
           [(1762, -1), (1783, -1), (1783, 152), (1844, 152), (1844, 250), (1783, 250), (1783, 330), (1762, 330), (1762, 250), (1712, 250), (1712, 152), (1762, 152)]): ce = np.maximum(ce, msc(P_))
lu = I @ np.float32((.3, .59, .11)); oro = (I[..., 0] > I[..., 2] * 1.12) & (I[..., 0] > .13); zona = msc([(1494, 170), (1500, 60), (1530, 18), (1880, 18), (1880, 330), (1700, 345), (1620, 330), (1560, 270)]) > .5
arb = (zona & ((lu < .150) | oro)).astype(np.uint8); arb = cv2.morphologyEx(cv2.morphologyEx(arb, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); n_, lb, st, _ = cv2.connectedComponentsWithStats(arb); arb = (np.isin(lb, [i for i in range(1, n_) if st[i, 4] > 500])).astype(np.float32); arb[:, 1762:] = zona[:, 1762:]; ce = np.maximum(ce, cv2.GaussianBlur(arb, (0, 0), .8)); ce[Y > suelo + 7] = 0
# atras: se borra lo de adelante; donde estaba la luna sigue la luna
fa = F.copy(); tapa = cv2.dilate((ce > .02).astype(np.uint8), np.ones((5, 5), np.uint8)); d = np.hypot(X - 1490, Y - 100); cs = np.median(I[40:95, 1296:1345].reshape(-1, 3), 0); cb = np.median(I[250:330, 340:420].reshape(-1, 3), 0); q_ = np.clip((Y - 60) / 240, 0, 1)[..., None]; cielo = cs * (1 - q_) + cb * q_; luna = np.float32((.80, .72, .84)) * np.clip(1.02 - .30 * (d / 121) ** 3, 0, 1)[..., None]; nube = np.float32((.36, .30, .43)); w = np.clip(121 - d, 0, 1)[..., None]; rel = cielo * (1 - w) + luna * w
nb = np.clip((np.sin(X / 23.) * 9 + np.sin(X / 11.) * 5 + Y - 92) / 8, 0, 1)[..., None] * w; rel = rel * (1 - nb) + nube * nb; g_ = tapa.astype(bool) & (X > 1290) & (Y < 380); fa[g_] = rel[g_]; r1 = tapa.astype(bool) & (X > 436) & (X < 1300) & (Y < 310); fa[r1] = cielo[r1]; m = (tapa.astype(bool) & ~g_ & ~r1).astype(np.uint8); m[Y > 600] = 0; chico = cv2.resize(u8(fa), (W // 2, H // 2), interpolation=cv2.INTER_AREA); fa2 = cv2.resize(cv2.inpaint(chico, cv2.dilate(cv2.resize(m, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST), np.ones((3, 3), np.uint8)), 5, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
fa = np.where(m[..., None] > 0, fa2, fa); np.save('w_hlejos.npy', cv2.copyMakeBorder((cv2.erode((ce > .5).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=16) == 0).astype(np.float32) * (Y < 575), OY, OY, OX, OX, cv2.BORDER_REPLICATE).astype(np.float16)); hon = cv2.erode((ce > .5).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=16) > 0; fa[hon & (Y > 330)] = (.075, .055, .080); fa[Y > 600] = (.10, .07, .09)
np.save('c_hlejos.npy', lienzo(fa).astype(np.float16)); bo = (cv2.erode((ce > .97).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) > 0) | (Y > 372); fr_ = ((~bo) & (cv2.dilate((ce > .01).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)).astype(np.uint8); Fc = np.where(fr_[..., None] > 0, cv2.inpaint(u8(F), fr_, 4, cv2.INPAINT_TELEA).astype(np.float32) / 255, F); np.save('c_hcerca.npy', lienzo(Fc, np.clip(ce, 0, 1)).astype(np.float16))
q = F.copy(); q[Y < suelo + 4] = pis[Y < suelo + 4] * .9; np.save('c_hpiso.npy', lienzo(q, np.clip((Y - suelo + 9) / 2, 0, 1)).astype(np.float16))
# ---------------------------------------------------------------- carroceria con los faros apagados y los huecos de las llantas abiertos: las llantas van en medio
HD = [(690, 676), (680, 600), (676, 570), (679, 530), (682, 490), (690, 462), (700, 440), (713, 420), (731, 402), (751, 390), (772, 385), (792, 389), (812, 399), (831, 416), (844, 436), (856, 464), (866, 492), (877, 524), (885, 550), (885, 600), (889, 628), (894, 660), (900, 688), (900, 760), (690, 760)]
HT = [(286, 540), (290, 520), (287, 490), (289, 452), (298, 440), (310, 432), (322, 430), (334, 439), (345, 455), (352, 475), (358, 500), (364, 530), (368, 556), (371, 585), (374, 604), (379, 619), (437, 630), (437, 720), (270, 720), (270, 540)]
TIRA, PAN = [(890, 397), (1267, 465), (1272, 482), (910, 425)], [(910, 425), (1272, 482), (1278, 505), (960, 457)]; TIR2, PAN2 = [(1570, 452), (1583, 462), (1597, 475), (1575, 492), (1565, 480)], [(1597, 475), (1624, 498), (1622, 502), (1584, 517), (1575, 492)]
B = I.copy(); T1, T2 = np.maximum(msc(TIRA), msc(TIR2)), np.maximum(msc(PAN), msc(PAN2)); hz = .50 * cv2.GaussianBlur(T1 + .6 * T2, (0, 0), 16) + .42 * cv2.GaussianBlur(T1 + .6 * T2, (0, 0), 44); B = np.maximum(B - hz[..., None] * np.float32((.74, .70, .78)), B * .42)
v = np.clip((X - 890) / 380, 0, 1)[..., None]; vid = np.float32((.150, .135, .172)) * (1 - v) + np.float32((.085, .075, .100)) * v; B = B * (1 - T1[..., None]) + vid * T1[..., None]; B = B * (1 - T2[..., None]) + np.float32((.072, .060, .084)) * T2[..., None]
for a, b, c in (((890, 398), (1266, 466), (.42, .38, .46)), ((910, 424), (1272, 481), (.24, .21, .27)), ((960, 457), (1277, 504), (.27, .23, .30)), ((1571, 453), (1597, 475), (.42, .38, .46))): cv2.line(B, a, b, c, 2, cv2.LINE_AA)
B[(Y > 686) & (X > 870) & (X < 1290)] = (.020, .016, .024); B[(Y > 712)] = (.012, .010, .015)
hu = np.maximum(msc(HD), msc(HT)); al = np.maximum(car, ala) * (1 - hu); bien = (al > .97) & (cv2.erode((np.maximum(car, ala) > .97).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0); m = ((~bien) & (cv2.dilate(al, np.ones((13, 13))) > .02)).astype(np.uint8); b = cv2.inpaint(u8(B), m, 4, cv2.INPAINT_TELEA).astype(np.float32) / 255; B = np.where(bien[..., None], B, b)
np.save('c_hcarro.npy', lienzo(B, al).astype(np.float16))
# ---------------------------------------------------------------- el carro reflejado en el agua: cada columna se voltea donde el carro toca el piso; mientras mas lejos, mas borroso y mas roto
PIE = [(200, 672), (286, 678), (330, 690), (437, 690), (690, 742), (780, 754), (900, 748), (1110, 730), (1410, 724), (1560, 716), (1641, 684), (1700, 672)]; pie = np.interp(X[0], [p[0] for p in PIE], [p[1] for p in PIE]).astype(np.float32)[None, :]
E_ = I.copy(); E_[(Y > 540) & (car < .05) & (ala < .05)] *= .25; E_ = np.where((np.maximum(car, ala) > .3)[..., None], E_, pis * .5); E_[(Y > 686) & (X > 690) & (X < 1290)] = (.020, .016, .024)
d = np.maximum(Y - pie, 0); nz2 = cv2.resize(np.random.default_rng(9).normal(size=(H // 4 + 1, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); mx, my = (X + nz2 * (1 + d * .10)).astype(np.float32), (pie - d * 1.55).astype(np.float32); r1 = cv2.remap(E_, mx, my, cv2.INTER_LINEAR); sil = cv2.remap(np.maximum(car, ala), mx, my, cv2.INTER_LINEAR); r2 = cv2.GaussianBlur(r1, (0, 0), 2.0, sigmaY=5); w2 = np.clip(d / 70, 0, 1)[..., None]; rf = r1 * (1 - w2) + r2 * w2
fre = (.40 + .30 * np.exp(-d / 60))[..., None]; som = np.exp(-d / 34)[..., None]; cu = rf * fre + pis * .42 * (1 - som * .8); sil = np.clip(cv2.GaussianBlur(sil, (0, 0), 3) * 1.6 - .3, 0, 1); lados = np.clip((X - 205) / 60, 0, 1) * np.clip((1695 - X) / 50, 0, 1); k_ = (sil * lados * np.clip(1.25 - d / 120, 0, 1))[..., None]; Q = F * (1 - k_) + cu * k_
ar = np.clip((d - .5) / 1.5, 0, 1) * (k_[..., 0] > .03) ; ar = cv2.morphologyEx((ar > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)).astype(np.float32); ar[Y > 832] = 0
np.save('c_hreflejo.npy', lienzo(Q, cv2.GaussianBlur(ar, (0, 0), .7)).astype(np.float16))
v = lambda q: u8(np.clip(q, 0, 1) ** (1 / 1.35))[..., ::-1]; chk = np.where(((X // 24 + Y // 24) % 2)[..., None] > 0, np.float32((.16, .30, .16)), np.float32((.12, .24, .12))); vv = lambda q, a: v(q * a[..., None] + chk * (1 - a[..., None])); f = .5; cv2.imwrite('../sal/hf.jpg', cv2.resize(np.vstack([np.hstack([v(fa), vv(F, ce)]), np.hstack([v(q), vv(B, al)]), np.hstack([vv(Q, ar), v(F)])]), None, fx=f, fy=f, interpolation=cv2.INTER_AREA), [1, 90]); print('listo', F.shape)
if __name__ == '__main__' and __import__('sys').argv[1:]:
    import sys, time, os; sys.path.insert(0, '../pinta'); from pinta import ajusta, peso
    from concurrent.futures import ThreadPoolExecutor
    def uno(a):
        k, _, n = a.partition('='); t = time.time(); L = np.load(f'c_{k}.npy').astype(np.float32); x0 = y0 = 0
        if L[..., 3].min() < .5: ys, xs = np.where(L[..., 3] > .02); x0, y0, x1, y1 = xs.min() - 60, ys.min() - 60, xs.max() + 61, ys.max() + 61; C = np.pad(L, ((60, 60), (60, 60), (0, 0)))[y0 + 60:y1 + 60, x0 + 60:x1 + 60]
        else: C = L[..., :3]
        w = None if not os.path.exists(f'w_{k}.npy') else peso(C) * (.02 + .98 * np.load(f'w_{k}.npy').astype(np.float32))
        P, v = ajusta(C, int(n), w=w, args=['-cand', 48, '-its', 130, '-lama', .35, '-tipos', 'rtemd', '-mx', 160], quieto=True); P = P.copy(); t2 = P[:, 0] == 1; o = (x0 - OX, y0 - OY)
        for j in (1, 2): P[:, j] += o[j - 1]
        for j in (3, 4, 5, 6): P[t2, j] += o[(j - 1) % 2]
        np.savez(f'pz_{k}.npz', P=P.astype(np.float32), v=u8(v), o=np.array(o)); m = C[..., 3] > .9 if C.shape[2] == 4 else np.ones(C.shape[:2], bool); e = ((v[..., :3] - C[..., :3]) ** 2).mean(2)[m].mean(); return f'{k:9s} {len(P):5d} piezas {C.shape[1]}x{C.shape[0]} psnr {-10 * np.log10(e):.1f} tipos {np.bincount(P[:, 0].astype(int), minlength=5)} {time.time() - t:.1f}s'
    for r in ThreadPoolExecutor(2).map(uno, sys.argv[1:]): print(r, flush=True)
