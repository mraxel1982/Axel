"""vid17.py NIVEL CUBO SALIDA.mp4 t0 t1 [fps W H crf]: video del simulador con el recorrido del robot y la cancion. Parte el tramo en pedazos que se hacen a la vez."""
import sys, os, subprocess
S = os.path.dirname(os.path.abspath(__file__)) + '/'; niv, cubo, sal = map(os.path.abspath, sys.argv[1:4]); t0, t1 = float(sys.argv[4]), float(sys.argv[5]); fps, W, H, crf = [int(v) for v in (sys.argv[6:10] + ['30', '1280', '576', '20'][len(sys.argv[6:10]):])]; n = 4; N = int(round((t1 - t0) * fps)); jug = sal + '.jug'; py = sal + '.py'
R = [l.split() for l in open(cubo)]; R = [[float(v) for v in l[:5]] for l in R]; import bisect; TT = [r[0] for r in R]
with open(jug, 'w') as f:
    for i in range(N):
        t = t0 + i / fps; j = min(len(R) - 1, bisect.bisect_left(TT, t))
        if abs(TT[j] - t) < .02: f.write('%.6f %.2f %.2f %.1f %g\n' % (t, *R[j][1:]))
with open(py, 'w') as f: [f.write('%.4f %.2f\n' % (r[0], r[2])) for r in R]
P = []; Q = []
for k in range(n):
    a, b = N * k // n, N * (k + 1) // n; p = f'{sal}.{k}.mp4'; Q.append(p); g = subprocess.Popen(['./gdsim', '--level', niv, '--t0', '%.6f' % (t0 + a / fps), '--t1', '%.6f' % (t0 + b / fps - 1e-4), '--fps', str(fps), '--w', str(W), '--h', str(H), '--jug', jug, '--py', py, '--estela', cubo], cwd=S + '../gdsim', stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    P.append(subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', str(crf), '-pix_fmt', 'yuv420p', p], stdin=g.stdout))
[p.wait() for p in P]; open(sal + '.txt', 'w').write(''.join(f"file '{q}'\n" for q in Q))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', sal + '.txt', '-ss', str(t0), '-t', str(t1 - t0), '-i', S + '../entrada/cancion.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'apad', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', sal]); [os.remove(q) for q in Q + [jug, py, sal + '.txt']]; print('listo', os.path.getsize(sal) // 1024, 'KB')
