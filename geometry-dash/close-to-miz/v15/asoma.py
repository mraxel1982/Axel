"""asoma.py crudo.txt salida.json : la calle, pieza por pieza.
1. Que piezas se pueden quitar sin que se note (gdsim_visg --poda): quita de menos a mas las que menos cambian la imagen, siempre comparada con la original.
2. Desde cuando y hasta cuando asoma cada una de las que quedan; antes y despues no hace falta tenerla encendida.
tidy.py (aplica) borra las primeras, prende las demas solo mientras se ven y reparte el orden de pintado: en la v14 eran 11,400 piezas a la vez y la imagen queda igual con unas 9,000."""
import sys, os, json, subprocess, tempfile; from collections import defaultdict; from concurrent.futures import ThreadPoolExecutor
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gdsim'); T0, T1 = 83.90, 91.46
METAS, RITMO, AREA, PARTE = '.1,.3', 10, 1.5, .3                                           # cuanto se deja cambiar la imagen por una pieza que se ve en RITMO cuadros (de 4 por segundo): si pasa en un momento ahorra poco y se le exige mas; puntos (de 1008x432) que tiene que asomar para contar, o que parte de ella si mide menos (una ventana al otro lado del rio)
# lo que no se puede dejar a medias: sin unos cuantos cables las luces del puente flotan, y a un barandal o una escalera les faltan barrotes. De ahi solo sale lo que de verdad no se ve
ENTERAS = set('puente15 riel15 farol balcon escape_frente escalera viaducto15 franja_ para orillas_muelle cornisa remate toldo texto neon letrero letras_lado grafiti garabato cartel semaforos15 estacion tira poste cosas_muelle tren15 arco reja cajon cosas tanque'.split()); TEXTURA = {'fachada', 'ladrillos', 'orilla_lejos', 'horizonte15', 'rio', 'raya', 'pared_larga', 'casa_tanque'}
def tope(q): return ' .02' if ENTERAS & set(q) else ' .08' if TEXTURA & set(q) else ''
CAPAS = {'fondo', 'lejos', 'suelo', 'medio', 'cruce', 'callejon', 'muelle', 'cerca15', 'reflejos', 'estacion'}      # solo se podan los lugares: nunca bloques, pinchos, gente, coches, lluvia ni los arbustos del frente (un hueco ahi deja ver todo lo de atras)
candidata = lambda q: q[-1] == 'previa' and q[-2] in CAPAS
PONEN = {'trozo', 'velo', 'vistas'}                                            # quien hace los grupos que solo prenden algo mientras se ve
def corre(*q): subprocess.run(['./gdsim_visg', '--w', '1008', '--h', '432', '--out', '/dev/null', *map(str, q)], cwd=D, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def mide(src, autor):
    s = open(src).read().split(';'); A = [l.strip().split('<') for l in open(autor)]; can = [i for i, q in enumerate(A) if candidata(q)]
    with tempfile.TemporaryDirectory() as tmp:
        P = lambda n: os.path.join(tmp, n); open(P('can'), 'w').write('\n'.join(f'{i}{tope(A[i])}' for i in can))
        corre('--level', src, '--quieto', '--t0', T0 + .05, '--t1', T1 - .06, '--fps', 12, '--cada', 3, '--candidatas', P('can'), '--metas', METAS, '--ritmo', RITMO, '--poda', P('poda')); quita = sorted(int(l.split()[0]) for l in open(P('poda'))); Q = set(quita)
        real = [i for i in range(len(s) - 1) if i not in Q]; trozo = {g for g, q in json.load(open(os.path.join(os.path.dirname(src), 'quien.json'))).items() if q.split('<')[0] in PONEN}
        def apaga(r): k = r.split(','); return k[1:2] == ['1049'] and dict(zip(k[::2], k[1::2])).get('51') in trozo
        open(P('nivel'), 'w').write(';'.join([s[0]] + [s[1 + i] for i in real])); open(P('suelto'), 'w').write(';'.join([s[0]] + ['1,1,2,0,3,-900' if apaga(s[1 + i]) else s[1 + i] for i in real])); n = 4; h = (T1 - T0) / n
        def pasa(q): nom, fps, k = q; corre('--level', P(nom), '--t0', T0 + h * k, '--t1', T0 + h * (k + 1), '--fps', fps, '--min', AREA, '--parte', PARTE, '--tiempos', P(f'{nom}{k}'), '--vis', P(f'{nom}v{k}'))
        with ThreadPoolExecutor(n) as ex: list(ex.map(pasa, [(nom, fps, k) for nom, fps in (('nivel', 60), ('suelto', 15)) for k in range(n)]))     # ya sin las que sobran: lo que tapaban puede asomar
        R = {}
        for nom, c in (('nivel', 2), ('suelto', 0)):                           # asoma: con el nivel como es. En pantalla: sin los grupos que ya apagaban pedazos de cada capa
            for k in range(n):
                for l in open(P(f'{nom}{k}')):
                    q = l.split(); i, t = real[int(q[0])], [float(x) for x in q[1:]]; v = R.setdefault(i, [T1, T0, 99., -1.])
                    if t[c] >= 0: v[c], v[c + 1] = min(v[c], t[c]), max(v[c + 1], t[c + 1])
    return {'quita': quita, 'asoma': R}                                        # pieza -> [en pantalla desde, hasta, asoma desde, hasta]; ultimo -1: se dibuja pero nunca llega a verse
# ---------------------------------------------------------------- lo que usa tidy.py
M, TRIG, ATRAS = .035, 30., ('-5', '-3', '-1', '1')                            # margen (s) antes y despues de asomar; piezas-segundo que tiene que ahorrar cada trigger; capas de pintado que se reparten
PULSO = 96 / 311.58                                                            # cada pieza que entra hace que el juego recorra la lista de dibujo de su capa desde ahi: si todas entran en los mismos instantes, la recorre una vez y no quince
def junto(t):
    """el instante compartido que esta justo antes de t (los mismos en que cambian los tramos de la calle)."""
    return T0 + .006 + PULSO * int((t - T0 - .006) / PULSO) if t > T0 + .006 + PULSO else T0
CALLE, GUARDA = [], set()                                                      # las piezas de la calle, para que tidy.py apunte donde quedaron (pintado.py); las que aqui se midieron y se quedan, que por chicas que sean no sobran
POCO = 24.                                                                     # piezas-segundo que tiene que ahorrar un grupo nuevo; si no, sus piezas se quedan como estaban
def reparte(ob, autor, R, desde):
    """primer reparto del orden de pintado en cuatro capas, para agrupar las piezas por capa. desde(i, v): cuando se prende la pieza. El definitivo lo hace pintado.py con lo que de verdad entra en cada cuadro."""
    import numpy as np
    I = [i for i, o in enumerate(ob) if o.get('24') in ATRAS and '25' in o and autor[i].endswith('previa')]; nv = {i: (int(ob[i]['24']), int(ob[i]['25'])) for i in I}; lv = sorted(set(nv.values())); n = len(lv); q = {v: k for k, v in enumerate(lv)}
    P = np.array([(q[nv[i]], desde(i, R[i]), R[i][3] + M) for i in I if i in R and R[i][3] > 0]); l, a, b = P[:, 0].astype(int), P[:, 1], P[:, 2]; j = np.arange(n + 1); C = np.zeros((n + 1, n + 1))
    for t in np.unique(a[a > T0 + .01]):                                       # en cada instante: cuantas hay prendidas y la mas baja de las que entran en cada tramo
        A = np.r_[0, np.cumsum(np.bincount(l[(a <= t) & (b > t)], minlength=n))]; e = np.unique(l[a == t]); x = np.full(n + 1, n); x[e] = e; x = np.minimum.accumulate(x[::-1])[::-1]; C += np.where(j[None] > x[:, None], A[None] - A[x][:, None], 0)
    C[j[None] < j[:, None]] = 1e18; mejor, de = C[0], []
    for _ in ATRAS[1:]: T = mejor[:, None] + C; de.append(T.argmin(0)); mejor = T.min(0)
    c = [n]
    for d in de[::-1]: c.append(int(d[c[-1]]))
    c = [0] + c[::-1]; k = np.searchsorted(c[1:], np.arange(n), side='right')
    for i in I: u = q[nv[i]]; ob[i]['24'], ob[i]['25'] = ATRAS[k[u]], str(u - c[k[u]] - 990)
def junta(I, lam):
    """I: [(desde, hasta, nunca antes de, nunca despues de, capa)] de cada pieza -> (grupo de cada una, [(desde, hasta)] de cada grupo). Se unen los grupos mas parecidos de una misma capa mientras
    un trigger mas no ahorre lo suficiente."""
    import numpy as np
    I = np.array(I); q = np.c_[np.round(I[:, :2] / .06), I[:, 4], np.where(I[:, 2] > I[:, 0] - .06, I[:, 2] * 1e3, 0), np.where(I[:, 3] < I[:, 1] + .06, I[:, 3] * 1e3, 0)].round().astype(int); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(-1); m = inv.max() + 1; n = np.bincount(inv).astype(float)
    a, b, y, z, c = np.full(m, 1e9), np.full(m, -1e9), np.full(m, 1e9), np.full(m, -1e9), np.zeros(m); c[inv] = I[:, 4]
    np.minimum.at(a, inv, I[:, 0]); np.maximum.at(b, inv, I[:, 1]); np.maximum.at(z, inv, I[:, 2]); np.minimum.at(y, inv, I[:, 3]); vivo = np.ones(m, bool); de = np.arange(m)
    cta = lambda a, b: 2. * (a > T0 + .01) + (b < T1 - .01)                    # triggers que gasta: quitar al inicio y prender, y apagar
    def fila(i):
        A, B = np.minimum(a[i], a), np.maximum(b[i], b); v = n[i] * ((B - A) - (b[i] - a[i])) + n * ((B - A) - (b - a)) - lam * (cta(a[i], b[i]) + cta(a, b) - cta(A, B))
        v[~vivo | (c != c[i]) | (A < np.maximum(z[i], z) - .004) | (B > np.minimum(y[i], y) + .004)] = 1e18; v[i] = 1e18; return v
    C = np.array([fila(i) for i in range(m)]); mn, am = C.min(1), C.argmin(1)
    while mn.min() < 0:
        i = int(mn.argmin()); j = int(am[i]); a[i], b[i], z[i], y[i] = min(a[i], a[j]), max(b[i], b[j]), max(z[i], z[j]), min(y[i], y[j]); n[i] += n[j]; vivo[j] = False; de[de == j] = i; mn[j] = 1e18; C[j] = 1e18; C[:, j] = 1e18; f = fila(i); C[i] = f; C[:, i] = f; mn[i], am[i] = f.min(), f.argmin()
        for q in np.flatnonzero(vivo & ((am == j) | (am == i))): mn[q], am[q] = C[q].min(), C[q].argmin()
        w = vivo & (f < mn); mn[w] = f[w]; am[w] = i
    v = np.flatnonzero(vivo); r = {k: j for j, k in enumerate(v)}; return [r[de[k]] for k in inv], [(a[k], b[k]) for k in v]
def aplica(ob, R, V, autor, G, x, seg, groups, setg, libre, adorno, intocable, trozos, why):
    """borra lo que no se nota y reparte lo demas en grupos que se prenden y se apagan. V: medida de vis.sh. x(t): lugar de un trigger que toca en el segundo t; seg: al reves. trozos: grupos que solo
    prendian pedazos de una capa cuando entraban a la pantalla; las piezas que ya van en un grupo mas fino los dejan, y con ellos sus triggers. libre: numeros de grupo sin usar."""
    D = {int(i): v for i, v in R['asoma'].items()}; sig, pon, qui = {}, {}, {}; K = []; mal = {i for i in R['quita'] if not intocable(ob[i])}
    for o in ob:
        if '51' not in o or float(o['2']) < 1000: continue
        g, t = int(o['51']), seg(float(o['2']))
        if o['1'] == '901' and o.get('58') == '1': sig[g] = t                  # desde cuando sigue a la camara cada plano: antes, la pieza estaria en un lugar que no es
        if o['1'] == '1049' and g in trozos: (pon if o.get('56') == '1' else qui)[g] = t
    antes = lambda i: max([sig.get(g, 0) for g in groups(ob[i])] or [0])
    def desde(i, v): t = max([pon.get(g, 0) for g in groups(ob[i])] or [0]); return T0 if v[2] - M <= T0 + .02 else t if v[2] - t < .08 else junto(v[2] - M)
    reparte(ob, autor, D, desde); CALLE.extend(o for i, o in enumerate(ob) if autor[i].endswith('previa'))
    def limites(i, v):                                                         # lo que su trozo apagaba estando en pantalla (al pasar de un lugar al siguiente) no puede quedar prendido ni antes ni despues
        G = groups(ob[i]); a, b = max([pon.get(g, 0) for g in G] or [0]), min([qui.get(g, 99) for g in G] or [99]); return max(min(antes(i), v[2] - M), a if a > v[0] + .07 else 0), b if b < v[1] - .07 else 99
    for i, v in D.items():
        if i in mal or ob[i]['1'] not in adorno or i not in V or V[i][3] <= T0 - .06 or not autor[i].endswith('previa') or intocable(ob[i]): continue
        if v[3] > 0:
            z, y = limites(i, v); K.append((i, max(z, T0 if v[2] - M <= T0 + .02 else junto(v[2] - M)), min(y, T1 if v[3] + M >= T1 - .05 or V[i][4] > T1 + .05 else v[3] + M), z, y, int(ob[i]['24'])))
        elif V[i][4] < T1 + .05: mal.add(i)
    de, W = junta([k[1:] for k in K], TRIG); por = defaultdict(list); [por[c].append(k[0]) for k, c in zip(K, de)]; add = []; n = 0; hay, ya = defaultdict(int), defaultdict(int)
    def ahorra(c):                                                             # cuanto menos estarian prendidas sus piezas que con el grupo que ya traen
        a, b = W[c]; t = 0.
        for i in por[c]: G_ = groups(ob[i]); u, w = max([D[i][0]] + [pon.get(g, 0) for g in G_] + [antes(i)]), min([D[i][1]] + [qui.get(g, 99) for g in G_]); t += max(0., w - u) - max(0., min(w, b) - max(u, a))
        return t
    va = {c: (W[c][0] > T0 + .01 or W[c][1] < T1 - .01) and ahorra(c) > POCO for c in por}; corto = va.get      # las que se ven toda la calle no llevan grupo
    en = {i for c, q in por.items() if corto(c) and len(q) >= 5 for i in q}; L = {int(o['51']) for o in ob if o['1'] == '3662' and '51' in o} - trozos
    for i, o in enumerate(ob):
        for g in L.intersection(groups(o)): hay[g] += i not in mal; ya[g] += i in en
    fin = {g for g in L if ya[g] > hay[g] / 2}; L -= fin                       # un solo enlace de vista por pieza: con dos, uno la mete y el otro la saca en cada cuadro
    grupo = {}                                                                 # primero se vacian los grupos viejos; sus numeros sirven para los nuevos
    for c, q in por.items():
        q = [i for i in q if L.isdisjoint(groups(ob[i])) and len(set(groups(ob[i])) - trozos) < 10]
        if not corto(c) or not q: continue
        grupo[c] = q
        for i in q: setg(ob[i], [k for k in groups(ob[i]) if k not in trozos])
    hay = defaultdict(int)
    for i, o in enumerate(ob):
        for g in groups(o): hay[g] += i not in mal
    def sobra(o): g = int(o.get('51', 0)); return o['1'] == '3662' and (g in fin or g in trozos and hay[g] < 5) or o['1'] == '1049' and g in trozos and not hay[g]
    m = len(ob); mal |= {i for i, o in enumerate(ob) if sobra(o)}; viejo = {g for g in trozos if not hay[g]} - {int(o['51']) for i, o in enumerate(ob) if '51' in o and i not in mal and o['51'].lstrip('-').isdigit()}; libre = sorted(set(libre) | viejo, reverse=True)
    T = lambda g, t, on: add.append({'1': '1049', '2': G(x(t)), '3': '0', '51': str(g), '155': '1', '36': '1', '20': '3', **({'56': '1'} if on else {})})
    for c, q in grupo.items():
        a, b = W[c]; g = libre.pop(); n += 1
        if a > T0 + .01 and sum(max(0., a - max(D[i][0], antes(i))) for i in q) > .5: T(g, .05, 0); T(g, a, 1)      # las que entran por la orilla no lo necesitan: antes no estaban en pantalla
        if b < T1 - .01 and sum(max(0., D[i][1] - b) for i in q) > .5: T(g, b, 0)
        if len(q) >= 5: add.append({'1': '3662', '2': G(x(T0) + 20 * (n % 40)), '3': G(1537 + 30 * (n // 40)), '51': str(g), '36': '1', '20': '4'})     # entran todas a la vez (enlace de vista)
        for i in q: setg(ob[i], groups(ob[i]) + [g])
    GUARDA.update(id(o) for i, o in enumerate(ob) if i not in mal and i in D and candidata(['', *autor[i].strip().split('<')]))
    ob = [o for i, o in enumerate(ob) if i not in mal]; tr = sum('51' in o for o in ob); why['piezas y triggers de la calle que no se notan'] += m - len(ob)
    print(f'calle: sobran {len(mal)} piezas; {len(K)} se prenden solo mientras se ven, en {n} grupos con {len(add)} triggers ({len(viejo)} grupos viejos libres, quedan {len(libre)}); prendidas por cuadro {sum((W[c][1] - W[c][0]) * len(q) for c, q in por.items()) / (T1 - T0):.0f}'); return ob + add
if __name__ == '__main__': r = mide(os.path.abspath(sys.argv[1]), os.environ['AUTOR']); json.dump(r, open(sys.argv[2], 'w')); print('calle: se pueden quitar', len(r['quita']), 'piezas; asoman', sum(v[3] > 0 for v in r['asoma'].values()), 'de', len(r['asoma']), 'que se dibujan')
