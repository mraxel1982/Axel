"""hoja17.py NIVEL SALIDA.jpg t0 paso n [W H cols] : hoja de cuadros con el cubo."""
import sys, numpy as np, cv2
from ve17 import cuadros
n_, sal, t0, dt, n = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); W, H, c = [int(v) for v in (sys.argv[6:] + ['640', '288', '3'][len(sys.argv[6:]):])]
T = [t0 + i * dt for i in range(n)]; F = []
for i in range(0, n, 7): F += list(cuadros(n_, T[i:i + 7], W, H, cubo=n_[:-4] + '.cubo'))
F = [cv2.putText(f.copy(), '%.1f' % t, (6, 20), 0, .6, (0, 255, 255), 2) for f, t in zip(F, T)]
while len(F) % c: F.append(np.zeros_like(F[0]))
cv2.imwrite(sal, np.vstack([np.hstack(F[i:i + c]) for i in range(0, len(F), c)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
