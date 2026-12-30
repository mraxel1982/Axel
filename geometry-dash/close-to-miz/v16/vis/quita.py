"""quita.py LISTA.json : junta lo que dicen las podas: la base (indices de siempre) y cada parte nueva (indices contados desde el inicio de esa parte).
quita.py -a NIVEL SALIDA LISTA.json : lo quita de un nivel recien armado (NIVEL.tramos.json dice donde empieza cada parte)."""
import sys, os, json
D = os.path.dirname(os.path.abspath(__file__)) + '/../'
if sys.argv[1] == '-a':
    N, O, J = sys.argv[2:5]; J = json.load(open(J)); S = open(N).read().split(';'); T = json.load(open(N[:-4] + '.tramos.json')); Q = set(J['base'])
    for k, (n, R) in J['partes'].items():
        a, b = T[k][:2]
        if b - a == n: Q |= {a + i for i in R}
        else:
            assert k == 'manos', (k, n, b - a); c = next(i for i in range(b - a) if ',20,5,' in S[1 + a + i]); Q |= {a + i if i < c else b - n + i for i in R}     # solo cambian los numeros del final
    Q = {i for i in Q if ',20,5,' not in S[1 + i]}; open(O, 'w').write(';'.join([S[0]] + [l for i, l in enumerate(S[1:]) if i not in Q])); print(len(S) - 2, '->', len(S) - 2 - len(Q)); sys.exit()
SEG = {'b3_calle': (83.85, 91.47), 'b3_derra': (98.95, 106.95), 'b3_cine': (91.4, 99.05)}; T = {int(l.split()[0]): (float(l.split()[3]), float(l.split()[4])) for l in open(D + 'sal/base.tie')}; lee = lambda f: {int(l.split()[0]) for l in open(f)}
P = {k: lee(k) for k in SEG}; Q = set(); no = 0
for i in set().union(*P.values()):
    a, b = T.get(i, (-1, -1)); s = [k for k, (u, v) in SEG.items() if a < v - .06 and b > u + .06] if a >= 0 else []
    if all(i in P[k] for k in s): Q.add(i)
    else: no += 1
print('base: quita', len(Q), 'se quedan por otra toma', no); R = {}
for v, n in (('k_', 'k'),):
    TR = json.load(open(D + f'sal/{n}.tramos.json'))
    for k, (a, b, *_ ) in TR.items():
        if os.path.exists(v + k): R[k] = (b - a, sorted(i - a for i in lee(v + k) if a <= i < b))
json.dump(dict(base=sorted(Q), partes=R), open(sys.argv[1], 'w')); print('partes', len(R), 'quitan', sum(len(r[1]) for r in R.values()))
