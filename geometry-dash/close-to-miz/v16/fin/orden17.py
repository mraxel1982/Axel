"""tidy.py crudo.txt vis salida.txt : ultimo paso. Quita lo que nunca se ve ni hace nada, une lo que hace lo mismo a la vez y
ordena los triggers en filas por funcion (camara, ritmo, color, mover...), sin encimarse y con su etiqueta en el editor."""
import sys, base64, time, json, os; AQ = os.path.dirname(os.path.abspath(__file__)); V15 = os.environ.get('V15', os.path.dirname(os.path.abspath(__file__)) + '/../..'); sys.path[:0] = [AQ, V15 + '/v15', V15 + '/v11']
import core; from core import *
class Level(core.Level):                                                       # el nivel nuevo trae sus propios portales de velocidad: SALIDA.seg.json dice donde empieza cada tramo
    def __init__(s, path): s.seg_ = json.load(open(SEG)); super().__init__(path); s.seg, s.res = [tuple(q) for q in s.seg_['seg']], s.seg_['res']
    def retime(s): s.moved = []
    def x(s, t):
        for i in range(len(s.seg) - 1, -1, -1):
            x0, t0, v = s.seg[i]; xx = x0 + (t + s.res[i] - t0) * v
            if xx >= x0 - 1e-6 or i == 0: return xx
    def t(s, x):
        for i in range(len(s.seg) - 1, -1, -1):
            x0, t0, v = s.seg[i]
            if x >= x0 or i == 0: return t0 + (x - x0) / v - s.res[i]
from collections import Counter, defaultdict
SRC, VIS, OUT, SEG = sys.argv[1:5]; T0 = time.time(); SIN = os.environ.get('SIN', '')
L = Level(SRC); ob = L.objs; N0 = len(ob); gi = lambda o, k: int(f(o, k)); SC = (1600 / 1008) ** 2
tr = lambda o: o['1'] in TRIG or 2904 <= (int(o['1']) if o['1'].isdigit() else 0) <= 2925
for o in ob: o.pop('_m', None)
n0 = Counter(tr(o) for o in ob); why = Counter()
V = {}
for l in open(VIS): i, id_, b, s, n, a, z = l.split(); V[int(i)] = (float(b), float(s) * SC, int(n), float(a), float(z))
GV = {int(l.split()[0]): float(l.split()[2]) for l in open(VIS + '.grad')}
assert all(ob[i]['1'] == l.split()[1] for i, l in zip(V, open(VIS))), 'la medida es de otro nivel'
DEC = {'211', '693', '3621', '3637', '1764', '1835', '1836', '1888', '1886', '1887', '1011', '3623', '503', '504', '1012'}
DEC_ = DEC | {'1837', '1838', '1009', '3636', '3622', '3639', '3624', '3625', '3629', '1754', '3831', '3832'}
GT = {'901', '1346', '2067', '1007', '1049', '1347'}; INF = 1e9
line = lambda o: tr(o) and o.get('62') != '1' and o.get('11') != '1'
def dur(o): return max(f(o, 10), f(o, 45) + f(o, 46) + f(o, 47))
def sig(o, skip=('2', '3', '155', '20', '36')): return tuple(sorted((k, v) for k, v in o.items() if k not in skip))
def setg(o, g):
    if g: o['57'] = '.'.join(map(str, dict.fromkeys(g)))
    else: o.pop('57', None)
# ---------------------------------------------------------------- 1. degradados: un ID que queda libre lo hereda el siguiente
def gradients(ob):
    on = [o for o in ob if o['1'] == '2903' and o.get('208') != '1']; off = {}
    for o in ob:
        if o['1'] == '2903' and o.get('208') == '1' and '209' in o: off.setdefault(gi(o, 209), o)
    live = [o for o in on if GV.get(gi(o, 209), 0) > 0]; live.sort(key=lambda o: f(o, 2)); iv = [(f(o, 2), f(off[gi(o, 209)], 2) if gi(o, 209) in off else INF, o) for o in live]
    xs = sorted({b for a, b, o in iv if b < INF}); cut0 = [x for x in xs if not any(a < x - .01 and b > x + .01 for a, b, _ in iv)]; bl = defaultdict(list)
    for q in iv: bl[round(q[0])].append(q)
    iv = []
    for x, v in sorted(bl.items()):                               # las caras de una plataforma, repartidas en fila (se encienden todavia fuera de pantalla)
        w = -(-len(v) // 2); ok = 4 <= len(v) <= 6 and L.t(x) > 1 and not any(x - 30 * w - 2 < c < x + 2 for c in cut0) and not 40 <= L.t(x) / BAR < 48.2 and not any(L.t(x - 30 * w) - .05 <= b * BAR <= L.t(x) + .05 for b in (8, 16, 24, 32, 40, 48, 56, 60, 64, 66, 72))
        for n, (a, b, o) in enumerate(v):
            if ok: a -= 30 * (w - 1 - n // 2); o['2'] = num(a)      # en el mismo orden de siempre: decide que cara tapa a cual
            iv.append((a, b, o))
    iv.sort(key=lambda q: q[0]); free = []; top = 0; busy = []    # busy: (fin, id)
    for a, b, o in iv:
        for q in [q for q in busy if q[0] <= a + .01]: busy.remove(q); free.append(q[1])
        if free: free.sort(); k = free.pop(0)
        else: top += 1; k = top
        busy.append((b, k)); o['209'] = str(k)
    xs = sorted({b for a, b, o in iv if b < INF}); cut = []
    for x in xs:                                                  # cuando ya no queda ninguno encendido: un solo "apagar todos"
        if not any(a < x - .01 and b > x + .01 for a, b, _ in iv): cut.append(x)
    keep = {id(o) for o in live}; out = [o for o in ob if o['1'] != '2903' or id(o) in keep]
    for x in cut: o = dict(next(q for q in off.values() if abs(f(q, 2) - x) < .01)); o.update({'2': num(max(0, x - 1.2)), '208': '1', '508': '1', '209': '0'}); out.append(o)
    why['degradados que nunca se ven'] += len(on) - len(live); why['apagados de degradado que sobraban'] += len(off) - len(cut); print('degradados', len(live), 'ids', top, 'apagar todos', len(cut)); return out
# ---------------------------------------------------------------- 2. lo que nunca se ve y los triggers que actuan sobre nada
def refs(it):
    R = set()
    for o in it:
        for k in ('71', '395', '203', '204', '205', '206'):
            if k in o: R.add(gi(o, k))
    return R
GUARDA = set()                                                                 # las piezas de la calle que ya midio asoma.py (se llena mas abajo)
def clean(ob, vis):
    """vis: indice de objeto -> medida (por identidad)"""
    byg = defaultdict(list)
    for o in ob:
        for g in groups(o): byg[g].append(o)
    prot, todo = set(), [gi(o, 51) for o in ob if o.get('11') == '1']            # lo que se mueve al TOCAR algo (monedas) no lo ve el simulador
    while todo:
        g = todo.pop()
        if g in prot: continue
        prot.add(g); todo += [gi(o, 51) for o in byg[g] if tr(o) and '51' in o and o['1'] != '1006']
    R = refs(ob); dead = set()
    for o in ob:
        v = vis.get(id(o))
        if v is None: continue
        b, s, n, a, z = v; gs = set(groups(o))
        if o['1'] not in DEC or gs & R or gs & prot or o.get('135') == '1': continue
        r = 'pieza que nunca se ve' if b < .012 else 'pieza casi transparente' if b < .035 and s < 25 else 'mota' if s < 3 and id(o) not in GUARDA else None
        if r: dead.add(id(o)); why[r] += 1
    while True:
        n1 = len(dead); live = [o for o in ob if id(o) not in dead]; M = defaultdict(list); ch = defaultdict(list); use = defaultdict(float)
        for o in live:
            for g in groups(o): M[g].append(o)
            if not tr(o):
                for k in ('21', '22'):
                    if k in o: ch[gi(o, k)].append(o)
            elif o['1'] == '2903':
                for k in ('203', '204', '205', '206'):
                    if k in o: use[gi(o, k)] = INF
                for k in ('21', '22'):
                    if k in o: ch[gi(o, k)].append(None)
            elif '395' in o: use[gi(o, '395')] = INF
            elif '71' in o: g = gi(o, 71); use[g] = max(use[g], INF if o.get('62') == '1' or o['1'] == '1347' else L.t(f(o, 2)) + dur(o) + .1)
        def span(o):
            if o is None: return 0, INF
            v = vis.get(id(o))
            if v is None or o['1'] not in DEC or set(groups(o)) & prot: return 0, INF
            b, s, n, a, z = v; lo, hi = (a, z) if a >= 0 else (INF, -1)
            if o.get('135') == '1' and o.get('121') != '1' and o['1'] in ('211', '1'): return 0, INF      # caja de choque
            for g in groups(o):
                if use.get(g): lo, hi = 0, max(hi, use[g])
            return lo, hi
        G = {}; C = {}
        def gspan(g):
            if g not in G: q = [span(o) for o in M.get(g, [])]; G[g] = (min(x[0] for x in q), max(x[1] for x in q)) if q else (INF, -1)
            return G[g]
        def cspan(c):
            if c not in C: q = [span(o) for o in ch.get(c, [])]; C[c] = (min(x[0] for x in q), max(x[1] for x in q)) if q else (INF, -1)
            return C[c]
        copied = {gi(o, 50) for o in live if '50' in o} | {int(d['9']) for d in L.chan.values() if '9' in d}
        for o in live:
            if not tr(o) or o['1'] not in GT | {'1006', '1268', '899'} or o.get('11') == '1': continue
            sp = o.get('62') == '1'; t = 0 if sp else L.t(f(o, 2)); tg = gi(o, 51)
            if o['1'] in ('1006', '899') and o.get('52') != '1':
                c = tg if o['1'] == '1006' else gi(o, 23)
                if c in (21, 22) or c in copied or c >= 1000: continue
                lo, hi = cspan(c)
                if hi < 0 or (not sp and (t > hi + .1 or (o['1'] == '1006' and t + dur(o) < lo - .1))): dead.add(id(o)); why['color o brillo sobre nada'] += 1
                continue
            lo, hi = gspan(tg)
            if hi < 0: dead.add(id(o)); why['trigger sobre un grupo vacio'] += 1; continue
            if o['1'] == '1268' or sp: continue
            off = (o['1'] == '1049' and o.get('56') != '1') or (o['1'] == '1007' and f(o, 35) < .02)          # apagar algo que ya salio si importa: la camara puede abrirse y volver a verlo
            if t > hi + .1 and not off: dead.add(id(o)); why['trigger que llega tarde'] += 1
            elif o['1'] == '1006' and t + dur(o) < lo - .1: dead.add(id(o)); why['color o brillo sobre nada'] += 1
        R2 = refs(live[i] for i in range(len(live)) if id(live[i]) not in dead)
        for o in live:
            v = vis.get(id(o))
            if v is None or id(o) in dead: continue
            gs = set(groups(o))
            if o['1'] in DEC and v[0] < .012 and gs & R and not gs & R2 and not gs & prot and (o.get('121') == '1' or o['1'] != '211'): dead.add(id(o)); why['centro sin uso'] += 1
        if len(dead) == n1: break
    return [o for o in ob if id(o) not in dead]
# ---------------------------------------------------------------- 3. grupos con la misma historia: un solo trigger para todos
def merge(ob, top):
    byg = defaultdict(list); T = defaultdict(list); other = set(); used = refs(ob)
    for o in ob:
        for g in groups(o): byg[g].append(o)
        if tr(o) and '51' in o:
            if not line(o): other.add((o['1'], gi(o, 51)))
            if o['1'] != '1006' or o.get('52') == '1': T[gi(o, 51)].append(o)
    dead = set()
    for kind in ('1049', '1007', '901', '1347'):
        H = defaultdict(list)
        for g, v in T.items():
            q = [o for o in v if o['1'] == kind and id(o) not in dead]
            if q and (kind, g) not in other and g > 30: H[tuple(sorted(sig(o, ('3', '155', '20', '36', '51')) for o in q))].append((g, q))
        for s, gs in H.items():
            if len(gs) < 2: continue
            seen = Counter(id(o) for g, _ in gs for o in byg[g]); binary = kind == '1049' or (kind == '1007' and all(f(o, 35) in (0, 1) and f(o, 10) == 0 for o in gs[0][1]))
            if not binary and max(seen.values()) > 1: continue
            if kind == '1347' and any('58' in o or '59' in o for o in gs[0][1]): continue
            U = {id(o): o for g, _ in gs for o in byg[g]}; lone = {g for g, q in gs if len(T[g]) == len(q) and g not in used}     # grupos que solo servian para esto
            if any(len([x for x in groups(o) if x not in lone]) + 1 > 10 for o in U.values()): continue
            c = nuevo()
            for o in U.values(): setg(o, [x for x in groups(o) if x not in lone] + [c]); byg[c].append(o)
            for g in lone: byg[g] = []
            for g, q in gs[1:]: dead.update(id(o) for o in q)
            T[c] = list(gs[0][1])
            for o in gs[0][1]: o['51'] = str(c)
            for g, q in gs: T[g] = [o for o in T[g] if o['1'] != kind]
            why['unidos: ' + {'1049': 'aparecer', '1007': 'transparencia', '901': 'mover', '1347': 'seguir'}[kind]] += (len(gs) - 1) * len(s)
    return [o for o in ob if id(o) not in dead], top
# ---------------------------------------------------------------- 4. lo que siempre suena junto: un bloque y un solo golpe
MAC = {'1006', '1007', '2067', '901', '1346', '1049', '1913', '1268', '899'}
def join(ob, top, mint=.5):
    P = defaultdict(int); own = {}; xs = {}
    for i, o in enumerate(ob):
        if o['1'] in MAC and '57' not in o and line(o) and '63' not in o and L.t(f(o, 2)) > mint and gi(o, 51) not in (21, 22): x = xs.setdefault(round(f(o, 2)), len(xs)); g = sig(o); P[g] |= 1 << x; own.setdefault((g, x), []).append(i)
    X = [k for k, v in sorted(xs.items(), key=lambda q: q[1])]; P = {g: m for g, m in P.items() if m.bit_count() > 1}; add, kill, nm = [], set(), 0
    def grow(seed):
        S, m, best = [seed], P[seed], (0, None, 0); cand = [(g, q) for g, q in P.items() if g != seed and (q & P[seed]).bit_count() > 1]
        while cand:
            k, g = max(((q & m).bit_count(), n) for n, (_, q) in enumerate(cand))
            if k < 2: break
            S.append(cand[g][0]); m &= cand[g][1]; cand.pop(g); v = len(S) * k - len(S) - k
            if v > best[0]: best = (v, list(S), m)
        return best
    while P:
        b = max((grow(g) for g in sorted(P, key=lambda g: -P[g].bit_count())[:60]), key=lambda q: q[0])
        if b[0] < 2: break
        v, S, m = b; Tm = [n for n in range(len(X)) if m >> n & 1]; g = nuevo(); nm += 1
        for q in S:
            o = dict(q); o['2'], o['3'] = num(X[Tm[0]]), '0'; o.update({'155': '1', '36': '1', '20': '4', '57': str(g), '62': '1', '87': '1'}); add.append(o)
            for x in Tm: kill.update(own[(q, x)])
            P[q] &= ~m
            if P[q].bit_count() < 2: del P[q]
        for x in Tm: add.append({'1': '1268', '2': num(min(f(ob[own[(q, x)][0]], 2) for q in S)), '3': '0', '51': str(g), '155': '1', '36': '1', '20': '3'})
    why['juntados en bloques'] += len(kill) - len(add); return [o for i, o in enumerate(ob) if i not in kill] + add, top
TAP = json.load(open(VIS + '.tap')) if os.path.exists(VIS + '.tap') else []; TAPA = defaultdict(list); SIGUE = set()
for k_, (_, _, b_, T_, C_) in enumerate(TAP):
    q_ = [i_ for i_ in C_ if i_ in V and V[i_][4] <= b_ - .016]                              # las que no se vuelven a ver en todo el nivel
    if len(q_) > .55 * len(T_): T_ = q_
    else: SIGUE.add(k_)
    for i_ in T_: TAPA[id(ob[i_])].append(k_)
def tapadas(ob):
    """lo que en una toma no se alcanza a ver (detras del coche, de la cara, de la rueda) se apaga mientras dura esa toma: el juego deja de pintarlo. Un trigger lo apaga y otro lo
    vuelve a prender; el segundo sobra si esas piezas ya no se ven en el resto del nivel."""
    N = Counter(); add = []; G = {}
    for o in ob:
        for k in TAPA.get(id(o), ()):
            if o['1'] in DEC_ and len(groups(o)) < 10:
                if k not in G: G[k] = nuevo()
                setg(o, groups(o) + [G[k]]); N[k] += 1
    for k, g in G.items(): n, a, b = TAP[k][:3]; add += [{'1': '1049', '2': num(L.x(t)), '3': '0', '51': str(g), '155': '1', '36': '1', '20': '3', **({'56': '1'} if on else {})} for t, on in ((a + .02, 0), (b - .06, 1)) if not on or k in SIGUE]
    print('apagadas por toma', len(G), 'grupos', {TAP[k][0]: N[k] for k in sorted(N)}, '| ya no se prenden', [TAP[k][0] for k in sorted(G) if k not in SIGUE]); why['toggles de lo tapado'] -= len(add); return ob + add
def guarda(ob):
    """lo que se apaga al inicio solo para prenderse mas tarde: en vez de dos triggers (quitar y poner) espera arriba, fuera de cuadro, y un solo movimiento lo baja a su sitio. Solo adornos, y solo si nada lo gira ni lo escala desde fuera antes de salir."""
    by = defaultdict(list); call = defaultdict(list); tg = defaultdict(list); C = defaultdict(list); raro = set()
    for o in ob:
        for g in groups(o): by[g].append(o)
    def ts(o): return ([L.t(f(o, 2))] if o.get('11') != '1' else []) if o.get('62') != '1' else [t for g in groups(o) for t in call[g]]
    for _ in range(7):
        N = defaultdict(set)
        for o in ob:
            if o['1'] == '1268': N[gi(o, 51)].update(round(t + f(o, 63), 4) for t in ts(o))
        if all(len(N[g]) == len(call[g]) for g in N): break
        call = defaultdict(list, {g: sorted(v)[:60] for g, v in N.items()})
    for o in ob:
        if not tr(o): continue
        q = ts(o)
        if o['1'] == '1049': tg[gi(o, 51)] += [(t, o.get('56') == '1', o, len(q)) for t in q]
        elif '71' in o or o['1'] in ('1346', '2067'): C[gi(o, 51)] += [(t, gi(o, 71), o['1']) for t in q[:2]]
        if o['1'] in ('901', '1347') and any(k in o for k in ('58', '59', '100', '395', '141', '142')) and '51' in o: raro.add(gi(o, 51))
        if o['1'] == '901' and '71' in o: raro.update((gi(o, 51), gi(o, 71)))
        if o.get('11') == '1' and '51' in o: raro.add(gi(o, 51))
    usa = defaultdict(list)                                       # quien usa cada centro
    for k, v in C.items():
        for t, c, i in v: usa[c].append((t, k))
    n = 0; muertos = set(); nuevos = []; CAMS = [(f(by[gi(o, 71)][0], 2), f(by[gi(o, 71)][0], 3)) for o in ob if o['1'] == '1914' and '71' in o and by[gi(o, 71)] and f(by[gi(o, 71)][0], 3) > 1500]
    def libre_(B, al):                                            # donde espera no puede quedar delante de una camara quieta de la cinematica
        for o in B:
            x, y, r = f(o, 2), f(o, 3) + al, 22 * max(f(o, 128) or 1, f(o, 129) or 1)
            if any(abs(x - X) < 480 + r and abs(y - Y) < 260 + r for X, Y in CAMS): return False
        return True
    for g, v in sorted(tg.items()):
        v.sort(key=lambda q: q[0]); B = by[g]
        if len(v) < 2 or v[0][1] or v[0][0] > 1 or not v[1][1] or v[1][3] != 1 or v[1][2].get('62') == '1' or v[0][3] != 1 or not B or len(B) > 4000: continue
        ton = v[1][0]; own = {id(o) for o in B}
        if ton < 2 or any(o['1'] not in DEC_ or f(o, 3) + 0 > 3000 for o in B): continue
        H = {h for o in B for h in groups(o)}
        if H & raro: continue
        if any(t < ton + .02 and i in ('1346', '2067') and c and not all(id(o) in own for o in by[c]) for h in H for t, c, i in C.get(h, ())): continue         # algo lo gira o lo escala desde fuera
        if any(t < ton + .02 and not all(id(o) in own for o in by[k]) for h in H for t, k in usa.get(h, ()) if by[h] and all(id(o) in own for o in by[h])): continue    # un centro que se va arriba con el grupo y que otros usan
        al = next((a for a in [1000 + 130 * ((n + j) % 9) for j in range(9)] + [2500 + 130 * j for j in range(8)] if libre_(B, a)), None)
        if al is None: continue
        n += 1
        for o in B: o['3'] = num(f(o, 3) + al)
        muertos.add(id(v[0][2])); o = v[1][2]; muertos.add(id(o)); q = {k: o[k] for k in ('2', '3', '51', '155', '36', '20') if k in o}; q.update({'1': '901', '28': '0', '29': num(-al), '10': '0'}); nuevos.append(q)
    why['esperan fuera de cuadro'] += n; print('grupos que esperan fuera de cuadro', n); return [o for o in ob if id(o) not in muertos] + nuevos
def compases(ob, per, t0=.013, adel=.05):
    """lo que se repite igual cada 'per' segundos (golpes de luz, llamadas, latidos) se escribe una sola vez: un bloque con sus retardos y una llamada por vuelta. Lo que aparece, desaparece o salta de golpe se queda directo: ahi importa el orden exacto."""
    P = defaultdict(int); own = {}; nm = 0; el = {}; suave = {'901', '2067', '1346', '1007'}
    for i, o in enumerate(ob):
        if not (o['1'] in ('1268', '1006') or (o['1'] in suave and f(o, 10) >= .04)) or '57' in o or not line(o) or f(o, 63) > 0 or L.t(f(o, 2)) < per or ('51' in o and o['1'] != '1006' and gi(o, 51) in (21, 22)): continue
        t = L.t(f(o, 2)) - t0 + adel; b = int(t // per); d = t - b * per; q = sig(o); k = next((k for k in el.get(q, ()) if abs(k - d) < .0035), None)
        if k is None: k = d; el.setdefault(q, []).append(k)
        if P[(q, k)] >> b & 1: continue
        P[(q, k)] |= 1 << b; own[(q, k, b)] = i
    P = {g: m for g, m in P.items() if m.bit_count() > 1}; add, kill = [], set(); libre_ = {g: dict(g[0])['1'] == '1268' for g in P}
    def coste(S): return len({round(g[1], 4) for g in S if not libre_[g]})                             # lo que no es una llamada comparte un retardo por instante
    def grow(seed):
        S, m, best = [seed], P[seed], (0, None, 0); cand = [(g, q) for g, q in P.items() if g != seed and (q & P[seed]).bit_count() > 1]
        while cand:
            k, n = max(((q & m).bit_count(), -n) for n, (_, q) in enumerate(cand)); n = -n
            if k < 2: break
            S.append(cand[n][0]); m &= cand[n][1]; cand.pop(n); v = len(S) * k - len(S) - k - coste(S)
            if v > best[0]: best = (v, list(S), m)
        return best
    while P:
        b = max((grow(g) for g in sorted(P, key=lambda g: -P[g].bit_count())[:70]), key=lambda q: q[0])
        if b[0] < 3 or len(LIBRES) < 330 + len(b[1]): break                                             # cada bloque gasta numeros de grupo: se dejan 330 para lo que sigue
        v, S, m = b; B = [n for n in range(m.bit_length()) if m >> n & 1]; g = nuevo(); nm += 1; sub = {}
        for q, k in S:
            o = dict(q); d = max(0, k + .0021); o.update({'2': '0', '3': '0', '155': '1', '36': '1', '20': '4', '62': '1', '87': '1', '57': str(g)})
            if o['1'] == '1268': o['63'] = f'{d:.4f}'
            else:
                r = round(k, 4)
                if r not in sub: sub[r] = nuevo(); add.append({'1': '1268', '2': '0', '3': '0', '51': str(sub[r]), '63': f'{d:.4f}', '155': '1', '36': '1', '20': '4', '62': '1', '87': '1', '57': str(g)})
                o['57'] = str(sub[r])
            add.append(o); kill.update(own[(q, k, x)] for x in B); P[(q, k)] &= ~m
            if P[(q, k)].bit_count() < 2: del P[(q, k)]
        for x in B: add.append({'1': '1268', '2': num(L.x(t0 + x * per - adel)), '3': '0', '51': str(g), '155': '1', '36': '1', '20': '3'})
    n = len(kill) - len(add); print(f'  se repite cada {per:.2f} s: {nm} bloques, {n} triggers menos, quedan {len(LIBRES)} grupos'); why['repetidos por compas'] += n; return [o for i, o in enumerate(ob) if i not in kill] + add
def inline(ob):
    """bloque que se llama una sola vez y es pequeno: sus triggers van directos a la linea."""
    call = defaultdict(list); mem = defaultdict(list)
    for o in ob:
        if o['1'] in ('1268', '1049', '1811', '1815', '1616', '1912') and '51' in o: call[gi(o, 51)].append(o)
        for g in groups(o): mem[g].append(o)
    dead = set()
    for g, c in call.items():
        if len(c) != 1 or c[0]['1'] != '1268' or not line(c[0]) or f(c[0], 63) > 0 or c[0].get('57'): continue
        m = mem[g]
        if len(m) > 7 or any(not tr(o) or o.get('62') != '1' or groups(o) != [g] for o in m): continue
        for o in m:
            for k in ('57', '62', '87'): o.pop(k, None)
            o['2'] = c[0]['2']
        dead.add(id(c[0])); why['llamadas de una sola vez'] += 1
    return [o for o in ob if id(o) not in dead]
def basics(ob, vis):
    """movimientos de cero, valores que ya estaban puestos y colores iniciales que caben en el propio canal."""
    dead = set(); st = {}; called = {gi(o, 51) for o in ob if tr(o) and not line(o) and o['1'] in ('1007', '899')} | {gi(o, 23) for o in ob if tr(o) and not line(o) and o['1'] == '899'}; first = {}; pul = {}
    for o in ob:
        if o['1'] == '901' and f(o, 28) == 0 and f(o, 29) == 0 and not any(k in o for k in ('58', '59', '100', '71', '394')): dead.add(id(o)); why['mover cero'] += 1
        v = vis.get(id(o))
        if v and v[3] >= 0:
            for k in ('21', '22'):
                if k in o: c = gi(o, k); first[c] = min(first.get(c, INF), v[3])
        elif not tr(o) or o['1'] == '2903':
            for k in ('21', '22'):
                if k in o: c = gi(o, k); first[c] = min(first.get(c, INF), L.t(f(o, 2)) if o['1'] == '2903' else first.get(c, INF))
    for o in sorted((o for o in ob if line(o)), key=lambda o: f(o, 2)):
        if o['1'] == '1006' and o.get('52') != '1': pul.setdefault(gi(o, 51), L.t(f(o, 2)))
        if o['1'] == '1007' and gi(o, 51) not in called:
            k = gi(o, 51); v = f(o, 35)
            if abs(st.get(k, 1.0) - v) < 1e-6: dead.add(id(o)); why['transparencia repetida'] += 1
            st[k] = v
    seen = set()
    for o in sorted((o for o in ob if line(o) and o['1'] == '899'), key=lambda o: f(o, 2)):
        c = gi(o, 23)
        if c in seen: continue
        seen.add(c); t = L.t(f(o, 2)); d = L.chan.get(c)
        if d is None or c < 276 or c >= 1000 or f(o, 10) > 0 or '50' in o or t > first.get(c, INF) + .02 or pul.get(c, INF) < t or '9' in d or c in called: continue
        if any(k in d for k in ('10', '9')): continue
        d.update({'1': o.get('7', '0'), '2': o.get('8', '0'), '3': o.get('9', '0'), '7': o.get('35', '1')}); d.pop('5', None)
        if o.get('17') == '1': d['5'] = '1'
        dead.add(id(o)); why['colores de inicio puestos en el canal'] += 1
    return [o for o in ob if id(o) not in dead]
vis = {id(ob[i]): v for i, v in V.items()}; ids = [id(o) for o in ob]
REF_ = ('51', '71', '395', '203', '204', '205', '206', '100', '401', '402', '516', '517', '518', '519', '138', '448', '449'); COMUN = GT | {'1006', '1268', '899', '1616', '2903', '3662', '1913', '1914', '2015', '1520', '2899'}
def sueltos(ob):
    """grupos que ya no usa ningun trigger: las piezas los sueltan. El numero queda libre para otra cosa y la pieza pesa menos."""
    U = set(range(60))
    for o in ob:
        if tr(o) or '51' in o or '71' in o:
            K = REF_ if o['1'] in COMUN else [k for k in o if k not in ('2', '3')]                      # de los triggers menos comunes cuenta cualquier numero que lleven
            U.update(int(float(o[k])) for k in K if k in o and o[k].replace('.', '', 1).replace('-', '', 1).isdigit()); U.update(groups(o))
    n, G = 0, set()
    for o in ob:
        if o['1'] in DEC_ and '57' in o:
            g = groups(o); q = [x for x in g if x in U]
            if len(q) < len(g): n += len(g) - len(q); G.update(set(g) - set(q)); setg(o, q)
    print('grupos sin uso que sueltan las piezas:', len(G), '| veces', n)
def gemelos(ob):
    """dos numeros de grupo con exactamente las mismas piezas, y uno de ellos solo sirve de centro o de esquina: basta el otro. Suelta numeros y las piezas llevan menos grupos."""
    M = defaultdict(list); R = defaultdict(set); raro = set(range(60)); pares = set()
    for i, o in enumerate(ob):
        for g in groups(o): M[g].append(i)
        if tr(o):
            for k in REF_:
                if k in o and o[k].replace('.', '', 1).replace('-', '', 1).isdigit(): R[int(float(o[k]))].add(k)
            if '51' in o and '71' in o: pares.add((gi(o, 51), gi(o, 71)))
            if o['1'] not in COMUN: raro.update(int(float(v)) for k, v in o.items() if k not in ('2', '3') and v.replace('.', '', 1).isdigit())
    por = defaultdict(list); cambia = {}; hecho = defaultdict(set)
    for g, m in M.items():
        if g not in raro and not any(tr(ob[i]) for i in m): por[tuple(m)].append(g)
    for m, gs in por.items():
        if len(gs) < 2: continue
        gs.sort(key=lambda g: (R[g] <= {'71', '203', '204', '205', '206'}, g)); a = gs[0]
        for g in gs[1:]:
            if not R[g] <= {'71', '203', '204', '205', '206'}: continue
            if any(x == a and y == g for x, y in pares) or any(x in cambia and cambia[x] == a for x, y in pares if y == g): continue          # que un giro no quede con el centro igual a lo que gira
            cambia[g] = a
    if cambia:
        for o in ob:
            if tr(o):
                for k in ('71', '203', '204', '205', '206'):
                    if k in o and o[k].replace('.', '', 1).isdigit() and int(float(o[k])) in cambia: o[k] = str(cambia[int(float(o[k]))])
            elif '57' in o:
                g = groups(o); q = [x for x in g if x not in cambia]
                if len(q) < len(g): setg(o, q)
    print('grupos gemelos que sobran:', len(cambia))
LIBRES = []
def libres(ob):
    """numeros de grupo que ya no usa nadie, para no pasar de 9999."""
    U = set(range(60))
    for o in ob:
        U.update(groups(o))
        if tr(o): U.update(int(float(o[k])) for k in ('51', '71', '395', '203', '204', '205', '206', '100', '401', '402', '516', '517', '518', '519', '138', '448', '449') if k in o and o[k].replace('.', '').replace('-', '').isdigit())
    LIBRES[:] = [g for g in range(9999, 0, -1) if g not in U]
def nuevo(): return LIBRES.pop()
import poco; AU = os.environ.get('AUTOR', ''); R0 = refs(ob); P0 = {gi(o, 51) for o in ob if o.get('11') == '1' and '51' in o}
if AU: print('poco detalle, piezas:', poco.marca(ob, open(AU).read().split('\n'), V, SC, lambda o: not R0.isdisjoint(groups(o)) or not P0.isdisjoint(groups(o)), DEC_))
CA = VIS + '.calle'
if AU and os.path.exists(CA) and 'calle' not in SIN:                                             # la calle: cada pieza prendida solo mientras se ve (asoma.py)
    import asoma; libres(ob); QN = json.load(open(os.path.join(os.path.dirname(VIS), 'quien.json')))
    ob = asoma.aplica(ob, json.load(open(CA)), V, open(AU).read().split('\n'), num, L.x, L.t, groups, setg, LIBRES, DEC_, lambda o: not R0.isdisjoint(groups(o)) or not P0.isdisjoint(groups(o)), {int(g) for g, a in QN.items() if a.split('<')[0] in asoma.PONEN}, why); GUARDA |= asoma.GUARDA
ob = gradients(ob); ob = basics(ob, vis); ob = clean(ob, vis); sueltos(ob); gemelos(ob); libres(ob); top = 0; print('grupos libres', len(LIBRES))
ob, top = merge(ob, top); ob = guarda(ob) if 'guarda' not in SIN else ob; ob = tapadas(ob); ob = inline(ob); sueltos(ob); libres(ob); print('grupos libres', len(LIBRES))
for _ in range(2): ob, top = join(ob, top)
print('grupos libres', len(LIBRES))
for per in (BAR, 2 * BAR, BAR / 2, 4 * BAR): ob = compases(ob, per) if 'compases' not in SIN else ob
L.objs = ob; L.new = []; why['podados al final'] += L.prune(); ob = L.objs; sueltos(ob); libres(ob); print('grupos libres', len(LIBRES))
# ---------------------------------------------------------------- 5. ordenar
BAND = [('CAMARA', {'1913', '2015', '1914', '1520', '1916', '2062', '2899', '3662'}), ('PANTALLA', {str(i) for i in range(2904, 2925)}), ('RITMO: LLAMA A UN BLOQUE', {'1268'}), ('COLOR', {'899'}), ('BRILLO AL RITMO', {'1006'}),
        ('TRANSPARENCIA', {'1007'}), ('APARECER Y QUITAR', {'1049'}), ('MOVER Y SEGUIR', {'901', '1347'}), ('GIRAR Y CRECER', {'1346', '2067'}), ('CARAS 3D', {'2903'}), ('OTROS', set())]
ESC = [(0, '1 CIUDAD, PUENTE Y AGUA'), (15.1, '2 ALCANTARILLA'), (20.4, '3 VECINDAD'), (30.5, '4 AEROPUERTO'), (38.1, '5 AVION'), (45.7, '6 PARACAIDAS'), (53.3, '7 BOSQUE'), (61, '8 CASAS'), (68.6, '9 FIESTA'), (76.2, '10 AUTOBUS Y CIUDAD'), (83.85, '11 CALLE REALISTA'), (91.45, '12 CINEMATICA DE LA CARRERA'), (106.76, '13 ESPACIO'), (112.4, '14 CAIDA A LA TIERRA'), (114.3, '15 CAMPO'), (121.93, '16 UN ARTE EN CADA PUM'), (137.15, '17 FINAL'), (146.7, '18 LAS MANOS')]
Y0 = 1515; PACK = 9
def band(o):
    if o['1'] == '901' and gi(o, 51) in (21,): return 0
    for n, (_, ids_) in enumerate(BAND):
        if o['1'] in ids_: return n
    return len(BAND) - 1
def text(s, x, y, k, g=None): return {'1': '914', '2': num(x), '3': num(y), '31': base64.urlsafe_b64encode(s.encode()).decode(), '128': num(k), '129': num(k), '20': '3', '64': '1', '67': '1', '96': '1', '116': '1', '121': '1', '135': '1'}
LN = [o for o in ob if line(o)]; LN.sort(key=lambda o: f(o, 2)); packs = []; big = []
cl = []                                                           # triggers del mismo instante
for o in LN:
    if cl and f(o, 2) - f(cl[-1][0], 2) < .8: cl[-1].append(o)
    else: cl.append([o])
cand = []
for c in cl:
    q = [o for o in c if o['1'] in GT | {'1006', '899'} and not o.get('57') and gi(o, 51) not in (21, 22) and not (o['1'] == '899' and gi(o, 23) >= 1000)]
    mv = defaultdict(list); [mv[round(f(o, 2) / .02)].append(o) for o in q if o['1'] in ('901', '1346', '2067', '1347')]      # lo que se mueve solo se junta si empieza en el mismo instante exacto
    m0 = max(mv, key=lambda k: len(mv[k])) if mv else None; sets = [(mv[m0] if mv else []) + [o for o in q if o['1'] not in ('901', '1346', '2067', '1347')]] + [v for k, v in mv.items() if k != m0]
    cand += [q for q in sets if not (len(q) < PACK and max(Counter(band(o) for o in q).values(), default=0) < 5)]
va = {id(q) for q in sorted(cand, key=lambda q: -len(q))[:max(0, len(LIBRES) - 12)]}; print('montones de triggers', len(cand), 'que se guardan en un bloque', len(va))      # si no alcanzan los numeros, primero los montones mas grandes
for q in cand:
        if id(q) not in va: continue
        g = nuevo(); x = f(q[0], 2) if mv else min(f(o, 2) for o in q)
        for o in q: o.update({'57': str(g), '62': '1'}); o['2'] = num(x)
        s = {'1': '1268', '2': num(max(x, 0)), '3': '0', '51': str(g), '155': '1', '36': '1', '20': '3'}; ob.append(s); big.append((g, len(q)))
LN = [o for o in ob if line(o)]; rows = {}
for n in range(len(BAND)):
    last = {}; rows[n] = []                                       # cada trigger va en el escalon de su golpe del compas (1, 2, 3 o 4): se ven escaleras que siguen la cancion, no una linea larga; si el escalon esta ocupado, en el primero libre
    for o in sorted((o for o in LN if band(o) == n), key=lambda o: f(o, 2)):
        x = max(0, f(o, 2)); o['2'] = num(x); r = next(r for r in [int((L.t(x) - .013) / BEAT + .02) % 4] + list(range(99999)) if last.get(r, -INF) + 30 <= x + .001); last[r] = x
        rows[n].append((r, o))
    last = range(max(last) + 1) if last else ()
    rows[n] = (len(last), rows[n])
y = Y0; lab = []; head = []
for n in range(len(BAND)):
    h, q = rows[n]
    if not h: continue
    for r, o in q: o['3'] = num(y + 30 * r); o['20'] = '3'
    head.append((BAND[n][0], y + 30 * h, sorted(f(o, 2) for _, o in q))); print('  fila', BAND[n][0], 'triggers', len(q), 'filas', h, 'y', y); y += 30 * (h + 1)
for i, (b, name) in enumerate(ESC):
    x = L.x(b) if b else 0; x2 = L.x(ESC[i + 1][0]) if i + 1 < len(ESC) else INF; lab.append(text('ESCENA ' + name, x + 330, y, 1))
    for t, yy, xs in head:
        if any(x - 60 <= a < x2 for a in xs): lab.append(text(t, x + 30 + 10.4 * len(t), yy, .8))       # la fila que en esta escena no tiene nada, sin letrero
# bloques llamados: un rectangulo de casillas por bloque, cerca de su primera llamada
call = defaultdict(lambda: INF)
for _ in range(6):
    for o in ob:
        if o['1'] == '1268':
            x = f(o, 2) if line(o) else min([call[g] for g in groups(o)] or [INF]); g = gi(o, 51); call[g] = min(call[g], x)
B = defaultdict(list)
for o in ob:
    if tr(o) and not line(o) and o.get('11') != '1': B[groups(o)[0]].append(o)
yb = y + 60; occ = set(); fam = {}
for g in sorted(B, key=lambda g: (call[g] if call[g] < INF else 0, g)):
    q = sorted(B[g], key=lambda o: (band(o), gi(o, 51))); w = min(len(q), 6 if len(q) <= 36 else 16); h = -(-len(q) // w); c1 = int((call[g] if call[g] < INF else 0) // 30)
    libre = lambda c0, r: not any((c0 + i, r + j) in occ for i in range(-1, w + 1) for j in range(-1, h + 1))
    c0, r = next((c1 + d, s - d // 5) for s in range(4000) for d in range(0, 5 * s + 1, 5) if libre(c1 + d, s - d // 5))        # el hueco libre mas cercano, hacia arriba o hacia la derecha: el tablero no crece tanto
    for n, o in enumerate(q): i, j = n % w, n // w; occ.add((c0 + i, r + j)); o['2'] = num(15 + 30 * (c0 + i)); o['3'] = num(yb + 30 * (r + j)); o['20'] = '4'
if B: lab += [text('BLOQUES QUE LLAMA EL RITMO', (L.x(b) if b else 0) + 200, yb - 30, .6) for b, _ in ESC]
HOLA = text('hola', 255, 188, 2.2); HOLA.update({'24': '11', '25': '999'}); lab.append(HOLA); lab.append(text('fin', L.x(156.3) + 430, 188, 1.6))       # lo primero que se ve al entrar al editor, hasta arriba (clave 135: jugando no sale). 'fin' es lo mas lejano del nivel: asi la camara no se frena antes de que acabe de oscurecerse
print('poco detalle, triggers:', poco.marca_triggers(ob, tr, groups, gi, refs)); L.objs = [o for o in ob if not tr(o)] + sorted((o for o in ob if tr(o)), key=lambda o: f(o, 2)) + lab
cell = Counter((int(f(o, 2) // 30), int(f(o, 3) // 30)) for o in L.objs if tr(o)); P = sorted((f(o, 3), f(o, 2)) for o in L.objs if tr(o)); enc = sum(1 for a, b in zip(P, P[1:]) if a[0] == b[0] and b[1] - a[1] < 29.99)
n1 = Counter(tr(o) for o in L.objs); print('quitado o unido:', dict(why)); print('objetos', N0, '->', len(L.objs), '| triggers', n0[True], '->', n1[True], '| bloques', len(B), 'paquetes', len(big), '| encimados', enc, '| y hasta', max(f(o, 3) for o in L.objs), '| grupos libres', len(LIBRES), '| seg %.1f' % (time.time() - T0))
assert max(len(groups(o)) for o in L.objs) <= 10; L.save_txt(OUT)
if 'asoma' in sys.modules: q = {id(o) for o in asoma.CALLE}; json.dump([i for i, o in enumerate(L.objs) if id(o) in q], open(OUT[:-4] + '.calle', 'w'))      # donde quedaron las piezas de la calle: lo usa pintado.py
