"""c16.py: la ciudad de la bahia (final) dibujada con geometria exacta: cada edificio con su cara, su costado en perspectiva, pisos, columnas de ventanas, cornisa y azotea; cerro con casas, malecon con locales, palmeras y lanchas. Deja pz/f_ciudad.npz y su reflejo pz/f_ciudad_r.npz."""
from c12 import *
import json, random
PX = 4.; X0, X1, ALTO = -452., 412., 196.; VX, KD = 45., .062; r = random.Random(77); PZ = []; ANT = []
mz = lambda a, b, k: tuple(u + (v - u) * k for u, v in zip(a, b)); es = lambda c, k: tuple(min(1, v * k) for v in c)
AIRE = (.128, .100, .094); CAL = [(1, .78, .46), (1, .84, .58), (1, .70, .36), (.94, .90, .80), (1, .74, .42)]
fx = lambda x: (x - X0) * PX; fy = lambda y: (ALTO - y) * PX
def rect(x, y, w, h, c, a=0.): PZ.append([0, fx(x), fy(y), w * PX / 2, h * PX / 2, -math.radians(a), 0, *c, 1, 0, w * h])
def rec4(x0, x1, y0, y1, c): rect((x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0), y1 - y0, c)
def tri(A, B, C, c): PZ.append([1, fx(A[0]), fy(A[1]), fx(B[0]), fy(B[1]), fx(C[0]), fy(C[1]), *c, 1, 0, abs((B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])) / 2])
def disc(x, y, a, b, c): PZ.append([2, fx(x), fy(y), a * PX, b * PX, 0, 0, *c, 1, 0, 3.14 * a * b])
def linea(x0, y0, x1, y1, w, c): rect((x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0), w, c, math.degrees(math.atan2(y1 - y0, x1 - x0)))
def costado(x, y0, h, sg, sw, c, k=KD):
    """cara lateral en perspectiva: el borde de arriba baja hacia el punto de fuga."""
    a = x + sg * sw; h2 = y0 + h - (y0 + h) * k; rec4(x, a, y0, h2, c); tri((x, h2), (x, y0 + h), (a, h2), c)
def torre(x, w, h, tipo, c, br, lit=.24, y0=0., corona=True, k=KD):
    sg = 1 if x < VX else -1; bd = x + sg * w / 2; sw = max(1.6, abs(VX - bd) * k); C = mz(c, AIRE, br); osc, cla = es(C, .56), es(C, 1.42); luz = mz(es(C, 1.55), (.34, .32, .33), .16); a, b = x - w / 2, x + w / 2; ve = es(C, .44)
    costado(bd, y0, h, sg, sw, luz, k); rec4(a, b, y0, y0 + h, C)
    nf = max(2, int((h - 5) / 5.6)); hv = (h - 5) / nf; nc = max(2, int((w - 3) / 5.4)); pv = (w - 3) / nc; X = lambda i: a + 1.5 + i * pv; Y = lambda j: y0 + 3 + j * hv
    if tipo == 'viv':                                                          # columnas de ventanas cortadas por las losas de cada piso
        for i in range(nc): rec4(X(i) + pv * .22, X(i) + pv * .78, Y(0) + 1, Y(nf) - .6, ve)
        for j in range(1, nf + 1): rec4(a + .4, b - .4, Y(j) - hv * .42, Y(j) + (.10 * hv if j < nf else 0), C)
    elif tipo == 'ofi':                                                        # franjas corridas y pilares
        for j in range(nf): rec4(a + 1.2, b - 1.2, Y(j) + hv * .10, Y(j) + hv * .64, ve)
        for i in range(0, nc + 1, 2): rec4(X(i) - .5, X(i) + .5, y0, y0 + h - 1.5, es(C, 1.15))
    else:                                                                      # torre de cristal: reflejo del cielo en diagonal y perfiles finos
        u = r.uniform(.2, .5); g1 = mz(C, (.30, .29, .32), .22); tri((a + w * u, y0 + h - 2), (min(b, a + w * (u + .55)), y0 + h - 2), (a + w * u, y0 + h * .36), g1); tri((a, y0 + h * .55), (a + w * .5, y0 + h * .30), (a, y0 + h * .12), g1)
        for i in range(nc + 1): rec4(X(i) - .28, X(i) + .28, y0, y0 + h - 1, osc)
        for j in range(0, nf + 1, 1): rec4(a, b, Y(j) - .28, Y(j) + .28, osc)
    pt = r.uniform(.6, 1.4) * lit; b0 = r.choice(CAL)
    for j in range(nf):
        lleno = r.random() < (.16 if tipo != 'viv' else .0); i = 0
        while i < nc:
            if lleno or r.random() < pt:
                q = r.choice(CAL) if r.random() < .3 else b0; q = (.62, .74, .92) if r.random() < .05 else q; q = es(mz(q, AIRE, br * .7), r.uniform(.55, 1.)); n = 1
                if tipo == 'viv': rec4(X(i) + pv * .22, X(i) + pv * .78, Y(j) + hv * .10, Y(j) + hv * .58, q)
                else: n = min(nc - i, r.randrange(1, 5) if not lleno else r.randrange(2, 6)); q = es(q, .82); rec4(X(i) + .7, X(i + n) - .7, Y(j) + hv * .12, Y(j) + hv * (.62 if tipo == 'ofi' else .86), q)
                i += n
            else: i += 1
    if sw > 5:                                                                 # ventanas del costado, siguiendo la fuga
        m = max(1, int(sw / 4.6))
        for j in range(nf):
            y = Y(j) + hv * .34; f = lambda u: y * (1 - k * u)
            if tipo != 'viv': linea(bd + sg * sw * .08, f(.08), bd + sg * sw * .92, f(.92), hv * .50, es(luz, .56))
            for i in range(m):
                u = (i + .5) / m; q = es(mz(r.choice(CAL), AIRE, br * .7), r.uniform(.5, .95)) if r.random() < pt * .8 else es(luz, .50)
                if tipo == 'viv' or q[0] > .3: rect(bd + sg * sw * u, f(u), sw / m * .52, hv * .46, q)
    rec4(bd - .35, bd + .35, y0, y0 + h, cla); top = y0 + h                       # arista con luz de luna
    rec4(a - .7, b + .7, top - 1.5, top + .5, cla); linea(bd, top - .5, bd + sg * sw, (top - .5) * (1 - k), 1.8, es(luz, 1.25))
    if not corona: return top
    e = r.random()
    if h > 74 and e < .75:
        w2, h2 = w * r.uniform(.5, .68), h * r.uniform(.10, .20); t = torre(x + sg * w * .06, w2, h2, tipo, c, br, lit, top, False, k); m = r.uniform(12, 20); linea(x, t, x, t + m, .9, osc); linea(x - 1.8, t + m * .55, x + 1.8, t + m * .55, .5, osc); ANT.append((x, t + m)); return t
    if e < .5: q = x + w * r.uniform(-.24, .1); rec4(q - w * .16, q + w * .16, top, top + 4.6, osc); rec4(q - w * .16 - .4, q + w * .16 + .4, top + 4.2, top + 5., C); m = r.uniform(7, 14); linea(q, top + 5, q, top + 5 + m, .6, osc); h > 60 and ANT.append((q, top + 5 + m))
    elif e < .8: q = x - sg * w * .2; [linea(q + s, top, q + s, top + 3, .5, osc) for s in (-1.8, 1.8)]; rec4(q - 2.6, q + 2.6, top + 2.8, top + 7.4, es(C, .74)); tri((q - 3, top + 7.4), (q, top + 9.4), (q + 3, top + 7.4), osc)
    for _ in range(2): q = x + w * r.uniform(-.4, .4); rec4(q - 1.6, q + 1.6, top, top + 2., es(C, .8))
    return top
PAL = [(.165, .125, .108), (.150, .142, .144), (.190, .168, .148), (.122, .112, .118), (.175, .140, .118)]; VID = [(.085, .092, .112), (.098, .100, .108)]
def fila(xs, alto, br, lit):
    for x, w in xs: h = alto(x) * r.uniform(.86, 1.12); tp = r.choices(('viv', 'ofi', 'vid'), (5, 3, 3 if h > 60 else .4))[0]; torre(x, w, h, tp, r.choice(VID if tp == 'vid' else PAL), br, lit)
def pasos(a, b, w0, w1, hue):
    x, R = a, []
    while x < b: w = r.uniform(w0, w1); R.append((x + w / 2, w)); x += w + r.uniform(*hue)
    return R
g = lambda x, m, s: math.exp(-((x - m) / s) ** 2)
def ciudad():
    lejos = lambda x: 34 + 92 * g(x, -208, 70) + 44 * g(x, -350, 60) + 26 * g(x, 128, 40) + 86 * g(x, 345, 62); cerca = lambda x: 24 + 44 * g(x, -270, 90) + 24 * g(x, -130, 50) + 10 * g(x, 60, 60) + 20 * g(x, 170, 60)
    for x, w, h, c in ((40, 60, 26, 0), (70, 50, 32, 0), (4, 44, 34, 0), (100, 40, 30, 0)): rec4(x - w / 2, x + w / 2, 0, h * .8, mz((.10, .085, .085), AIRE, .5))
    A = pasos(-450, 0, 30, 46, (-1, 7)) + pasos(96, 412, 30, 44, (0, 9)); A.sort(key=lambda a: -abs(a[0] - VX)); fila(A, lejos, .42, .20)
    # cerro con casas
    cer = lambda x: 3 + 66 * g(x, 268, 98) + 22 * g(x, 150, 50); N = 34; xs = [100 + i * (320 / N) for i in range(N + 1)]
    for i in range(N): a, b = xs[i], xs[i + 1]; ya, yb = cer(a), cer(b); m = min(ya, yb); co = es((.072, .070, .054), r.uniform(.8, 1.2)); rec4(a - .2, b + .2, 0, m, co); tri((a, m), ((a if ya > yb else b), max(ya, yb)), (b, m), co)
    CS = []
    for j in range(9):
        q = 1 - j / 9; x = 112 + r.uniform(0, 14)
        while x < 408: CS.append((q, x, cer(x) * q)); x += r.uniform(15, 27)
    for q, x, y in CS:
        if y < 7: continue
        for _ in range(2): u = x + r.uniform(-11, 11); s = r.uniform(3.2, 6.2); co = r.choice([(.040, .050, .032), (.050, .054, .036), (.034, .042, .030)]); disc(u, y + s * .5, s * 1.1, s, co); disc(u + s * .25, y + s * .9, s * .62, s * .5, es(co, 1.5))
        if r.random() < .80:
            w, h = r.uniform(9, 14), r.uniform(6, 9); c = mz(r.choice([(.25, .20, .16), (.29, .25, .21), (.22, .15, .12), (.20, .20, .20), (.30, .22, .15)]), AIRE, .25 * q); sd = 3.2; a, b = x - w / 2, x + w / 2; y -= 3
            rec4(a - sd, a + .1, y, y + h - .4, es(c, 1.3)); rec4(a, b, y, y + h, c); te = r.choice([(.20, .085, .055), (.17, .080, .058), (.13, .10, .09)])
            if r.random() < .6: tri((a - .8, y + h - .3), (x, y + h + 4), (b + .8, y + h - .3), te); tri((a - .8, y + h - .3), (x, y + h + 4), (a - sd - .8, y + h + .4), es(te, 1.6)); tri((x, y + h + 4), (x - sd, y + h + 4.4), (a - sd - .8, y + h + .4), es(te, 1.6))
            else: rec4(a - .6, b + .6, y + h - .6, y + h + .7, es(c, 1.5)); rec4(a - sd - .4, a, y + h - .8, y + h + .4, es(c, 1.8))
            for f in ((.18, .62) if w < 11.5 else (.10, .42, .74)): on = r.random() < .62; q_ = es(r.choice(CAL), r.uniform(.62, 1.)) if on else es(c, .42); rec4(a + w * f, a + w * (f + .2), y + h * .36, y + h * .76, q_)
    B = pasos(-452, 122, 32, 48, (0, 6)); B.sort(key=lambda a: -abs(a[0] - VX)); fila(B, cerca, .12, .26)
    # malecon
    for a in range(-452, 412, 144): rec4(a, a + 144.2, -1, 5.4, (.060, .052, .048)); rec4(a, a + 144.2, 5.0, 6.0, (.20, .165, .135)); rec4(a, a + 144.2, -.6, .8, (.030, .028, .026))
    LO = ((-392, 58, (.62, .12, .08)), (-300, 46, (.16, .36, .26)), (-150, 66, (.66, .16, .08)), (-62, 44, (.72, .42, .10)), (52, 62, (.18, .34, .40)), (158, 52, (.62, .14, .08)), (262, 60, (.70, .40, .12)), (352, 44, (.20, .36, .28)))
    for x, w, c in LO:
        a, b = x - w / 2, x + w / 2; sg = 1 if x < VX else -1; bd = x + sg * w / 2; rec4(bd, bd + sg * (2 + abs(VX - bd) * .03), 5.4, 19, (.17, .135, .11)); rec4(a, b, 5.4, 20, (.115, .088, .074)); rec4(a + 1.6, b - 1.6, 7, 15.4, (1, .74, .40)); n = int(w / 7.2); pv = (w - 3.2) / n
        for i in range(n): f = r.random(); f < .62 and rec4(a + 1.6 + i * pv + .8, a + 1.6 + (i + 1) * pv - .8, 11.4, 15.2, (1, .86, .58)); f < .5 and (rec4(a + 1.6 + (i + .5) * pv - .8, a + 1.6 + (i + .5) * pv + .8, 7, 10.4, (.20, .10, .06)), disc(a + 1.6 + (i + .5) * pv, 11.2, .9, .9, (.20, .10, .06)))
        for i in range(n + 1): rec4(a + 1.6 + i * pv - .45, a + 1.6 + i * pv + .45, 5.4, 16, (.10, .07, .055))
        m = max(4, int(w / 6)); [rec4(a - 1 + i * (w + 2) / m, a - 1 + (i + 1) * (w + 2) / m + .05, 15.2, 18.2, es(c, .8) if i % 2 else es((.70, .62, .52), .74)) for i in range(m)]; rec4(a - 1, b + 1, 18, 19, es(c, .5)); rec4(a - .6, b + .6, 19.8, 21, (.24, .19, .155)); rec4(a + w * .22, b - w * .22, 21, 24.4, (.070, .055, .050)); rec4(a + w * .26, b - w * .26, 22, 23.4, mz(c, (1, .82, .5), .55))
    for x in range(-440, 412, 31):
        if any(abs(x - a) < w / 2 + 2 for a, w, _ in LO): continue
        linea(x, 5.4, x, 20, .8, (.090, .075, .066)); linea(x, 20, x + 3, 21, .7, (.090, .075, .066)); disc(x + 3.2, 20.2, 1.4, 1.1, (1, .86, .58))
    for x in (-430, -346, -258, -226, -196, -104, -18, 4, 98, 120, 206, 222, 308, 392):
        h = r.uniform(17, 25); d = r.uniform(-2.4, 2.4); u, v = x + d, 5 + h; linea(x, 5, x + d * .4, 5 + h * .55, 1.5, (.105, .080, .062)); linea(x + d * .4, 5 + h * .55, u, v, 1.2, (.120, .092, .070))
        for a in (8, 42, 84, 132, 168, 205, 335): a_ = math.radians(a + r.uniform(-9, 9)); L_ = r.uniform(7, 9.5); m = (u + L_ * .6 * math.cos(a_), v + L_ * .6 * math.sin(a_) + 1.3); p = (u + L_ * math.cos(a_) * 1.08, v + L_ * math.sin(a_) - 2.4); co = es((.056, .066, .040), r.uniform(.8, 1.5)); tri((u, v - .5), m, (u + .3, v + .9), co); tri((m[0], m[1] + .5), p, (m[0] - .3 * math.cos(a_), m[1] - 1.3), co)
    for x, s, c in ((-410, 1, (.30, .29, .28)), (-352, -1, (.24, .10, .08)), (-236, 1, (.27, .26, .25)), (-108, -1, (.16, .20, .22)), (112, 1, (.30, .28, .26)), (214, -1, (.26, .11, .08)), (318, 1, (.28, .27, .26))):
        rec4(x - 11, x + 11, -2.4, 1.8, c); tri((x + s * 11, 1.8), (x + s * 17, 2.6), (x + s * 11, -2.4), c); rec4(x - 11, x + 11, 1.2, 2.2, es(c, 1.7)); rec4(x - 7, x + 2, 2, 6, es(c, .75)); rec4(x - 6, x + 1, 3.2, 5, (1, .78, .46) if r.random() < .6 else (.10, .09, .09)); linea(x - 2, 6, x - 2, 14, .45, (.16, .14, .13)); rec4(x - 11, x + 11, -3, -2, (.035, .030, .030))
def pinta(P, H, W, ids=False):
    I = np.zeros((H, W, 3), np.float32) if not ids else np.full((H, W), -1, np.int32); A = np.zeros((H, W), np.uint8)
    for i, p in enumerate(P):
        c = tuple(float(v) for v in p[7:10]) if not ids else int(i); S = 16
        if p[0] == 1: Q = np.array(p[1:7]).reshape(3, 2)
        elif p[0] == 2: a = np.arange(28) * math.pi / 14; Q = np.stack([p[1] + p[3] * np.cos(a), p[2] + p[4] * np.sin(a)], 1)
        else: u, v = math.cos(p[5]), math.sin(p[5]); Q = np.array([[p[1] + a * p[3] * u - b * p[4] * v, p[2] + a * p[3] * v + b * p[4] * u] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        q = [np.round((Q - .5) * S).astype(np.int32)]; cv2.fillPoly(I, q, c, shift=4); cv2.fillPoly(A, q, 1, shift=4)
    return I, A
if __name__ == '__main__':
    t = time.time(); ciudad(); P = np.array(PZ, float); W, H = int((X1 - X0) * PX), int((ALTO + 4) * PX); n0 = len(P)
    I, _ = pinta(P, H, W, True); vis = np.bincount(I[I >= 0], minlength=len(P)) / PX ** 2; ok = vis > np.maximum(.35, P[:, 12] * .035); P = P[ok]; P[:, 12] = np.minimum(P[:, 12], vis[ok])        # fuera lo que queda tapado
    N = niveles(P); np.savez_compressed(AQ + '/pz/f_ciudad.npz', P=P.astype(np.float32), N=N.astype(np.int16), M=json.dumps(dict(px=PX, w=W, h=int(2 * ALTO * PX)))); json.dump([[round(a - (X0 + X1) / 2, 1), round(b, 1)] for a, b in ANT], open(AQ + '/pz/f_ciudad.json', 'w'))
    I, A = pinta(P, H, W); T = np.dstack([I, A.astype(np.float32)]); cv2.imwrite(B3 + '/r/ciudad_exacta.jpg', (np.clip(I + (1 - A[..., None]) * np.array((.05, .05, .06)), 0, 1)[..., ::-1] * 255).astype(np.uint8)); print(f'f_ciudad {n0} -> {len(P)} piezas, escalones {N.max()}, tipos {np.bincount(P[:, 0].astype(int))}, {time.time() - t:.1f}s', flush=True)
    px = 1.6; T = cv2.resize(T[:int(ALTO * PX)], (int((X1 - X0) * px), int(ALTO * px)), interpolation=cv2.INTER_AREA); hace('f_ciudad_r', cv2.GaussianBlur(agua(T, px, 12, .80, (.030, .024, .022), 1.5)[:int(56 * px)], (0, 0), sigmaX=.8, sigmaY=1.3), 420, px, tipos='rtem', its=100, cand=36, lama=.26, mx=200)
