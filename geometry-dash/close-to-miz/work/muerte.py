"""muerte.py: al morir, el jugador y la camara se paran, pero los movimientos que corren por tiempo siguen y pueden dejar descubierta una orilla. Mata al jugador en varios instantes
y mira si un segundo despues asoma en una orilla de la pantalla una franja negra que no estaba al morir ni estaria si siguiera vivo. Fuera de la calle puede dar falsas alarmas:
las luces de los lados se apagan entre golpe y golpe de la cancion; ahi hay que mirar el cuadro.
uso, desde gdsim/: python3 -I ../work/muerte.py nivel.txt t0 t1 [cada] [segundos]"""
import subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
L, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); cada = float(sys.argv[4]) if len(sys.argv) > 4 else .9; seg = float(sys.argv[5]) if len(sys.argv) > 5 else 1.; W, H = 800, 360
def negro(im, der):
    """cuantas columnas seguidas estan negras desde la orilla, renglon por renglon."""
    n = im.max(2) < 3; n = n[:, ::-1] if der else n; return np.where(n.all(1), W, n.argmin(1))
def cuadros(ts, *mas):
    r = subprocess.run(['./gdsim', '--level', L, '--shapes', 'shapes.txt', '--times', ','.join(f'{t:.4f}' for t in ts), '--w', str(W), '--h', str(H), '--quieto', *mas], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    return np.frombuffer(r, np.uint8).reshape(len(ts), H, W, 3)
def uno(t): return t, cuadros([t, t + seg], '--muere', f'{t:.4f}')
T = np.arange(t0, t1 + 1e-6, cada); mal = 0
with ThreadPoolExecutor(3) as ex:
    V = ex.submit(cuadros, T + seg); M = list(ex.map(uno, T))                                                                                # V: los mismos instantes con el jugador vivo
for (t, (a, b)), v in zip(M, V.result()):
    i, d = [int((negro(b, z) - np.maximum(negro(a, z), negro(v, z)) >= 16).sum()) for z in (0, 1)]                                           # 16 columnas = 14 unidades: menos que eso es el pulso de la camara
    if max(i, d) > H * .05: mal += 1; print(f'muerto en {t:.2f}: franja negra en {i} renglones a la izquierda y {d} a la derecha, de {H}')
print(f'{len(T)} muertes revisadas, con franja negra: {mal}'); sys.exit(mal > 0)
