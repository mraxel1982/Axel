"""juega17.py NIVEL SEG.json SALIDA.cubo : juega el archivo final de verdad: saca del texto del nivel los bloques, lo que mata, orbes, trampolines, portales y teletransportes (no del generador) y busca un camino vivo de principio a fin; despues toca cada moneda."""
import sys, json, math, os
from ruta17 import *
class Tiempo:
    def __init__(s, seg): s.seg = seg
    def x(s, t): a = [q for q in s.seg if q[1] <= t + 1e-9][-1] if t > 0 else s.seg[0]; return a[0] + (t - a[1]) * a[2]
    def t(s, x): a = [q for q in s.seg if q[0] <= x + 1e-9][-1] if x > 0 else s.seg[0]; return a[1] + (x - a[0]) / a[2]
def mundo(niv):
    M = Mundo(); raro = []
    for l in open(niv).read().split(';')[1:]:
        if not l: continue
        q = l.split(','); d = dict(zip(q[::2], q[1::2])); i = d['1']
        if d.get('121') == '1' or i not in ('1', '8', '36', '141', '1333', '35', '140', '1332', '12', '13', '660', '10', '11', '747', '1329'): continue
        x, y = float(d['2']), float(d['3']); a, b = [abs(float(d.get(k, d.get('32', 1)))) for k in ('128', '129')]; r = float(d.get('6', 0)) % 180
        if i in ('1', '8') and d.get('57'): raro.append((i, x, y, d['57']))
        if abs(r - 90) < 1: a, b = b, a
        elif i in ('1', '8') and min(r, 180 - r) > .5: raro.append(('girado', i, x, y, r))
        if i == '1': M.S.append((x - 15 * a, x + 15 * a, y - 15 * b, y + 15 * b))
        elif i == '8': M.M.append((x - 3 * a, x + 3 * a, y - 6 * b, y + 6 * b))
        elif i in ('36', '141', '1333'): M.O.append((x, y, i, 1))
        elif i in ('35', '140', '1332'): M.P.append((x, y, i, 1))
        elif i in ('12', '13', '660'): M.C.append((x, {'12': 'cubo', '13': 'nave', '660': 'onda'}[i], None))
        elif i in ('10', '11'): M.C.append((x, None, 1 if i == '10' else -1))
        elif i == '747': M.T.append((x, round(y + float(d.get('54', 100)), 1)))      # la salida se cuenta desde el centro de cada trozo
        else: M.monedas.append((x, y))
    M.T = sorted(set(M.T)); M.C = sorted(set(M.C), key=str); return M, raro
def cubre(q, A):
    """los trozos del archivo llenan el rectangulo del generador, sin huecos."""
    a, b, c, e = q; X = [a + 2 + k * (b - a - 4) / max(1, int((b - a) / 9)) for k in range(max(1, int((b - a) / 9)) + 1)]; Y = [c + 2, (c + e) / 2, e - 2]; d = [p for p in A if p[0] < b and p[1] > a and p[2] < e and p[3] > c]
    return all(any(p[0] <= x <= p[1] and p[2] <= y <= p[3] for p in d) for x in X for y in Y)
if __name__ == '__main__':
    M, raro = mundo(sys.argv[1]); L = Tiempo(json.load(open(sys.argv[2]))['seg']); M.lista(); print('bloques', len(M.S), 'matan', len(M.M), 'orbes', len(M.O), 'trampolines', len(M.P), 'portales', len(M.C), 'teletransportes', len(M.T), 'monedas', M.monedas, '| raros', raro[:6], len(raro))
    import nivel17, io, contextlib
    with contextlib.redirect_stdout(io.StringIO()): _, N, _ = nivel17.arma(os.path.dirname(os.path.abspath(__file__)) + '/sal/jg%d.txt' % os.getpid())
    for n in 'SM':
        A, B = [sorted(tuple(round(v, 0) for v in q) for q in getattr(W, n)) for W in (M, N)]; f = [q for q in B if not cubre(q, A)]; print(n, 'del generador que faltan en el archivo', len(f), f[:6])
    M.oculto = N.oculto; ruta(M, L, [(0, 91.4)], sys.argv[3] + '1'); ruta(M, L, [(106.76, 156.3)], sys.argv[3] + '2', y=684.)
