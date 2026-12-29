"""lupa.py img x0 y0 x1 y1 escala salida [gamma]: recorte ampliado con cuadricula de coordenadas."""
import sys, cv2, numpy as np
f, x0, y0, x1, y1, e, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]; g = float(sys.argv[8]) if len(sys.argv) > 8 else .75
a = cv2.imread(f)[y0:y1, x0:x1]; a = (255 * (a / 255.) ** g).astype(np.uint8); a = cv2.resize(a, None, fx=e, fy=e, interpolation=cv2.INTER_CUBIC); p = 50 if e >= 1.5 else 100
for x in range((x0 + p - 1) // p * p, x1, p): X = int((x - x0) * e); cv2.line(a, (X, 0), (X, a.shape[0]), (90, 90, 0) if x % 100 else (160, 160, 0), 1); cv2.putText(a, str(x), (X + 2, 11), 0, .4, (0, 255, 255), 1)
for y in range((y0 + p - 1) // p * p, y1, p): Y = int((y - y0) * e); cv2.line(a, (0, Y), (a.shape[1], Y), (90, 90, 0) if y % 100 else (160, 160, 0), 1); cv2.putText(a, str(y), (2, Y - 2), 0, .4, (0, 255, 255), 1)
cv2.imwrite(out, a)
