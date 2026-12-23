"""celdas.py nivel... : objetos que el juego cuenta en cada cuadro de 100x100 al terminar de cargar (si uno pasa de 4000 u 8000, el juego te saca al jugar)."""
import sys, collections, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/lib')
import gmd
for p in sys.argv[1:]:
    lv = gmd.load(p)[2] if p.endswith('.gmd') else open(p).read(); h, *o = lv.strip().strip(';').split(';'); C = collections.Counter(); X = collections.Counter(); my = collections.Counter()
    for s in o:
        v = s.split(','); d = dict(zip(v[::2], v[1::2])); x, y = float(d['2']), float(d['3']); a, b = int(max(x, 0) / 100), int(max(y, 0) / 100); C[a, b] += 1; X[a] += 1; my[a] = max(my[a], b)
    us = len(C); n = max(X) + 1; em = sum(my[a] + 1 for a in X) - us
    print(os.path.basename(p), 'objetos', len(o), '| cuadros usados', us, 'vacios', em, 'vacios/usados %.2f' % (em / us)); print('   por cuadro 100x100:', [((a * 100, b * 100), n) for (a, b), n in C.most_common(8)], '| >4000:', sum(v > 4000 for v in C.values()), '>3000:', sum(v > 3000 for v in C.values())); print('   por columna de 100:', [(a * 100, n) for a, n in X.most_common(6)], '| >4000:', sum(v > 4000 for v in X.values()))
