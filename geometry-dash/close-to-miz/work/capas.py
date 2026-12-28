"""capas.py NIVEL t [n]: que objetos pintan mas area en un instante (los que cuestan en el celular), agrupados por su primer grupo propio."""
import sys, subprocess, re, collections, os
L, t = os.path.abspath(sys.argv[1]), sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 14
import tempfile; S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/gdsim'; D = tempfile.mkdtemp() + '/d'
subprocess.run(['./gdsim', '--level', L, '--times', t, '--w', '1008', '--h', '454', '--stats', '--dump', D, '--out', '/dev/null'], cwd=S, capture_output=True)
W, H = 1008, 454; C = collections.Counter(); N = collections.Counter(); T = collections.Counter(); tot = 0
for l in open(D + '_0.txt'):
    m = re.match(r'(\d+) (\d+) zl(-?\d+) zo(-?\d+) c\d+ a([\d.]+) .* px\[(-?\d+) (-?\d+) (-?\d+) (-?\d+)\].* g(.*)', l)
    if not m: continue
    i, id_, zl, zo, a, x0, y0, x1, y1, g = m.groups(); x0, y0, x1, y1 = map(int, (x0, y0, x1, y1)); w, h = max(0, min(W, x1) - max(0, x0)), max(0, min(H, y1) - max(0, y0)); ar = w * h / (W * H); k = g.strip('.').split('.'); q = '.'.join(k[:3]) or '-'; C[(zl, q)] += ar; N[(zl, q)] += 1; T[id_] += ar; tot += ar
print('t', t, 'capas (por caja) %.1f' % tot, 'por id', [(k, round(v, 1)) for k, v in T.most_common(6)])
for (zl, q), v in C.most_common(n): print(f'  zl{zl} grupos {q:24} {v:5.2f} pantallas en {N[(zl, q)]} objetos')
