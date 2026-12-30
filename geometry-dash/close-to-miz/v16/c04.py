"""c04.py: corte de la calle y cloaca -> piezas."""
from ajusta17 import *
from concurrent.futures import ThreadPoolExecutor
# nombre: (piezas, px, abajo, saturacion)
N = dict(corte=(700, 2.2, 110, .82), clo_pared=(760, 2., 24, .8), clo_hondo=(200, 2., 24, .8), clo_canal=(60, 2., 24, .8), c_piso=(260, 2., 90, .85), c_poza3=(110, 2.4, 90, .85), c_techo=(330, 2., -160, .8), c_tubo=(110, 2.4, 4, .85), c_tubo1=(80, 2.4, 4, .85), c_tambo=(60, 2.4, 4, .85), c_reja3=(80, 2.4, 4, .9), c_reja2=(56, 2.4, 4, .9), c_cuelga=(70, 2.4, -132, .85))
def uno(k): n, px, ab, sa = N[k]; hace(k, sat(lee('m_' + k), sa), n, px, its=90, cand=32, lama=.3, mx=130, abajo=ab)
if __name__ == '__main__':
    q = sys.argv[1:] or list(N)
    with ThreadPoolExecutor(4) as E: list(E.map(uno, q))
