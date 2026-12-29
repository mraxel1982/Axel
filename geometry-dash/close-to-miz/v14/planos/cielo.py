"""cielo sin edificios: el de r1 y, detras de sus torres, el de r4 y r2; lo que nadie ensena se rellena."""
from base import *
def tapa(*Q, d=5): m = pol(*Q); return cv2.dilate(m, np.ones((2 * d + 1, 2 * d + 1)))
AB = lambda x0, y0, x1: caja(x0, y0, x1, 440)
t1 = tapa(AB(-9, -9, 298), AB(327, 46, 454), AB(353, 18, 364), AB(396, 34, 408), AB(466, 104, 497), AB(529, 220, 584), AB(549, 196, 560), AB(732, 214, 791), AB(810, 66, 902), AB(868, 18, 890), AB(926, 230, 950), AB(964, 216, 1018), AB(1008, 142, 1082), AB(1028, 124, 1036), AB(1178, 48, 1292), AB(1192, 38, 1204), AB(1052, 182, 1148), AB(1136, 150, 1344), AB(780, 270, 812), AB(596, 286, 732), AB(-9, 292, 1344))
t4 = tapa([(-9, 100), (312, 246), (690, 440), (-9, 440)], AB(50, 50, 160), AB(118, 20, 128), AB(188, 138, 262), AB(262, 212, 300), AB(282, 62, 378), AB(380, 206, 428), AB(433, 160, 507), AB(486, 250, 574), AB(608, 284, 648), [(690, 440), (756, 300), (756, 262), (832, 262), (834, 278), (900, 312), (980, 304), (1050, 236), (1112, 162), (1112, 136), (1160, 134), (1160, 112), (1174, 112), (1174, 140), (1236, 150), (1344, 208), (1344, 440)])
t2 = tapa(AB(-9, -9, 412), caja(380, 100, 790, 232), AB(384, 196, 736), AB(740, 200, 1344), AB(846, -9, 1344), caja(412, 90, 452, 150)); t2[232:300, 600:740] = 0
s1, s4, s2 = (np.minimum(sin_lluvia(I[k], 9), sin_lluvia(I[k], 5)) for k in ('r1', 'r4', 'r2')); g = lambda m, s=4: cv2.GaussianBlur(m, (0, 0), s)
def une(a, ma, b, mb):
    """donde a esta tapada y b no, entra b (con el borde suave y el mismo tono)."""
    q = ma * (1 - mb); q = np.clip(g(cv2.erode(q, np.ones((3, 3))), 5) * 1.0, 0, 1) * (mb < .02); r = cv2.GaussianBlur(a * (1 - ma)[..., None], (0, 0), 24) / (cv2.GaussianBlur((1 - ma), (0, 0), 24)[..., None] + 1e-3); o = cv2.GaussianBlur(b * (1 - mb)[..., None], (0, 0), 24) / (cv2.GaussianBlur((1 - mb), (0, 0), 24)[..., None] + 1e-3); k = np.clip(cv2.GaussianBlur((1 - ma), (0, 0), 24) * 3, 0, 1)[..., None]
    q = np.where(mb < .02, ma, 0); return a * (1 - q[..., None]) + np.clip(b + (r - o) * k * .8, 0, 1) * q[..., None], ma * (mb > .02)
t1[286:] = 1; t4[272:] = 1; t1 = np.maximum(t1, tapa(AB(150, 170, 240), AB(296, 200, 330), AB(500, 262, 830), AB(926, 200, 1160), d=2)); u = t4.copy(); u[:, 330:800] = 1; u[:, 915:] = 1
A, m = une(s1, t1, s4, u)
# abajo todo es bruma: del tono del cielo al del horizonte
BR = np.array([.215, .245, .290], np.float32); A[398:] = BR; m[398:] = 0
# lo que falta: suavizado desde los bordes (piramide)
def llena(a, m):
    if min(a.shape[:2]) < 6 or not (m > 0).any(): w = 1 - m; q = (a * w[..., None]).sum((0, 1)) / max(1e-6, w.sum()); return a * w[..., None] + q * m[..., None]
    w = 1 - m; h, l = a.shape[0] // 2, a.shape[1] // 2; p = cv2.resize(a * w[..., None], (l, h), interpolation=cv2.INTER_AREA); q = cv2.resize(w, (l, h), interpolation=cv2.INTER_AREA); b = llena(p / np.maximum(q, 1e-4)[..., None], (q < .02).astype(np.float32)); return a * w[..., None] + cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC) * m[..., None]
m = (m > .01).astype(np.float32); A = llena(A, m); B = cv2.GaussianBlur(A, (0, 0), 3); k = g(m, 3)[..., None]; A = A * (1 - k) + B * k; A = np.clip(A[:440], 0, 1); np.save('cielo.npy', A.astype(np.float32)); ver(A, '../sal/cielo.png', .6)
