"""poda.py: del recorte quita lo que en realidad es del lugar de antes (se deja de ver antes de 83.91) o del de despues (aparece desde 106.6 y sigue tras 107.45), y las subidas de camara de antes."""
import sys, json; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../../v15', os.path.dirname(os.path.abspath(__file__)) + '/../../v11']
from core import *
from collections import Counter
S = os.path.dirname(os.path.abspath(__file__)) + '/../'; L = Level(S + 'base/corte.txt'); ob = L.objs; J = json.load(open(S + 'base/corte.json'))
def vis(f_): return {int(r[0]): (float(r[5]), float(r[6])) for l in open(f_) for r in [l.split()] if int(r[4]) > 0}
V = {}
for n in range(12):
    for i, (a, b) in vis(S + f'base/v240/c.{n}').items(): p = V.get(i, (a, b)); V[i] = (min(p[0], a), max(p[1], b))
fuera = {i for i, (a, b) in V.items() if b < 83.915 or (a >= 106.60 and '5150' not in ob[i].get('57', '').split('.'))}; tr = lambda o: o['1'] in TRIG or (o['1'].isdigit() and 2904 <= int(o['1']) <= 2925)
P = ('200', '201', '202', '203', '1334'); n0 = len(ob); q = []; c = Counter()
for i, o in enumerate(ob):
    t = L.t(f(o, 2))
    if i in fuera: c['de otro lugar'] += 1; continue
    if not tr(o) and i not in V and o.get('121') == '1' and o.get('135') != '1' and o['1'] not in P: c['nunca se ve'] += 1; continue
    if not tr(o) and o.get('121') != '1' and o['1'] not in P and (t < 83.7 or t > 106.5): c['choque de antes o despues'] += 1; continue
    if o['1'] == '901' and o.get('51') == '21' and f(o, 29) and t < 83.77: c['altura de camara'] += 1; continue
    q.append(o)
L.objs = q
while True:                                                                    # lo que empieza antes de la calle y solo mueve puntos escondidos o nada
    ve = {g for i, o in enumerate(L.objs) if not tr(o) and o.get('135') != '1' for g in groups(o)}; llama = {}
    for o in L.objs:
        if tr(o) and o.get('62') == '1': [llama.setdefault(g, []).append(o) for g in groups(o)]
    ref = {int(f(o, k)) for o in L.objs if tr(o) for k in ('71', '395') if k in o and int(f(o, 51)) in ve}
    util = lambda o: (int(f(o, 51)) in ve or int(f(o, 51)) in ref or int(f(o, 51)) == 21) if o['1'] in ('901', '1346', '2067', '1007', '1347', '3662') or (o['1'] == '1006' and o.get('52') == '1') else None
    mal = set()
    for o in L.objs:
        if not tr(o): continue
        u = util(o)
        if u is False: mal.add(id(o))
        elif o['1'] in ('1268', '1049') and int(f(o, 51)) not in ve and not llama.get(int(f(o, 51))): mal.add(id(o))
    if not mal: break
    c['triggers sin efecto'] += len(mal); L.objs = [o for o in L.objs if id(o) not in mal]
q = L.objs; print(n0, '->', len(q), dict(c), 'triggers sin nada que hacer', L.prune())
usa = {int(f(o, k)) for o in L.objs for k in ('21', '22', '23', '50') if k in o} | {int(f(o, 51)) for o in L.objs if o['1'] == '1006'} | {int(d['9']) for d in L.chan.values() if '9' in d} | set(range(1000, 1015)); L.chorder = [c for c in L.chorder if c in usa]
L.save_txt(S + 'base/base17.txt'); g = {x for o in L.objs for x in groups(o)} | {int(f(o, k)) for o in L.objs if tr(o) for k in ('51', '71', '395') if k in o}; J.update(canales=sorted(c for c in usa if c), grupos=sorted(g)); json.dump(J, open(S + 'base/base17.json', 'w')); print('objetos', len(L.objs), 'triggers', sum(tr(o) for o in L.objs), 'grupos', len(g), 'canales', len(L.chorder))
print([(round(L.t(f(o, 2)), 2), o['1'], o.get('51')) for o in L.objs if tr(o) and o.get('62') != '1' and L.t(f(o, 2)) < 83.7][:40])
