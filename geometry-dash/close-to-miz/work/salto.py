"""salto.py NIVEL SALIDA.jpg [t0 t1]: busca en la calle cosas que aparecen, desaparecen o quedan flotando de golpe.
En cada instante en que se prende o se apaga un grupo compara el cuadro con el que saldria si ese cambio tocara 0.05 s despues: si
nadie lo notara serian iguales. Lista lo que cambia, de mas a menos, y lo dibuja (izquierda, sin el cambio; derecha, con el).
Salen tambien los cambios a proposito (semaforo, ventanas que se prenden, orbes): hay que mirarlos. Se ejecuta desde gdsim/."""
import sys, os, subprocess, numpy as np, cv2, io, contextlib
from scipy import ndimage
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + '/../v15', AQUI + '/../v11']
niv, out = map(os.path.abspath, sys.argv[1:3]); T0, TF = (float(q) for q in sys.argv[3:5]) if len(sys.argv) > 4 else (83.90, 91.40)
W, H, VX, TARDE = 1200, 540, 311.58, .05; SIM = os.path.abspath(AQUI + '/../gdsim'); donde = os.getcwd(); os.chdir(AQUI + '/../v15')
with contextlib.redirect_stdout(io.StringIO()):
    from core import Level
    x0 = Level().x(83.90)
os.chdir(donde); s = open(niv).read().split(';'); K = set()
for i, r in enumerate(s[1:], 1):
    if not r.startswith('1,1049,'): continue
    k = r.split(','); o = dict(zip(k[::2], k[1::2]))
    if o.get('62') == '1' or o.get('11') == '1': continue                      # los que prende otro trigger o el cubo al tocarlos no van por lugar
    t = 83.90 + (float(o['2']) - x0) / VX
    if T0 + .03 < t < TF - .06: o['2'] = '%.3f' % (float(o['2']) + TARDE * VX); s[i] = ','.join(a + ',' + b for a, b in o.items()); K.add(round(t, 3))
var = out + '.var.txt'; open(var, 'w').write(';'.join(s)); J = []
for t in sorted(K):                                                            # los cambios casi simultaneos se miran juntos
    if J and t - J[-1][0] < .022: J[-1].append(t)
    else: J.append([t])
T = [round(j[-1] + .022, 4) for j in J]; print(len(K), 'instantes,', len(T), 'cuadros')
def ren(a):
    l, q = a; r = subprocess.run(['./gdsim', '--level', l, '--shapes', 'shapes.txt', '--times', ','.join('%.4f' % v for v in q), '--w', str(W), '--h', str(H), '--quieto'], cwd=SIM, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3)[..., ::-1]
h = (len(T) + 1) // 2; R = list(ThreadPoolExecutor(4).map(ren, [(l, q) for l in (niv, var) for q in (T[:h], T[h:]) if q])); os.remove(var); n = len(R) // 2; A, B = np.concatenate(R[:n]), np.concatenate(R[n:]); Q = []
for t, a, b, j in zip(T, A, B, J):
    d = np.abs(a.astype(int) - b).max(2); L, n = ndimage.label(ndimage.binary_dilation(d > 12, iterations=5))
    for i, sl in enumerate(ndimage.find_objects(L), 1):
        w = (L[sl] == i) & (d[sl] > 12); c = int(w.sum())
        if c >= 10: Q.append((float(d[sl][w].sum()), j[0], (sl[1].start + sl[1].stop) // 2, (sl[0].start + sl[0].stop) // 2, c, a, b))
Q.sort(key=lambda q: -q[0]); F = []
for i, (v, t, x, y, c, a, b) in enumerate(Q[:45]):
    print(f'#{i} t {t:.3f} en ({x},{y}): {c} pixeles, suma {v:.0f}'); u, w = max(0, min(W - 190, x - 95)), max(0, min(H - 150, y - 75))
    f = cv2.resize(np.hstack([np.clip(z[w:w + 150, u:u + 190].astype(float) * 1.7, 0, 255).astype(np.uint8) for z in (b, a)]), None, fx=1.6, fy=1.6); cv2.putText(f, '%d  %.3f' % (i, t), (6, 20), 0, .6, (0, 255, 255), 2); F.append(cv2.copyMakeBorder(f, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(255, 255, 255)))
print(len(Q), 'cambios a la vista')
while len(F) % 3: F.append(np.zeros_like(F[0]))
if F: cv2.imwrite(out, np.vstack([np.hstack(F[i:i + 3]) for i in range(0, len(F), 3)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
