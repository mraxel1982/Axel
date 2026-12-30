"""corta.py nivel vis_prefijo n salida: deja de un nivel terminado solo la calle y la cinematica (83.76-107.42 s) y todo de lo que dependen."""
import sys, json, os; sys.path.insert(0, os.environ.get('CORE', os.path.dirname(os.path.abspath(__file__)) + '/../../v15'))
from core import *
from collections import Counter, defaultdict
NIV, VIS, N, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; L = Level(NIV); ob = L.objs; gi = lambda o, k: int(f(o, k)); A, B = 83.76, 107.42; xa, xb = L.x(A), L.x(B)
tr = lambda o: o['1'] in TRIG or (o['1'].isdigit() and 2904 <= int(o['1']) <= 2925)
vis = {int(q[0]) for k in range(N) for l in open(f'{VIS}.{k}') for q in [l.split()] if int(q[4]) > 0}
K = {i for i, o in enumerate(ob) if not tr(o) and (o['1'] in ('200', '201', '202', '203', '1334') or i in vis or (o.get('121') != '1' and xa - 40 < f(o, 2) < xb + 40))}
TG = ('901', '1346', '2067', '1007', '1049', '1347', '3662', '1006'); esp = lambda o: o.get('62') == '1' or o.get('11') == '1'
por = defaultdict(list); de = defaultdict(list)                                 # grupo -> triggers que se llaman con el / objetos que lo llevan
for i, o in enumerate(ob):
    for g in groups(o): (por if tr(o) and esp(o) else de)[g].append(i)
R = lambda o: {gi(o, k) for k in ('71', '395', '203', '204', '205', '206', '401', '402') if k in o}
T = {i for i, o in enumerate(ob) if tr(o) and not esp(o) and xa <= f(o, 2) <= xb}; G = set()
def toca(i, G, C, pila=()):
    """el trigger i hace algo a lo que se queda?"""
    o = ob[i]; t = o['1']
    if t in ('1268', '1049') and False: pass
    if t == '1268': g = gi(o, 51); return g not in pila and any(toca(j, G, C, pila + (g,)) for j in por.get(g, ()))
    if t == '1006' and o.get('52') != '1': return False
    if t in ('1914', '2899'): return True
    if t in TG: return gi(o, 51) in G
    if t == '899': return gi(o, 23) in C
    return False
while True:
    n = len(K), len(T); G = {g for i in K | T for g in groups(ob[i])}; C = {gi(ob[i], k) for i in K for k in ('21', '22') if k in ob[i]} - {0}
    for c in list(C):
        d = L.chan.get(c, {}); 
        if '9' in d: C.add(int(d['9']))
    for i in list(T):
        o = ob[i]
        if o['1'] in ('1268', '1811', '1815', '1616', '1912', '1049'): T.update(j for j in por.get(gi(o, 51), ()))
        for g in R(o): K.update(j for j in de.get(g, ()) if ob[j].get('135') == '1' or len(de[g]) <= 2 and not tr(ob[j]))
    for i, o in enumerate(ob):
        if i not in T and tr(o) and not esp(o) and f(o, 2) < xa and toca(i, G, C): T.add(i)
    if (len(K), len(T)) == n: break
# de los macros que se llaman desde antes, fuera lo que actua sobre cosas que ya no estan; y los de color anteriores: solo el ultimo de cada canal
while True:
    G = {g for i in K | T for g in groups(ob[i])}
    fuera = {i for i in T if ob[i]['1'] in TG and ob[i]['1'] != '1006' and gi(ob[i], 51) not in G} | {i for i in T if ob[i]['1'] == '1006' and ob[i].get('52') == '1' and gi(ob[i], 51) not in G}
    viv = {g for i in T - fuera if esp(ob[i]) for g in groups(ob[i])}; fuera |= {i for i in T if ob[i]['1'] == '1268' and gi(ob[i], 51) not in viv}
    if not fuera: break
    T -= fuera
ult = {}
for i in sorted((i for i in T if ob[i]['1'] == '899' and not esp(ob[i]) and f(ob[i], 2) < xa), key=lambda i: f(ob[i], 2)): ult.setdefault(gi(ob[i], 23), []).append(i)
for c, v in ult.items():
    for i in v[:-1]: T.discard(i)
S = [o for i, o in enumerate(ob) if i in K or i in T]; print('objetos', len(K), 'triggers', len(T), 'grupos', len(G), 'canales', len(C)); print('triggers anteriores', Counter((ob[i]['1'], int(L.t(f(ob[i], 2)) // 10) * 10) for i in T if not esp(ob[i]) and f(ob[i], 2) < xa))
usa = {gi(ob[i], k) for i in K for k in ('21', '22') if k in ob[i]} | {gi(ob[i], 23) for i in T if '23' in ob[i]} | {gi(ob[i], 51) for i in T if ob[i]['1'] == '1006' and ob[i].get('52') != '1'} | {gi(ob[i], 50) for i in T if '50' in ob[i]}
for c in list(usa):
    if '9' in L.chan.get(c, {}): usa.add(int(L.chan[c]['9']))
L.chorder = [c for c in L.chorder if c in usa or c >= 1000]; L.objs = S; L.new = []; L.save_txt(OUT); allg = {g for o in S for g in groups(o)} | {gi(o, k) for o in S if tr(o) for k in ('51', '71', '395') if k in o}
json.dump(dict(canales=sorted(usa), grupos=sorted(allg), cam=L.cam(A)), open(OUT[:-4] + '.json', 'w')); print('cam', L.cam(A), 'peso', os.path.getsize(OUT))
