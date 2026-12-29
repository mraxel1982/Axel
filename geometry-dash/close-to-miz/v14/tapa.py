"""tapa.py crudo.txt salida.tap : en cada tramo de la calle y en cada toma de la cinematica, que piezas se dibujan sin que se alcancen a ver: tapadas (detras del coche, de la cara,
de la rueda...) o tan chicas que no llegan a MIN puntos en una pantalla de 1008x432. En los recuerdos, que van detras de un velo oscuro mientras se juega, el limite es mas alto.
tidy.py las apaga mientras dura ese tramo: el juego deja de pintarlas y la imagen queda igual."""
import sys, os, json, subprocess; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from noche import tq
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gdsim'); L, OUT = map(os.path.abspath, sys.argv[1:3])
MIN = {'recuerdo': 6}; AU = os.environ.get('AUTOR', ''); LETRA = {i for i, l in enumerate(open(AU)) if {'corona', 'letra', 'texto'} & set(l.strip().split('<'))} if AU else set()      # de una corona o una letra no se quita un pedazo por ser chico
TOMAS = [(f'calle{i}', tq(44 + i), tq(45 + i)) for i in range(4)] + [('frente', tq(48), tq(48, 12)), ('tras', tq(48, 12), tq(49, 8)), ('pista', tq(49, 8), tq(50, 4)), ('mujer', tq(50, 4), tq(50, 10)), ('cabina', tq(50, 10), tq(51, 2)), ('salida', tq(51, 2), tq(51, 10)), ('rueda', tq(51, 10), tq(52)), ('arranca', tq(52), tq(52, 8)), ('sale', tq(52, 8), tq(53)), ('caza', tq(53), tq(53, 8)), ('lado', tq(53, 8), tq(54, 4)), ('rebasa', tq(54, 4), tq(55)), ('derrape', tq(55), tq(55, 11)), ('recuerdo', tq(69), tq(70))]
def corre(f, a, b):
    """{pieza: puntos que aporta en su mejor cuadro} de lo que se dibuja entre a y b."""
    subprocess.run(['./gdsim_visg', '--level', L, '--t0', '%.4f' % a, '--t1', '%.4f' % b, '--fps', '80', '--w', '1008', '--h', '432', '--vis', f, '--dib', '--out', '/dev/null'], cwd=D, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    R = {int(q[0]): float(q[3]) for q in map(str.split, open(f)) if int(q[5])}; os.remove(f); os.remove(f + '.grad') if os.path.exists(f + '.grad') else None; return R
def mide(q):
    """T: lo que no se ve en la toma. C: lo mismo, pero contando tambien sus ultimos dos cuadros (para lo que se puede quedar apagado de ahi en adelante)."""
    n, a, b = q; f = f'{OUT}.{n}'; m = MIN.get(n, 1.5); R = corre(f, a + .012, b - .046); fin = corre(f, b - .046, b - .022)
    M = lambda i: min(m, 1.5) if i in LETRA else m; T = [i for i, s in R.items() if s < M(i)]; return n, a, b, T, [i for i in T if fin.get(i, 0) < M(i)], len(R)
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(mide, TOMAS))
    json.dump([(n, round(a, 4), round(b, 4), T, C) for n, a, b, T, C, _ in R], open(OUT, 'w')); [print(f'{n:8} {a:7.2f}-{b:7.2f} dibujadas {d:6} no se ven {len(T):6}') for n, a, b, T, C, d in R]
