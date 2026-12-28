"""escalan.py nivel t1,t2.. : que grupos se estan escalando en cada instante, cuantos objetos llevan y cuantos se ven (centro dentro de la vista)."""
import sys, os; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [RAIZ + '/v13', RAIZ + '/v11']; A = sys.argv[1:]; sys.argv = ['x']
from core import *
from collections import defaultdict
L = Level(A[0]); by = defaultdict(list); call = defaultdict(list); T = []
for o in L.objs:
    for g in groups(o): by[g].append(o)
def ts(o): return ([L.t(f(o, 2))] if o.get('11') != '1' else []) if o.get('62') != '1' else [t for g in groups(o) for t in call[g]]
for _ in range(8):
    N = defaultdict(set)
    for o in L.objs:
        if o['1'] == '1268': N[int(f(o, 51))].update(round(t + f(o, 63), 4) for t in ts(o))
    if all(len(N[g]) == len(call[g]) for g in N): break
    call = defaultdict(list, {g: sorted(v) for g, v in N.items()})
S = [(t, f(o, 10), int(f(o, 51)), f(o, 150) if '150' in o else 1, f(o, 151) if '151' in o else 1) for o in L.objs if o['1'] == '2067' for t in ts(o)]
for t in map(float, A[1].split(',')):
    act = defaultdict(list); 
    for a, d, g, x, y in S:
        if a <= t < a + d: act[g].append((round(a, 3), round(d, 3), x, y))
    R = sorted(((sum(o['1'] not in TRIG for o in by[g]), g, v) for g, v in act.items()), reverse=True); tot = sum(n for n, *_ in R); print('== %.2f s: %d grupos, %d objetos (con repetidos)' % (t, len(R), tot))
    for n, g, v in R[:int(A[2]) if len(A) > 2 else 14]: print('  grupo %5d  %5d objetos  %s' % (g, n, v[:2]))
