"""Trazado de personas: tonos planos con luz de contorno."""
from persona import *; from traza import *
NOM = {21: 'piel', 22: 'ropa', 23: 'pantalon', 24: 'zapato', 25: 'pelo', 26: 'camiseta', 27: 'gorra', 28: 'objeto', 29: 'ojos', 30: 'labios'}
def tono(g, rim=(-.8, .35, .5), rim2=(.9, .3, .3), key=(.2, .6, -.8), amb=.08, k1=1.0, k2=.55, kd=.26):
    N = g.n; e = 1 - g.nv; return amb + kd * np.clip(N @ U(key), 0, 1) + k1 * np.clip(N @ U(rim), 0, 1) ** 1.5 * (.22 + e ** 1.2) + k2 * np.clip(N @ U(rim2), 0, 1) ** 2 * (.15 + e ** 1.5)
def caja(V, cam, mg=2): q = V[(V - cam.p) @ cam.d > .05] if not cam.ortho else V; S = cam(q); return (math.floor(S[:, 0].min() - mg), math.floor(S[:, 1].min() - mg), math.ceil(S[:, 0].max() + mg), math.ceil(S[:, 1].max() + mg))
def gente(M, cam, res=8, tol=.3, amin=2.0, umbral=(.30, .56), tonos=(.10, .34, .72), luz=None, D=None, win=None, pre='', occ=None, sm=.3, corte=None):
    """traza una figura. occ: malla que la tapa (coche) para recortar lo que no se ve."""
    V = M.join()[0]; win = win or caja(V, cam)
    if occ is not None: A_ = Mesh(); A_.merge(M); A_.merge(occ); M = A_
    g = GBuf(M, cam, win, res); on = (g.id >= 0) & np.isin(g.m, list(NOM)); on = on & (g.p[..., 1] > corte) if corte is not None else on; T = tono(g, **(luz or {})); D = D or Dib(); levels(D, g, T, on, pre + 'silueta', (), (.02,), tol, amin)
    for m, n in NOM.items():
        k = on & (g.m == m)
        if k.sum() < (.25 if m > 28 else amin * .5) * res * res: continue
        if n == 'objeto': levels(D, g, T, k, pre + n, (), (1,), tol * .7, amin * .3)
        elif n in ('ojos', 'labios'): levels(D, g, T, k, pre + n, (), (.5,), tol * .5, .25)
        else: levels(D, g, T, k, pre + n, umbral, tonos, tol, amin * (.6 if n in ('piel', 'zapato') else 1), sm=sm)
    return D, g
def puesto(M, x, z, yaw=0, y=0, k=1.0): return M.moved(yaw=yaw, pos=(x, y, z), k=k)
