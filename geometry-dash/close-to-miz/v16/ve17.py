"""ve17.py NIVEL SALIDA.jpg t1,t2,... [ancho alto cols cubo.txt] : cuadros del simulador (con el cubo si se da su recorrido)."""
import subprocess, sys, numpy as np, cv2, os
S = os.path.dirname(os.path.abspath(__file__)) + '/'
def cuadros(niv, T, W=1200, H=540, cubo=None, n=3):
    if cubo:                                                                   # el simulador dibuja la fila de cada instante exacto: se toma la mas cercana
        R = {}
        for l in open(cubo): v = l.split(); R.setdefault(v[5] if len(v) > 5 else '0', []).append([float(q) for q in v[:5]])
        todo_ = os.path.abspath(cubo); cubo = f'{os.path.abspath(niv)}.{os.getpid()}.jug'; h = open(cubo + '.py', 'w'); h.write(''.join('%.4f %.2f\n' % (q[0], q[2]) for q in R['0'])); h.close(); f = open(cubo, 'w')
        for r in R.values():
            r = np.array(r)
            for t in T:
                j = int(np.argmin(abs(r[:, 0] - t)))
                if abs(r[j, 0] - t) < .01: f.write('%.4f %.2f %.2f %.1f %g\n' % (float('%.4f' % t), *r[j, 1:]))
        f.close()
    P = [subprocess.Popen(['./gdsim', '--level', os.path.abspath(niv), '--times', ','.join('%.4f' % t for t in T[i::n]), '--w', str(W), '--h', str(H)] + (['--jug', os.path.abspath(cubo), '--py', os.path.abspath(cubo) + '.py', '--estela', todo_] if cubo else []), cwd=S + '../gdsim', stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) for i in range(n) if T[i::n]]
    F = [None] * len(T)
    for i, p in enumerate(P): F[i::n] = np.frombuffer(p.communicate()[0], np.uint8).reshape(-1, H, W, 3)[..., ::-1]
    if cubo: os.remove(cubo); os.remove(cubo + '.py')
    return F
if __name__ == '__main__':
    a = sys.argv; T = [float(t) for t in a[3].split(',')]; W, H, c = [int(v) for v in (a[4:7] + ['1200', '540', '2'][len(a[4:7]):])]; F = cuadros(a[1], T, W, H, a[7] if len(a) > 7 else None); R = []
    for f, t in zip(F, T): f = f.copy(); cv2.putText(f, '%.2f' % t, (8, 26), 0, .8, (0, 255, 255), 2); R.append(f)
    while len(R) % c: R.append(np.zeros_like(R[0]))
    cv2.imwrite(a[2], np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
