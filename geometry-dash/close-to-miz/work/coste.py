"""coste.py NIVEL t0 t1 [ventana .5] [paso 3] : cuanto trabaja el juego en cada ventana (medias por cuadro) y milisegundos calculados"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/gdsim'
N, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); v = float(sys.argv[4]) if len(sys.argv) > 4 else .5; p = int(sys.argv[5]) if len(sys.argv) > 5 else 3
W = []; t = a
while t < b - 1e-6: W.append((t, min(b, t + v))); t += v
def corre(k):
    w = W[len(W) * k // 4:len(W) * (k + 1) // 4]
    if not w: return []
    o = subprocess.run([S + '/gdsim', '--level', N, '--shapes', S + '/shapes.txt', '--coste', '--paso', str(p), '--w', '800', '--h', '360', '--times', ','.join('%.3f,%.3f' % q for q in w)], capture_output=True, text=True).stdout.strip().split('\n')
    return [dict(zip(o[0].split(), map(float, l.split()))) for l in o[1:]]
def ms(r, f=None):  # milisegundos por cuadro: reparto ajustado con capturas del juego real; sale pesimista
    return 7.6 + .27 * r['activas'] / 1e3 + 1.5 * r['corridas'] / 1e3 + 4.0 * r['girar'] * p / 1e4 + 11 * r['estirar'] * p / 1e4 + .7 * r['seguir'] * p / 1e4 + .15 * r['relleno']
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: R = [x for q in ex.map(corre, range(4)) for x in q]
    C = ['activas', 'revisadas', 'entran', 'salen', 'seguir', 'moverE', 'moverC', 'girar', 'estirar', 'seccion', 'relleno', 'sucias', 'corridas', 'buscar']
    print('  t0     t1   ' + ' '.join('%8s' % c[:8] for c in C) + '   ms  fps')
    for r in R: print('%6.2f %6.2f ' % (r['t0'], r['t1']) + ' '.join(('%8.2f' if c == 'relleno' else '%8.1f' if c in ('entran', 'salen') else '%8.0f') % r[c] for c in C) + '  %5.1f %4.0f' % (ms(r), 1000 / max(8.2, ms(r))))
    n = len(R); print('media         ' + ' '.join('%8.1f' % (sum(r[c] for r in R) / n) for c in C) + '  %5.1f' % (sum(ms(r) for r in R) / n))
