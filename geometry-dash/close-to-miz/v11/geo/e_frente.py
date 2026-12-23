from escena import *
from lp import *
t0 = time.time(); u, W, H, HZ, k = .455, 1672, 941, 640, .85; B = abre('../../entrada/ref/p_pista/000.png')[:, ::-1].copy()
bg = cv2.warpAffine(B, np.float32([[k, 0, 836 * (1 - k)], [0, k, HZ * (1 - k)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
road = cv2.resize(B[676:768, 0:1335], (W, H - 650), interpolation=cv2.INTER_CUBIC); f = np.linspace(0, 1, H - 650)[:, None, None]; road = cv2.GaussianBlur(road, (0, 0), 3) * (1.0 - .35 * f); bg = cv2.GaussianBlur(bg, (0, 0), 1.6); bg[650:] = np.clip(road, 0, 1)
hc, cyh = .46, (470 - HZ) * u; P, Lk, F = (3.30, hc, 5.35), (.05, hc, .55), 1540 * u; cxh = 118 * u; ORO = dict(chapa=(.032, .029, .040), giro=-24, metal=.8, brillo=1.3, gris=.62, ruido=.03)
T, m, g, s = coche_lp(2, spin=.35, steer=-16); cam = ml.Cam(P, look=Lk, f=F, cx=cxh, cy=cyh); t2, c2, m2 = pinta_lp(T, m, g, s, cam, faros=1, **ORO); rcam = ml.Cam((P[0], -hc, P[2]), look=(Lk[0], -hc, Lk[2]), f=F, cx=cxh, cy=cyh); tr, cr_, _ = pinta_lp(T, m, g, s, rcam, faros=.10, **ORO); tr = tr.copy(); tr[..., 1] = 2 * cyh - tr[..., 1]; print('coche', len(t2), '%.1f' % (time.time() - t0))
def raster(t, c):
    im, a = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    for q, w in zip(t, c): q = np.round(np.stack([q[:, 0] / u + 836, 470 - q[:, 1] / u], -1) * 16).astype(np.int32); cv2.fillConvexPoly(im, q, [float(v) for v in w], 8, 4); cv2.fillConvexPoly(a, q, 1.0, 8, 4)
    return im, a
R, ar = raster(tr, cr_); I, a = raster(t2, c2); Rf = cv2.GaussianBlur(R, (0, 0), sigmaX=3, sigmaY=15); am = cv2.GaussianBlur(ar, (0, 0), 6)[..., None]; rr = np.random.default_rng(3); st = cv2.GaussianBlur(rr.random((H, 1)).astype(np.float32), (1, 0), sigmaX=.1, sigmaY=2.2); st = ((st - st.min()) / (st.max() - st.min()))[..., None] * .8 + .45
ms = (np.arange(H) >= 650)[:, None, None]; bg = np.where(ms, np.clip(bg * (1 - .80 * am) + Rf * .62 * st, 0, 1), bg).astype(np.float32); so = cv2.GaussianBlur(np.maximum(a, 0), (0, 0), sigmaX=16, sigmaY=5)[..., None]; bg = np.where(ms, bg * (1 - .55 * so), bg).astype(np.float32); pre = bg * (1 - a[..., None]) + I; guarda('../ver/fr1.png', pre)
TT = lambda Q: [(836 + k * (1671 - x - 836), HZ + k * (y - HZ)) for x, y in Q]
ciu = [(690, 500), (772, 420), (780, 250), (800, 236), (858, 250), (862, 338), (1028, 338), (1030, 286), (1085, 284), (1085, 240), (1098, 150), (1130, 130), (1134, 48), (1142, 48), (1148, 130), (1186, 150), (1186, 214), (1242, 220), (1244, 330), (1274, 330), (1274, 286), (1308, 280), (1314, 232), (1326, 300), (1326, 460), (1240, 470), (1232, 675), (690, 672)]
por = [(636, 330), (680, 330), (680, 345), (860, 345), (860, 334), (1027, 334), (1027, 345), (1224, 345), (1224, 330), (1270, 330), (1270, 684), (1210, 684), (1230, 455), (680, 455), (684, 600), (636, 600)]
izq = [(-260, 212), (60, 214), (170, 226), (212, 180), (248, 92), (276, 130), (286, 180), (330, 128), (380, 104), (440, 100), (500, 88), (580, 128), (612, 190), (650, 220), (674, 290), (640, 340), (642, 440), (690, 436), (762, 470), (702, 540), (690, 640), (560, 680), (-260, 680)]
der = [(1262, 430), (1290, 330), (1320, 262), (1372, 256), (1386, 224), (1396, 204), (1450, 204), (1448, 60), (1470, 20), (1520, -120), (1940, -120), (1940, 680), (1262, 680)]
mo = TT([(1012, 272)])[0]; peso = pesos(H, W, [(elip(mo[0], mo[1], 84), 2.2)]) if True else None
capas = [('cielo', None, dict(N=700, todo=True)), ('ciudad', [TT(ciu)], dict(N=420, ext=50)), ('port', [TT(por)], dict(N=440, ext=20)), ('der', [TT(izq)], dict(N=900)), ('izq', [TT(der)], dict(N=760)), ('piso', [[(0, 648), (W, 648), (W, H), (0, H)]], dict(N=1500, ext=16))]
out = escena('frente', bg, capas, u, 836, 470, N=1, peso=peso, ext=60, filtro=(6, 10)); l = np.where(m2 == 6, 4, np.where(m2 == 12, 5, np.where(m2 == 7, 1, np.where(m2 == 5, 6, np.where(m2 == 2, 7, 0))))).astype(np.int8); # fondo oscuro con la silueta del coche: por las rendijas entre piezas ya no se cuela la luz de atras
import mapbox_earcut as ec
from shapely.ops import unary_union
S_ = unary_union([Polygon(q).buffer(.25) for q in t2]); S_ = max(S_.geoms, key=lambda p: p.area) if S_.geom_type == 'MultiPolygon' else S_; e_ = np.array(Polygon(S_.exterior).buffer(-1.0).simplify(.6).exterior.coords)[:-1]; ix = ec.triangulate_float64(e_, np.array([len(e_)], np.uint32)).reshape(-1, 3); fo = e_[ix]; print('silueta', len(fo)); t2 = np.concatenate([fo, t2]); c2 = np.concatenate([np.tile((.020, .017, .024), (len(fo), 1)), c2]); l = np.concatenate([np.zeros(len(fo), np.int8), l]); m2 = np.concatenate([np.zeros(len(fo), m2.dtype), m2])
out['coche'] = (t2, c2, l)
np.savez_compressed('../malla/frente.npz', **{f'{n}_{e}': w.astype(np.float32 if e != 'l' else np.int8) for n, (a_, b_, c_) in out.items() for e, w in (('t', a_), ('c', b_), ('l', c_))}); [print('clase', e, np.round(t2[l == e].reshape(-1, 2).min(0), 1), np.round(t2[l == e].reshape(-1, 2).max(0), 1), (l == e).sum()) for e in (0, 4, 5, 6, 7)]
PAR = dict(cielo=.15, ciudad=.26, port=.45, izq=.62, der=.62, piso=.96, coche=1.0); guarda('../ver/e_frente.png', np.vstack([vista(out, cam=(20, -30), par=PAR, z=1.10), vista(out, cam=(70, -60), par=PAR, z=1.75)])); print('total %.1f' % (time.time() - t0))
