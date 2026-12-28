"""Pinceles (luces, discos, haces, poligonos) y triggers para construir los fondos de la v9."""
from core import *
import random
SOLID, TRI, DISC, GLOW, GLOWM, GLOWS, LIN, QGLOW = 211, 693, 3621, 1888, 1886, 1887, 1011, 1012

class Lay:
    """Una capa: coordenadas de pantalla (0,0 = centro de camara al empezar la escena), grupos, capa z y canal."""
    def __init__(s, L, base, gr, zl=-5, zo=0, ch=None, hd=False):
        s.L, s.bx, s.by, s.gr, s.zl, s.zo, s.ch, s.hd = L, base[0], base[1], list(gr), zl, zo, ch, hd
        s.n = 0
    def sub(s, **k):
        q = Lay(s.L, (s.bx, s.by), s.gr, s.zl, s.zo, s.ch, s.hd)
        for a, v in k.items():
            if a == 'add': q.gr = s.gr + (v if isinstance(v, list) else [v])
            else: setattr(q, a, v)
        return q
    def put(s, i, x, y, sx, sy, rgb=None, ch=None, zo=None, rot=0, rx=None, ry=None, gr=None, hd=None, flip=(0, 0)):
        if abs(sx) < .004 or abs(sy) < .004: return None
        o = {'1': str(i), '2': num(s.bx + x), '3': num(s.by + y)}
        if rx is not None: o['131'] = num(round(rx, 2)); o['132'] = num(round(ry, 2))
        elif rot % 360: o['6'] = num(round(rot % 360, 2))
        o['128'] = num(sx); o['129'] = num(sy)
        c = ch if ch is not None else s.ch
        if c is not None: o['21'] = str(c)                       # los puntos de apoyo ocultos no llevan color
        if rgb is not None: o['41'] = '1'; o['43'] = hsv_from_red(rgb)
        o['24'] = str(s.zl); o['25'] = str(int(s.zo if zo is None else zo))
        g = s.gr + (gr if isinstance(gr, list) else [gr] if gr else [])
        if g: o['57'] = '.'.join(map(str, dict.fromkeys(g)))
        o['20'] = '2'
        for k in ('64', '67', '96', '121', '116'): o[k] = '1'
        if s.hd if hd is None else hd: o['103'] = '1'
        s.L.new.append(o); s.n += 1; s.L.firma(o)
        return o
    # ---- luces y formas
    def glow(s, x, y, rx, ry, rgb, rot=0, **k):
        i, r = (GLOW, 30) if max(rx, ry) > 14 else (GLOWM, 20) if max(rx, ry) > 7 else (GLOWS, 10)
        return s.put(i, x, y, rx / r, ry / r, rgb, rot=rot, **k)
    def disc(s, x, y, r, rgb, ry=None, **k): return s.put(DISC, x, y, r / 15, (ry or r) / 15, rgb, **k)
    def rect(s, x, y, w, h, rgb, rot=0, **k): return s.put(SOLID, x, y, w / 30, h / 30, rgb, rot=rot, **k)
    def lin(s, x, y, w, h, rgb, rot=0, **k):
        """degradado lineal: fuerte abajo, se apaga hacia arriba (girar con rot)."""
        return s.put(LIN, x, y, w / 30, h / 30, rgb, rot=rot, **k)
    def aff(s, i, cx, cy, ax, ay, bx, by, rgb, w=30, h=30, **k):
        """objeto i con ejes locales a (ancho) y b (alto) en unidades de mundo."""
        la, lb = math.hypot(ax, ay), math.hypot(bx, by)
        if la < .05 or lb < .05: return None
        ry = math.degrees(math.atan2(-ay, ax)); rx = math.degrees(math.atan2(bx, by))
        d = (rx - ry + 180) % 360 - 180
        if abs(d) < .3: return s.put(i, cx, cy, la / w, lb / h, rgb, rot=ry, **k)
        return s.put(i, cx, cy, la / w, lb / h, rgb, rx=rx % 360, ry=ry % 360, **k)
    def line(s, x0, y0, x1, y1, w, rgb, i=SOLID, **k):
        d = math.hypot(x1 - x0, y1 - y0); a = -math.degrees(math.atan2(y1 - y0, x1 - x0))
        return s.put(i, (x0 + x1) / 2, (y0 + y1) / 2, d / 30, w / 30, rgb, rot=a, **k)
    def tri(s, A, B, C, rgb, **k):
        """triangulo cualquiera (B = vertice del 'angulo recto')."""
        ax, ay, bx, by = B[0] - A[0], B[1] - A[1], C[0] - B[0], C[1] - B[1]
        if abs(ax * by - ay * bx) < .3: return None
        return s.aff(TRI, (A[0] + C[0]) / 2, (A[1] + C[1]) / 2, ax, ay, bx, by, rgb, **k)
    def quad(s, A, B, C, D, rgb, **k):
        ax, ay, bx, by = B[0] - A[0], B[1] - A[1], D[0] - A[0], D[1] - A[1]
        if abs(C[0] - (B[0] + bx)) + abs(C[1] - (B[1] + by)) < .4:
            return s.aff(SOLID, A[0] + (ax + bx) / 2, A[1] + (ay + by) / 2, ax, ay, bx, by, rgb, **k)
        s.tri(A, B, C, rgb, **k); s.tri(C, D, A, rgb, **k)
    def poly(s, P, rgb, **k):
        for A, B, C in earclip(P): s.tri(A, B, C, rgb, **k)
    def beam(s, x, y, ang, length, w0, w1, rgb, **k):
        """haz de luz desde (x,y): degradado lineal 503/1011 en trapecio (dos mitades)."""
        a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
        w = (w0 + w1) / 2
        return s.aff(LIN, x + ux * length / 2, y + uy * length / 2, nx * -w, ny * -w, ux * length, uy * length, rgb, **k)

def earclip(P):
    P = list(P); A = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    if A < 0: P.reverse()
    out = []; idx = list(range(len(P)))
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    guard = 0
    while len(idx) > 3 and guard < 4000:
        guard += 1; best = None
        for q in range(len(idx)):
            i, j, k = idx[q - 1], idx[q], idx[(q + 1) % len(idx)]
            if cr(P[i], P[j], P[k]) <= 1e-9: continue
            if any(cr(P[i], P[j], P[m]) >= -1e-9 and cr(P[j], P[k], P[m]) >= -1e-9 and cr(P[k], P[i], P[m]) >= -1e-9 for m in idx if m not in (i, j, k)): continue
            best = q; break
        if best is None: break
        out.append((P[idx[best - 1]], P[idx[best]], P[idx[(best + 1) % len(idx)]])); idx.pop(best)
    if len(idx) == 3: out.append(tuple(P[i] for i in idx))
    return out

class Trig:
    """triggers; la x sale siempre del tiempo musical."""
    def __init__(s, L, y0=2600): s.L, s.y, s.k = L, y0, 0
    def raw(s, i, x, **kv):
        s.k += 1
        o = {'1': str(i), '2': num(max(x, 1.0)), '3': num(s.y + 12 * (s.k % 60)), '36': '1', '20': '3'}
        for k, v in kv.items(): o[k.lstrip('k')] = num(v)
        s.L.new.append(o); return o
    def at(s, i, t, **kv): return s.raw(i, s.L.x(t), **kv)
    def lleva(s, t, g, kx, dur):
        """pega un grupo al avance del jugador (kx: cuanto lo sigue). A diferencia de Follow, el juego mueve el adorno una vez por cuadro y no 240 por segundo."""
        return s.at(901, t, k51=g, k28=0, k29=0, k10=dur, k58=1, k143=round(kx, 2), k144=1)
    def follow(s, t, g, mx, my, dur, ref=21): return s.at(1347, t, k51=g, k71=ref, k10=dur, k72=mx, k73=my)
    def move(s, t, g, dx=0, dy=0, dur=0, ease=0, rate=2, **k):
        q = dict(k51=g, k28=dx, k29=dy, k10=dur)
        if ease: q.update(k30=ease, k85=rate)
        q.update(k); return s.at(901, t, **q)
    def rot(s, t, g, c, deg, dur, ease=0, rate=2, lock=False):
        q = dict(k51=g, **({'k71': c} if c else {}), k68=deg, k10=dur)
        if ease: q.update(k30=ease, k85=rate)
        if lock: q['k70'] = 1
        return s.at(1346, t, **q)
    def scale(s, t, g, c, sx, sy, dur, ease=0, rate=2, div=False):
        q = dict(k51=g, k71=c, k150=sx, k151=sy, k10=dur)
        if div: q.update(k153=1, k154=1)
        if ease: q.update(k30=ease, k85=rate)
        return s.at(2067, t, **q)
    def alpha(s, t, g, a, dur=0): return s.at(1007, t, k51=g, k35=a, k10=dur)
    def toggle(s, t, g, on): return s.at(1049, t, k51=g, k56=1 if on else 0)
    def color(s, t, c, rgb, dur=0, op=1, blend=False):
        r, g, b = [int(round(max(0, min(1, v)) * 255)) for v in rgb]
        q = dict(k23=c, k7=r, k8=g, k9=b, k35=op, k10=dur)
        if blend: q['k17'] = 1
        return s.at(899, t, **q)
    def pulse(s, t, tgt, rgb, fi=0, ho=.03, fo=.3, grp=False):
        r, g, b = [int(round(max(0, min(1, v)) * 255)) for v in rgb]
        q = dict(k51=tgt, k45=fi, k46=ho, k47=fo, k7=r, k8=g, k9=b)
        if grp: q['k52'] = 1
        return s.at(1006, t, **q)
    def zoom(s, t, z, dur, ease=0, rate=2):
        q = dict(k371=z, k10=dur)
        if ease: q.update(k30=ease, k85=rate)
        return s.at(1913, t, **q)
    def shake(s, t, st, dur): return s.at(1520, t, k75=st, k10=dur)
