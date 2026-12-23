"""Dibujos de la persecucion (escena 2): los dos coches vistos desde atras y los reflejos de las farolas que les pasan por encima."""
from auto import *; import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else '../arte/'
def barrido(n, x0, w=.16):
    """reflejos de farola que recorren el coche de delante hacia atras: n fases -> tags luz0..luz(n-1)"""
    def f(g, m, T, D):
        z = g.p[..., 2]; ch = m == 1
        for i in range(n):
            c = z.max() - (z.max() - z.min() + .6) * (i + .5) / n; b = np.exp(-((g.p[..., 2] - c) / w) ** 4) * (g.n[..., 1] > .25) + np.exp(-((g.p[..., 2] - c) / (w * 1.3)) ** 4) * (np.abs(g.n[..., 0]) > .5) * (g.p[..., 1] > .5); levels(D, g, b, ch, f'luz{i}', (.45,), (.9,), .4, 5, base=False, sm=.5)
    return f
if __name__ == '__main__':
    cam = Cam((0, 1.05, 0), f=300); k = dict(tonos=(.08, .20, .38, .70), umbral=(.15, .30, .56)); w = []
    for nm, pos, yaw, tol, am in (('tras1', (-1.75, 0, 7.4), 0, .42, 5.0), ('tras2', (2.35, 0, 9.6), 0, .42, 4.6)):
        D, g, m = coche(None, cam, res=10, pos=pos, yaw=yaw, tol=tol, amin=am, extra=barrido(5, pos[0]), simple=True, fins=False, light=dict(key=(-.3 if pos[0] < 0 else .3, .7, .1)), **k); D.save(OUT + nm + '.json'); print(nm, 'win', g.win, 'piezas', D.n(), {t: sum(len(z.get('T', ())) for z in D.L if z['tag'] == t) for t in dict.fromkeys(q['tag'] for q in D.L)})
    # vista de lado (escena 2b): sin ruedas, que van aparte y giran
    U_ = 38; cam = Cam((40, .62, 0), look=(0, .62, 0), f=U_, ortho=True)
    for nm, tol, am in (('lado', .42, 5.0),):
        D, g, m = coche(None, cam, res=10, wheels=False, tol=tol, amin=am, simple=True, light=dict(key=(.7, .7, .1), amb=.08), **k); D.save(OUT + nm + '.json'); print(nm, 'win', g.win, 'piezas', D.n())
