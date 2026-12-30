"""El piso mojado de los escenarios de la recta. El asfalto es un espejo: cada cosa que esta parada encima se repite de cabeza bajo su propia linea de piso, en el mismo plano de distancia, asi al mover la camara
el reflejo se corre exactamente lo que se correria uno de verdad y no hace falta ni un trigger mas. Refleja mucho hacia el horizonte y poco junto a la camara (Fresnel); encima va lo que rompe el espejo:
asfalto rugoso, charcos, marcas de llanta, rizos que tiemblan y anillos de las gotas."""
from plato import *
import colorsys
PIE = {'211', '693', '3621', '1888', '1886', '1887', '1011', '1012', '3623'}      # las unicas piezas que se reflejan
LUZ = {'1888', '1886', '1887', '1011', '1012'}
def fresnel(y, f_, a=.10, b=.66):
    """cuanto refleja el agua a y unidades por debajo del horizonte."""
    return a + b * max(0, 1 - abs(y) / (f_ * 1.12)) ** 4
def refleja(P, tope=1400, fuerza=1.0, sin=(), hondo=172, amin=2.2, lejos=60, medio=(0, 0)):
    """copia de cabeza lo que ya se dibujo a los lados y sobre la pista. tope: cuantas piezas como mucho (las que mas se ven). Lo que se mueve por su cuenta (viento, brincos) se refleja quieto; las luces que prenden y
    apagan si llevan su grupo. sin: planos (metros) que no se reflejan."""
    L, s = P.L, P.v; x0, y0 = P.pos; f_, H = P.f, P.H; Dz = {str(q[0]): z for z, q in P.D.items()}; Wx = {str(q[0]): X for X, q in P.W.items()}; pt = {str(q[0]): n for n, q in P.sub_.items()}; deja = {str(g) for g in [*getattr(P, 'rojo', []), getattr(P, 'verde', None), *getattr(P, 'lam', []), *s.vent] if g} | {str(P.sub_['recta'][0])} if 'recta' in P.sub_ else set(); C = []
    for o, p in P.obs:
        b, _, _ = P.piezas[p]
        if b < 2 or b > 4 or o['1'] not in PIE or o.get('135') == '1' or '43' not in o: continue
        G = o.get('57', '').split('.')
        if any(pt.get(g, 'recta') != 'recta' for g in G): continue
        z = next((Dz[g] for g in G if g in Dz), None); X = next((Wx[g] for g in G if g in Wx), None)
        if X is None and (z is None or z > lejos): continue
        E = [(a - x0, c - y0) for a, c in esquinas(o)]; R = [(a, -c - (2 * H * a / X if X else 2 * f_ * H / z)) for a, c in E]; ys = [q[1] for q in R]; xs = [q[0] for q in R]; yc = sum(ys) / 4
        if max(ys) < -hondo or min(ys) > -2 or min(xs) > 440 or max(xs) < -440: continue
        lz = o['1'] in LUZ; w, h = min(440, max(xs)) - max(-440, min(xs)), min(-2, max(ys)) - max(-hondo, min(ys)); ar = f(o, 128, 1) * f(o, 129, 1) * 900 * (.5 if o['1'] == '693' else .3 if lz else .8); ar = min(ar, max(.1, w * h)); hu, sa, v, *_ = o['43'].split('a'); v = float(v); op = 1
        if ar < amin: continue
        k = fresnel(yc, f_) * fuerza; C.append((ar ** .75 * (v * k * (1.6 if float(sa) > .6 else 1) + .10), o, p, X, z, k, yc))
    C.sort(key=lambda q: -q[0]); C = C[:tope]; elegidas = {id(q[1]): q for q in C}; pid = {}; n = 0
    Q = sorted({q[2] for q in C}, key=lambda p: P.piezas[p][:2])                     # se pintan en el mismo orden que lo de arriba, debajo de las rayas pintadas en el asfalto
    for i, p in enumerate(Q): pid[p] = len(P.piezas); P.piezas.append((1, -6990 + 80 * i / max(1, len(Q)), pid[p])); (p in P.puros) and P.puros.add(pid[p])
    for o, p in list(P.obs):
        q = elegidas.get(id(o))
        if q is None: continue
        _, _, _, X, z, k, yc = q; r = dict(o); r['2'], r['3'] = o['2'], o['3']; G = np.array([[1, 0], [-2 * H / X, -1]]) if X else np.array([[1, 0], [0, -1]]); deforma(r, x0, y0, G, 0, 0 if X else -2 * f_ * H / z)
        hu, sa, v, *_ = o['43'].split('a'); v = float(v) * k; r['43'] = f"{hu}a{num(round(float(sa) * (.92 if o['1'] in LUZ else .86), 2))}a{num(round(max(v, .012), 3))}a0a0"; r['57'] = '.'.join(g for g in o['57'].split('.') if g in Dz or g in Wx or g in deja); r.pop('103', None)
        if n % 5 > 2: r['103'] = '1'                                               # en modo de poco detalle quedan tres de cada cinco
        L.new.append(r); P.obs.append((r, pid[p])); P.de[id(r)] = P.forma = P.forma + 1; n += 1
    return n
def rugoso(P, n=70, m=46, sem=5, ancho=6.2, z0=2.4, z1=30, claros=True):
    """lo que rompe el espejo: rayitas del color del asfalto, largas y acostadas, que tiemblan de lado y cortan los reflejos en rebanadas; grano claro y marcas oscuras de llanta que corren al punto de fuga."""
    s = P.v; rnd = random.Random(sem); f_, H = P.f, P.H; g = lambda x, z: P.P(x, 0, z)
    for i in range(n):
        z = z0 * (z1 / z0) ** ((i + rnd.random()) / n); X = rnd.uniform(-ancho, ancho); q = P.piso(z, 5600); a, b = g(X, z); u = P.u(z); q.sub(gr=s.rizos[i % 3]).disc(a, b, rnd.uniform(.22, .62) * u, sc((.050, .042, .060), rnd.uniform(.5, 1.0)), ry=max(.34, rnd.uniform(.012, .026) * u * H / z * 5), ch=s.ve(rnd.choice((.42, .58, .58, .76))), step=0, hd=i % 3 == 2)
    for i in range(m if claros else 0): z = z0 * (12 / z0) ** rnd.random(); X = rnd.uniform(-ancho, ancho); q = P.piso(z, 5580); a, b = g(X, z); u = P.u(z); w = rnd.uniform(.010, .028) * u; q.rect(a, b, w * rnd.uniform(1.5, 3.5), max(.3, w * .5), sc((.205, .180, .222), rnd.uniform(.6, 1.2)), ch=s.ve(rnd.choice((.42, .58))), step=0, hd=i % 2 == 1)
    Z = [z0 * 1.34 ** i for i in range(9)]
    for x, w, v in ((-2.62, .24, .42), (-1.02, .22, .42), (.92, .22, .42), (2.52, .24, .42), (2.95, .15, .30), (-3.30, .15, .30)):      # huellas de llanta, hacia el punto de fuga
        q = P.raya(x, 5950); [q.quad(g(x - w / 2, a), g(x + w / 2, a), g(x + w / 2, b), g(x - w / 2, b), (.012, .010, .015), ch=s.ve(v), step=0) for a, b in zip(Z, Z[1:]) if rnd.random() < .86]
def anillos(P, n=26, sem=9, ancho=6.0, z0=2.6, z1=15, grupos=5):
    """gotas de lluvia que pegan en el piso: un anillo que se abre y se borra y una coronita que salta. Cinco juegos que se turnan; cada vuelta caen en los mismos lugares, pero hay tantos que no se nota."""
    s, L, T = P.v, P.L, P.T; nuevo = s.una('anillos'); G = s.comp('anillo', grupos); S_ = s.comp('salpica', grupos); rnd = random.Random(sem); f_, H = P.f, P.H
    for i in range(n):
        z = z0 * (z1 / z0) ** ((i * .618) % 1); X = rnd.uniform(-ancho, ancho); q = P.piso(z, 5400); a, b = P.P(X, 0, z); u = P.u(z); j = i % grupos; r = rnd.uniform(.10, .19) * u; e = min(.5, H / z * 1.05)
        for f2, v in ((1, .42), (.55, .30)): q.la.put(3636, a, b, r * f2 / 25, max(.012, r * f2 * e / 25), (.80, .74, .84), ch=s.ve(v), zo=q.z + 1, gr=q.gr + [G[j]])
        c = q.sub(gr=q.gr + [S_[j]]); c.z = q.z + 2; [c.line(a + d * r * .16, b + .3, a + d * r * .46, b + r * h, max(.28, .010 * u), (.92, .88, .95), ch=s.ve(.58), step=0) for d, h in ((-1, .55), (.1, .85), (.9, .50))]
    if nuevo:
        per = .60; [T.alpha(.06, g, 0, 0) for g in G + S_]; s.bucle(per, [(round(per / grupos * i + d, 3), 1007, alf_(g, v, u)) for i in range(grupos) for g, d, v, u in ((S_[i], 0, 1, 0), (S_[i], .075, 0, .03), (G[i], .03, 1, .03), (G[i], .14, 0, .26))])
