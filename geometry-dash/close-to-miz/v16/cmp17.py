"""cmp17.py A B t0 t1 fps [cubo] : compara dos versiones del nivel cuadro por cuadro. Dice los cuadros con mas diferencia: dB de todo el cuadro y el peor cuadrito de 24 px."""
import subprocess, sys, os, numpy as np
from multiprocessing import Pool
S = os.path.dirname(os.path.abspath(__file__)) + '/../gdsim'; W, H = 960, 432
def corre(q):
    A, B, T, py = q; X = ['--times', ','.join('%.4f' % t for t in T), '--w', str(W), '--h', str(H)] + (['--py', py] if py else [])
    P = [subprocess.Popen(['./gdsim', '--level', os.path.abspath(n)] + X, cwd=S, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) for n in (A, B)]; R = []; n = W * H * 3
    for t in T:
        a, b = [np.frombuffer(p.stdout.read(n), np.uint8).reshape(H, W, 3).astype(np.float32) / 255 for p in P]; e = ((a - b) ** 2).mean(2); m = e.reshape(H // 24, 24, W // 24, 24).mean((1, 3)); j = np.unravel_index(m.argmax(), m.shape); R.append((-10 * np.log10(max(1e-10, e.mean())), float(np.sqrt(m.max())), float(t), int(j[1] * 24 + 12), int(j[0] * 24 + 12)))
    return R
if __name__ == '__main__':
    A, B, t0, t1, fps = sys.argv[1:6]; T = np.arange(float(t0), float(t1), 1 / float(fps)); cubo = sys.argv[6] if len(sys.argv) > 6 else None; py = None
    if cubo: py = os.path.dirname(os.path.abspath(__file__)) + '/sal/cmp%d.py' % os.getpid(); open(py, 'w').write(''.join('%s %s\n' % (l.split()[0], l.split()[2]) for l in open(cubo) if len(l.split()) < 6 or l.split()[5] == '0'))
    K = 4; n = int(np.ceil(len(T) / K)); R = sum(Pool(2).map(corre, [(A, B, T[i:i + n], py) for i in range(0, len(T), n)], 1), []); d = np.array([r[0] for r in R]); print('cuadros', len(R), 'iguales', int((d > 95).sum()), 'media %.1f dB' % np.minimum(d, 99).mean(), 'peor %.1f dB' % d.min(), 'bajo 38:', int((d < 38).sum()))
    for r in sorted(R, key=lambda r: -r[1])[:14]: print('  t %.2f  %.1f dB  cuadrito %.3f en (%d, %d)' % (r[2], r[0], r[1], r[3], r[4]))
