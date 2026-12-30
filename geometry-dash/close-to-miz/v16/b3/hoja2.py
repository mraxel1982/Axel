"""hoja2.py SALIDA fondo_gris nombre[:ancho] ... : muestra de renders en una hoja."""
import os
import sys, cv2, numpy as np
R = os.path.dirname(os.path.abspath(__file__)) + '/../b3/r/'; g = float(sys.argv[2]); L = []; fila = []; x = 0; W = 2000
for a in sys.argv[3:]:
    n, _, w = a.partition(':'); im = cv2.imread(R + n + '.png', -1).astype(np.float32) / 65535; f = im[..., :3] * im[..., 3:] + g * (1 - im[..., 3:]) if im.shape[2] == 4 else im; k = min(1, (float(w) if w else W) / f.shape[1]); f = cv2.resize((f * 255).astype('uint8'), None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    if x + f.shape[1] > W and fila: L.append(fila); fila = []; x = 0
    fila.append(f); x += f.shape[1] + 8
L.append(fila); O = []
for F in L:
    h = max(f.shape[0] for f in F); q = np.full((h + 8, W, 3), int(g * 255), 'uint8'); x = 0
    for f in F: q[:f.shape[0], x:x + f.shape[1]] = f; x += f.shape[1] + 8
    O.append(q)
cv2.imwrite(sys.argv[1], np.vstack(O), [1, 85])
