from ajusta17 import *
A = lee('s01_p'); H, W = A.shape[:2]; c = int(-302 * 1.6 + W / 2); B = A[int(30 * 1.6):int(240 * 1.6), c - int(34 * 1.6):c + int(38 * 1.6)].copy(); yy = 216 - (np.arange(B.shape[0]) / 1.6 + 30); xx = np.arange(B.shape[1]) / 1.6 - 34
m = np.ones(B.shape[:2]); m[(yy > -1)] = 0; m[:, (xx > -20) & (xx < 30)] = 1; B[..., 3] *= m; B = cv2.resize(B, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); hace('i_torre', np.clip(B, 0, 1), 300, 3.2, its=110, cand=40, lama=.25)
