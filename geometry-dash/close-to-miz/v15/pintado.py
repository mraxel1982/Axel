"""pintado.py nivel.txt : el orden de pintado de la calle, repartido entre las capas del juego.
El juego lleva una lista de dibujo por capa y, cuando entra una pieza, recorre todas las que se pintan despues de ella en esa lista. gdsim --entradas dice que entra y que sale en cada cuadro; con eso las piezas
de la calle, de atras a adelante, se cortan en cinco capas por donde menos se recorre en total. Quien tapa a quien no cambia. De la capa del jugador solo se mueve lo de hasta abajo (el piso): bloques, pinchos y
orbes se quedan donde estan. nivel.calle: donde quedo cada pieza de la calle (tidy.py)."""
import sys, os, json, subprocess, tempfile, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gdsim'); T = '83.92,91.42'
CAPAS = (-5, -3, -1, 1, 3); PISO, SITIO = -900, 90                             # de la capa 3 se mueve lo que se pinta antes de PISO; ahi caben SITIO niveles de otras
def corta(E, nv, fijo):
    """E: [(entran, salen)] de cada cuadro; nv: pieza -> nivel (0, 1, 2... de atras a adelante); fijo: desde que nivel ya no se mueve nada. -> los cortes y cuantas piezas se recorren por cuadro"""
    n = max(nv.values()) + 1; act = np.zeros(n, np.int32); A = np.zeros((len(E), n + 1), np.int32); X = np.full((len(E), n + 1), n, np.int32)
    for f, (en, sa) in enumerate(E):
        for i in en:
            if i in nv: act[nv[i]] += 1; X[f, nv[i]] = nv[i]
        for i in sa:
            if i in nv: act[nv[i]] -= 1
        A[f, 1:] = np.cumsum(act)
    X = np.minimum.accumulate(X[:, ::-1], axis=1)[:, ::-1]; C = np.full((n + 1, n + 1), 1e15); j = np.arange(n + 1)     # C[a, b]: lo que se recorre si los niveles a..b van en una misma capa
    for a in range(n + 1):
        e = X[:, a]; v = e < n; C[a, a:] = 0
        if v.any(): e = e[v]; B = A[v]; C[a, a:] = ((B - B[np.arange(len(e)), e][:, None]) * (j[None] > e[:, None])).sum(0)[a:]
    mejor, de = C[0].copy(), []; ok = (j <= fijo) & (j >= fijo - SITIO)
    for k in range(1, len(CAPAS)): W = np.where(ok, mejor, 1e15) if k == len(CAPAS) - 1 else mejor; M = W[:, None] + C; de.append(M.argmin(0)); mejor = M.min(0)
    c = [n]
    for d in de[::-1]: c.append(int(d[c[-1]]))
    c = [0] + c[::-1]; return c, mejor[n] / len(E), lambda q: sum(C[a, b] for a, b in zip(q, q[1:])) / len(E)
def reparte(src):
    s = open(src).read().split(';'); suya = json.load(open(src[:-4] + '.calle'))
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['./gdsim', '--level', os.path.abspath(src), '--entradas', tmp + '/e', '--paso', '4', '--w', '320', '--h', '144', '--times', T, '--out', '/dev/null'], cwd=D, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        E = [([int(x[1:]) for x in l.split() if x[0] == '+'], [int(x[1:]) for x in l.split() if x[0] == '-']) for l in open(tmp + '/e')]
    O = {i: dict(zip(q[::2], q[1::2])) for i in suya for q in [s[1 + i].split(',')]}; O = {i: o for i, o in O.items() if '25' in o and int(o.get('24', 99)) in CAPAS}
    z = {i: (int(o['24']), int(o['25'])) for i, o in O.items()}; lv = sorted(set(z.values())); q = {v: k for k, v in enumerate(lv)}; nv = {i: q[v] for i, v in z.items()}; fijo = next((k for k, v in enumerate(lv) if v >= (3, PISO)), len(lv))
    c, v, cuenta = corta(E, nv, fijo); antes = [next((k for k, u in enumerate(lv) if u[0] >= w), len(lv)) for w in CAPAS] + [len(lv)]; print('calle: piezas que se recorren por cuadro al entrar otras: %.0f -> %.0f; niveles por capa %s' % (cuenta(antes), v, [b - a for a, b in zip(c, c[1:])]))
    for i, k in nv.items():
        if k >= fijo: continue
        m = next(m for m in range(len(CAPAS)) if c[m] <= k < c[m + 1]); O[i]['24'], O[i]['25'] = str(CAPAS[m]), str(k - c[m] - 995); s[1 + i] = ','.join(w for p in O[i].items() for w in p)
    open(src, 'w').write(';'.join(s))
if __name__ == '__main__': reparte(sys.argv[1])
