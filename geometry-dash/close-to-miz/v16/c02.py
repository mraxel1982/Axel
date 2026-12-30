"""c02.py: las cosas del malecon -> piezas."""
from ajusta17 import *
from concurrent.futures import ThreadPoolExecutor
AB = dict(muro=126, baranda=8, farol=10, banca=8, maceta=8, arbol=8, cono=5, valla=6, varilla3=6, varilla2=6, tambo=5, cajon1=5, cajon2=5, jersey=5, tubos=5, tapa=6)
N = dict(muro=430, baranda=190, farol=120, arbol=430, banca=70, maceta=120, cono=34, valla=70, varilla3=110, varilla2=80, tambo=46, cajon1=60, cajon2=95, jersey=90, tubos=150, tapa=120)
def uno(k): I = lee('m_' + k); hace('m_' + k, I, N[k], 2.4, its=90, cand=32, lama=.3, mx=130, abajo=AB[k])
if __name__ == '__main__':
    q = sys.argv[1:] or list(N)
    with ThreadPoolExecutor(4) as E: list(E.map(uno, q))
