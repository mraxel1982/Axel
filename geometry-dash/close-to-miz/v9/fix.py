"""Arreglos de juego: monedas al frente, con aro y destello al cogerlas, y sin adornos flotando despues."""
from sync import *
def coins(L, T):
    gold, gl = L.channel((1, 0, 0), False, 1, 'oro'), L.channel((.85, 0, 0), True, 1, 'oro_luz'); G1, G2 = (1, .80, .28), (1, .93, .62); fx = []
    for c in [o for o in L.objs if o['1'] == '1329' and abs(f(o, 2) - 46445) < 2]:      # moneda 3: con la fisica de la nave solo quedaban 3 unidades de margen
        x, y = f(c, 2), f(c, 3); dx, dy = 46430 - x, 750 - y
        for o in L.objs:
            if o is c or (abs(f(o, 2) - x) <= 34 and abs(f(o, 3) - y) <= 34 and '5000' in o.get('57', '').split('.') and (int(f(o, 21)) in (23, 24) or '5091' in o['57'].split('.') or (o['1'] == '3637' and int(f(o, 21)) == 185))): o['2'], o['3'] = num(f(o, 2) + dx), num(f(o, 3) + dy)
    for n, c in enumerate([o for o in L.objs if o['1'] == '1329']):
        x, y = f(c, 2), f(c, 3); own = groups(c); c['24'] = '5'; c['25'] = '40'; dec = L.group(f'moneda{n}')
        for o in L.objs:                                     # rayos y brillos de la v8: al frente y con grupo propio
            if o is c or o.get('135') == '1' or abs(f(o, 2) - x) > 34 or abs(f(o, 3) - y) > 34: continue
            if int(f(o, 21)) in (23, 24) and o.get('24') == '1' and o.get('25') in ('57', '58') or (int(f(o, 21)) == 185 and o['1'] == '3637' and o.get('25') in ('90', '91')):
                o['57'] = '.'.join([g for g in o.get('57', '').split('.') if g] + [str(dec)])
                if o.get('24') == '1': o['24'] = '5'; o['25'] = '30'
        la = Lay(L, (0, 0), own + [dec], zl=5, zo=20, ch=gl); la.glow(x, y, 70, 70, dim(G1, .60)); la.glow(x, y, 60, 4, dim(G2, .8)); la.glow(x, y, 4, 60, dim(G2, .8))
        ring(Lay(L, (0, 0), own + [dec], zl=5, zo=25, ch=gold), x, y, 27, G1)
        # al tocarla: se van los adornos y sale un aro de luz
        for dx, dy in ((-5, -5), (5, -5), (-5, 5), (5, 5)): L.new.append({'1': '1049', '2': num(x + dx), '3': num(y + dy), '51': str(dec), '11': '1', '155': '1', '36': '1', '20': '3', **({'57': '.'.join(map(str, own))} if own else {})})
        g, ce = L.group(f'aro{n}'), L.group(f'aroc{n}'); q = Lay(L, (0, 0), own + [g], zl=5, zo=45, ch=gl); ring(q, x, y, 20, G2); q.glow(x, y, 40, 40, dim(G2, .9)); q.put(SOLID, x, y, .1, .1, (0, 0, 0), gr=ce)
        T.raw(1007, max(5, x - 1300), k51=g, k35=0, k10=0)
        m = Macro(L, T, x - 900); m.alpha(g, 1); m.scale(g, ce, 4.2, .50, 15); m.after(.06).alpha(g, 0, .42)
        for e in L.edge.at(L.t(x) / BEAT, 1.0): m.pulse(e, (1, .66, .16), 0, .10, .60)
        L.new.append({'1': '1268', '2': num(x), '3': num(y), '51': str(m.g), '11': '1', '155': '1', '36': '1', '20': '3', **({'57': '.'.join(map(str, own))} if own else {})})
def faces(L, T):
    """caras laterales de pilares y plataformas (degradados): la v8 las blanqueaba en cada golpe y, al ser oscuras, se ponian grises. Ahora suben de brillo en su propio azul."""
    for c in (59, 100, 113, 173):
        G = [o for o in L.objs if o['1'] == '2903' and o.get('208') != '1' and o.get('21') == str(c)]; assert G, c
        nc = L.channel((.78, 0, 0), False, 1, f'cara{c}')
        for o in G: o['21'] = o['22'] = str(nc)
        for o in [o for o in L.objs if o['1'] == '1006' and o.get('52') != '1' and o.get('51') == str(c)]:
            q = dict(o); q['51'], q['7'], q['8'], q['9'] = str(nc), '255', '26', '26'; L.new.append(q)
def orbs(L):
    """al usar un orbe la v8 borraba el orbe pero dejaba su brillo flotando: ahora se van juntos."""
    n = 0; O = [o for o in L.objs if o['1'] in ORBS and 6125 <= max(groups(o) or [0]) <= 6172]
    for o in O:
        g = max(groups(o)); x, y = f(o, 2), f(o, 3); v = [d for d in L.objs if d['1'] == '1888' and d.get('21') == '24' and abs(f(d, 2) - x) < 2 and abs(f(d, 3) - y) < 2]; assert len(v) == 1, (o['1'], x, len(v))
        for d in v: d['57'] = '.'.join([q for q in d.get('57', '').split('.') if q] + [str(g)]); n += 1
    assert n == 48, n
def build(L, T):
    coins(L, T); faces(L, T); orbs(L); landing(L); arcs(L); assert joints(L) > 100
    for b, k in ((78, 1), (78.4, .7), (79, .8), (79.5, .9)):     # en su lugar: rafaga de luz fria
        for c in L.edge.at(b): T.pulse(b * BEAT + .004, c, dim(mix(AZURE, ICE, .30), k), 0, .04, .16)
        T.pulse(b * BEAT + .004, L.names['s3_jet'], (1, .12, .12), 0, .05, .18)
    L.edge.finish(T)
def landing(L):
    """al caer, la v8 dejaba una rayita blanca y dos cuadritos sueltos: ahora un destello suave en el bloque y dos chispas redondas."""
    nl = ns = 0; C1, C2 = hsv_from_red(dim(mix(AZURE, ICE, .70), .95)), hsv_from_red(mix(AZURE, ICE, .85)); lin = set()
    for o in L.objs:
        if o['1'] != '211' or o.get('21') != '23': continue
        z = (o.get('128'), o.get('129'))
        if z == ('0.03', '0.007'): o['1'], o['128'], o['129'], o['43'] = str(GLOW), num(58 / 95 / 30), num(8 / 40 / 30), C1; lin |= set(groups(o)); nl += 1
        elif z == ('0.12', '0.05'): o['1'], o['128'], o['129'], o['43'] = str(DISC), '0.1', '0.1', C2; ns += 1
        elif z == ('0.06', '0.5'): o['1'], o['128'], o['129'] = str(GLOW), '0.12', '0.62'          # trampolines: estelas de luz en vez de barritas
    m = 0
    for o in L.objs:
        if o['1'] == '2067' and o.get('150') in ('95', '76') and o.get('151') == '10' and int(o.get('51', 0)) in lin: o['151'] = '40'; m += 1
    assert nl == m and ns == 2 * nl, (nl, ns, m)
    # la v8 ponia la raya a 1 unidad del centro de escala, y al crecer x10 acababa flotando 10 unidades sobre el bloque
    G = {}
    for o in L.objs:
        for g in groups(o): G.setdefault(g, []).append(o)
    for t in [o for o in L.objs if o['1'] == '2067' and o.get('151') == '40' and int(o.get('51', 0)) in lin]:
        ce = G[int(t['71'])][0]; s6 = t['150'] == '76'
        for o in G[int(t['51'])]:
            sg = 1 if f(o, 3) > f(ce, 3) else -1; assert o['1'] == str(GLOW) and abs(abs(f(o, 3) - f(ce, 3)) - 1) < .01
            o['3'] = num(f(ce, 3) + sg * (2 if s6 else 5) / 40)
        for o in [o for o in L.objs if s6 and o['1'] == '1007' and o.get('51') == t['51']]: o['2'] = num(f(o, 2) - 12); o['10'] = '0.13'     # planeta: el suelo se curva al alejarse, se apaga antes
def arcs(L):
    """arcos del planeta: tiras solidas cortadas en las puntas -> estela de luz con chispas, que nace y muere suave (mismos objetos)."""
    ch = L.channel((1, 0, 0), True, 1, 'arco'); A = {}; rnd = random.Random(84)
    for o in L.objs:
        if o['1'] == '211' and o.get('21') == '145' and o.get('129') == '0.15': A.setdefault(groups(o)[1], {}).setdefault(groups(o)[0], []).append(o)
    assert sorted(A) == [3721, 3729, 3737, 3747] and all(len(v) == 6 for c in A.values() for v in c.values()), {g: len(c) for g, c in A.items()}
    for c in A.values():
        for i, k in enumerate(sorted(c)):
            q = (.16, .42, .74, 1)[min(i, len(c) - 1 - i, 3)]; v = c[k]; x, y = sum(f(o, 2) for o in v) / 6, sum(f(o, 3) for o in v) / 6; a = math.radians(f(v[0], 6))
            sp = [(rnd.uniform(-16, 16), rnd.uniform(-13, 13), rnd.uniform(1.6, 4.2)) for _ in range(3)]
            P = [(0, 0, 36, 15, dim(BLUE, .85 * q)), (0, 0, 30, 4.6, dim(mix(AZURE, ICE, .35), .95 * q)), (0, 7, 27, 2.4, dim(mix(BLUE, VIO, .5), .9 * q))] + [(u, w, r, r, dim(ICE, (.55 + .45 * q) * .9)) for u, w, r in sp]
            for o, (u, w, rx, ry, col) in zip(v, P):                 # u: a lo largo de la estela, w: hacia fuera del planeta
                o['1'], o['2'], o['3'] = str(GLOW), num(x + u * math.cos(a) + w * math.sin(a)), num(y - u * math.sin(a) + w * math.cos(a))
                o['128'], o['129'], o['21'], o['22'], o['43'] = num(rx / 30), num(ry / 30), str(ch), str(ch), hsv_from_red(col)
def joints(L):
    """aros de luz que se desvanecen: la v8 montaba un poco sus cuartos y, al ser transparentes, salia una rayita en cada union."""
    fade = {int(o['51']) for o in L.objs if o['1'] == '1007' and o.get('51')}; C = []; n = 0
    def corner(o):                                                     # esquina de la pieza que cae en el centro del aro
        sx, sy = f(o, 128, 1) * (-1 if o.get('4') == '1' else 1), f(o, 129, 1) * (-1 if o.get('5') == '1' else 1)
        rx, ry = (math.radians(f(o, 131)), math.radians(f(o, 132))) if '131' in o else (math.radians(f(o, 6)),) * 2; h = 15 if o['1'] == '1835' else 7.5; u, v = h * sx, -h * sy
        return f(o, 2) + u * math.cos(ry) + v * math.sin(rx), f(o, 3) - u * math.sin(ry) + v * math.cos(rx), max(abs(sx), abs(sy))
    for o in L.objs:
        if o['1'] not in ('1835', '1836') or not fade & set(groups(o)): continue
        x, y, S = corner(o); k = (o['1'], o.get('57'), o.get('21'), o.get('43'))
        for c in C:
            if c[0] == k and abs(c[1] - x) < 1.2 and abs(c[2] - y) < 1.2 and abs(c[3] - S) < .02 * S: c[4].append((o, x, y)); break
        else: C.append((k, x, y, S, [(o, x, y)]))
    for k, _, _, S, P in C:
        if not 2 <= len(P) <= 4: continue
        for a, i in ((1, '2'), (2, '3')):
            lo, hi = min(p[a] for p in P), max(p[a] for p in P); w, t = hi - lo, .012 * S; m = (lo + hi) / 2
            if not t * 1.2 < w < min(.45, .004 + .40 * S): continue
            for p in P: p[0][i] = '%.4f' % (f(p[0], int(i)) + (p[a] - m) * (t / w - 1))
            n += 1
    return n
ORBS = {'36', '84', '141', '1022', '1330', '1333', '1704', '1751', '35', '67', '140', '1332', '1329'}
def patch(L):
    """aros de ritmo y portales verdes o marrones -> azul hielo y cian; los orbes guardan su color porque dicen que hacen."""
    L.objs = [o for o in L.objs if o['1'] != '2921']            # inversion de color de la v8: pantallazo blanco y amarillo
    # bolas de las antenas de la grabadora: 37 carillas invisibles de tan pequenas -> dos discos lisos
    for g, c in (('1328', '67'), ('1329', '67'), ('1330', '67'), ('1331', '67'), ('1332', '67'), ('5205', '205')):
        v = [o for o in L.objs if g in o.get('57', '').split('.') and o['1'] in ('693', '211') and o.get('21') == c]; top = max(f(o, 3) for o in v) - 26
        v = sorted([o for o in v if f(o, 3) > top], key=lambda o: f(o, 2)); cl = [[v[0]]]
        for o in v[1:]:
            if f(o, 2) - f(cl[-1][-1], 2) > 9: cl.append([o])
            else: cl[-1].append(o)
        for q in cl:
            xs, ys = [f(o, 2) for o in q], [f(o, 3) for o in q]; r = (max(xs) - min(xs) + max(ys) - min(ys)) / 4 + .9; x, y = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
            assert len(cl) == 2 and 20 < len(q) < 45, (g, len(cl), len(q))
            for (dx, dy, k, rgb), o in zip(((0, 0, 1, (.10, .32, .92)), (-.26, .28, .42, (.46, .70, 1))), q):
                for d in ('6', '131', '132'): o.pop(d, None)
                o['1'], o['2'], o['3'], o['128'], o['129'], o['43'] = '3621', num(x + dx * r), num(y + dy * r), num(r * k / 15), num(r * k / 15), hsv_from_red(rgb)
            for o in q[2:]: o['1'] = '0'
    L.objs = [o for o in L.objs if o['1'] != '0']
    # al pisar una plataforma la v8 la pintaba entera de un color plano: ahora se ilumina y conserva sus detalles
    for o in L.objs:
        if o['1'] == '1006' and o.get('52') == '1' and o.get('48') != '1': o['48'], o['49'] = '1', '0a-0.13a0.34a1a1'
        elif o['1'] == '1006' and o.get('48') == '1' and o.get('49'):
            # pilares y cristales al pasar: la v8 les quitaba el color y quedaban grises; ahora se encienden en su propio azul
            q = o['49'].split('a')
            if q[3] == '0' and float(q[1]) < .75: k = float(q[1]); q[1] = num(.74 + .2 * k); q[2] = num(max(float(q[2]), 1.7 if k < .5 else 1.5)); o['49'] = 'a'.join(q)
    # mina flotante del planeta: negra sobre cielo oscuro -> halo azul para verla venir
    for o in L.objs:
        if o['1'] == '1888' and '3762' in o.get('57', '').split('.'):
            if f(o, 128) > 1: o['128'] = o['129'] = '2.1'; o['43'] = hsv_from_red((.12, .46, 1))
            else: o['128'] = o['129'] = '.62'
    # Saturno: las franjas claras eran gris neutro y junto a tanto azul se veian marrones -> azul acero
    for o in L.objs:
        if o.get('21') in ('151', '233') and o.get('43') and {3920, 5341} & set(groups(o)):
            h, sa, v = rgb2hsv(apply_hsv((1, 0, 0), o['43']))
            if v > .6 and sa < .55: o['43'] = hsv_from_red(hsv2rgb(h, min(.95, .62 + .6 * sa), v))
    # espuma bajo los muelles: gris -> azul claro
    for o in L.objs:
        if o.get('21') in ('34', '263') and o.get('43') and o['1'] not in ('899', '1006'):
            h, sa, v = rgb2hsv(apply_hsv((1, 0, 0), o['43']))
            if sa < .46 and v > .5: o['43'] = hsv_from_red(hsv2rgb(218, .46, v))
    # aros dorados, naranjas y rojos de los portales: el dorado queda solo para las monedas -> azul hielo
    GO = {g for o in L.objs if o['1'] == '1836' and o.get('21') == '25' and o.get('43') and (float(o['43'].split('a')[0]) % 360 <= 75) for g in groups(o)[:1]}
    np_ = 0
    for o in L.objs:
        if o.get('21') in ('23', '24', '25') and o.get('43') and GO & set(groups(o)[:1]):
            q = o['43'].split('a')
            if float(q[0]) % 360 <= 75: q[0] = '-160'; q[1] = num(min(.65, float(q[1]) * .87)); o['43'] = 'a'.join(q); np_ += 1
    assert np_ >= 100, (np_, GO)
    OB = [(f(o, 2), f(o, 3)) for o in L.objs if o['1'] in ORBS]
    for o in L.objs:
        if o.get('21') not in ('23', '24', '25') or not o.get('43'): continue
        q = o['43'].split('a'); h, sa = float(q[0]) % 360, float(q[1]); x, y = f(o, 2), f(o, 3)
        green, warm = 105 <= h <= 196, h <= 75 or h >= 325
        ring_ = green and o['1'] in ('1835', '1836') and o['21'] in ('23', '25')      # aros verdes grandes del orbe de impulso: tambien azul hielo
        if not ring_ and (not (green or warm) or min(abs(a - x) + abs(b - y) for a, b in OB) < 60): continue
        if warm and not (o['1'] in ('1835', '1836') and o['21'] == '23'): continue
        nh = 200 if green else 208
        q[0] = str(int(nh if nh <= 180 else nh - 360)); q[1] = num(min(1, max(.5, sa * (1 if green else .9)))); o['43'] = 'a'.join(q)
