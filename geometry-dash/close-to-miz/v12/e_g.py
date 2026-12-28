"""Arreglos de todo el nivel: destellos, aros, monedas, brillos de los pinchos, tonos y restos."""
from shot import *
from collections import defaultdict
def hv(o, kv=1.0, ks=1.0, dh=0):
    """cambia brillo, saturacion y tono de un objeto que va por HSV relativo."""
    if o.get('41') != '1' or '43' not in o: return
    h, s, v, a, b = o['43'].split('a'); h = (float(h) + dh + 180) % 360 - 180; o['43'] = f"{num(round(h, 1))}a{num(round(min(1, float(s) * ks), 3))}a{num(round(float(v) * kv, 3))}a{a}a{b}"
def index(L):
    by, tr = defaultdict(list), defaultdict(list)
    for o in L.objs:
        if o['1'] in TRIG:
            if '51' in o: tr[int(f(o, 51))].append(o)
        else:
            for g in groups(o): by[g].append(o)
    return by, tr
def flashes(sh):
    """fuera los 39 destellos palidos de la v9: solo quedan los golpes grandes, cortos y en azul profundo."""
    sh.L.chan[21].pop('5', None)                                  # el cuadro de los destellos usa siempre mezcla normal: un canal no debe cambiar de modo a mitad del nivel
    L, T = sh.L, sh.T; L.objs = [o for o in L.objs if not (o['1'] == '899' and int(f(o, 23)) == 21)]
    for b, a in ((8, .46), (16, .30), (24, .30), (32, .34), (40, .24), (56, .5), (60, .28), (66, .30), (72, .28)):
        v = b == 56; T.color(tq(b) - .012, 21, (.86, .84, .92) if v else (.10, .32, 1), 0, op=.42 if v else a); T.color(tq(b) + .02, 21, (.20, .18, .24) if v else (.02, .10, .55), .16 if v else .30, op=0)
def thin(o):
    """cuarto de aro grueso -> el mismo aro con la mitad de grosor."""
    if o['1'] == '1836': o['1'] = '1835'; o['128'] = num(f(o, 128, 1) / 2); o['129'] = num(f(o, 129, 1) / 2)
def rings(L):
    """cada orbe soltaba dos aros gordos: queda uno, fino y pequeno. Portales, huecos y jefe: aros a la mitad de grosor y de luz."""
    by, tr = index(L); kill = set(); n = defaultdict(int)
    for g, ob in by.items():
        if len(ob) != 4 or any(o['1'] not in ('1835', '1836') for o in ob): continue
        sc = [t for t in tr[g] if t['1'] == '2067']; c = int(f(ob[0], 21)); k = f(ob[0], 128, 1)
        if not sc or c in (28, 34, 257, 263): continue                                    # las ondas del agua se quedan igual
        big = max(sc, key=lambda t: f(t, 10))
        if c == 23 and ob[0]['1'] == '1836' and abs(k - .069) < .003: kill |= {id(o) for o in ob}; n['dobles'] += 1; continue
        if c == 23 and abs(k - .051) < .003: r, v = .50, .80; n['orbe'] += 1
        elif c == 23 and ob[0]['1'] == '1836': r, v = .72, .55; n['portal'] += 1
        elif c == 23: r, v = .62, .50; n['hueco'] += 1
        else: r, v = .80, .50; n['otros %d' % c] += 1
        for o in ob: thin(o); hv(o, v)
        if len(sc) > 1:
            for a in ('150', '151'): big[a] = num(round(f(big, int(a)) * r, 3))
    L.objs = [o for o in L.objs if id(o) not in kill]
    for o in L.objs:
        if o['1'] in ('1836',) and o.get('21') == '166': thin(o); hv(o, .8)               # aros de paso de la cueva
    return dict(n)
def coins(sh):
    """monedas originales: sin marco, sin rayos y numeradas 1, 2 y 3; solo un brillo suave detras que se va al cogerlas."""
    L, T = sh.L, sh.T; C = sorted([o for o in L.objs if o['1'] == '1329'], key=lambda o: f(o, 2)); assert len(C) == 3
    dead = {6557, 6558, 6562, 6563, 6567, 6568}; L.objs = [o for o in L.objs if not dead.intersection(groups(o)) and int(f(o, 51)) not in dead]
    macro = set()                                                                          # macros de la v9 que solo servian para esos adornos
    for i, c in enumerate(C):
        x, y = f(c, 2), f(c, 3); c['12'] = str(i + 1); g = L.group(f'moneda{i + 1}'); own = groups(c); ch = L.channel((1, 0, 0), blend=True); la = Lay(L, (0, 0), own + [g], zl=5, zo=30, ch=ch); la.glow(x, y, 40, 40, (.62, .44, .10)); L.names[f'moneda{i + 1}'] = g
        for o in [o for o in L.objs if o['1'] in ('1049', '1268') and o.get('11') == '1' and abs(f(o, 2) - x) < 12 and abs(f(o, 3) - y) < 12]: macro.add(id(o))
        t = {'1': '1049', '2': num(x), '3': num(y), '51': str(g), '11': '1', '36': '1', '20': '3'}
        if own: t['57'] = '.'.join(map(str, own))
        L.new.append(t)
    L.objs = [o for o in L.objs if id(o) not in macro]
def halos(L):
    """el halo blanco de pinchos y puntas pasa a un brillo azul corto; la punta se sigue viendo clara."""
    out = []
    for o in L.objs:
        if o.get('21') == '436' and o['1'] == '1888' and f(o, 128, 1) > 1: continue
        if o.get('21') == '436' and o['1'] in ('1886', '1888'): o['43'] = hsv_from_red((.10, .26, .62))
        out.append(o)
    n = len(L.objs) - len(out); L.objs = out; return n
def tones(L):
    """casas del planeta mas nocturnas; el reflejo gris de las letras, en su color."""
    for o in L.objs:
        if o['1'] in TRIG: continue
        G = groups(o); c = int(f(o, 21))
        if 3329 in G and c in (123, 124, 125, 127, 128) and o.get('24') in ('1', '3', '-1', '-3'): hv(o, .74, 1.12)
        if c == 273 and o['1'] == '3621' and 5486 in G: pink = any(5941 <= g <= 5977 for g in G); o['43'] = hsv_from_red((.75, .10, .34) if pink else (.10, .34, .95)); o['35'] = num(min(1, f(o, 35, 1)))
def edges(L):
    """luces de borde repetidas para cada zoom del alejamiento (90-92 s): un solo golpe cada una y casi no se veian, pero cubrian media pantalla."""
    n = len(L.objs); L.objs = [o for o in L.objs if not (o['1'] == '1888' and 22 in groups(o) and int(f(o, 21)) in (448, 449, 451, 452, 453, 454, 455, 456, 457, 458, 459))]; return n - len(L.objs)
def corners(o):
    """vertices A, B (angulo recto) y C de un triangulo 693 ya colocado."""
    x, y = f(o, 2), f(o, 3); w, h = 30 * f(o, 128, 1), 30 * f(o, 129, 1); rx, ry = ((f(o, 131), f(o, 132)) if '131' in o else (f(o, 6), f(o, 6))); rx, ry = math.radians(rx), math.radians(ry)
    a, b = (w * math.cos(ry), -w * math.sin(ry)), (h * math.sin(rx), h * math.cos(rx))
    return (x - a[0] / 2 - b[0] / 2, y - a[1] / 2 - b[1] / 2), (x + a[0] / 2 - b[0] / 2, y + a[1] / 2 - b[1] / 2), (x + a[0] / 2 + b[0] / 2, y + a[1] / 2 + b[1] / 2)
def points(L):
    """los pinchos del planeta (torres de los tejados y bolas) parecian adornos oscuros: cara clara, cara oscura y borde claro, como el resto de pinchos."""
    ice = (.76, .90, 1); val = lambda o: float(o['43'].split('a')[2]); by = defaultdict(list); balls = roofs = 0
    for o in L.objs:
        if o['1'] in ('693', '3621', '211') and o.get('24') == '3' and o.get('21') == '123' and 3329 in groups(o): by[tuple(groups(o))].append(o)
    for g, ob in by.items():
        tri = [o for o in ob if o['1'] == '693']; big = [o for o in tri if o.get('25') == '4']
        for o in ob:
            if o['1'] == '3621' and o.get('25') == '6': o['43'] = hsv_from_red(ice); balls += 1
        if len(big) > 8:                                                                     # bola: las diez puas de atras hacen de borde
            for o in big: o['43'] = hsv_from_red(ice)
            continue
        while big:
            o = big.pop(); A = corners(o); q = min(big, key=lambda q: math.dist(A[1], corners(q)[1]), default=None)
            if q is None or math.dist(A[1], corners(q)[1]) > 1: continue
            big.remove(q); Q = corners(q); tip = min(((a, math.dist(a, c)) for a in (A[0], A[2]) for c in (Q[0], Q[2])), key=lambda e: e[1])[0]
            lit, dark = (o, q) if val(o) > val(q) else (q, o); lit['43'] = hsv_from_red((.42, .64, 1)); dark['43'] = hsv_from_red((.05, .10, .42))
            caps = sorted([c for c in tri if c.get('25') == '5' and math.dist((f(c, 2), f(c, 3)), tip) < 12], key=val); [c.__setitem__('43', hsv_from_red(v)) for c, v in zip(caps, ((.50, .68, 1), (.94, .98, 1)))]
            la = Lay(L, (0, 0), list(g), zl=3, zo=7, ch=123); roofs += 1
            for P in (A, Q):
                e = max((P[0], P[2]), key=lambda c: math.dist(c, tip)); la.line(e[0], e[1], tip[0], tip[1], 1.5, ice)
            for c in ob:
                if c['1'] == '211' and c.get('25') == '6' and math.dist((f(c, 2), f(c, 3)), A[1]) < 8: c['43'] = hsv_from_red((.62, .80, 1))
    return roofs, balls
def orphan(L):
    """puntos de apoyo ocultos de efectos que ya no existen."""
    used = set()
    for o in L.objs + L.new:
        for k in ('51', '71', '395', '401', '402'):
            if k in o: used.add(int(f(o, int(k))))
    def dead(o): return o['1'] == '211' and f(o, 128, 1) <= .1 and f(o, 129, 1) <= .1 and o.get('121') == '1' and groups(o) and not used.intersection(groups(o))
    n = len(L.objs); L.objs = [o for o in L.objs if not dead(o)]; return n - len(L.objs)
def glob(sh):
    L = sh.L; flashes(sh); print('aros', rings(L), 'halos fuera', halos(L)); coins(sh); tones(L); print('pinchos del planeta (torres, bolas)', points(L)); print('luces de borde fuera', edges(L)); print('apoyos fuera', orphan(L))
