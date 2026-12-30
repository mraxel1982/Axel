"""c09.py: casas al anochecer y fiesta -> piezas."""
from ajusta17 import *
C = dict(h_club=(520, 1.7, 4), h_fila=(640, 1.6, None), h_arbs=(200, 1.6, None), h_cerca=(420, 1.9, None), h_suelo=(110, 2.1, 120), h_seto=(90, 2.6, 4), h_seto2=(140, 2.6, 4), h_botes=(70, 2.6, 4), h_carro=(150, 2.6, 4), h_rosal=(80, 2.6, 4), h_asador=(36, 2.6, 4), h_pilar=(34, 2.6, 4), d_escena=(980, 1.6, None), d_piso=(80, 2.0, 120), d_col=(210, 1.7, None), d_case=(60, 2.7, 4), d_case2=(70, 2.7, 4), d_subs=(90, 2.7, 4), d_torre=(84, 2.7, 4), d_mesa=(44, 2.7, 4), d_copas=(40, 2.7, 4), d_copas2=(30, 2.7, 4), d_lanza=(20, 2.7, 4))
def uno(k):
    n, px, ab = C[k]; kw = {}
    if ab is not None: c = k in ('h_suelo', 'd_piso'); kw = dict(abajo=ab + (MG / px if c else 0), **(dict(corta=5) if c else {}))
    Lm = lee(k); f = dict(h_suelo=.60, h_cerca=.80, h_club=.70, h_pilar=.8, h_seto=.85, h_seto2=.85).get(k, 1.); Lm[..., :3] *= f
    return hace(k, Lm, n, px, its=70, cand=28, lama=.22, mx=170 if n > 300 else 130, **kw)
if __name__ == '__main__': [uno(k) for k in sys.argv[1:]]
