"""Escena 7 (91.44-106.68 s): la cinematica de la carrera, de noche y en arte geometrico. Sin juego: jugador oculto y suelo invisible.
Cada toma son capas de triangulos con profundidad propia; la camara se mueve con triggers continuos (nada va a saltos)."""
from noche import *
B0, B1 = tq(48), tq(56)
BAR_ = 14                                                                    # bandas de cine finas (unidades a zoom 1)
GOTA = (.52, .47, .55)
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
    while x < L.x(tq(55, 12)) + 60: L.new.append({'1': '1', '2': num(x), '3': '640', '128': '5', '129': '1', '135': '1', '20': '2', '64': '1', '67': '1', '24': '-5', '155': '2'}); x += 149
    for o in L.objs:
        if o['1'] == '12' and abs(f(o, 2) - 37686) < 40: o['3'] = '690'
    xs = L.x(B0) - 40; [L.new.append({'1': '1829', '2': num(xs), '3': num(y), '135': '1', '20': '2', '64': '1', '67': '1'}) for y in range(675, 1000, 30)]                       # corta el dash para que el jugador caiga al suelo
    T.at(2899, B0 + .06, k162=1, k165=1)                          # el jugador vuelve cuando el cubo cae (vidrio.py)
def vibra(sh, g, t0, t1, a=.7, per=.12):
    """motor al ralenti: temblor corto y continuo."""
    return sh.loop(t0, t1, lambda m: (sh.spawned(m, 901, k51=g, k28=0, k29=a, k10=round(per * .4, 3)), sh.spawned(m, 901, dly=round(per * .5, 3), k51=g, k28=0, k29=-a, k10=round(per * .4, 3))), per)
def trio(L, base, r): from types import SimpleNamespace as N; return N(r=r, c=base.c, b=base.b)
def corre_luces(C, capas, n, t0, t1, per=.62, lo=.34, hi=1.5, sel=None, clase=1):
    """las luces rojas de esas capas se encienden por turnos, de izquierda a derecha. Devuelve los canales."""
    L, sh = C.L, C.sh; S = [L.channel(red(lo)) for _ in range(n)]; X = []
    for nom in capas: t, c, l = malla_(C.nom)[nom]; q = t.mean(1); m = (l == clase) & (sel(q[:, 0], q[:, 1]) if sel else True); X += [(v, nom) for v in q[m][:, 0]]
    v = np.array([a for a, _ in X]); cor = np.quantile(v, np.linspace(0, 1, n + 1)) if len(v) else np.zeros(n + 1); r = [int(a * 255 + .5) for a in red(hi)]
    sh.loop(t0 + .02, t1, lambda m: [sh.spawned(m, 1006, dly=round(i * per / n, 3), k51=c, k45=.02, k46=.05, k47=round(per * .55, 3), k7=r[0], k8=r[1], k9=r[2]) for i, c in enumerate(S)], per); return S, cor
def capa_corre(C, nom, S, cor, sel=None, clase=1, **k):
    """estampa una capa repartiendo sus luces de color entre los canales S segun la x (cor: cortes en unidades de la malla)."""
    p = C.par.get(nom, 1); ox, oy = C.off(p); base = C.k.z; f_ = lambda Q: (Q.mean(1)[:, 0] - ox, Q.mean(1)[:, 1] - oy); es = lambda Q, l: (l == clase) & (sel(*f_(Q)) if sel else True); n = len(S)
    C.capa(nom, sel=lambda Q, c, l: ~es(Q, l), **k)
    for i, ch in enumerate(S): C.capa(nom, sel=lambda Q, c, l, i=i: es(Q, l) & (np.clip(np.searchsorted(cor[1:-1], f_(Q)[0], 'right'), 0, n - 1) == i), lz=trio(C.L, C.lz, ch), step=0, **k)
def cono(C, x, y, dx, dy, w1, c, n=6, p=1.0, v=.12, gr=None, q=None):
    """haz de luz geometrico: triangulos encajados desde la lampara; se suman cerca del foco y se apagan lejos."""
    q = q or C.ink(p); d = math.hypot(dx, dy); nx, ny = -dy / d, dx / d; q.z += 1; ch = C.al(v)
    for i in range(n): u = (i + 1.6) / (n + .6); w = w1 * u * (1 - .10 * (i % 2)); q._tri((x + dx * u + nx * w, y + dy * u + ny * w), (x, y), (x + dx * u - nx * w, y + dy * u - ny * w), c, q._kw(dict(ch=ch, **({'gr': gr} if gr else {}))))
    C.k.z = max(C.k.z, q.z)
def niebla(C, P_, c, t0, t1, p=1.0, op=.5, d=26):
    """bancos de niebla a ras de suelo que se deslizan despacio. P_: [(x, y, rx, ry)]."""
    L, T = C.L, C.T; ch = L.channel(red(1), op=op)
    for i, (x, y, rx, ry) in enumerate(P_): g = L.group(); q = C.ink(p, ch=ch); q.sub(gr=g).glow(x, y, rx, ry, c); T.move(t0 + .02, g, d if i % 2 else -d, 0, t1 - t0 - .04); C.k.z = max(C.k.z, q.z + 1)
def hojas(C, P_, t0, t1, c=(.30, .19, .10), p=1.3, s=3.2):
    """hojas que caen girando. P_: [(x, y, dx, dy, retraso, giro)]."""
    L, T = C.L, C.T
    for x, y, dx, dy, d, a in P_:
        g = L.group(); q = C.ink(p); u = q.sub(gr=g); u.z += 1; cen = C.punto(x, y, [C.g, C.grupo(p), g]); u.quad((x - s, y), (x, y + s * .55), (x + s, y), (x, y - s * .55), c); u.tri((x - s, y), (x, y + s * .55), (x + s, y), sc(c, 1.7)); T.move(t0 + .02 + d, g, dx, dy, t1 - t0 - d - .04); T.rot(t0 + .02 + d, g, cen, a, t1 - t0 - d - .04); C.k.z = max(C.k.z, u.z)
def respira(C, g, t0, t1, a=1.1, per=BEAT * 2):
    """vaiven suave de un personaje."""
    return C.sh.loop(t0 + .02, t1, lambda m: (C.sh.spawned(m, 901, k51=g, k28=0, k29=a, k10=round(per * .48, 3), k30=13), C.sh.spawned(m, 901, dly=round(per * .5, 3), k51=g, k28=0, k29=-a, k10=round(per * .48, 3), k30=13)), per)
def destello(sh, t, c, ho=.0, fo=.22, op=1.0, zl=11):
    """golpe de luz a pantalla completa."""
    L, T = sh.L, sh.T; la, g = plano(sh, t - .02, t + ho + fo + .05, zl=zl); q = L.group(); Ink(la, 60).rect(0, 0, 1500, 900, c, gr=q); T.alpha(max(.05, t - .3), q, op, 0) if op < 1 else None; T.alpha(t + ho, q, 0, fo); return q
def t_frente(sh):
    """compas 48: el coche de frente. Se encienden las lineas de luz, luego los faros, y la camara se acerca despacio."""
    L, T = sh.L, sh.T; t0, t1 = tq(48), tq(49); C = Camara(sh, 'frente', t0, t1, [(t0, -6, -30, 1.10), (t1, 74, -58, 1.52, 1, 1.8)], dict(cielo=.15, ciudad=.26, port=.45, izq=.62, der=.62, piso=.96, coche=1.0)); C.capa('cielo'); C.capa('ciudad'); C.halos('ciudad', v=.26, amin=5, cal=(1, .80, .62)); C.capa('port'); C.halos('port', v=.34, cal=(1, .80, .62)); C.halos('port', cl=(1,), lum=.6, v=.26, r=2.2, amin=9)
    for n in ('der', 'izq'): C.capa(n); C.halos(n, v=.42, cal=(1, .77, .54), amin=5); C.halos(n, cl=(1,), lum=.7, v=.26, r=1.5, amin=60)
    niebla(C, [(-190, -74, 150, 24), (170, -76, 160, 26), (330, -80, 130, 30), (-330, -82, 130, 26)], (.19, .16, .21), t0, t1, p=.80, op=.40); C.capa('piso'); X, Y = C.off(1); on, off = tq(48, 4), red(.10)
    fa, dr, pi_ = L.channel(red(.16)), L.channel(red(.12)), L.channel(red(.9)); re = L.group(); q = C.ink(.98); q.sub(gr=re)                                    # reflejo de los faros en el asfalto: vetas verticales
    for x, w, h in ((150, 92, 1.0), (254, 20, .8)):
        for i, (dy, k, a) in enumerate(((-20, 1.0, .30), (-31, .82, .30), (-43, .62, .20), (-56, .44, .12))): C.luz(q, X + x, Y - 116 + dy, w * k, 10 * h, (.96, .92, .98), a, re)
        for i in range(7): u = -.8 + 1.6 * i / 6 + C.rnd.uniform(-.08, .08); C.luz(q, X + x + u * w, Y - 142 - 6 * C.rnd.random(), 4.5, 17, (.88, .84, .90), .20, re)
    C.k.z = q.z; g = L.group(); C.capa('coche', gr=g, clases={4: fa, 5: dr, 1: pi_}, orden=True); lu = L.group(); q = C.ink(1); [(C.luz(q, X + x, Y + y, a, b, (.96, .93, 1), v, [lu, g])) for x, y, a, b, v in ((116, -48, 118, 34, .30), (116, -50, 72, 22, .42), (262, -56, 46, 30, .42), (150, -52, 210, 70, .12), (258, -57, 120, 60, .12))]
    q.z += 1; q.quad((X - 40, Y - 48.6), (X + 190, Y - 47.4), (X + 330, Y - 48.6), (X + 190, Y - 49.8), (.96, .93, 1), ch=C.al(.30), gr=[lu, g]); C.k.z = q.z                      # destello horizontal, como en una lente de cine
    for a in (lu, re): T.alpha(max(.05, t0 - .3), a, 0)
    T.color(t0 + .10, dr, red(.75), .10); T.color(on, dr, red(1.0), .03); T.color(on, fa, red(1.32), .04); T.color(on + .06, fa, red(1.0), .35)
    for a in (lu, re): T.alpha(on, a, 1, .05); T.alpha(on + .09, a, .62, .5)
    T.shake(on, .9, .16); vibra(sh, g, on + .10, t1, .35, .11); vaho(sh, C.ink(.9), X - 150, Y - 128, t0 + .1, -90, 26, 18, 54, 1.3, C.rnd, m=8, sp=.18, op=.30, c=(.26, .19, .24), tf=t1); C.pulsa([(48, (0, 11))], r=1.5); return C
def t_tras(sh):
    """compas 49: la parte de atras. Los pilotos se encienden de lado a lado y la camara se abre hasta ver la calle entera."""
    L, T = sh.L, sh.T; t0, t1 = tq(49), tq(50); tm = tq(49, 5); C = Camara(sh, 'tras', t0, t1, [(t0, -262, -8, 1.46), (tm, -240, -6, 1.36, 0, 2), (t1, 74, 2, 1.075, 1, 2.0)], dict(cielo=.12, ciudad=.28, port=.55, izq=.78, der=.78, piso=1, c2=.62, c3=.95, c1=1.12))
    C.capa('cielo'); C.capa('ciudad'); C.halos('ciudad', v=.26, cal=(1, .80, .62)); S, cor = corre_luces(C, ['port'], 4, t0, t1, sel=lambda x, y: np.abs(x - 41) < 70); capa_corre(C, 'port', S, cor, sel=lambda x, y: np.abs(x - 41) < 70); C.halos('port', v=.30, cal=(1, .80, .62))
    C.capa('izq'); C.halos('izq', v=.42, cal=(1, .80, .62)); C.capa('der'); C.halos('der', v=.42, cal=(1, .80, .62)); pil = L.channel(red(.10)); q = C.capa('piso', lz=trio(L, C.lz, pil), sel=lambda Q, c, l: Q.mean(1)[:, 0] < -120 - C.off(1)[0] * 0 + C.off(1)[0]); C.capa('piso', sel=lambda Q, c, l: Q.mean(1)[:, 0] >= -120 + C.off(1)[0], step=0)
    niebla(C, [(-40, -78, 150, 30), (210, -84, 170, 34), (60, -70, 120, 26)], (.20, .17, .22), t0, t1, p=.9, op=.42)
    p2 = L.channel(red(.9)); g2 = L.group(); C.capa('c2', lz=trio(L, C.lz, p2), gr=g2); T.move(tm, g2, -10, 5, t1 - tm); C.capa('c3', lz=trio(L, C.lz, p2)); C.halos('c3', cl=(1,), v=.34, lum=.5, r=2.4, amin=8)
    g1 = L.group(); P_ = [L.channel(red(.10)) for _ in range(5)]; t, c, l = malla_('tras')['c1']; X = t[l == 1].mean(1)[:, 0]; a, b = np.percentile(X, [1, 99]); ox = C.off(1.12)[0]; tr = lambda Q: np.clip(((Q.mean(1)[:, 0] - ox - a) / (b - a) * 5).astype(int), 0, 4)
    for i in range(5): C.capa('c1', gr=g1, lz=trio(L, C.lz, P_[i]), sel=lambda Q, c, l, i=i: (l == 1) & (tr(Q) == i), step=1 if i == 0 else 0)
    C.capa('c1', gr=g1, sel=lambda Q, c, l: l != 1, step=0); on = t0 + .10
    for i, ch in enumerate(P_): T.color(on + .055 * i, ch, red(1.9), .05); T.color(on + .055 * i + .07, ch, red(1.15), .4)
    T.color(on + .10, pil, red(1.5), .10); T.color(on + .22, pil, red(1.0), .4)
    # destello rojo a lo largo de la barra de pilotos
    fl = L.group(); q = C.ink(1.12); oy = C.off(1.12)[1]; [(C.luz(q, x + ox, -18 + oy, 104, 20, (1, .10, .20), .42, fl), C.luz(q, x + ox, -18 + oy, 60, 52, (1, .08, .18), .20, fl)) for x in (-406, -220)]; C.k.z = q.z; T.alpha(max(.05, t0 - .3), fl, 0); T.alpha(on + .12, fl, 1, .12); T.alpha(on + .5, fl, .55, .7)
    vaho(sh, C.ink(1.12), -318 + ox, -112 + oy, t0 + .16, -56, 26, 18, 56, 1.15, C.rnd, m=8, sp=.15, op=.30, c=(.27, .18, .22), tf=t1); vibra(sh, g1, on + .2, t1, .45, .12); rt = sh.macro([('pulse', ch, 1.6, .04, .34) for ch in P_] + [('pulse', C.lz.c, 1.15, .04, .34)]); [sh.fire(tq(49, q) + .01, rt) for q in (6, 11)]; return C
def t_pista(sh):
    """compas 50: la pista entera; la camara sube como una grua desde el asfalto hasta la luna."""
    L, T = sh.L, sh.T; t0, t1 = tq(50), tq(50, 12); C = Camara(sh, 'pista', t0, t1, [(t0, -26, -70, 1.36), (t1, 22, 20, 1.075, 1, 2.0)], dict(cielo=.15, ciudad=.30, port=.62, izq=.82, der=.82, piso=1, vallas=1.05, hojas=1.35, frente=1.45)); V = (0, 3, 6, 11)
    C.capa('cielo'); C.capa('ciudad'); C.halos('ciudad', v=.26, amin=5); s_ = lambda x, y: y > 60; S, cor = corre_luces(C, ['port'], 4, t0, t1, sel=s_); capa_corre(C, 'port', S, cor, sel=s_); C.halos('port', v=.34); C.halos('port', cl=(1,), lum=.6, v=.24, r=2.2, amin=9)
    niebla(C, [(120, -62, 130, 26), (-90, -66, 140, 24), (250, -72, 120, 30)], (.17, .14, .18), t0, t1, p=.8, op=.26)
    for n in ('izq', 'der'): C.capa(n); C.halos(n, v=.42, cal=(1, .77, .54))
    for x, y in ((362, 262), (1412, 262), (548, 646)): X, Y = C.pt('izq', x, y); cono(C, X, Y - 2, 0, -92, 46, (.62, .44, .30), p=.82)
    C.capa('piso'); f_ = lambda x, y: y > -98; S2, c2 = corre_luces(C, ['vallas'], 5, t0, t1, sel=f_); capa_corre(C, 'vallas', S2, c2, sel=f_)
    hojas(C, [(-150, 120, 130, -190, 0, 300), (40, 170, 120, -230, .2, -420), (190, 60, 90, -150, .1, 360), (-60, 40, 150, -120, .35, 500), (-260, 60, 170, -150, .5, -380)], t0, t1); C.capa('hojas'); C.capa('frente'); C.pulsa([(50, V)]); return C
def helicoptero(C, x, y, k, p, t0, t1):
    """helicoptero de facetas con rotor que gira, luz de aviso y foco que barre la calle."""
    L, T, sh = C.L, C.T, C.sh; g = L.group(); q = C.ink(p).sub(gr=g); q.z += 2; P = lambda a, b: (x + a * k, y + b * k); D, E, F = (.020, .018, .028), (.060, .055, .078), (.16, .145, .18)
    cen = C.punto(*P(-4, -7), [C.g, C.grupo(p), g]); foco = L.group(); u = q.sub(gr=foco); cono(C, *P(-4, -7), -30 * k, -170 * k, 40 * k, (.86, .82, .86), n=8, q=u, v=.07); C.luz(u, *P(-4, -7), 15 * k, 12 * k, BLA, .76); q.z = u.z
    for A_, c in ((((-16, 2), (-12, 7), (-2, 9), (-2, -4)), E), (((-16, 2), (-13, -3), (-2, -6), (-2, 2)), D), (((-2, 9), (9, 8), (12, 1), (-2, 1)), F), (((-2, 1), (12, 1), (8, -5), (-2, -6)), D), (((9, 7), (32, 3), (32, 1), (10, 1)), E), (((30, 1), (36, 9), (39, 9), (35, 1)), F), (((-14, 3), (-11, 6), (-7, 6.5), (-7, 2)), (.16, .15, .20))): q.poly([P(*v) for v in A_], c)
    q.line(*P(-14, -9), *P(8, -9), 1.0 * k, D); q.line(*P(-9, -9), *P(-8, -4), .8 * k, D, step=0); q.line(*P(4, -9), *P(3, -4), .8 * k, D, step=0); q.line(*P(-1, 9), *P(-1, 12), 1.6 * k, D)
    r1, r2 = L.group(), L.group(); q.line(*P(-33, 12.4), *P(31, 12.4), 1.0 * k, (.10, .09, .13), gr=r1); q.line(*P(-14, 12.4), *P(12, 12.4), 1.3 * k, (.12, .11, .15), gr=r2); T.toggle(.05, r2, False); sh.loop(t0 + .02, t1, lambda m: [sh.spawned(m, 1049, dly=d, k51=a, k56=b) for d, a, b in ((0, r1, 0), (0, r2, 1), (.034, r1, 1), (.034, r2, 0))], .068)
    lu = L.group(); C.luz(q, *P(34, 8), 9 * k, 9 * k, ROJ, .76, lu); q.disc(*P(34, 8), 1.5 * k, (1, .5, .56), gr=lu); C.k.z = max(C.k.z, q.z); sh.loop(t0 + .02, t1, lambda m: (sh.spawned(m, 1007, k51=lu, k35=1, k10=0), sh.spawned(m, 1007, dly=.08, k51=lu, k35=0, k10=.14)), .476); return g, foco, cen
def t_calle(sh):
    """compas 51: plano general. El helicoptero cruza por delante de la luna y su foco barre la calle mientras la camara baja y se abre."""
    L, T = sh.L, sh.T; t0, t1 = tq(51), tq(51, 12); C = Camara(sh, 'calle', t0, t1, [(t0, 96, 84, 1.66), (tq(51, 4), 82, 78, 1.56, 0, 2), (t1, -4, 2, 1.085, 1, 2.0)], dict(cielo=.80, lejos=.85, medio=.93, piso=1, vallas=1.03, frente=1.30)); C.capa('cielo')
    X, Y = C.pt('cielo', 1330, 60); e = L.group(); q = C.ink(.80).sub(gr=e); [q.line(X + 9 * i, Y + 5.2 * i, X + 9 * i + 9.6, Y + 5.2 * i + 5.5, 1.3 - .2 * i, BLA, ch=C.al(v)) for i, v in enumerate((.76, .58, .42, .20, .12))]; C.k.z = q.z; T.alpha(max(.05, t0 - .3), e, 0); T.alpha(tq(51, 2), e, 1, .05); T.move(tq(51, 2), e, -88, -52, .42); T.alpha(tq(51, 2) + .24, e, 0, .18)
    C.capa('lejos'); C.halos('lejos', v=.28, amin=5)                                                    # el helicoptero vuela por delante de los edificios del fondo: asi su foco llega entero hasta la calle
    X, Y = C.pt('cielo', 1262, 218); g, foco, cen = helicoptero(C, X, Y, 1.05, .80, t0, t1); T.move(t0 + .02, g, -176, 16, t1 - t0 - .04); T.rot(t0 + .02, foco, cen, -34, .68, 1, 2); T.rot(t0 + .72, foco, cen, 30, .68, 1, 2)
    S, cor = corre_luces(C, ['medio'], 4, t0, t1, sel=lambda x, y: (y > 50) & (np.abs(x - 30) < 110)); niebla(C, [(-230, -52, 110, 40), (150, -68, 120, 30), (-60, -72, 110, 24), (260, -60, 100, 34)], (.20, .165, .21), t0, t1, p=.90, op=.34); capa_corre(C, 'medio', S, cor, sel=lambda x, y: (y > 50) & (np.abs(x - 30) < 110)); C.halos('medio', v=.42, r=3.4, rojo=lambda x, y: y > 50 and abs(x - 50) < 90); C.halos('medio', cl=(3,), v=.20, lum=.8, r=2.0, amin=30)
    for x, y in ((184, 164), (308, 386), (668, 458), (1318, 352), (1146, 486)): a, b = C.pt('medio', x, y); cono(C, a, b - 2, 0, -78, 38, (.66, .46, .28), p=.93)
    C.capa('piso'); f_ = lambda x, y: x > 130; S2, c2 = corre_luces(C, ['vallas'], 4, t0, t1, sel=f_); capa_corre(C, 'vallas', S2, c2, sel=f_)
    [vaho(sh, C.ink(1.0), *C.pt('piso', *P), t0 + d, dx, 40, 14, 52, 1.2, C.rnd, m=9, sp=.17, op=.30, c=(.27, .23, .28), tf=t1) for P, d, dx in (((330, 600), .1, 34), ((1190, 640), .18, -38))]; C.capa('frente'); C.halos('frente', cl=(1,), lum=.5, v=.42, r=2.6, amin=20); C.pulsa([(51, (0, 6, 11))]); return C
def t_mujer(sh):
    """primera mitad del compas 52: retrato. Respira, la capucha se mueve con el viento y un reflejo rojo le cruza los lentes."""
    L, T = sh.L, sh.T; t0, t1 = tq(52), tq(52, 8); C = Camara(sh, 'mujer', t0, t1, [(t0, -26, 4, 1.10), (t1, -4, 20, 1.30, 0, 2)], dict(cielo=.2, ciudad=.35, izq=.6, der=.6, lentes=1, mujer=1)); C.capa('cielo'); C.capa('ciudad'); C.halos('ciudad', v=.26)
    for n in ('izq', 'der'): C.capa(n); C.halos(n, v=.40)
    g = L.group(); C.capa('lentes', gr=g); X, Y = C.off(1); b = L.group(); q = C.ink(1).sub(gr=[g, b]); x0, y0 = px('mujer', 742, 162); x0 += X; y0 += Y; w = lambda a, e, k: q.quad((x0 + a - 13, y0 + 52), (x0 + e - 13, y0 + 52), (x0 + e + 13, y0 - 52), (x0 + a + 13, y0 - 52), k); w(-26, 6, (.38, .030, .070)); w(-20, 0, (.92, .13, .22)); w(4, 8, (.98, .84, .84)); C.k.z = q.z
    tb = tq(52, 3); T.toggle(max(.05, t0 - .3), b, False); T.toggle(tb, b, True); T.move(tb, b, 196, 0, .46); T.toggle(tb + .46, b, False); C.capa('mujer', gr=g); respira(C, g, t0, t1, 1.5, BEAT * 1.6); C.pulsa([(52, (0, 4, 6))], r=1.6); T.color(tb + .1, C.lz.r, red(1.5), .2); T.color(tb + .34, C.lz.r, red(1.0), .3); return C
def t_cabina(sh):
    """segunda mitad del compas 52: dentro del coche. La aguja salta con cada acelerada y el volante tiembla."""
    L, T = sh.L, sh.T; t0, t1 = tq(52, 8), tq(53); C = Camara(sh, 'cabina', t0, t1, [(t0, 0, -26, 1.30), (t1, 0, 2, 1.06, 3, 2)], dict(fuera=.55, dentro=1, mi=1.1, md=1.1)); C.capa('fuera'); C.halos('fuera', v=.42, amin=5)
    X, Y = C.pt('fuera', 830, 168); q = C.ink(.55); lam = []
    for i, dx in enumerate((-28, 0, 28)): g = L.group(); lam.append(g); q.disc(X + dx, Y, 8.4, (.05, .012, .020)); q.disc(X + dx, Y, 7.4, (.95, .10, .20), gr=g); q.disc(X + dx, Y, 4.0, (1, .62, .66), gr=g); C.luz(q, X + dx, Y, 27, 25, ROJ, .42, g); q.z += 1
    C.k.z = max(C.k.z, q.z); [T.toggle(max(.05, t0 - .3), g, False) for g in lam[1:]]; g = L.group(); C.capa('dentro', gr=g); cx, cy = C.pt('dentro', 830, 597); n, c = L.group(), C.punto(cx, cy, [C.g, C.grupo(1), g]); q = C.ink(1).sub(gr=[g, n]); a0 = math.radians(222); u, w = (math.cos(a0), math.sin(a0)), (-math.sin(a0), math.cos(a0)); q.z += 1
    q.tri((cx - w[0] * 2.4, cy - w[1] * 2.4), (cx + u[0] * 41, cy + u[1] * 41), (cx + w[0] * 2.4, cy + w[1] * 2.4), (1, .16, .24)); q.line(cx, cy, cx + u[0] * 41, cy + u[1] * 41, 6, ROJ, ch=C.al(.30)); C.k.z = max(C.k.z, q.z); q = C.ink(1).sub(gr=g); q.disc(cx, cy, 7.2, (.060, .050, .066)); q.disc(cx, cy, 4.2, (.16, .13, .16)); C.k.z = max(C.k.z, q.z)
    for t, up, d, b in ((t0 + .06, 150, .16, .22), (tq(52, 11), 205, .13, .20), (tq(52, 14), 252, .12, .14)): T.rot(t, n, c, up, d, 3, 2); T.rot(t + d + .03, n, c, -up + (26 if up > 210 else 0), b, 1, 2); T.shake(t, 1.0 + up / 160, .20)
    m = L.group(); C.capa('mi', gr=[g, m]); C.capa('md', gr=[g, m]); vibra(sh, m, t0 + .04, t1, .7, .09); T.toggle(tq(52, 12), lam[1], True); C.pulsa([(52, (8, 11, 14))], r=1.7, c=1.2); return C
def parche(C, k, X, Y):
    """la calle que queda a la vista cuando los coches arrancan: asfalto mojado, linea de salida y muro bajo."""
    R = random.Random(5); xs = (62, 104, 150, 200, 246, 284); ys = (-24, -38, -53, -70, -92)
    for sg in (-1, 1):
        for a, b in zip(ys, ys[1:]):
            for u, v in zip(xs, xs[1:]): p = [(X + sg * (e + (a_ + 24) * -.18), Y + a_) for e, a_ in ((u, a), (v, a), (v, b), (u, b))]; g = R.uniform(.075, .150) * (1 - .30 * (u - 62) / 220); col = (g * 1.08, g * .92, g * 1.02); m = R.random() < .5; k.z += 1; [k._tri(p[i0], p[i1], p[i2], sc(col, R.uniform(.85, 1.2)), {}, (1, 1, 1)) for i0, i1, i2 in (((0, 1, 2), (2, 3, 0)) if m else ((1, 2, 3), (3, 0, 1)))]
        k.poly([(X + sg * 58, Y - 55), (X + sg * 296, Y - 58), (X + sg * 298, Y - 61), (X + sg * 58, Y - 57.6)], (.74, .69, .68)); k.poly([(X + sg * 58, Y - 20), (X + sg * 300, Y - 27), (X + sg * 304, Y - 37), (X + sg * 58, Y - 27)], (.045, .038, .052)); k.poly([(X + sg * 58, Y - 19), (X + sg * 300, Y - 25.6), (X + sg * 300, Y - 27.6), (X + sg * 58, Y - 20.4)], (.46, .14, .19))
def t_salida(sh):
    """primera mitad del compas 53: la linea de salida con los dos coches; el semaforo se llena. Despues de la llanta vuelve para el arranque."""
    L, T = sh.L, sh.T; t0, t1, ta, t2 = tq(53), tq(53, 8), tq(53, 12), tq(54); C = Camara(sh, 'salida', t0, t2, [(t0, -88, -34, 1.62), (t1, 4, 2, 1.12, 1, 2.2), (ta, 4, 2, 1.12, 0, 2), (t2, 0, -10, 1.30, 2, 2)], dict(cielo=.15, lejos=.25, lados=.72, port=.55, piso=1, vallas=.9, azul=1.05, rojo=1.05, p1=1.12, p2=1.12)); T.toggle(t1 - .02, C.g, False); T.toggle(ta - .02, C.g, True); T.zoom(ta - .02, 1.12, 0)
    C.capa('cielo'); C.capa('lejos'); C.capa('lados'); C.halos('lados', v=.40, amin=6); C.halos('lados', cl=(1,), lum=.8, v=.26, r=1.6, amin=60); s_ = lambda x, y: (np.abs(y - 22) < 7) & (np.abs(x) < 118); S, cor = corre_luces(C, ['port'], 6, t0, t2, per=.476, sel=s_); capa_corre(C, 'port', S, cor, sel=s_); C.halos('port', v=.40); X, Y = C.off(.55); q = C.ink(.55); lam, ver = [], []
    for x in (-26, -1, 25):
        g, v = L.group(), L.group(); lam.append(g); ver.append(v); x += X; y = 63 + Y; q.disc(x, y, 8.6, (.040, .012, .018)); q.disc(x, y, 7.4, (.96, .10, .20), gr=g); q.disc(x, y, 3.8, (1, .66, .70), gr=g); C.luz(q, x, y, 28, 25, ROJ, .42, g); q.disc(x, y, 7.4, (.16, .92, .48), gr=v); q.disc(x, y, 3.8, (.80, 1, .88), gr=v); C.luz(q, x, y, 34, 31, (.16, .92, .48), .42, v)
    C.k.z = max(C.k.z, q.z); T.toggle(max(.05, t0 - .3), lam[2], False); [T.toggle(max(.05, t0 - .3), v, False) for v in ver]; T.toggle(tq(53, 4), lam[2], True); T.shake(tq(53, 4), 1.2, .16); [T.toggle(ta, g, False) for g in lam]; [T.toggle(ta, v, True) for v in ver]
    C.capa('piso'); C.capa('vallas'); k = C.ink(1); X, Y = C.off(1); parche(C, k, X, Y); ve = L.group(); k.z += 1; [k.quad((a + X, -92 + Y), (b + X, -92 + Y), (b + X, -175 + Y), (a + X, -175 + Y), (.022, .018, .025), ch=C.al(.76), gr=ve) for a, b in ((-340, -66), (70, 340))]; T.alpha(max(.05, t0 - .3), ve, 0); T.alpha(ta + .10, ve, 1, .26); C.k.z = k.z;      # el reflejo de los coches se va con ellos
    vx, vy = 6, 36                                                                    # punto de fuga de la calle
    ca, cr = L.group(), L.group(); X, Y = C.off(1.05); gA, gR = C.grupo(1.05), None
    for n, g, sx in (('azul', ca, -1), ('rojo', cr, 1)): C.capa(n, gr=g); C.halos(n, cl=(1,), v=.34, r=2.3, lum=.5, amin=14, gr=g)
    pp, cc, hu = [], [], L.group()                                                    # hu: todo el humo, para poder repetir la toma sin el
    for n in ('p1', 'p2'): g = L.group(); pp.append((g, -70 if n == 'p1' else 70)); C.capa(n, gr=g); respira(C, g, t0, t1, 1.2, BEAT * (1.5 if n == 'p1' else 1.8)); T.move(ta + .10, g, -70 if n == 'p1' else 70, -8, .34, 3, 2)
    k = C.ink(1.05); [vaho(sh, k, x + X, -84 + Y, t0 + .04 + d, sx * 50, 14, 16, 48, .8, C.rnd, m=6, sp=.12, op=.30, c=(.30, .23, .28), tf=t1, gr=hu) for x, sx, d in ((-196, -1, 0), (206, 1, .07))]; vibra(sh, ca, t0 + .05, t1, .35, .10); vibra(sh, cr, t0 + .08, t1, .35, .10)
    # arranque: los dos coches se clavan, sueltan y se van hacia el fondo entre humo
    for g, x, d in ((ca, vx - 34, .0), (cr, vx + 34, .035)): c = C.punto(x + X, vy + Y, [C.g, gA, g]); cc.append((g, c)); T.move(ta + d, g, 0, -3.5, .07, 3, 2); T.scale(ta + d + .08, g, c, 2.3, 2.3, t2 - ta - d - .10, 2, 1.7, div=True)
    [humareda(sh, k, x + X, -80 + Y, ta - .02 + d, sx * 70, 34, 9, 40, 1.0, C.rnd, m=9, sp=.034, ab=84, op=.58, fin=.6, tf=t2, gr=hu) for x, sx, d in ((-236, -.6, 0), (-120, .55, .02), (132, -.55, .03), (250, .6, .05))]; C.pulsa([(53, (0, 4))], r=1.5, c=1.2); T.shake(ta, 3.2, .40); m = sh.macro([('pulse', C.lz.r, 1.9, .05, .4), ('pulse', C.lz.c, 1.3, .05, .4)]); sh.fire(ta, m); sh.rec['salida'] = dict(C=C, lam=lam, ver=ver, pp=pp, cc=cc, hu=hu, ve=ve, S=S, cen=C.punto(0, 0, [C.g])); return C
def t_rueda(sh):
    """tercer golpe del compas 53: la llanta patina y suelta humo."""
    L, T = sh.L, sh.T; t0, t1 = tq(53, 8), tq(53, 12); C = Camara(sh, 'rueda', t0, t1, [(t0, 8, -6, 1.14), (t1, 26, -12, 1.34, 0, 2)], dict(fondo=.6, coche=1)); C.capa('fondo'); C.halos('fondo', v=.42); C.halos('fondo', cl=(1,), lum=.7, v=.30, amin=30); g = L.group(); C.capa('coche', gr=g); X, Y = C.off(1); x, y = 81 + X, -29.5 + Y; r, G = L.group(), [C.g, C.grupo(1), g]; c = C.punto(x, y, G); q = C.ink(1).sub(gr=[g, r]); D, E, F = (.055, .050, .062), (.20, .185, .21), (.42, .39, .43)
    n = 30; A_ = [2 * math.pi * i / n for i in range(n + 1)]; k = C.ink(1).sub(gr=g); k.disc(x, y, 86, (.016, .013, .020)); k.disc(x, y, 58, (.050, .044, .055)); k.disc(x, y, 50, (.030, .026, .036)); C.k.z = q.z = k.z
    for i in range(5):
        for s_ in (-1, 1):
            a = 2 * math.pi * i / 5 + .3 + s_ * .17; b = 2 * math.pi * i / 5 + .3 + s_ * .30; u = lambda t, R, w=0: (x + R * math.cos(t) - w * math.sin(t), y + R * math.sin(t) + w * math.cos(t)); q.z += 1; q.quad(u(a, 16, -4.4), u(b, 80, -5.8), u(b, 80, 5.8), u(a, 16, 4.4), E); q.z += 1; q.quad(u(a, 16, 1.2), u(b, 80, 1.8), u(b, 80, 5.8), u(a, 16, 4.4), F if s_ > 0 else sc(F, .72))
    k = C.ink(1).sub(gr=g, z=q.z + 1)                                         # aro: la luz de arriba se queda quieta mientras los radios giran
    for a, b in zip(A_, A_[1:]): v = .5 + .5 * math.sin((a + b) / 2 + .5); u = lambda t, R: (x + R * math.cos(t), y + R * math.sin(t)); k.quad(u(a, 79), u(a, 88), u(b, 88), u(b, 79), mix((.07, .064, .078), (.52, .48, .53), v ** 1.6)); k.quad(u(a, 88), u(a, 90.5), u(b, 90.5), u(b, 88), mix((.03, .028, .036), (.20, .18, .21), v))
    k.disc(x, y, 18, (.020, .017, .024)); k.disc(x, y, 14.5, (.055, .046, .058)); k.poly([(x + a * .95, y + b * .95) for a, b in corazon(22, 1.0)], (1, .12, .23)); C.luz(k, x, y, 30, 28, ROJ, .42); C.k.z = k.z + 1; T.rot(t0, r, c, 660, t1 - t0 + .02)
    k = C.ink(1); humareda(sh, k, x - 92, -146 + Y, t0 - .16, -250, 74, 24, 56, .74, C.rnd, m=16, sp=.030, ab=90, op=.76, fin=.7, tf=t1); humareda(sh, k, x - 34, -148 + Y, t0 - .06, -90, 16, 14, 34, .60, C.rnd, m=9, sp=.045, ab=60, op=.76, fin=.6, tf=t1); vibra(sh, g, t0 + .02, t1, 1.3, .06); T.shake(t0, 2.0, t1 - t0); C.pulsa([(53, (8, 11))], r=1.6); return C
