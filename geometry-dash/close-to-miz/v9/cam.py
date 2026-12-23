"""Camara real de la v8 (del simulador) para colocar cada escena donde empieza."""
import os
from core import HERE
C = []
for l in open(os.path.join(HERE, 'cam_v8.txt')):
    p = l.split(); C.append((float(p[0]), float(p[2]), float(p[4]), float(p[6]), float(p[8]), float(p[10])))
def cam(t):
    """(px, cx, cy, zoom, rot) en el tiempo t."""
    i = max(0, min(len(C) - 2, int(t * 60))); a, b = C[i], C[i + 1]; k = (t - a[0]) / (b[0] - a[0]); k = min(1, max(0, k))
    return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
