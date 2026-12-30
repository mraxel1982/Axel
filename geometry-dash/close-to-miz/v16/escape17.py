"""escape17.py NIVEL t0:t1:y0 ... : busca caminos por donde el cubo sobrevive fuera de la pantalla (huecos del recorrido).
Explora todo lo alcanzable guardando los estados mas bajos, los mas altos y otros al azar; avisa donde alguno pasa mas de .25 s fuera de la vista."""
import os
from ruta17 import *
import inspect, subprocess, random, fis17, re
VIS = os.path.dirname(os.path.abspath(__file__)) + '/../gdsim/gdsim_visg'
def camara(niv, t0, t1, paso=.05):
    ts = np.arange(t0, t1, paso); o = subprocess.run([VIS, '--level', os.path.abspath(niv), '--times', ','.join('%.3f' % t for t in ts), '--cam', '--out', '/dev/null'], capture_output=True, text=True, cwd=os.path.dirname(VIS)).stdout
    R = [(float(m[1]), float(m[2]), float(m[3]), float(m[4])) for m in re.finditer(r'^([\d.]+) px \S+ cx (\S+) cy (\S+) z (\S+)', o, re.M)]; return np.array(R)
src = inspect.getsource(fis17.camino).replace('def camino', 'def alcance').replace("E = sorted(N.values(), key=lambda q: q[5])[:ancho]", "E = GANCHO(t, x, list(N.values()), HM[-1])")
if __name__ == '__main__':
    import nivel17
    niv = sys.argv[1]; L, M, LU = nivel17.arma(os.path.dirname(os.path.abspath(__file__)) + '/sal/esc%d.txt' % os.getpid()); R = random.Random(3)
    def GANCHO(t, x, V, mo):
        global C, F; cy = np.interp(t, C[:, 0], C[:, 2]); z = np.interp(t, C[:, 0], C[:, 3]); h = 160 / z + 45; V.sort(key=lambda q: q[0])
        for q in (V[0], V[-1]):
            d = q[0] - cy
            if abs(d) > h: F.setdefault('abajo' if d < 0 else 'arriba', []).append((t, x, q[0], cy, mo[0]))
        return V if len(V) <= 900 else V[:300] + V[-300:] + R.sample(V[300:-300], 300)
    ns = dict(vars(fis17)); ns['GANCHO'] = GANCHO; exec(src, ns)
    for tr in sys.argv[2:]:
        t0, t1, y = [float(v) for v in tr.split(':')[:3]]; mo = (tr.split(':')[3:] + ['cubo'])[0]; F = {}; C = camara(niv, t0, t1 + .1); r = ns['alcance'](M, L, t0, t1, y, modo=mo, suelo=mo == 'cubo'); print(tr, 'vivo', r['vivo'], '' if r['vivo'] else r['t'], 'camara', C[0, 2], C[-1, 2])
        for k, v in F.items():
            a = v[0]; p = a
            for q in v[1:] + [(1e9, 0, 0, 0, '')]:
                if q[0] - p[0] > .03:
                    if p[0] - a[0] > .25: print('  FUERA %s de %.2f a %.2f  x %.0f..%.0f  y %.0f..%.0f  camara %.0f %s' % (k, a[0], p[0], a[1], p[1], a[2], p[2], a[3], a[4]))
                    a = q
                p = q
