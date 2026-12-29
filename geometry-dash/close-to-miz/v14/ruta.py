"""Recorrido del cubo en la calle de noche (83.90-91.40 s): cada golpe de la cancion es un salto, un pad, un orbe o una caida."""
from fisica import *
from song import tq
def ruta(L):
    X = lambda u: L.x(tq(44, u)); R, B1, B2 = 795., 825., 855.; pin = []; blo = []
    plat = [(31806., X(4) + 13, B1), (X(9.45), X(12.85), B1), (X(14.6), X(22.75), B2), (X(22.75), X(30.35), B1), (X(42.6), X(50.65), B1), (X(57.7), X(60.9), B1)]
    s = lambda c, n, y, p=20.: [(c + (i - (n - 1) / 2) * p, y) for i in range(n)]
    PI = s(X(6.0), 2, R) + s(X(11.15), 4, B1, 21) + s(X(21.75), 3, B2) + s(X(29.65), 2, B1) + s(X(38.0), 13, R, 22) + s(X(49.75), 3, B1) + s(X(53.85), 2, R) + s(X(59.3), 4, B1, 21)
    pads = [(X(8), R + 2.5, '35'), (X(32), R + 2.5, '35'), (X(56) + 27.5, R + 2.5, '35')]; orb = [(X(12), 906., '36'), (X(36), 906., '36'), (X(40), 877., '36'), (X(60), 906., '36')]
    clics = [X(u) for u in (4, 12, 20, 28, 36, 40, 48, 52, 60)]
    return dict(X=X, R=R, plat=plat, pin=PI, pads=pads, orb=orb, clics=clics, aro=(X(0.76), X(63.76)))
def mundo(r, e=.72):
    """cajas que el juego usa de verdad."""
    B = [(a, b, 600., y) for a, b, y in r['plat']] + [(31900., r['X'](63.4), 600., r['R'])]; P = [(x - 3 * e, x + 3 * e, y + 15 * e - 6 * e, y + 15 * e + 6 * e) for x, y in r['pin']]; return Mundo(B, P, r['pads'], r['orb'])
if __name__ == '__main__':
    from core import Level
    L = Level(); r = ruta(L); M = mundo(r); X = r['X']; v, ev, tr = corre(M, 31940., 840., r['clics'], X(63.76), suelo=True, traza=True); print('vivo' if v else 'MUERE')
    for e in ev: print(e[0], 'u=%.2f' % ((e[1] - X(0)) / (X(1) - X(0))), e[1:], end=' | ')
    print('\nfinal y', round(tr[-1][1], 1)); print('margen (adelantar, atrasar) ms:', margenes(M, 31940., 840., r['clics'], X(63.76), suelo=True))
