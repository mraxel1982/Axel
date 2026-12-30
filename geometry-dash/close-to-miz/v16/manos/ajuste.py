import sys; from vec import *; from ajusta17 import hace, AQ; from concurrent.futures import ThreadPoolExecutor
NP = dict(L0=1700, R0=640, L1d=110, L1p=110, L2d=140, L2p=70, L3d=150, L3p=60, L4d=115, L4p=60, R1d=140, R1p=85, R2d=135, R2p=35, R3d=140, R3p=80, R4=65, R5d=105, R5p=90)
E_ = 2
def uno(n):
    i = NOM.index(n); m = (M == i).astype(np.uint8); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) if n not in ('L0', 'R0') else cv2.dilate(m, np.ones((5, 5), np.uint8)); br = G(V, 2.2); al = np.clip((br - (.150 if n in ('L0', 'R0') else .125)) / .05, 0, 1) * m
    b = B
    if n == 'R0': yy, xx = np.mgrid[0:1080, 0:1080]; X_, Y_ = (xx - 40) * 1.6, (yy - 180) * 1.6; orilla = X_ < np.interp(Y_, [440, 560, 806, 860], [972, 948, 918, 900]); al = al * ~orilla          # el brillo suave de la izquierda se pone con luz
    if n == 'L0':          # el brazo sigue por debajo de la otra mano: asi no se ve cortado mientras se juntan
        r = M == NOM.index('R0'); A_ = np.float32([[1, 0, 46], [0, 1, 27]]); b = B.copy(); a2 = al.copy(); zo = cv2.dilate(m, np.ones((3, 3), np.uint8)) * 0 + (cv2.distanceTransform((M != 0).astype(np.uint8), cv2.DIST_L2, 5) < 40) * r
        yy, xx = np.mgrid[0:1080, 0:1080]; debajo = (zo > 0) & (yy > 180 + 800 / 1.6 + (xx - 40 - 920 / 1.6) * .52); sB = cv2.warpAffine(B, A_, (1080, 1080)); sa = cv2.warpAffine(al.astype(np.float32), A_, (1080, 1080)); b[debajo] = sB[debajo]; a2[debajo] = sa[debajo]; al = a2
    I = np.dstack([b, al]).astype(np.float32); I = cv2.resize(I, None, fx=E_, fy=E_, interpolation=cv2.INTER_CUBIC).clip(0, 1); I[..., 3] = (I[..., 3] > .5); return hace('z_' + n, I, NP[n], E_, its=110, cand=44, lama=.20, mx=90, tipos='rtem' if n in ('L0', 'R0') else 'rte')
if __name__ == '__main__':
    with ThreadPoolExecutor(2) as Ex: list(Ex.map(uno, sys.argv[1:] or NOM))
