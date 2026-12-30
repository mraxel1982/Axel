"""Ultimo paso: quita lo que nunca se ve, junta centros ocultos y reune los pulsos repetidos en grupos con spawn.
uso: finish.py v9.txt vis2.txt v9f.txt"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
from collections import Counter, defaultdict
SRC, VIS, OUT = sys.argv[1:4]
hd, ob = gmd.parse_objs(open(SRC).read()); N0 = len(ob)
SC = (1600 / 960) ** 2; V = {}
for l in open(VIS):
    i, id_, b, s, n, a, z = l.split(); V[int(i)] = (float(b), float(s) * SC, int(n), float(a), float(z))
L = Level(); TM = L.tm
DEC = {'211', '693', '3621', '3637', '1764', '1835', '1836', '1888', '1886', '1887', '1011', '3623', '503', '504', '1012'}
GT = {'901', '1346', '2067', '1007', '1049', '1347'}
gi = lambda o, k: int(f(o, k))
def refs(it):
    R = set()
    for o in it:
        for k in ('71', '395', '203', '204', '205', '206'):
            if k in o: R.add(gi(o, k))
    return R
# grupos que solo se mueven cuando el jugador TOCA algo (monedas): el simulador no los ve, asi que no se tocan
byg = defaultdict(list)
for i, o in enumerate(ob):
    for g in groups(o): byg[g].append(i)
prot, todo = set(), [gi(o, 51) for o in ob if o.get('11') == '1']
while todo:
    g = todo.pop()
    if g in prot: continue
    prot.add(g)
    for i in byg[g]:
        o = ob[i]
        if i not in V and '51' in o and o.get('52') != '0' and o['1'] != '1006': todo.append(gi(o, 51))
R = refs(ob); dead = set(); why = Counter()
for i, (b, s, n, a, z) in V.items():
    o = ob[i]; gs = set(groups(o))
    if o['1'] == '211' and o.get('135') == '1' and not gs & R: dead.add(i); why['centro v8 sin uso'] += 1; continue
    if o['1'] not in DEC or gs & R or gs & prot or o.get('135') == '1': continue
    nw = gi(o, 21) >= 276; r = None
    if b < .012: r = 'nunca visible'
    elif b < .04 and s < 25: r = 'casi transparente'
    elif not nw and s < 12: r = 'mota v8'
    elif nw and (s < 3 or (s < 6 and b < .2)): r = 'mota nueva'
    if r: dead.add(i); why[r] += 1
# muchas motas juntas forman una figura (bolas, caras de un modelo): esas se quedan
cell = defaultdict(list); MOTA = {}
for i in dead:
    b, s, n, a, z = V.get(i, (0, 0, 0, 0, 0))
    if b >= .04: MOTA[i] = (f(ob[i], 2), f(ob[i], 3), ob[i].get('57')); cell[(MOTA[i][2], int(MOTA[i][0] // 6), int(MOTA[i][1] // 6))].append(i)
back = set()
for i, (x, y, g) in MOTA.items():
    cx, cy = int(x // 6), int(y // 6); q = [j for dx in (-1, 0, 1) for dy in (-1, 0, 1) for j in cell[(g, cx + dx, cy + dy)] if math.hypot(MOTA[j][0] - x, MOTA[j][1] - y) < 5]
    if sum(V[j][1] for j in q) > 24: back.add(i)
dead -= back; why['motas que forman figura (vuelven)'] = len(back)
# --- disparadores que ya no hacen nada (se repite hasta que no quede ninguno)
t_of = {i: TM.t(f(o, 2)) for i, o in enumerate(ob) if i not in V}
def dur(o): return max(f(o, 10), f(o, 45) + f(o, 46) + f(o, 47))
while True:
    n0 = len(dead); live = [i for i in range(N0) if i not in dead]
    M = defaultdict(list); ch = defaultdict(list); use = defaultdict(float); INF = 1e9
    for i in live:
        o = ob[i]
        for g in groups(o): M[g].append(i)
        if i in V:
            for k in ('21', '22'):
                if k in o: ch[gi(o, k)].append(i)
        elif o['1'] == '2903':
            for k in ('203', '204', '205', '206'): use[gi(o, k)] = INF
            for k in ('21', '22'): ch[gi(o, k)].append(None)
        elif '395' in o: use[gi(o, '395')] = INF
        elif '71' in o:
            g = gi(o, 71); use[g] = max(use[g], (t_of[i] + dur(o) + .1) if o.get('62') != '1' else INF)
    def span(i):
        """primer y ultimo instante en que importa el objeto i"""
        if i is None: return 0, INF
        o = ob[i]
        if i not in V or o['1'] not in DEC: return 0, INF
        b, s, n, a, z = V[i]; lo, hi = (a, z) if a >= 0 else (INF, -1)
        for g in groups(o):
            if use.get(g): lo, hi = 0, max(hi, use[g])
        if set(groups(o)) & prot: lo, hi = 0, INF
        return lo, hi
    G = {}
    def gspan(g):
        if g not in G:
            q = [span(i) for i in M.get(g, [])]; G[g] = (min(x[0] for x in q), max(x[1] for x in q)) if q else (INF, -1)
        return G[g]
    C = {}
    def cspan(c):
        if c not in C:
            q = [span(i) for i in ch.get(c, [])]; C[c] = (min(x[0] for x in q), max(x[1] for x in q)) if q else (INF, -1)
        return C[c]
    copied = {gi(ob[i], 50) for i in live if '50' in ob[i]}
    for i in live:
        o = ob[i]
        if i in V or o['1'] not in GT | {'1006', '1268'}: continue
        t = t_of[i]; sp = o.get('62') == '1'; tg = gi(o, 51)
        if o['1'] == '1006' and o.get('52') != '1':
            lo, hi = cspan(tg)
            if tg in (21, 22) or tg in copied: continue
            if hi < 0 or (not sp and (t > hi + .05 or t + dur(o) < lo - .05)): dead.add(i); why['pulso inutil'] += 1
            continue
        lo, hi = gspan(tg)
        if hi < 0: dead.add(i); why['disparador sin nada'] += 1; continue
        if o['1'] == '1268' or sp: continue
        off = (o['1'] == '1049' and o.get('56') != '1') or (o['1'] == '1007' and f(o, 35) < .02)
        if t > hi + .05 and not off: dead.add(i); why['disparador tarde'] += 1
        elif o['1'] == '1006' and t + dur(o) < lo - .05: dead.add(i); why['pulso inutil'] += 1
    # centros que ya nadie usa
    R2 = refs(ob[i] for i in live if i not in dead)
    for i in live:
        if i in dead or i not in V: continue
        o = ob[i]; gs = set(groups(o))
        if o['1'] in DEC and V[i][0] < .012 and gs & R and not gs & R2 and not gs & prot: dead.add(i); why['centro sin uso'] += 1
    if len(dead) == n0: break
# --- centros ocultos en el mismo punto y con los mismos movimientos: uno solo con varios grupos
R2 = refs(ob[i] for i in range(N0) if i not in dead); tgt = {gi(ob[i], 51) for i in range(N0) if i not in dead and ob[i]['1'] in GT and i not in V}
cnt = Counter(g for i in range(N0) if i not in dead for g in groups(ob[i])); K = defaultdict(list)
for i in V:
    if i in dead: continue
    o = ob[i]; gs = groups(o); own = [g for g in gs if g in R2 and g not in tgt and cnt[g] == 1]
    if not own: continue
    K[(num(f(o, 2)), num(f(o, 3)), tuple(sorted(set(gs) - set(own))))].append((V[i][0] < .012 and o['1'] in DEC, i, own))
for k, v in K.items():
    v.sort(key=lambda q: q[0])                            # primero uno visible, si lo hay
    base = v[0]; bg = groups(ob[base[1]])
    for hid, i, own in v[1:]:
        if not hid or len(bg) + len(own) > 10: continue
        bg += own; dead.add(i); why['centro repetido'] += 1
    if len(bg) != len(groups(ob[base[1]])): ob[base[1]]['57'] = '.'.join(map(str, bg))
ob = [o for i, o in enumerate(ob) if i not in dead]; print('quitados', dict(why)); print('quedan', len(ob))
# --- lo que siempre suena junto (mismos tiempos) -> un grupo y un spawn por golpe; se repite para juntar tambien los spawn
SK = ('2', '3', '155', '20', '36'); sig = lambda o: tuple(sorted((k, v) for k, v in o.items() if k not in SK))
MAC = {'1006', '1007', '2067', '901', '1346', '1049', '1913', '1268'}
top = max([max(groups(o) or [0]) for o in ob] + [gi(o, 51) for o in ob if '51' in o and o['1'] != '1006']) + 1
def join(ob, top):
    P = defaultdict(int); own = {}; xs = {}
    for i, o in enumerate(ob):
        if o['1'] in MAC and '57' not in o and o.get('11') != '1' and o.get('62') != '1' and '63' not in o and TM.t(f(o, 2)) > .5:
            x = xs.setdefault(round(f(o, 2)), len(xs)); g = sig(o); P[g] |= 1 << x; own.setdefault((g, x), []).append(i)
    X = [k for k, v in sorted(xs.items(), key=lambda q: q[1])]; P = {g: m for g, m in P.items() if m.bit_count() > 2}; add, kill, nm = [], set(), 0
    def grow(seed):
        S, m, best = [seed], P[seed], (0, None, 0); cand = [(g, q) for g, q in P.items() if g != seed and (q & P[seed]).bit_count() > 2]
        while cand:
            k, g = max(((q & m).bit_count(), n) for n, (_, q) in enumerate(cand))
            if k < 3: break
            S.append(cand[g][0]); m &= cand[g][1]; cand.pop(g); v = len(S) * k - len(S) - k
            if v > best[0]: best = (v, list(S), m)
        return best
    while P:
        b = max((grow(g) for g in sorted(P, key=lambda g: -P[g].bit_count())[:60]), key=lambda q: q[0])
        if b[0] < 3: break
        v, S, m = b; T = [n for n in range(len(X)) if m >> n & 1]; g = top; top += 1; nm += 1; x0 = X[T[0]]
        for n, q in enumerate(S):
            o = dict(q); o['2'], o['3'] = num(x0 + 2 * n), num(2400 + 6 * (n % 40)); o.update({'155': '1', '36': '1', '20': '3', '57': str(g), '62': '1', '87': '1'}); add.append(o)
            for x in T: kill.update(own[(q, x)])
            P[q] &= ~m
            if P[q].bit_count() < 3: del P[q]
        for x in T: add.append({'1': '1268', '2': num(min(f(ob[own[(q, x)][0]], 2) for q in S)), '3': '2388', '51': str(g), '155': '1', '36': '1', '20': '3'})
    print('grupos', nm, 'ahorro', len(kill) - len(add)); return [o for i, o in enumerate(ob) if i not in kill] + add, top
for _ in range(2): ob, top = join(ob, top)
print('total', len(ob), 'ultimo grupo', top)
assert top < 10000, top
open(OUT, 'w').write(';'.join([hd] + [','.join(f'{k},{v}' for k, v in o.items()) for o in ob]) + ';')
