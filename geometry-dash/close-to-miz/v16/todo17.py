"""todo17.py SALIDA: arma el nivel completo y corre el robot en las dos mitades (antes de la calle y despues del vidrio); la calle no cambia y la cinematica no se juega."""
from ruta17 import *
if __name__ == '__main__':
    import nivel17
    S = sys.argv[1]; L, M, LU = nivel17.arma(S + '.txt', sys.argv[2:] or None); H1, _ = ruta(M, L, [(0., 84.05)], S + '.c1', y=15.); H2, _ = ruta(M, L, [(106.76, 156.3)], S + '.c2', y=684.); open(S + '.cubo', 'w').write(open(S + '.c1').read() + open(S + '.c2').read())
