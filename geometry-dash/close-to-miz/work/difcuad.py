"""difcuad.py nivelA nivelB salida.jpg t1,t2,...: cada fila = A, B y donde cambian (rojo)."""
import sys, subprocess, numpy as np, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
A, B, out, ts = sys.argv[1:5]; ts = [float(t) for t in ts.split(',')]; W, H = int(os.environ.get('ANCHO', 960)), 0; H = W * 9 // 20; D = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', os.environ.get(k, 'gdsim')) for k in ('SA', 'SB')]
def q(p):
    k, L, t = p; r = subprocess.run(['./gdsim', '--level', os.path.abspath(L), '--t0', str(t), '--t1', str(t + .009), '--fps', '120', '--w', str(W), '--h', str(H)], cwd=D[k], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    return np.frombuffer(r[:W * H * 3], np.uint8).reshape(H, W, 3)
with ThreadPoolExecutor(4) as ex: R = list(ex.map(q, [(k, L, t) for t in ts for k, L in enumerate((A, B))]))
im = Image.new('RGB', (W * 3, H * len(ts))); d = ImageDraw.Draw(im)
for i, t in enumerate(ts):
    a, b = R[2 * i], R[2 * i + 1]; e = np.abs(a.astype(int) - b).max(2); m = (b * .35).astype(np.uint8); m[e > 24] = (255, 40, 60); ys, xs = np.nonzero(e > 24)
    print(t, 'cambia %.2f%%' % (100 * (e > 24).mean()), 'caja', (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None)
    for k, v in enumerate((a, b, m)): im.paste(Image.fromarray(v), (k * W, i * H))
    d.text((6, i * H + 4), '%.3f' % t, fill=(255, 255, 0))
im.save(out, quality=88)
