"""tapa.py crudo.txt salida.tap : en cada toma de la cinematica, que piezas se dibujan pero quedan del todo tapadas (detras del coche, de la cara, de la rueda...).
tidy.py las apaga mientras dura esa toma: el juego deja de pintarlas y no cambia nada de lo que se ve."""
import sys, os, json, subprocess; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from noche import tq
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gdsim'); L, OUT = map(os.path.abspath, sys.argv[1:3])
TOMAS = [('frente', tq(48), tq(48, 12)), ('tras', tq(48, 12), tq(49, 8)), ('pista', tq(49, 8), tq(50, 4)), ('mujer', tq(50, 4), tq(50, 10)), ('cabina', tq(50, 10), tq(51, 2)), ('salida', tq(51, 2), tq(51, 10)), ('rueda', tq(51, 10), tq(52)), ('arranca', tq(52), tq(52, 8)), ('sale', tq(52, 8), tq(53)), ('derrape', tq(55), tq(55, 11))]
def mide(q):
    n, a, b = q; f = f'{OUT}.{n}'; subprocess.run(['./gdsim_visg', '--level', L, '--t0', '%.4f' % (a + .012), '--t1', '%.4f' % (b - .046), '--fps', '80', '--w', '1008', '--h', '432', '--vis', f, '--dib', '--out', '/dev/null'], cwd=D, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    T = []; dib = 0
    for l in open(f):
        i, _, m, s, v, d = l.split()
        if int(d): dib += 1; (T.append(int(i)) if int(v) == 0 and float(s) < 1 else None)
    os.remove(f); os.remove(f + '.grad') if os.path.exists(f + '.grad') else None; return n, a, b, T, dib
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(mide, TOMAS))
    json.dump([(n, round(a, 4), round(b, 4), T) for n, a, b, T, _ in R], open(OUT, 'w')); [print(f'{n:8} {a:7.2f}-{b:7.2f} dibujadas {d:6} tapadas {len(T):6}') for n, a, b, T, d in R]
