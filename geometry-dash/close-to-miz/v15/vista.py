"""vista.py salida.jpg ancho cols t1,t2,... mod.fn [mod.fn ...] : dibuja solo esas partes de la calle con la camara real del nivel y las saca en una hoja."""
import sys, subprocess, importlib, time, numpy as np
from calle import *
from PIL import Image
SIM, TMP = RAIZ + '/gdsim', RAIZ + '/v15/sal'
def nivel(fns, extra=()):
    L = Level(); K = {'21', '22'}; P = {'200', '201', '202', '203', '1334'}; cam = {'1913', '1914', '1916', '2015', '2062'}
    L.objs = [o for o in L.objs if o['1'] in P or o['1'] in cam or (o['1'] in ('901', '1347') and o.get('51') in K) or (o['1'] not in TRIG and '21' in o.get('57', '').split('.'))]; sh = Show(L); import previa
    try: previa.camara(sh)
    except Exception as e: print('camara', e)
    c = Calle(sh)
    for q in fns: m, f_ = q.split('.'); n0 = len(L.new); t = time.time(); getattr(importlib.import_module(m), f_)(c); A = L.new[n0:]; print(f'{q:28} objetos {sum(o["1"] not in TRIG for o in A):5} triggers {sum(o["1"] in TRIG for o in A):4} seg {time.time() - t:.1f}')
    return L
def pinta(p, ts, w, cols, out, sim='gdsim', zona=None):
    """zona: (x0, y0, x1, y1) en 0-1 para ver un pedazo a la resolucion real del celular."""
    h = int(w * .45); e = subprocess.run([SIM + '/' + sim, '--level', p, '--times', ','.join('%.4f' % t for t in ts), '--w', str(w), '--h', str(h)], cwd=SIM, capture_output=True); F = np.frombuffer(e.stdout, np.uint8)
    if F.size != len(ts) * h * w * 3: print(e.stderr.decode()[-600:]); return
    F = F.reshape(len(ts), h, w, 3)
    if zona: a, b, c, d = zona; F = F[:, int(b * h):int(d * h), int(a * w):int(c * w)]; h, w = F.shape[1:3]
    rows = -(-len(ts) // cols); im = Image.new('RGB', (w * cols, h * rows)); [im.paste(Image.fromarray(F[i]), ((i % cols) * w, (i // cols) * h)) for i in range(len(ts))]; im.save(out, quality=92); print(out, im.size)
if __name__ == '__main__':
    t = time.time(); L = nivel(sys.argv[5:]); L.prune(); p = os.path.abspath(TMP + '/_vista.txt'); L.save_txt(p); print('canales', L._ch, 'grupos', L._gr); pinta(p, [float(x) for x in sys.argv[4].split(',')], int(sys.argv[2]), int(sys.argv[3]), sys.argv[1], zona=eval(os.environ.get('ZONA', 'None'))); print('seg %.1f' % (time.time() - t))
