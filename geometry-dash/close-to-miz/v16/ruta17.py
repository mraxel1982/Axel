"""ruta17.py: comprueba con el robot que cada lugar se puede pasar, con que margen y si los toques caen en los tiempos; escribe el recorrido para las muestras."""
from vida17 import *
def ruta(M, L, tr, sal, y=15., golpes=None, tope=8):
    """tr: [(t0, t1)] tramos seguidos."""
    H = []; g = golpes or [Bt(b / 2) for b in range(0, 660)]; t0 = tr[0][0]; mo, gg, v, su = 'cubo', 1, 0., True
    for a, b in tr:
        t = time.time(); r = camino(M, L, a, b, y, modo=mo, g=gg, v=v, suelo=su, golpes=g); H += r['hist']; c = clics(r['hist']); d = [min(abs(q - x) for x in g) for q in c]
        fuera_en = [round(q, 2) for q, w in zip(c, d) if w > .05]; print(f'  {a:.2f}-{b:.2f} vivo {r["vivo"]}', '' if r['vivo'] else f'MUERE en {r["t"]:.2f} x {r["x"]:.0f} {r["ult"]}', f'{len(c)} toques, fuera de tiempo {sum(q > .05 for q in d)} {fuera_en}, {time.time() - t:.1f}s')
        if not r['vivo']: break
        y, v, su = r['fin']; mo, gg = H[-1][4], H[-1][5]
    open(sal, 'w').write(''.join('%.4f %.2f %.2f %.1f %g\n' % (*h[:4], 0 if any(a < h[0] < b for a, b in M.oculto) else aspecto(M, h)) for h in H)); return H, r
import time, os
def aspecto(M, h): return 1 if h[4] == 'cubo' else 3 if h[4] == 'nave' else 2 + next((c for a, b, c in M.dual if a <= h[0] <= b), 0) / 1e4
if __name__ == '__main__':
    import nivel17
    L, M, LU = nivel17.arma(sys.argv[1] + '.txt', sys.argv[3:] or None); H, r = ruta(M, L, [(float(a.split(':')[0]), float(a.split(':')[1])) for a in sys.argv[2].split(',')], sys.argv[1] + '.cubo', y=float(os.environ.get('Y', 15))); print([round((q - .013) / BEAT, 2) for q in clics(H)])
