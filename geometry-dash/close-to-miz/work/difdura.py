"""difdura.py nivelA nivelB [t0 t1]: diferencias que DURAN. Mira 12 cuadros por segundo; de cada pulso se queda con el cuadro que menos cambia: si ni ese casa, algo quedo mal (no es un corrimiento de milesimas)."""
import sys, subprocess, numpy as np, os
from concurrent.futures import ThreadPoolExecutor
A, B = map(os.path.abspath, sys.argv[1:3]); t0, t1 = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0., 152.2); F = 12.6; W, H = 320, 144; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gdsim'); n = 8; E = np.linspace(t0, t1, n + 1)
def q(p):
    a, b = p; S = [subprocess.Popen(['./gdsim', '--level', L, '--t0', '%.4f' % a, '--t1', '%.4f' % b, '--fps', str(F), '--w', str(W), '--h', str(H)], cwd=D, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) for L in (A, B)]
    with ThreadPoolExecutor(2) as x: r = list(x.map(lambda s: np.frombuffer(s.communicate()[0], np.uint8).reshape(-1, H, W, 3).astype(np.int16), S))
    m = min(map(len, r)); d = np.abs(r[0][:m] - r[1][:m]).max(3); return [(a + i / F, float((d[i] > 24).mean() * 100)) for i in range(m)]
with ThreadPoolExecutor(2) as ex: R = [z for r in ex.map(q, zip(E[:-1], E[1:])) for z in r]
P = {}
for t, v in R: P.setdefault(int((t - .013) / .47619), []).append((v, t))
print('cuadros', len(R), 'con cambio >.05%:', sum(v > .05 for _, v in R), '| pulsos', len(P)); M = [(min(v), max(v), k) for k, v in P.items() if len(v) > 2 and min(v)[0] > .05]
for lo, hi, k in M: print('pulso %d (%.2f s) minimo %.2f%% en %.3f  maximo %.2f%%' % (k, .013 + k * .47619, lo[0], lo[1], hi[0]))
print('pulsos con diferencia que dura:', len(M))
