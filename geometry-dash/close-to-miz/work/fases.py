"""El mismo nivel con el jugador adelantado una fraccion de paso (como puede tocarle a cada quien en el juego): si algo cambia de sitio, un trigger depende de la suerte.
   fases.py NIVEL t0 t1 paso [fases]   -> instantes donde alguna fase no se parece a la primera ni 3 pasos antes ni 3 despues"""
import subprocess, sys, os, atexit, shutil, tempfile, numpy as np, time
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/gdsim'; D = tempfile.mkdtemp(); atexit.register(shutil.rmtree, D, True); W, H = 240, 108; K = (-4, -2, -1, 0, 1, 2, 4)
lvl, t0, t1, dt = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); FA = sys.argv[5].split(',') if len(sys.argv) > 5 else ['0', '.35', '.7', '1.05']
ts = np.arange(t0, t1, dt); T = time.time()
def corre(i, f, tt): return subprocess.Popen([S + '/gdsim', '--level', lvl, '--shapes', S + '/shapes.txt', '--times', ','.join('%.4f' % t for t in tt), '--w', str(W), '--h', str(H), '--fase', f, '--quieto'], stdout=open(D + f'/fase{i}.raw', 'wb'), stderr=subprocess.DEVNULL)
base = [t + k / 240 for t in ts for k in K]; P = [corre(0, FA[0], base)] + [corre(i, f, ts) for i, f in enumerate(FA) if i]; [p.wait() for p in P]
def suave(a): return a[:, :H // 12 * 12, :W // 12 * 12].reshape(len(a), H // 12, 12, W // 12, 12, 3).mean((2, 4))
lee = lambda i: suave(np.fromfile(D + f'/fase{i}.raw', np.uint8).reshape(-1, H, W, 3).astype(np.int16))
A = lee(0).reshape(len(ts), len(K), H // 12, W // 12, 3); mal = []
B = [lee(i) for i in range(1, len(FA))]
for i, t in enumerate(ts):
    d = [min(np.abs(b[i] - A[i, k]).max() for k in range(len(K))) for b in B]
    if max(d) > 12: mal.append((round(float(t), 2), [round(float(x)) for x in d]))
print(f'{len(ts)} instantes x {len(FA)} fases en {time.time() - T:.0f} s; distintos: {len(mal)}')
for m in mal[:int(sys.argv[6]) if len(sys.argv) > 6 else 60]: print(*m)
