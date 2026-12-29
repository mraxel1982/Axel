"""toma.py salida.jpg ancho cols t1,t2,... mod.fn [mod.fn ...] : dibuja solo esas tomas de la cinematica, con la camara real del nivel. ZONA="(x0,y0,x1,y1)" recorta; GUARDA=ruta guarda el nivel."""
import sys, importlib, time, os
from concurrent.futures import ThreadPoolExecutor
from cine import *
from vista import pinta, SIM, TMP
import numpy as np
from PIL import Image, ImageDraw
def nivel(fns, bandas=True):
    L = Level(); K = {'21', '22'}; P = {'200', '201', '202', '203', '1334'}; cam = {'1913', '1914', '1916', '2015', '2062'}
    L.objs = [o for o in L.objs if o['1'] in P or o['1'] in cam or (o['1'] in ('901', '1347') and o.get('51') in K) or (o['1'] not in TRIG and '21' in o.get('57', '').split('.'))]; sh = Show(L); import previa
    previa.camara(sh); sh.zooms = []; zona(sh); sh.T.at(2015, B0, k68=0, k10=0)
    for q in fns:
        m, f_ = q.split('.'); n0 = len(L.new); t = time.time(); getattr(importlib.import_module(m), f_)(sh); A = L.new[n0:]; print(f'{q:28} objetos {sum(o["1"] not in TRIG for o in A):5} triggers {sum(o["1"] in TRIG for o in A):4} seg {time.time() - t:.1f}')
    if bandas: import cinema; sh.rec.setdefault('derrape', 107.0); cinema.bandas(sh)
    return L, sh
def cuadros(p, ts, w, sim='gdsim'):
    """los cuadros pedidos, cuatro procesos a la vez."""
    import subprocess; h = int(w * .45)
    def run(q): e = subprocess.run([SIM + '/' + sim, '--level', p, '--times', ','.join('%.4f' % t for t in q), '--w', str(w), '--h', str(h)], cwd=SIM, capture_output=True); F = np.frombuffer(e.stdout, np.uint8); assert F.size == len(q) * h * w * 3, e.stderr.decode()[-500:]; return F.reshape(len(q), h, w, 3)
    P = [ts[i::4] for i in range(4) if ts[i::4]]
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(run, P))
    D = {t: R[i][j] for i, q in enumerate(P) for j, t in enumerate(q)}; return [D[t] for t in ts]
def hoja(F, ts, cols, out, zona=None):
    if zona: h, w = F[0].shape[:2]; a, b, c, d = zona; F = [f_[int(b * h):int(d * h), int(a * w):int(c * w)] for f_ in F]
    h, w = F[0].shape[:2]; rows = -(-len(F) // cols); im = Image.new('RGB', (w * cols, h * rows)); dr = ImageDraw.Draw(im)
    for i, f_ in enumerate(F): im.paste(Image.fromarray(f_), ((i % cols) * w, (i // cols) * h)); dr.text(((i % cols) * w + 4, (i // cols) * h + 3), '%.3f' % ts[i], fill=(255, 255, 0))
    im.save(out, quality=93); print(out, im.size)
if __name__ == '__main__':
    t = time.time(); L, sh = nivel(sys.argv[5:]); L.prune(); p = os.path.abspath(os.environ.get('GUARDA', TMP + '/_toma.txt')); L.save_txt(p); print('canales', L._ch, 'grupos', L._gr, 'objetos', sum(o['1'] not in TRIG for o in L.new)); ts = [float(eval(x.replace('b', 'tq_('))) if 'b' in x else float(x) for x in sys.argv[4].split(',')]; hoja(cuadros(p, ts, int(sys.argv[2])), ts, int(sys.argv[3]), sys.argv[1], eval(os.environ.get('ZONA', 'None'))); print('seg %.1f' % (time.time() - t))
