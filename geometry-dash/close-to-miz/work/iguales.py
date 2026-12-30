"""iguales.py A B t0 t1 [fps] : compara cuadro por cuadro a 960x432 y dice los que mas cambian (porcentaje de puntos que cambian mas de 24 y mas de 60, y cambio medio).
Sin la sacudida de la camara: usa numeros al azar y cada nivel tira los suyos, asi que con ella dos niveles iguales salen distintos."""
import sys, os, subprocess, numpy as np; from concurrent.futures import ThreadPoolExecutor
A, B = map(os.path.abspath, sys.argv[1:3]); t0, t1 = map(float, sys.argv[3:5]); F = float(sys.argv[5]) if len(sys.argv) > 5 else 10; W, H = 960, 432; D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/gdsim'
n = max(1, round((t1 - t0) / 1.6)); E = np.linspace(t0, t1, n + 1)
def s(L, a, b): return np.frombuffer(subprocess.run(['./gdsim', '--level', L, '--t0', '%.4f' % a, '--t1', '%.4f' % b, '--fps', str(F), '--w', str(W), '--h', str(H), '--quieto'], cwd=D, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout, np.uint8).reshape(-1, H, W, 3)
def q(p):
    a, b = p; x, y = s(A, a, b), s(B, a, b); R = []
    for i in range(min(len(x), len(y))): d = np.abs(x[i].astype(np.int16) - y[i].astype(np.int16)).max(2); R.append((a + i / F, (d > 24).mean() * 100, (d > 60).mean() * 100, d.mean()))
    return R
with ThreadPoolExecutor(2) as ex: R = [r for z in ex.map(q, zip(E[:-1], E[1:])) for r in z]
R.sort(key=lambda r: -r[1]); print('cuadros', len(R), '| cambio medio %.3f' % np.mean([r[3] for r in R]), '| mayor de 24: medio %.3f%% peor %.3f%%' % (np.mean([r[1] for r in R]), R[0][1])); [print('  %.3f s  >24 %.3f%%  >60 %.3f%%  medio %.2f' % r) for r in R[:6]]
