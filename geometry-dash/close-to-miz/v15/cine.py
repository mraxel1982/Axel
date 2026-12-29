"""Escena 7 (91.44-106.68 s), lo comun de la cinematica: deja el tramo sin lo que habia en la v9 (jugador oculto y suelo invisible) y da el temblor del motor y las hojas sueltas."""
from noche import *
B0, B1 = tq(48), tq(56)
def zona(sh):
    """quita el juego viejo de la escena y deja un suelo invisible y recto, sin pinchos; jugador oculto y sin controles."""
    L, T = sh.L, sh.T; a, b = L.x(B0) - 210, L.x(B1) - 12; own = lambda o: any(3918 <= g < 4242 for g in groups(o)); n0 = len(L.objs); keep = []
    for o in L.objs:
        x = f(o, 2); G = groups(o); tr = o['1'] in TRIG
        if tr and o.get('62') != '1' and L.x(B0) - 20 < x < b - 20:
            if o['1'] in ('901', '1347') and o.get('51') == '21': keep.append(o); continue
            if o['1'] == '899' and int(f(o, 23)) in (21, 435, 438, 436) and not (int(f(o, 23)) == 435 and L.x(tq(54)) < x < L.x(B1) - 30): keep.append(o); continue
            if o['1'] == '2903' and o.get('208') == '1': keep.append(o); continue
            if o['1'] in ('1049', '1007', '1347', '901', '2067', '1346') and not (3918 <= int(f(o, 51)) < 4242): keep.append(o); continue
            continue
        if not tr:
            if own(o): continue
            if o['1'] in ('1933', '10', '1329') and a < x < b: continue
            if o['1'] in ('1', '8') and not G and a < x < L.x(tq(55, 12)): continue
        keep.append(o)
    L.objs = keep; print('escena 7: quitados', n0 - len(keep))
    x = a - 60; q = dict(k135=1)
    while x < L.x(tq(55, 12)) + 60: L.new.append({'1': '1', '2': num(x), '3': '640', '128': '5', '129': '1', '135': '1', '20': '2', '64': '1', '67': '1', '24': '-5'}); x += 149
    for o in L.objs:
        if o['1'] == '12' and abs(f(o, 2) - 37686) < 40: o['3'] = '690'
    xs = L.x(B0) - 40; [L.new.append({'1': '1829', '2': num(xs), '3': num(y), '135': '1', '20': '2', '64': '1', '67': '1'}) for y in range(675, 1000, 30)]                       # corta el dash para que el jugador caiga al suelo
    T.at(2899, B0 + .06, k162=1, k165=1)                          # el jugador vuelve cuando el cubo cae (vidrio.py)
def vibra(sh, g, t0, t1, a=.7, per=.12):
    """motor al ralenti: temblor corto y continuo."""
    return sh.loop(t0, t1, lambda m: (sh.spawned(m, 901, k51=g, k28=0, k29=a, k10=round(per * .4, 3)), sh.spawned(m, 901, dly=round(per * .5, 3), k51=g, k28=0, k29=-a, k10=round(per * .4, 3))), per)
def trio(L, base, r): from types import SimpleNamespace as N; return N(r=r, c=base.c, b=base.b)
def hojas(C, P_, t0, t1, c=(.30, .19, .10), p=1.3, s=3.2):
    """hojas que caen girando. P_: [(x, y, dx, dy, retraso, giro)]."""
    L, T = C.L, C.T
    for x, y, dx, dy, d, a in P_:
        g = L.group(); q = C.ink(p); u = q.sub(gr=g); u.z += 1; cen = C.punto(x, y, [C.g, C.grupo(p), g]); u.quad((x - s, y), (x, y + s * .55), (x + s, y), (x, y - s * .55), c); u.tri((x - s, y), (x, y + s * .55), (x + s, y), sc(c, 1.7)); T.move(t0 + .02 + d, g, dx, dy, t1 - t0 - d - .04); T.rot(t0 + .02 + d, g, cen, a, t1 - t0 - d - .04); C.k.z = max(C.k.z, u.z)
