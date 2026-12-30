"""tresmonedas.py CUBO : las tres monedas: libres de bloques, y se alcanzan sin morir despues."""
import sys, os, io, contextlib
from moneda17 import *
import nivel17
with contextlib.redirect_stdout(io.StringIO()): L, M, LU = nivel17.arma(sys.argv[1] + '.m%d' % os.getpid())
os.remove(sys.argv[1] + '.m%d' % os.getpid()); cu = lee(sys.argv[1])
for x, y in nivel17.MONEDAS if hasattr(nivel17, 'MONEDAS') else [(8551, 457), (20541, 449), (40480, 671)]:
    choca = [b for b in M.S + M.M if b[0] < x + 20 and b[1] > x - 20 and b[2] < y + 20 and b[3] > y - 20]; c = min(cu[1], key=lambda r: abs(r[1] - x)); print('moneda', (x, y), 't %.2f' % c[0], 'el cubo pasa en y %.0f' % c[2], '| dentro de algo:', len(choca), '| se alcanza y se sigue vivo:', alcanza(M, L, cu, x, y))
