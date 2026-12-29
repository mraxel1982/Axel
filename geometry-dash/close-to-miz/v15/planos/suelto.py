"""piezas sueltas: entrada del metro (r1 = r3), con su lampara, y arbusto de delante (r6)."""
from base import *
from borde import pega_borde
I1, I6, I5 = I['r1'], I['r6'], I['r5']; S = I1.copy(); L = lienzo()
P = [(0, 332), (30, 312), (75, 292), (146, 275), (152, 275), (244, 304), (245, 313), (199, 326), (199, 443), (0, 443)]
b = S[455:512, 82:232].copy(); g = b.mean(2, keepdims=True) * np.array((1.0, .98, 1.02)); r = np.clip((b[..., 0] - b[..., 1]) * 6 - .2, 0, 1)[..., None]; b = b * (1 - r) + np.minimum(g, .2) * r; S[442:499, 50:200] = b; S[442:499, 0:50] = b[:, 100:150]; S[442:444, 0:200] = (.42, .42, .45); S[444:446, 0:200] = .2
pone(L, S, P); pone(L, S, caja(0, 442, 200, 498)); pone(L, I1, [(151, 498), (153, 240), (156, 214), (166, 198), (182, 188), (212, 187), (224, 200), (218, 205), (178, 203), (168, 208), (163, 224), (164, 498)]); L[:, :OX] = 0; guarda('metro', L)
# arbusto: grabcut
def recorta(im, x0, y0, x1, y1, dentro, fuera, n=6):
    u = (np.clip(im[y0:y1, x0:x1], 0, 1) ** .7 * 255).astype(np.uint8)[..., ::-1].copy(); m = np.full(u.shape[:2], cv2.GC_PR_BGD, np.uint8); T = lambda P: np.int32([(x - x0, y - y0) for x, y in P])
    for Q in dentro: cv2.fillPoly(m, [T(Q)], cv2.GC_PR_FGD)
    for Q in fuera: cv2.fillPoly(m, [T(Q)], cv2.GC_BGD)
    a, b = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(u, m, None, a, b, n, cv2.GC_INIT_WITH_MASK); k = np.isin(m, (1, 3)).astype(np.float32); k = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((3, 3))); M = np.zeros((H, W), np.float32); M[y0:y1, x0:x1] = cv2.GaussianBlur(k, (0, 0), .6); return M
der = recorta(I6, 900, 580, 1344, 756, [[(935, 756), (980, 690), (1010, 660), (1060, 640), (1090, 600), (1120, 595), (1160, 615), (1180, 650), (1230, 640), (1300, 600), (1344, 595), (1344, 756)]], [[(900, 580), (1070, 580), (1060, 620), (980, 650), (930, 700), (900, 756)]])
izq = recorta(I5, 0, 540, 470, 756, [[(0, 756), (0, 575), (60, 565), (150, 590), (220, 620), (300, 660), (400, 720), (430, 756)]], [[(200, 540), (470, 540), (470, 756), (440, 740), (330, 640), (220, 590)]])
for im, M in ((I6, der), (I5, izq)):
    l = im.mean(2); q = ((im[..., 0] > im[..., 1] * .97) & (l > .075)).astype(np.float32); q = cv2.morphologyEx(q, cv2.MORPH_OPEN, np.ones((4, 4))); M *= 1 - cv2.GaussianBlur(cv2.dilate(q, np.ones((3, 3))), (0, 0), .6); M *= cv2.GaussianBlur((cv2.morphologyEx((M > .5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((4, 4)))).astype(np.float32), (0, 0), .5)
for n, im, M in (('mata_d', I6, der), ('mata_i', I5, izq)): np.save(f'c_{n}.npy', np.concatenate([im, M[..., None]], 2).astype(np.float16)); ver(np.concatenate([im, M[..., None]], 2)[540:], f'../sal/c_{n}.png', .55)
