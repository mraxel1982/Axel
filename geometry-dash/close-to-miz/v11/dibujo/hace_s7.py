"""Dibujos de la cinematica (escena 7): salida de la carrera."""
from auto import *; from gente import *; from hace_s2 import barrido; import sys, time; from concurrent.futures import ProcessPoolExecutor
OUT = '../arte/'; P5 = dict(tonos=(.07, .17, .32, .52, .80), umbral=(.13, .26, .42, .66)); P4 = dict(tonos=(.08, .20, .40, .74), umbral=(.15, .31, .58), simple=True)
def guarda(n, D): D.save(OUT + n + '.json'); return n, D.n()
C1 = lambda: Cam((0, 1.5, 0), f=420, cx=0, cy=20)
def c1_coches(_):
    r = []
    for n, x in (('c1_azul', -2.55), ('c1_rosa', 2.55)): D, g, m = coche(None, C1(), res=9, pos=(x, 0, 7.6), tol=.60, amin=9, fins=False, light=dict(key=(0, .5, .8), seed=2), **P4); r.append(guarda(n, D))
    return r
def c1_gente(_):
    r = []; L_ = dict(rim=(-.95, .35, .05), rim2=(.95, .35, .05), key=(0, .5, -1), amb=.06, kd=.24, k2=.9)
    M = puesto(fig(POSES['cruzado'], coat='capucha', hair='gorra', head=(-35, 0), h=1.80), -4.55, 6.6, 24); r.append(guarda('c1_el', gente(M, C1(), tol=.54, amin=5, luz=L_)[0]))
    for i, w in enumerate(((.05, .02, 0), (.10, .04, .01), (.15, .03, .02), (.10, .05, .01))): M = puesto(fig(POSES['cadera'], fem=True, hair='largo', wind=w, head=(30, 0), h=1.68), 4.55, 6.6, -14); r.append(guarda(f'c1_ella{i}', gente(M, C1(), tol=.54, amin=5, luz=L_)[0]))
    return r
def c1_gestos(_):
    """los pilotos se miran: el voltea y asiente; ella voltea y saluda con el brazo en alto."""
    r = []; L_ = dict(rim=(-.95, .35, .05), rim2=(.95, .35, .05), key=(0, .5, -1), amb=.06, kd=.24, k2=.9)
    for i, (y, p) in enumerate(((10, 0), (80, 0), (80, -13))): M = puesto(fig(POSES['cruzado'], coat='capucha', hair='gorra', head=(y, p), h=1.80), -4.55, 6.6, 24); r.append(guarda(f'c1_el{i + 1}', gente(M, C1(), tol=.54, amin=5, luz=L_)[0]))
    for n, y, ar, w in (('c1_ellam0', -30, None, (.10, .04, .01)), ('c1_ellam1', -80, None, (.14, .03, .02)), ('c1_ellas0', -62, ((-.55, .85, .1), (-.02, 1, .1)), (.06, .02, 0)), ('c1_ellas1', -62, ((-.55, .85, .1), (-.72, .75, .1)), (.13, .05, .01))): M = puesto(fig(dict(POSES['cadera'], armL=ar) if ar else POSES['cadera'], fem=True, hair='largo', wind=w, head=(y, 0), h=1.68), 4.55, 6.6, -14); r.append(guarda(n, gente(M, C1(), tol=.54, amin=5, luz=L_)[0]))
    return r
def c1_publico(_):
    r = []; rnd = np.random.default_rng(3); cam = Cam((0, 1.1, -8), look=(0, 1.0, 0), f=400); L_ = dict(rim=(-.8, .5, .1), rim2=(.8, .5, .1), amb=.03, kd=.14)
    P = [dict(POSES['arriba'], hair='corto'), dict(POSES['cruzado'], hair='corto', coat='capucha'), dict(POSES['cadera'], fem=True, hair='largo'), dict(armL=((-.4, -1, .1), (.2, .6, .8)), armR=((.4, .75, .2), (.05, 1, .15)), hair='coleta', fem=True, obj='tel'), dict(armL=((-.3, -1, 0), (0, -1, .2)), armR=((.5, .8, .1), (-.2, 1, .1)), hair='gorra', coat='capucha'), dict(POSES['arriba'], hair='corto', obj='tel', h=1.82), dict(armL=((-.6, .5, .3), (.7, .75, .2)), armR=((.6, .5, .3), (-.7, .75, .2)), fem=True, hair='largo')]
    for i, p in enumerate(P): M = fig(p); r.append(guarda(f'pub{i}', gente(M.moved(yaw=rnd.uniform(-20, 20)), cam, res=6, tol=.75, amin=5, umbral=(.34,), tonos=(.07, .46), luz=L_)[0]))
    rnd = np.random.default_rng(3)
    for i, p in enumerate(P):                                                                  # version ligera para verlos de lejos: silueta y ropa
        D = gente(fig(p).moved(yaw=rnd.uniform(-20, 20)), cam, res=6, tol=1.35, amin=11, umbral=(), tonos=(.07,), luz=L_)[0]; D.L = [q for q in D.L if q['tag'] in ('silueta', 'ropa', 'objeto')]; r.append(guarda(f'publ{i}', D))
    return r
def c2_frente(_): D, g, m = coche((-215, -122, 215, 92), Cam((0, .78, -5.55), look=(0, .66, 0), f=640), res=6, yaw=180, tol=.55, amin=8, light=dict(key=(.1, .8, -.4), city=.75, seed=5), tonos=(.06, .13, .24, .38, .56, .82), umbral=(.11, .20, .32, .48, .70), extra=barrido(5, 0, .13)); return [guarda('c2_frente', D)]
CAM3 = lambda: Cam((1.1, 1.32, -6.4), look=(.25, 1.02, 0), f=560)
def c3_coche(_): D, g, m = coche((-360, -170, 360, 190), CAM3(), res=5, pos=(1.65, 0, 1.75), yaw=232, tol=.55, amin=9, steer=-18, light=dict(key=(-.5, .8, -.5), seed=4), **{**P5, 'simple': True}); return [guarda('c3_coche', D)]
def c3_gente(_):
    r = []; car_ = car().moved(yaw=232, pos=(1.65, 0, 1.75)); L_ = dict(rim=(-.95, .3, -.1), rim2=(.95, .3, -.1), key=(-.45, .45, -.75), amb=.10, kd=.44, k1=.75, k2=.7)
    M = puesto(fig(POSES['cruzado'], coat='capucha', hair='gorra', head=(28, -6), h=1.82, lean=(-5, 0)), .32, .10, 196); r.append(guarda('c3_el', gente(M, CAM3(), res=6, tol=.52, amin=5.5, umbral=(.24, .40, .62), tonos=(.12, .30, .52, .84), luz=L_)[0]))
    for i, w in enumerate(((.05, .02, 0), (.11, .05, .01), (.17, .04, .02), (.11, .06, .01))): M = puesto(fig(POSES['cadera'], fem=True, hair='largo', wind=(-w[0], w[1], w[2]), head=(-24, 0), h=1.69), -.72, -.10, 164); r.append(guarda(f'c3_ella{i}', gente(M, CAM3(), res=6, tol=.52, amin=5.5, umbral=(.24, .40, .62), tonos=(.12, .30, .52, .84), luz=L_)[0]))
    return r
def loc(w, pos, yaw): return (A(w, float) - A(pos, float)) @ rot(yaw=yaw)
def c3_choque(_):
    """choque de punos antes de la carrera: medio camino y contacto."""
    r = []; L_ = dict(rim=(-.95, .3, -.1), rim2=(.95, .3, -.1), key=(-.45, .45, -.75), amb=.10, kd=.44, k1=.75, k2=.7); K = dict(res=6, tol=.52, amin=5.5, umbral=(.24, .40, .62), tonos=(.12, .30, .52, .84), luz=L_); C, H = POSES['cruzado'], POSES['cadera']; pe, pa = (.32, 0, .10), (-.72, 0, -.10)
    for i, (e, a_) in enumerate((((.02, 1.12, -.20), (-.44, 1.02, -.30)), ((-.135, 1.16, -.15), (-.285, 1.15, -.17)))):
        M = puesto(fig(dict(C, armL=((-.28, -1, .02), (.06, -.95, .25)), ikR=(loc(e, pe, 196), (.2, -1, -.2))), coat='capucha', hair='gorra', head=(36, -6), h=1.82, lean=(-3, -2)), .32, .10, 196); r.append(guarda(f'c3_elc{i}', gente(M, CAM3(), **K)[0]))
        w = ((.11, .05, .01), (.17, .04, .02))[i]; M = puesto(fig(dict(H, ikL=(loc(a_, pa, 164), (-.2, -1, -.2))), fem=True, hair='largo', wind=(-w[0], w[1], w[2]), head=(-32, 0), h=1.69), -.72, -.10, 164); r.append(guarda(f'c3_ellac{i}', gente(M, CAM3(), **K)[0]))
    return r
def mano(M, c, d, up, sg=1):
    """guante que agarra el volante visto desde el asiento: c centro del agarre, d direccion del aro, up hacia el conductor."""
    d, up = U(d), U(up); s = U(np.cross(d, up)) * sg; P = [('e', c - s * .030 + up * .020, (.036, .044, .026)), ('c', c - s * .012 + d * .038 + up * .026, c - s * .012 - d * .036 + up * .026, .019, .017)]
    solid(M, P, 24, .020, h=.004)
    for i in range(4): a = c + d * (.036 - .0235 * i); solid(M, [('c', a - s * .010 + up * .030, a + s * .020 + up * .026, .0122, .0112), ('c', a + s * .020 + up * .026, a + s * .032 + up * .002, .0112, .010)], 24, .006, h=.0032)
    solid(M, [('c', c - s * .022 + d * .044 + up * .020, c + s * .004 + d * .066 + up * .012, .0145, .012)], 24, .01, h=.0035)
    w = c - s * .064 + up * .030 - A([0, .010, 0]); e = w - s * .17 + up * .10 - A([0, .20, 0]); solid(M, [('c', w + s * .016, w - s * .010, .034, .036)], 27, .01, h=.005); solid(M, [('c', w - s * .006, e, .040, .060)], 22, .02, h=.007)
def c4_manos(_):
    r = []; cam = Cam((0, 0, -1.0), f=640)
    for n, a, sg in (('c4_izq', 160, -1), ('c4_der', 20, 1)): M = Mesh(); t = math.radians(a); c = A([math.cos(t) * .185, math.sin(t) * .185 - .10, 0]); mano(M, c, (-math.sin(t), math.cos(t), 0), (0, 0, -1), 1 if sg < 0 else -1); r.append(guarda(n, gente(M, cam, res=6, tol=.34, amin=2.4, umbral=(.26, .44, .64), tonos=(.10, .26, .46, .80), luz=dict(rim=(-.3, .95, .1), rim2=(.8, .5, .2), key=(0, .75, -.6), amb=.08, kd=.40))[0]))
    return r
def c5_trasera(_): cam = Cam((40, .52, -1.34), look=(0, .52, -1.34), f=250, ortho=True); D, g, m = coche((-330, -132, 392, 175), cam, res=4, wheels=False, tol=.6, amin=10, light=dict(key=(.7, .7, .1), amb=.07, seed=1), **P5); return [guarda('c5_rosa', D)]
CAM6 = lambda: Cam((0, 1.25, 0), f=430, cx=0, cy=10)
def c6_coches(_):
    r = []
    for n, x, y in (('c6_azul', -2.7, 184), ('c6_rosa', 2.7, 176)): D, g, m = coche(None, CAM6(), res=8, pos=(x, 0, 9.2), yaw=y, tol=.46, amin=6, light=dict(key=(0, .9, -.2), seed=6), **P4); r.append(guarda(n, D))
    return r
def c6_salida(_):
    r = []; L_ = dict(rim=(-.98, .2, .0), rim2=(.98, .2, .0), key=(0, .8, -.6), amb=.05, k1=1.2, k2=1.2, kd=.18)
    for i, u in enumerate((0, .28, .55, .8, 1.0)):
        a = -78 + 156 * u; d = lambda s, a: (s * math.cos(math.radians(a)), math.sin(math.radians(a)), .06); M = puesto(fig(dict(armL=(d(-1, a), d(-1, min(88, a + 10 + 16 * math.sin(math.pi * u)))), armR=(d(1, a), d(1, min(88, a + 10 + 16 * math.sin(math.pi * u)))), legL=((-.20, -1, 0), (-.12, -1, 0)), legR=((.20, -1, 0), (.12, -1, 0))), fem=True, hair='coleta', obj='varas', wind=(.05 + .05 * (i % 2), .01, .02), h=1.70), 0, 4.1, 0); r.append(guarda(f'c6_sal{i}', gente(M, CAM6(), res=7, tol=.48, amin=4.6, umbral=(.26, .5), tonos=(.05, .30, .85), luz=L_)[0]))
    return r
if __name__ == '__main__':
    F = [c1_coches, c1_gente, c1_gestos, c1_publico, c2_frente, c3_coche, c3_gente, c3_choque, c4_manos, c5_trasera, c6_coches, c6_salida]; q = sys.argv[1:]; F = [f for f in F if not q or f.__name__ in q]; t = time.time()
    with ProcessPoolExecutor(4) as ex: print([x for r in [ex.submit(f, 0) for f in F] for x in r.result()], round(time.time() - t, 1), 's')
