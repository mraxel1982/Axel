"""dificil17.py t0 t1 y va:vb [paso] : que tan justo es cada salto. En ventanas de 1 s se inflan solo los obstaculos de esa ventana y se ve hasta cuanto sigue habiendo camino. Lista las que aguantan menos de `tope` unidades por lado."""
import os
from ruta17 import *
import nivel17, io, contextlib, copy
from multiprocessing import Pool
def corre(q):
    i, a, b, m = q; N = copy.copy(M); xa, xb = L.x(a) , L.x(b); N.M = [(x0 - m, x1 + m, y0 - m, y1 + m) if x1 > xa and x0 < xb else (x0, x1, y0, y1) for x0, x1, y0, y1 in M.M]; N.lista(); r = camino(N, L, T0, min(T1, b + 2.5), Y, modo='cubo', golpes=G_); return i, m, r['vivo'], r.get('t')
if __name__ == '__main__':
    with contextlib.redirect_stdout(io.StringIO()): L, M, LU = nivel17.arma(os.path.dirname(os.path.abspath(__file__)) + '/sal/df%d.txt' % os.getpid())
    T0, T1, Y = map(float, sys.argv[1:4]); va, vb = map(float, sys.argv[4].split(':')); w = float((sys.argv[5:] + ['1'])[0]); G_ = [Bt(b / 2) for b in range(0, 660)]; V = [(va + i * w, min(vb, va + i * w + w)) for i in range(int(math.ceil((vb - va) / w)))]; bien = {i: 0 for i in range(len(V))}; vivos = set(bien)
    with Pool(3) as p:
        for m in (2, 4, 6, 9):
            R = p.map(corre, [(i, *V[i], m) for i in sorted(vivos)], 1)
            for i, m_, ok, t in R:
                if ok: bien[i] = m
                else: vivos.discard(i); print('  %.2f-%.2f no aguanta %d (muere en %.2f, x %.0f)' % (*V[i], m, t, L.x(t)), flush=True)
    print('ventanas', len(V), 'que aguantan 9 o mas:', sum(v >= 9 for v in bien.values()))
