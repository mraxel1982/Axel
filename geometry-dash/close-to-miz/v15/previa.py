"""Justo antes de la cinematica (83.90-91.40 s): el cubo corre de noche por la calle mojada. Aqui estan la camara del tramo, los tintes, la luz de lo que se juega y el anillo de entrada;
los lugares los dibujan calle15.py y los demas *15.py; lo que se toca, juego14.py."""
from cine import *
from carrera import copa, arbol
import json
YT, YB = 825, 742                                                              # techo de las plataformas y borde de la calle
T0, TF = 83.90, 91.40
PLAT = ((31740, 32023), (32237, 32442), (32453, 32627), (32852, 33073), (33082, 33190), (33613, 33813), (33825, 33961))
PINCHOS = (32425.8, 32611.3, 33056.3, 33797.3, 33945.6)
SIERRAS = ((32328.0, 902.7), (32959.1, 876.2), (33701.0, 910.7))
FIL, FIB = (1, .15, .27), (.96, .88, .90)                                      # filos: rojo neon y blanco
class Lugar:
    """un sitio de fondo: capas de malla con profundidad. par[capa] = cuanto sigue a la camara (1 = lejisimos)."""
    def __init__(s, sh, nom, t0, t1, par, e=1.05, dy=0, seed=3, fondo=(.030, .026, .042)):
        L, T = sh.L, sh.T; s.dy = dy; s.sh, s.L, s.T, s.nom, s.t0, s.t1, s.par, s.e = sh, L, T, nom, t0, t1, par, e; s.g = L.group(); T.toggle(.05, s.g, False); T.toggle(t0, s.g, True); T.toggle(t1, s.g, False); s.dx = L.x(t1) - L.x(t0); s.la = Lay(L, L.cam(t0 - .04)[1:3], [s.g], zl=-5, ch=L.channel(red(1))); s.k = Ink(s.la, -990); s.G = {}; s.rnd = random.Random(seed); s.lz = Noche(L); s.n = 0; s.k.rect(0, 0, 1000, 460, fondo, gr=s.grupo(1.0))
    def grupo(s, k):
        k = round(k, 3)
        if k not in s.G: g = s.G[k] = s.L.group(); s.T.follow(s.t0 - .04, g, k, 1, s.t1 - s.t0 + .06)
        return s.G[k]
    def off(s, k): return (1 - k) * s.dx / 2                                    # a mitad del lugar cada capa esta en su sitio
    def ink(s, k, **q): return s.k.sub(gr=s.grupo(k), **q)
    def al(s, v): return veladura(s.sh, v)
    def luz(s, q, x, y, rx, ry, c, v=.42, gr=None): return q.glow(x, y, rx, ry, c, ch=s.al(v), **({'gr': gr} if gr else {}))
    def vent(s, k): w = 420 + abs(1 - k) * s.dx / 2 + 6; return (-w, -196, w, 196)
# ---------------------------------------------------------------- piezas del juego (en coordenadas del nivel)
def lados(a, b, n):
    """angulos de una elipse para que n cuerdas se separen todas lo mismo de la curva: el paso va con la raiz de la velocidad."""
    m = 720; W = [0.]
    for i in range(m): u = 2 * math.pi * (i + .5) / m; W.append(W[-1] + math.hypot(a * math.sin(u), b * math.cos(u)) ** -.5)
    R, j = [], 0
    for i in range(n + 1):
        w = W[-1] * i / n
        while j < m - 1 and W[j + 1] < w: j += 1
        R.append(2 * math.pi * (j + (w - W[j]) / (W[j + 1] - W[j])) / m)
    return R
def anillo(sh, x, y, t, lz, rnd, ta, rx=19, ry=52, blanco=False):
    """portal: aro al rojo blanco delante, llanta oscura detras y pedacitos flotando. El cubo pasa por en medio: media pieza va detras de el y media delante."""
    L, T = sh.L, sh.T; g, fr, on, ra, ce = (L.group() for _ in range(5)); ve = lambda v: veladura(sh, v); ch = L.channel(red(1)); T.toggle(.05, g, False); T.toggle(ta, g, True); T.toggle(t - .024 if blanco else t + .60, g, False); la = Lay(L, (x, y), [g], zl=1, ch=lz.n); A = Ink(la, 700); B = Ink(la.sub(zl=5), 100); o = la.put(GLOWS, 0, 0, .05, .05, (0, 0, 0), gr=[fr, on, ra, ce]); o['135'] = '1'; N = 22; E = lambda a, b, u, dx=0: (dx + a * math.cos(u), b * math.sin(u))
    NE = (.62, .60, .72) if blanco else FIL; T3 = ((-1.5, 4.2, (.52, .50, .62), 0), (-2.2, 2.2, (.86, .85, .94), 1), (-1.3, 1.1, (1, 1, 1), 2)) if blanco else ((-1.5, 4.2, (.98, .10, .22), 0), (-2.2, 2.2, (1, .42, .50), 1), (-1.3, 1.1, (1, .93, .93), 2)); P2 = ((.95, .94, 1), (.40, .38, .48)) if blanco else ((1, .16, .28), (.42, .05, .12))
    A.glow(0, 0, rx * 2.9, ry * 1.75, NE, ch=ve(.30)); A.disc(15, 0, rx + 3, (.020, .016, .024), ry=ry + 3); [A.disc(d, 0, rx - 1, (.013 + .004 * i, .010, .016), ry=ry - 1) for i, d in enumerate((11, 5))]; A.disc(0, 0, rx - 1, (.050, .046, .062) if blanco else (.060, .012, .024), ry=ry - 1, ch=ve(.76)); A.glow(-2, 0, rx * .9, ry * .8, NE, ch=ve(.30))
    for i in range(N):                                                         # llanta: tacos por fuera, y el aro en tres tonos
        u, v = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N; m = (u + v) / 2; q = B if math.cos(m) > 0 else A
        if math.cos(m) > -.25:
            q.z = max(q.z, 100 if q is B else 0); p = [E(rx + 1, ry + 1, u, 3), E(rx + 1, ry + 1, v, 3), E(rx + 3, ry + 3, v, 17), E(rx + 3, ry + 3, u, 17)]; q.quad(*p, (.050, .040, .054) if i % 2 else (.098, .080, .104)); a, b = u + .05, v - .05; q.quad(E(rx + 3, ry + 3, a, 16), E(rx + 3, ry + 3, b, 16), E(rx + 8, ry + 8, b, 15), E(rx + 8, ry + 8, a, 15), (.075, .060, .080)) if i % 2 else None
    V = lados(rx, ry, 34)
    for r0, r1, c, z in T3:
        for u, v in zip(V, V[1:]): v += (v - u) * .04; q = B if math.cos((u + v) / 2) > 0 else A; q.z = (400 if q is B else 760) + z; q.quad(E(rx + r0, ry + r0 * 1.5, u), E(rx + r0, ry + r0 * 1.5, v), E(rx + r1, ry + r1 * 1.5, v), E(rx + r1, ry + r1 * 1.5, u), c, ch=ch)
    B.z = 410; [B.disc(*E(rx + 5, ry + 6, u, 13), 2.6, P2[0] if blanco else (1, .34, .44), ch=ch) for u in (1.05, .30, -.42, -1.1)]; q = A.sub(gr=fr, z=770)
    for i in range(15): a = rnd.uniform(.35, 1.65) * math.pi if i < 11 else rnd.uniform(-.4, .4) * math.pi; d = rnd.uniform(1.22, 1.95); s_ = rnd.uniform(1.5, 4.0) * (1.25 - .3 * d); X, Y = rx * 1.2 * d * math.cos(a), ry * (.82 + .22 * d) * math.sin(a); q.rect(X, Y, 2 * s_, 2 * s_, mix(*P2, rnd.random()), rot=rnd.choice((0, 0, 14, 30)), ch=ch)
    # se acerca: los pedacitos giran despacio; al cruzar: estallan, sale una onda y barridos de luz
    T.rot(ta, fr, ce, 70, t - ta + .5); T.color(t - .20, ch, red(1.5), .20); T.scale(t, fr, ce, 2.5, 2.5, .50, 3, 2.4); T.alpha(t + .08, g, 0, .22); q = Ink(la.sub(zl=5), 500).sub(gr=on); q.z += 1
    q._c(q.la.put(3636, 0, 0, rx / 25, ry / 25, None, **q._kw(dict(ch=ve(.58)))), (.94, .93, 1) if blanco else (1, .62, .68))
    T.toggle(.05, on, False); T.toggle(t, on, True); T.scale(t, on, ce, 4.6, 3.8, .46, 3, 2.2); q = Ink(la.sub(zl=5), 520).sub(gr=ra); T.toggle(.05, ra, False); T.toggle(t - .02, ra, True); T.scale(max(.06, t - .5), ra, ce, .22, 1, 0)
    for i in range(9): Y = rnd.uniform(-.92, .92) * ry; w = rnd.uniform(.4, 1) * 250 * (1.15 - abs(Y) / ry * .6); h = rnd.uniform(.7, 2.2); X = rnd.uniform(-40, 60); q.z += 1; q.quad((X - w, Y), (X, Y - h), (X + w, Y), (X, Y + h), (1, .90, .90) if blanco or not i % 3 else (1, .30, .40), ch=ve(.58 if i % 3 else .42))
    T.scale(t - .02, ra, ce, 4.6, 1, .16, 3, 2); return ch
class LuzJuego(Noche):
    def __init__(s, L): super().__init__(L); s.n = L.channel(red(1))
# ---------------------------------------------------------------- fuera el planeta
PLANETA = {3328, 3329, 3331, 3332, 3333, 3336, 3337, 3422, 6294, 6295, 6296, 6297, 6298, 6299, 6300, 6301, 6302, 6303, 6304, 3717, 3879, 3881} | set(range(3618, 3705))
ORILLAS, BORDES = {6591, 6610, 6523}, {6405, 6428, 6430, 6433, 6525, 6528, 6530, 6532}      # luces azules de los lados de la pantalla: pulsos y piezas
def planeta_fuera(sh):
    """al cruzar el primer anillo el planeta desaparece de verdad: una sola orden lo apaga y se quitan todos los triggers que lo seguian moviendo a escondidas."""
    L, T = sh.L, sh.T; xa, xb = L.x(T0 - .005), L.x(TF + .06); TG = lambda o: o['1'] in TRIG or (o['1'].isdigit() and 2904 <= int(o['1']) <= 2925); gi = lambda o, k: int(f(o, k))
    P = [o for o in L.objs + L.new if not TG(o) and PLANETA & set(groups(o))]; ids = {id(o) for o in P}; U, C, M = {}, {}, {}
    for o in L.objs + L.new:
        if TG(o):
            for g in groups(o): M.setdefault(g, []).append(o)
            if o['1'] != '2903': continue
        k = id(o) in ids or o['1'] == '2903'
        if not TG(o): [U.setdefault(g, set()).add(k) for g in groups(o)]
        for q in ('21', '22'):
            if q in o: C.setdefault(gi(o, q), set()).add(k)
    def nada(o, h=0):
        i = o['1']
        if i in ('901', '1346', '2067', '1347', '1007', '1049') or (i == '1006' and o.get('52') == '1'): return U.get(gi(o, 51)) == {True}
        if i == '1006': return C.get(gi(o, 51)) == {True}
        if i == '899': return C.get(gi(o, 23)) == {True} or gi(o, 23) == 435
        if i == '1268' and gi(o, 51) in ORILLAS: return True
        if i == '1268': return h < 6 and gi(o, 51) in M and all(nada(q, h + 1) for q in M[gi(o, 51)])
        return False
    g = L.group(); T.toggle(T0, g, False); B7 = tq(56)
    L.objs[:] = [o for o in L.objs if not (o['1'] == '1049' and o.get('62') != '1' and gi(o, 51) in BORDES and T0 < L.t(f(o, 2)) < B7)]; [T.toggle(T0, q, False) for q in (6405, 6430)]; T.toggle(B7 + .02, 6405, True)      # apagadas durante toda la noche
    for o in P:
        G = groups(o); assert len(G) < 10, o; o['57'] = '.'.join(map(str, G + [g]))
    ini = {gi(o, 209): f(o, 2) for o in L.objs if o['1'] == '2903' and o.get('208') != '1'}; fin, n, m = set(), 0, 0
    for o in L.objs + L.new:
        if not TG(o) or o.get('62') == '1' or o.get('11') == '1': continue
        x = f(o, 2); d = max(f(o, 10), f(o, 45) + f(o, 46) + f(o, 47))
        if o['1'] == '2903' and x >= xa - 400 and gi(o, 209) in ini and (xa <= x < xb if o.get('208') == '1' else xa <= x < xb):
            if o.get('208') == '1' and ini[gi(o, 209)] < xa: o['2'] = num(xa); m += 1
            else: fin.add(id(o)); n += 1
            continue
        if xa <= x < xb and nada(o): fin.add(id(o)); n += 1
        elif L.x(70) < x < xa and L.t(x) + d > T0 + .06 and o['1'] in ('901', '1346', '1347', '2067') and nada(o):
            k = (T0 + .03 - L.t(x)) / d
            if o['1'] == '1347' or '30' not in o:                          # movimientos parejos: se cortan en el anillo sin que cambie nada de lo que se ve
                o['10'] = num(round(d * k, 3)); m += 1
                for q in ('28', '29', '68'):
                    if q in o and o['1'] != '1347': o[q] = num(round(f(o, q) * k, 3))
    L.objs[:] = [o for o in L.objs if id(o) not in fin]; L.new[:] = [o for o in L.new if id(o) not in fin]; print('planeta fuera: objetos', len(P), 'triggers quitados', n, 'cortados', m)
def camara(sh):
    """camara nivelada que respira con el bombo y al final empuja hacia el ultimo anillo. Fuera la despedida del planeta: alejarse, bajar y girar."""
    L, T = sh.L, sh.T; fin, dy = set(), 0
    for o in L.objs:
        t = L.t(f(o, 2)) if o['1'] in ('901', '1913', '2015') else 0
        if o['1'] == '901' and o.get('51') == '21' and 90.20 < t < 91.30: fin.add(id(o)); dy += f(o, 29)
        elif (o['1'] == '1913' and 90.20 < t < 90.30) or (o['1'] == '2015' and 83.70 < t < 91.50): fin.add(id(o))
    L.objs[:] = [o for o in L.objs if id(o) not in fin]; T.move(tq(48) + .10, 21, 0, dy, 0); T.at(2015, T0, k68=0, k10=0); T.zoom(90.26, .97, 1.10, 2, 1.5); print('camara: quitados', len(fin), 'bajada', round(dy, 1))
ORBES = set(range(3783, 3799)) | set(range(3851, 3871)) | set(range(6154, 6159)) | {3879, 3880, 3881, 3882}      # adornos de los orbes viejos, su polvo y el anillo azul de la entrada
CALLE = ('calle15.fondo', 'lejos15.lejos', 'calle15.suelo', 'medio15.medio', 'cruce15.cruce', 'callejon15.callejon', 'muelle15.muelle', 'casas15.cerca15', 'estacion15.estacion', 'reflejos15.reflejos', 'juego14.juego', 'callejon15.portico15', 'vida15.todo', 'calle15.cuentas')
def tintes(sh):
    """fuera los adornos del juego viejo; quedan dos golpes de luz calida: al cruzar el primer anillo y al cruzar el ultimo."""
    L, T = sh.L, sh.T; xa, xb = L.x(T0) - 60, L.x(TF) + 60; n = len(L.objs)
    L.objs[:] = [o for o in L.objs if not (int(f(o, 51)) in ORBES if o['1'] in TRIG else xa < f(o, 2) < xb and ORBES & set(groups(o)))]
    L.objs[:] = [o for o in L.objs if not (o['1'] == '899' and int(f(o, 23)) == 21 and T0 - .02 < L.t(f(o, 2)) < 91.3)]
    for t in (T0, TF): z = t == TF; T.color(t - (.024 if z else .012), 21, (1, .84, .78) if z else (1, .50, .46), 0, .40 if z else .20); T.color(t + (.030 if z else .012), 21, (.60, .16, .13) if z else (.55, .10, .12), .20 if z else .18, 0)
    print('tintes: piezas viejas fuera', n - len(L.objs))
def previa(sh):
    """la calle entera, entre la escena del planeta y la cinematica (calle.py y sus hermanos)."""
    import importlib; from calle import Calle; from calle_juego import quita_viejo
    planeta_fuera(sh); camara(sh); tintes(sh); L = sh.L; quita_viejo(L); C = Calle(sh)
    for q in CALLE: m, fn = q.split('.'); n0 = len(L.new); getattr(importlib.import_module(m), fn)(C); A = L.new[n0:]; print(f'  {q:24} objetos {sum(o["1"] not in TRIG for o in A):5} triggers {sum(o["1"] in TRIG for o in A):4}')
    C.enlaza()
