"""video10.py nivel salida.mp4 [fps] [crf] : recorrido completo dibujado por el simulador, con un ritmo de guia hecho aqui (bombo, palma, platillo y punteo; no es la cancion)."""
import subprocess, sys, os, wave, numpy as np
from concurrent.futures import ThreadPoolExecutor
LV, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); FPS = int(sys.argv[3]) if len(sys.argv) > 3 else 30; CRF = sys.argv[4] if len(sys.argv) > 4 else '25'
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = S + '/gdsim'; D = S + '/work/vid'; END = 153.6; N = int(END * FPS); K = 24
def guia(p):
    sr = 44100; n = int(END * sr); y = np.zeros(n + sr); T0, S16 = .013, 60 / 126 / 4; r = np.random.default_rng(1)
    t = np.arange(int(.35 * sr)) / sr; kick = np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t * 11) * .85
    w = r.standard_normal(len(t)); hp = w - np.convolve(w, np.ones(9) / 9, 'same'); hat = hp * np.exp(-t * 75) * .10; clap = (w - np.convolve(w, np.ones(31) / 31, 'same')) * np.exp(-t * 26) * .20
    pl = lambda f, a: a * sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in (1, 2, 3, 4)) * np.exp(-t * 9)
    def put(s, bar, q, a=1.0): i = int((T0 + (bar * 16 + q) * S16) * sr); y[i:i + len(s)] += s * a
    for b in range(80):
        full = 8 <= b < 39 or 56 <= b < 64 or 66 <= b < 72; half = 40 <= b < 48
        if b < 7: [put(pl(293.66, .16), b, q, .35 + .09 * b) for q in (0, 3, 6, 8, 11, 14)]
        if b >= 72 or 48 <= b < 55: [put(pl(293.66, .16), b, q, .8 if b >= 72 else .4) for q in (0, 3, 6, 8, 11, 14)]
        if full: [put(kick, b, q) for q in (0, 4, 8, 12)]; [put(clap, b, q) for q in (4, 12)]; [put(hat, b, q) for q in (2, 6, 10, 14)]; [put(pl(220, .13), b, q) for q in (3, 9)]
        if half: [put(kick, b, q) for q in (0, 8)]; [put(hat, b, q, .7) for q in (4, 12)]
        if b == 39: [put(clap, b, q, .3 + q / 22) for q in range(0, 14, 2)]
    y = np.tanh(y[:n] * 1.05) * .8
    with wave.open(p, 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((y * 32767).astype(np.int16).tobytes())
def seg(i):
    a, b = i * N // K, (i + 1) * N // K; p = f'{D}/p{i:02d}.mp4'; ts = ','.join('%.4f' % (j / FPS + .001) for j in range(a, b))
    s = subprocess.Popen(['./gdsim', '--level', LV, '--times', ts, '--w', '1280', '--h', '720'], cwd=G, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1280x720', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', CRF, '-pix_fmt', 'yuv420p', '-threads', '1', p], stdin=s.stdout, check=True); s.stdout.close(); s.wait(); return p
os.makedirs(D, exist_ok=True); guia(D + '/guia.wav')
with ThreadPoolExecutor(4) as ex: P = list(ex.map(seg, range(K)))
open(D + '/l.txt', 'w').write(''.join(f"file '{p}'\n" for p in P))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', D + '/l.txt', '-i', D + '/guia.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '96k', '-shortest', '-movflags', '+faststart', OUT], check=True)
print('listo', round(os.path.getsize(OUT) / 1e6, 1), 'MB')
