"""video11.py nivel salida.mp4 cancion.mp3 t0 t1 fps ancho alto [crf] [recorrido.txt] : trozo del nivel dibujado por el simulador, con la cancion de verdad y, si se da el recorrido (work/cubo.py), con el cubo."""
import subprocess, sys, os, shutil
from concurrent.futures import ThreadPoolExecutor
LV, OUT, MUS = map(os.path.abspath, sys.argv[1:4]); T0, T1 = map(float, sys.argv[4:6]); FPS, W, H = map(int, sys.argv[6:9]); CRF = sys.argv[9] if len(sys.argv) > 9 else '22'; JUG = ['--jug', os.path.abspath(sys.argv[10])] if len(sys.argv) > 10 else []
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/gdsim'; D = OUT + '.partes'; os.makedirs(D, exist_ok=True); A, B = int(round(T0 * FPS)), int(round(T1 * FPS)); K = max(4, (B - A) // 150)
def seg(i):
    a, b = A + i * (B - A) // K, A + (i + 1) * (B - A) // K; p = f'{D}/p{i:03d}.mp4'; ts = ','.join('%.6f' % (j / FPS + .001) for j in range(a, b))
    s = subprocess.Popen(['./gdsim', '--level', LV, '--times', ts, '--w', str(W), '--h', str(H), *JUG], cwd=G, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', CRF, '-pix_fmt', 'yuv420p', '-threads', '1', p], stdin=s.stdout, check=True); s.stdout.close(); s.wait(); return p
with ThreadPoolExecutor(3) as ex: P = list(ex.map(seg, range(K)))
open(D + '/l.txt', 'w').write(''.join(f"file '{p}'\n" for p in P))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', D + '/l.txt', '-ss', str(A / FPS), '-t', str((B - A) / FPS), '-i', MUS, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', OUT], check=True)
shutil.rmtree(D); print('listo', round(os.path.getsize(OUT) / 1e6, 1), 'MB', B - A, 'cuadros')
