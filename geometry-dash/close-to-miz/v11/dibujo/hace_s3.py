"""Publico del concierto (de espaldas, a contraluz) y bailarines cuadro a cuadro de la disco y de la fiesta de coches."""
from hace_s7 import guarda, loc, OUT; from auto import *; from gente import *; import sys, time; from concurrent.futures import ProcessPoolExecutor
CAM_ = lambda: Cam((0, 1.1, -8), look=(0, 1.0, 0), f=400)
def dos(M, cam, res=6, tol=.8, amin=6, corte=None, rim=.36, luz=None, tag='borde'):
    """silueta y un solo tono de luz de contorno (unas 45 piezas). corte: altura (m) por debajo de la que no se dibuja."""
    win = caja(M.join()[0], cam); g = GBuf(M, cam, win, res); on = g.id >= 0
    if corte is not None: on = on & (g.p[..., 1] > corte)
    T = tono(g, **(luz or {})); D = Dib(); o = on & (g.m != 28); levels(D, g, T, o, 'silueta', (), (.02,), tol, amin); levels(D, g, T, o, tag, (rim,), (0, .5), tol, amin * .7, base=False)
    if (on & (g.m == 28)).sum() > 8: levels(D, g, T, on & (g.m == 28), 'objeto', (), (1,), tol * .6, 1)
    return D
def masa(i):
    A2 = POSES['arriba']; L_ = dict(rim=(-.75, .6, .15), rim2=(.75, .6, .15), amb=.02, kd=.10)
    P = [dict(A2, hair='corto', armL=((-.5, .85, .1), (.15, 1, .1)), armR=((.42, .9, .1), (.2, 1, .1))), dict(armL=((-.35, -1, .2), (.3, -.2, .9)), armR=((.30, .95, .1), (.02, 1, .1)), hair='gorra', coat='capucha'), dict(armL=((-.5, .7, .3), (.75, .8, .1)), armR=((.5, .7, .3), (-.75, .8, .1)), fem=True, hair='largo', wind=(.05, .02, 0)),
         dict(armL=((-.4, -1, .1), (.2, .6, .8)), armR=((.35, .85, .3), (-.05, 1, .1)), hair='coleta', fem=True, obj='tel'), dict(armL=((-.7, .7, .1), (-.35, 1, 0)), armR=((.7, .7, .1), (.35, 1, 0)), hair='corto', h=1.84), dict(armL=((-.3, .95, .1), (.05, 1, .1)), armR=((.35, -1, .1), (.1, -.7, .7)), fem=True, hair='coleta', wind=(.06, .04, 0)), dict(armL=((-.4, .5, .5), (.6, .75, .3)), armR=((.4, .5, .5), (-.6, .75, .3)), hair='gorra', h=1.80)]
    if i < 7: M = fig(P[i], cara=False).moved(yaw=(-14, 10, 6, -8, 0, 16, -4)[i])
    else:                                                       # ella subida a sus hombros
        M = fig(dict(armL=((-.45, -.35, .5), (.45, .75, .2)), armR=((.45, -.35, .5), (-.45, .75, .2))), hair='corto', h=1.84, cara=False); N = fig(dict(armL=((-.5, .85, .05), (-.05, 1, .05)), armR=((.5, .85, .05), (.05, 1, .05)), legL=((-.35, -.15, 1), (-.02, -1, -.15)), legR=((.35, -.15, 1), (.02, -1, -.15)), pelvis=(0, 1.70, -.04)), fem=True, hair='largo', wind=(.10, .05, -.02), cara=False, h=1.62); M.merge(N)
    return [guarda(f'mas{i}', dos(M, CAM_(), corte=.55, luz=L_, tol=1.15, amin=9))]
def el_solo(f):
    """chico con gorra: bota y sube el puno."""
    u = (0, 1, 0, 1)[f]; s = (1, 1, -1, -1)[f]; y = .93 - .07 * u; k = .30 * u
    return fig(dict(pelvis=(.03 * s, y, 0), lean=(4 + 5 * u, 4 * s), twist=12 * s, legL=((-.16, -1, k), (-.06, -1, -k * .9)), legR=((.16, -1, k), (.06, -1, -k * .9)), armL=((-.45, .55 if s > 0 else -.6, .35), (.15, 1 if s > 0 else .5, .35)), armR=((.45, .55 if s < 0 else -.6, .35), (-.15, 1 if s < 0 else .5, .35)), head=(8 * s, -6 * u)), coat='capucha', hair='gorra', h=1.80)
def ella_sola(f):
    """chica: caderas y brazos en alto."""
    s = (1, 0, -1, 0)[f]; u = f % 2
    return fig(dict(pelvis=(.07 * s, .93 - .03 * (1 - u), 0), lean=(-2, -9 * s), twist=18 * s, legL=((-.10 - .05 * s, -1, .10 * (s > 0)), (-.02, -1, -.10)), legR=((.10 - .05 * s, -1, .10 * (s < 0)), (.02, -1, -.10)), armL=((-.40, .85, .15), (.25 + .2 * s, 1, .1)), armR=((.40, .85, .15), (-.25 + .2 * s, 1, .1)), head=(-14 * s, -4)), fem=True, hair='largo', wind=(.10 * s, .05 * u, .02), h=1.68)
def pasos(f):
    """chico: paso lateral con brazos sueltos."""
    s = (1, 0, -1, 0)[f]; u = f % 2
    return fig(dict(pelvis=(.05 * s, .92 - .04 * u, 0), lean=(6, 6 * s), twist=-20 * s, legL=((-.26 if s > 0 else -.05, -1, .28 if u else .05), (.05, -1, -.25 if u else 0)), legR=((.26 if s < 0 else .05, -1, .28 if u else .05), (-.05, -1, -.25 if u else 0)), armL=((-.6, -.55, .3 + .3 * s), (.35, .35, .8)), armR=((.6, -.55, .3 - .3 * s), (-.35, .35, .8)), head=(-10 * s, -5)), hair='corto', h=1.78)
def pareja(f):
    """el (azul) y ella (rosa) bailan: ella gira bajo el brazo de el."""
    e_yaw, a_yaw = 78, (-70, 20, 110, 200)[f]; pe, pa = (-.40, 0, 0), (.36, 0, 0); up = (.02, (1.42, 1.94, 1.98, 1.94)[f], -.06); lo = (.02, 1.08, .10); w = ((.02, 0, 0), (.16, .06, .04), (.18, .05, -.02), (.12, .06, .02))[f]; u = f % 2
    H = fig(dict(pelvis=(0, .92 - .03 * u, 0), lean=(3, 3 - 5 * u), legL=((-.14, -1, .10), (-.04, -1, -.08)), legR=((.14, -1, .16 * u), (.04, -1, -.12 * u)), ikL=(loc(up, pe, e_yaw), (-.3, -1, -.1)), ikR=(loc((.0, 1.05, -.16) if f in (0, 2) else (-.62, .98, -.12), pe, e_yaw), (.3, -1, -.3)), head=(0, 2)), hair='corto', h=1.80).moved(yaw=e_yaw, pos=pe)
    S = fig(dict(pelvis=(0, .93 - .02 * (1 - u), 0), lean=(-3, 4 - 7 * u), legL=((-.10, -1, .05), (-.02, -1, -.05)), legR=((.16, -1, .22 * u), (.02, -1, -.20 * u)), **{('ikL' if f in (0, 3) else 'ikR'): (loc(up, pa, a_yaw), (.0, -1, -.4)), ('armR' if f in (0, 3) else 'armL'): (((.5, -.75, .2), (.3, .2, .9)) if f in (0, 3) else ((-.7, -.55, .1), (-.6, .25, .5)))}, head=(0, 0)), fem=True, hair='largo', wind=w, h=1.67).moved(yaw=a_yaw, pos=pa); return H, S
def dj(f):
    """pinchadiscos con cascos detras de la mesa: cabecea, pincha y levanta el brazo."""
    d = f % 2; K = dict(lean=(12 - 6 * d, 3 if f < 2 else -4), head=(-10 if f < 2 else 12, 14 - 16 * d), coat='capucha', hair='gorra', cascos=True, gafas=True, h=1.80, ikL=((-.40, 1.10, .42), (-.6, -.6, -.2)), pelvis=(0, .93 - .02 * (1 - d), 0))
    K.update(dict(ikR=((.36 + .05 * d, 1.10, .44), (.6, -.6, -.2))) if f < 2 else dict(armR=((.52, .70 + .15 * d, .20), (-.05 - .1 * d, 1, .10)))); return fig(**K)
def baila(q):
    n, f = q; K = dict(res=6, tol=.85, amin=7, umbral=(.17, .52), tonos=(.13, .42, .80)); L_ = dict(rim=(-.85, .5, .1), rim2=(.85, .5, .1), key=(.12, .35, -1), amb=.04, kd=.34, k1=.95, k2=.75)
    if n == 'par':
        H, S = pareja(f); D = Dib(); cam = CAM_(); X = Mesh(); X.merge(H); X.merge(S); win = caja(X.join()[0], cam); far, near = (H, S); gente(H, cam, win=win, D=D, luz=L_, **K); gente(S, cam, win=win, D=D, luz=L_, pre='a_', **K); return [guarda(f'par{f}', D)]
    lig = n.endswith('l'); n0 = n; n = n.rstrip('l') if lig else n
    M = dict(bot=el_solo, cad=ella_sola, pas=pasos, dj=dj)[n](f).moved(yaw=dict(bot=168, cad=190, pas=200, dj=176)[n]); return [guarda(f'{n0}{f}', gente(M, CAM_(), luz=L_, corte=1.0 if n == 'dj' else None, **(dict(K, tol=.5, amin=3.5) if n == 'dj' else dict(K, tol=1.35, amin=16) if lig else K))[0])]
if __name__ == '__main__':
    t = time.time(); J = [(masa, i) for i in range(8)] + [(baila, (n, f)) for n in ('bot', 'cad', 'pas', 'par', 'dj') for f in range(4)] + [(baila, (n, f)) for n in ('botl', 'cadl', 'pasl') for f in (0, 2)]; q = sys.argv[1:]; J = [j for j in J if not q or (j[0].__name__ in q)]
    with ProcessPoolExecutor(4) as ex: print([x for r in [ex.submit(a, b) for a, b in J] for x in r.result()], round(time.time() - t, 1), 's')
