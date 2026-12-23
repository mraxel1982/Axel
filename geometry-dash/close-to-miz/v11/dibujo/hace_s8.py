"""Dibujos ligeros de los coches para las escenas con juego (menos piezas: ahi se ven pequenos y en movimiento)."""
from hace_s7 import *
def r_coches(_):
    r = []; k = dict(simple=True, tonos=(.08, .22, .44, .74), umbral=(.16, .34, .60))
    for n, x in (('r_azul', -2.55), ('r_rosa', 2.55)): D, g, m = coche(None, C1(), res=9, pos=(x, 0, 7.6), tol=1.05, amin=36, fins=False, light=dict(key=(0, .5, .8), seed=2), **k); r.append(guarda(n, D))
    return r
def f_coches(_):
    """de frente, para el tunel: camara baja delante de ellos."""
    r = []; k = dict(simple=True, tonos=(.08, .22, .44, .74), umbral=(.16, .34, .60)); cam = Cam((0, 1.15, 0), f=400, cx=0, cy=0)
    for n, x, z, yaw in (('f_azul', -1.75, 6.6, 180), ('f_rosa', 2.35, 8.6, 180)): D, g, m = coche(None, cam, res=9, pos=(x, 0, z), yaw=yaw, tol=.95, amin=28, fins=False, light=dict(key=(0, .6, -.8), city=.7, seed=4), **k); r.append(guarda(n, D)); print(n, 'win', g.win)
    return r
def l_coche(_):
    """de lado, ligero (pantallas del concierto y recuerdos)."""
    k = dict(simple=True, tonos=(.08, .22, .44, .74), umbral=(.16, .34, .60)); D, g, m = coche(None, Cam((40, .62, 0), look=(0, .62, 0), f=38, ortho=True), res=10, wheels=False, tol=1.0, amin=30, light=dict(key=(.7, .7, .1), amb=.08), **k); return [guarda('r_lado', D)]
if __name__ == '__main__': print([f(0) for f in (r_coches, f_coches, l_coche) if not sys.argv[1:] or f.__name__ in sys.argv[1:]])
