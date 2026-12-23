"""suave.py video fps t0 : mide si la imagen avanza en todos los cuadros (cuadros repetidos = se veria a menos cuadros) y busca destellos de un solo cuadro. Los tramos que el video no trae enteros se saltan."""
import subprocess, sys, numpy as np
V, FPS, T0 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); W, H = 400, 180
p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', V, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE).stdout
F = np.frombuffer(p, np.uint8).reshape(-1, H, W).astype(np.float32); n = len(F); d = np.abs(np.diff(F, axis=0)).mean((1, 2)); d2 = np.abs(F[2:] - F[:-2]).mean((1, 2)); print('cuadros', n)
TR = [('previa 1', 83.95, 85.7), ('previa 2', 85.8, 87.6), ('previa 3', 87.7, 89.5), ('previa 4', 89.6, 91.38), ('frente', 91.6, 93.3), ('tras', 93.4, 95.2), ('pista', 95.3, 96.6), ('calle', 96.75, 98.05), ('mujer', 98.15, 99.0), ('cabina', 99.1, 99.95), ('salida', 100.05, 100.9), ('rueda', 101.0, 101.38), ('arranque', 101.45, 101.85), ('caza', 101.95, 102.8), ('lado', 102.9, 103.75), ('rebasa', 103.85, 104.7), ('derrape', 104.85, 106.05), ('vidrio', 106.68, 107.3)]
for nom, a, b in TR:
    i, j = int((a - T0) * FPS), int((b - T0) * FPS)
    if i < 0 or j > len(d): continue                       # el video no trae ese tramo entero
    q = d[i:j]; quieto = q < .02; print(f'{nom:9s} cambio medio {q.mean():5.2f}  minimo {q.min():.3f}  cuadros sin cambio {int(quieto.sum())}/{len(q)}')
# destello de un cuadro: el cuadro k se aleja de k-1 y k+1 mientras k-1 y k+1 se parecen
R = [(k + 1, d[k], d[k + 1], d2[k]) for k in range(n - 2) if min(d[k], d[k + 1]) > 6 and d2[k] < .35 * min(d[k], d[k + 1])]
print('destellos de un cuadro:', [(round(T0 + k / FPS, 3), round(float(a), 1), round(float(c), 1)) for k, a, b, c in R][:20])
c = [(round(T0 + (k + 1) / FPS, 3), round(float(d[k]), 1)) for k in np.argsort(-d)[:26]]; print('mayores saltos (cortes):', sorted(c))
