"""fis17.py: la fisica del jugador (cubo, nave y onda, con la gravedad para los dos lados) y un robot que busca el camino: que se pueda pasar, con cuanto margen, y por donde va el jugador (para las muestras).
Constantes del juego (240 pasos por segundo): gravedad .958199, salto 11.18, orbes y pads como en el juego."""
import math, bisect
G, VJ, VMAX = .958199024 * 54 * 54, 11.1800318 * 54, 15 * 54.
PAD = {'35': 16 * 54., '140': .65 * 16 * 54, '1332': 1.25 * 16 * 54}; ORBE = {'36': VJ, '141': .72 * VJ, '1333': 1.38 * VJ}
DT = 1 / 240
class Mundo:
    """solidos (x0, x1, y0, y1), mortales (x0, x1, y0, y1), orbes y pads (x, y, id, g), cambios [(x, modo o None, g o None)] ordenados."""
    def __init__(s): s.S, s.M, s.O, s.P, s.C, s.monedas = [], [], [], [], [], []; s.oculto = []; s.dual = []; s.T = []
    def lista(s):
        s.C.sort(key=lambda c: c[0])
        for n in 'SM': q = sorted(getattr(s, n)); setattr(s, n, q); setattr(s, '_a' + n, [r[0] for r in q]); setattr(s, '_w' + n, max([r[1] - r[0] for r in q] or [0]))
        s.O.sort(); s.P.sort(); s._o = [o[0] for o in s.O]; s._p = [o[0] for o in s.P]
    def cerca(s, n, x, m):
        q = getattr(s, n); a = getattr(s, '_a' + n); return [r for r in q[bisect.bisect_left(a, x - m - getattr(s, '_w' + n)):bisect.bisect_right(a, x + m)] if r[1] > x - m]
def paso_cubo(M, x, y, v, suelo, g, pulsa, nuevo, usados, S, H, O, P):
    """un paso de 1/240. v: velocidad hacia arriba (segun la gravedad g). -> (vivo, y, v, suelo, usados, gasto, giro_g)"""
    gasto = False; ng = g
    for i, (px, py, t, _) in P:
        if ('p', i) not in usados and abs(x - px) < 27.5 and abs(y - py) < 17.5: usados = usados | {('p', i)}; v = PAD[t]; suelo = False
    if not suelo and pulsa and nuevo:
        for i, (ox, oy, t, _) in O:
            if ('o', i) not in usados and abs(x - ox) < 33 and abs(y - oy) < 33: usados = usados | {('o', i)}; v = ORBE[t]; gasto = True; break
    if suelo and pulsa: v = VJ; suelo = False; gasto = True
    elif not suelo: v = max(-VMAX, v - G * DT)
    y0 = y; y += 0 if suelo else g * v * DT; ap = None
    for a, b, c, d in S:
        if x + 15 <= a or x - 15 >= b: continue
        if g > 0:
            if v <= 0 and y - 15 <= d + 1e-6 and y0 - 15 >= d - 10 and y > d: ap = d + 15 if ap is None else max(ap, d + 15)
            elif x + 4.5 > a and x - 4.5 < b and y + 4.5 > c and y - 4.5 < d: return False, y, v, suelo, usados, gasto
        else:
            if v <= 0 and y + 15 >= c - 1e-6 and y0 + 15 <= c + 10 and y < c: ap = c - 15 if ap is None else min(ap, c - 15)
            elif x + 4.5 > a and x - 4.5 < b and y + 4.5 > c and y - 4.5 < d: return False, y, v, suelo, usados, gasto
    if g > 0 and y <= 15 and v <= 0: ap = 15 if ap is None else max(ap, 15)
    if ap is not None: y, v, suelo = ap, 0., True
    elif suelo: suelo = False
    for a, b, c, d in H:
        if x + 15 > a and x - 15 < b and y + 15 > c and y - 15 < d: return False, y, v, suelo, usados, gasto
    return True, y, v, suelo, usados, gasto
def camino(M, L, t0, t1, y, modo='cubo', g=1, v=0., suelo=True, golpes=None, yr=(-200, 3000), dec=4, ancho=260, m=0., ver=False):
    """busca un camino vivo de t0 a t1. golpes: tiempos (s) donde conviene pulsar. dec: cada cuantos pasos se decide. m: margen extra alrededor de lo que mata.
    Devuelve [(t, x, y, giro o angulo, modo, g, pulsa)] a 240 por segundo, o el t mas lejano al que llega."""
    M.lista(); n = int(round((t1 - t0) / DT)); golpes = sorted(golpes or [])
    def costo(t):
        if not golpes: return 0
        i = bisect.bisect_left(golpes, t); return min(abs(t - golpes[k]) for k in (i - 1, i) if 0 <= k < len(golpes))
    # estado: y, v, suelo, usados, pulsando, costo, historia (enlazada)
    E = [(y, v, suelo, frozenset(), False, 0., None)]; ci = ti = 0; M.T.sort()
    while ti < len(M.T) and M.T[ti][0] - 28 < L.x(t0) - 1: ti += 1
    while ci < len(M.C) and M.C[ci][0] < L.x(t0) - 1: ci += 1
    HM = [(modo, g)]
    for k in range(n):
        t = t0 + (k + 1) * DT; x = L.x(t); mo, gg = HM[-1]
        while ci < len(M.C) and M.C[ci][0] <= x + (32 if M.C[ci][1] else 27.5):
            _, a, b = M.C[ci]; ci += 1
            if a and a != mo: E = [(q[0], q[1] * (.5 if a == 'nave' or mo == 'nave' else 1.) * 1., False) + q[3:] for q in E]
            if b and b != gg: E = [(q[0], -q[1] * .5, False) + q[3:] for q in E]
            mo, gg = a or mo, b or gg
        while ti < len(M.T) and M.T[ti][0] <= x + 28: E = [(M.T[ti][1], q[1], False) + q[3:] for q in E]; ti += 1
        HM.append((mo, gg)); S = M.cerca('S', x, 15); H = [(a - m, b + m, c - m, d + m) for a, b, c, d in M.cerca('M', x, 15 + m)]
        i0, i1 = bisect.bisect_left(M._o, x - 34), bisect.bisect_right(M._o, x + 34); O = [(i, M.O[i]) for i in range(i0, i1)]; i0, i1 = bisect.bisect_left(M._p, x - 28), bisect.bisect_right(M._p, x + 28); P = [(i, M.P[i]) for i in range(i0, i1)]
        N = {}; toca = k % dec == 0
        for q in E:
            y, v, su, us, pu, co, h = q
            if mo == 'cubo':
                ops = [pu] if not toca else ([False, True] if su or any(('o', i) not in us and abs(x - o[0]) < 33 and abs(y - o[1]) < 33 for i, o in O) else [False])
                if pu and not toca: ops = [True]
                for p in ops:
                    nuevo = p and not pu; ok, y2, v2, s2, u2, ga = paso_cubo(M, x, y, v, su, gg, p and (nuevo or su), nuevo, us, S, H, O, P)
                    if not ok or not yr[0] < y2 < yr[1]: continue
                    c2 = co + (costo(t) * 6 + .02 if nuevo else 0); K = (round(y2, 0), round(v2 / 12), s2, p, u2 if O or P else 0); r = (y2, v2, s2, u2, p, c2, (h, p, y2))
                    if K not in N or N[K][5] > c2: N[K] = r
            elif mo == 'nave':
                for p in ([pu] if k % 6 else (False, True)):
                    a = (1397.05 if v <= 103.485 else 1117.64) if p else (-1341.17 if v >= 103.485 else -894.11); v2 = min(432., max(-345.6, v + a * DT)); y2 = y + gg * v2 * DT; ok = yr[0] < y2 < yr[1]
                    for a_, b_, c_, d_ in S:
                        if x + 15 > a_ and x - 15 < b_ and y2 + 15 > c_ and y2 - 15 < d_:
                            if v2 <= 0 and y - 15 >= d_ - 10 and gg > 0: y2, v2 = d_ + 15, 0.
                            elif v2 >= 0 and y + 15 <= c_ + 10 and gg > 0: y2, v2 = c_ - 15, 0.
                            elif x + 4.5 > a_ and x - 4.5 < b_ and y2 + 4.5 > c_ and y2 - 4.5 < d_: ok = False
                    if not ok or any(x + 15 > a_ and x - 15 < b_ and y2 + 15 > c_ and y2 - 15 < d_ for a_, b_, c_, d_ in H): continue
                    c2 = co + (.03 + costo(t) * .5 if p != pu else 0); K = (round(y2 / 1.5), round(v2 / 16), p); r = (y2, v2, False, us, p, c2, (h, p, y2))
                    if K not in N or N[K][5] > c2: N[K] = r
            else:                                                              # onda: 45 grados
                vx = (L.x(t) - L.x(t - DT)) / DT
                for p in ([pu] if k % dec else (False, True)):
                    y2 = y + gg * (vx if p else -vx) * DT; ok = yr[0] < y2 < yr[1]
                    if not ok or any(x + 6 > a_ and x - 6 < b_ and y2 + 6 > c_ and y2 - 6 < d_ for a_, b_, c_, d_ in H) or any(x + 6 > a_ and x - 6 < b_ and y2 + 6 > c_ and y2 - 6 < d_ for a_, b_, c_, d_ in S): continue
                    c2 = co + (.05 + costo(t) * 3 if p != pu else 0); K = (round(y2 / 1.2), p); r = (y2, 0., False, us, p, c2, (h, p, y2))
                    if K not in N or N[K][5] > c2: N[K] = r
        if not N: return dict(vivo=False, t=t, x=x, ult=E[:3] and [(round(q[0], 1), round(q[1]), q[2]) for q in E[:6]], hist=_hist(min(E, key=lambda q: q[5])[6], HM, L, t0))
        E = sorted(N.values(), key=lambda q: q[5])[:ancho]
    b = min(E, key=lambda q: q[5]); return dict(vivo=True, fin=b[:3], hist=_hist(b[6], HM, L, t0), n=len(E))
def _hist(h, HM, L, t0):
    q = []
    while h: q.append(h[1:]); h = h[0]
    q.reverse(); R = []; giro = 0.; ya = None
    for k, (p, y) in enumerate(q):
        t = t0 + (k + 1) * DT; mo, g = HM[k + 1]; dy = 0 if ya is None else y - ya; ya = y; dx = L.x(t) - L.x(t - DT)
        if mo == 'cubo': giro = giro + 415.4 * DT * g if abs(dy) > .02 else giro + (round(giro / 90) * 90 - giro) * min(1, DT * 28)
        else: a = -math.degrees(math.atan2(dy, dx)); giro = a if mo == 'onda' else giro + (a - giro) * .15
        R.append((t, L.x(t), y, giro, mo, g, p))
    return R
def clics(H): return [round(b[0], 3) for a, b in zip(H, H[1:]) if b[6] and not a[6]]
def margen(M, L, t0, t1, y, tope=8, **k):
    """hasta cuantas unidades se pueden inflar los obstaculos sin que deje de haber camino."""
    r = None
    for m in (0, 1, 2, 3, 4, 6, 8, 10, 12)[:tope]:
        if not camino(M, L, t0, t1, y, m=m, **k)['vivo']: break
        r = m
    return r
