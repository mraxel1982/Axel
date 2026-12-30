"""objs.py NIVEL t [n]: que grupos ponen mas objetos a la vista en un instante."""
import sys, subprocess, re, collections, os
L, t = os.path.abspath(sys.argv[1]), sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 14
import tempfile; S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/gdsim'; D = tempfile.mkdtemp() + '/d'
subprocess.run(['./gdsim', '--level', L, '--times', t, '--w', '1008', '--h', '454', '--stats', '--dump', D, '--out', '/dev/null'], cwd=S, capture_output=True); N = collections.Counter(); A = collections.Counter(); X = {}; tot = 0
for l in open(D + '_0.txt'):
    m = re.match(r'(\d+) (\d+) zl(-?\d+) zo(-?\d+) c\d+ a([\d.]+) .* px\[(-?\d+) (-?\d+) (-?\d+) (-?\d+)\].* g(.*)', l)
    if not m: continue
    i, id_, zl, zo, a, x0, y0, x1, y1, g = m.groups(); x0, y0, x1, y1 = map(int, (x0, y0, x1, y1)); q = '.'.join(g.strip('.').split('.')[:3]); N[q] += 1; tot += 1; A[q] += (x1 - x0) * (y1 - y0) < 12; b = X.get(q, (9e9, 9e9, -9e9, -9e9)); X[q] = (min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1))
os.remove(D + '_0.txt'); print('t', t, 'objetos', tot, 'diminutos (<12 px2)', sum(A.values()))
for q, v in N.most_common(n): print(f'  {q:22} {v:5} objetos, {A[q]:4} diminutos, caja {X[q]}')
