"""moneda17.py CUBO t0:t1 [modo] : donde cabe una moneda: libre de bloques, se alcanza sin morir despues y pide salirse del camino normal."""
import os
from ruta17 import *
import inspect, fis17, bisect
src = inspect.getsource(fis17.camino).replace('def camino', 'def forzado').replace("E = sorted(N.values(), key=lambda q: q[5])[:ancho]", "E = FILTRO(x, sorted(N.values(), key=lambda q: q[5]))[:ancho]\n        if not E: return dict(vivo=False, t=t, x=x)")
def alcanza(M, L, cu, x, y, antes=3., despues=2.6, r=21, **k):
    """hay un camino vivo que toca la moneda (x, y)?  cu: recorrido del robot, para arrancar de un estado conocido."""
    t = L.t(x) if hasattr(L, 't') else None; T, R = cu; i = min(range(0, len(R), 8), key=lambda i: abs(R[i][1] - x)); t = R[i][0]; j = bisect.bisect_left(T, t - antes); st = {}
    while j > 0 and not (abs(R[j][2] - R[j - 1][2]) < .01 and abs(R[j][2] - R[j - 3][2]) < .01) and R[j][4] == 1: j -= 1
    def FILTRO(xx, V):
        if xx < x - r and x - r - xx < 2.5: st['a'] = 1
        if abs(xx - x) < .9 or (xx >= x and 'b' not in st): st['b'] = 1; return [q for q in V if abs(q[0] - y) < r]
        return V
    ns = dict(vars(fis17)); ns['FILTRO'] = FILTRO; exec(src, ns); p = R[j]
    q = ns['forzado'](M, L, p[0], t + despues, p[2], modo='cubo' if p[4] == 1 else 'nave' if p[4] == 3 else 'onda', suelo=p[4] == 1, ancho=200, **k); return q['vivo']
def lee(f): R = [tuple(float(v) for v in l.split()) for l in open(f) if l.strip()]; return [r[0] for r in R], R
if __name__ == '__main__':
    import nivel17
    L, M, LU = nivel17.arma(os.path.dirname(os.path.abspath(__file__)) + '/sal/mon%d.txt' % os.getpid()); cu = lee(sys.argv[1]); a, b = [float(v) for v in sys.argv[2].split(':')]; B = []
    for t in np.arange(a, b, .12):
        x, yr = [cu[1][bisect.bisect_left(cu[0], t)][i] for i in (1, 2)]
        for dy in (-90, -70, -52, 52, 70, 90, 110):
            y = yr + dy
            if any(p < x + 26 and q > x - 26 and c < y + 24 and d > y - 24 for p, q, c, d in M.S + M.M) or any(abs(o[0] - x) < 44 and abs(o[1] - y) < 44 for o in M.O + M.P): continue
            if alcanza(M, L, cu, x, y): B.append((round(float(t), 2), round(x), round(y), dy))
    print('\n'.join('t %.2f x %d y %d (camino %+d)' % (q[0], q[1], q[2], -q[3]) for q in B))
