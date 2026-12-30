"""Dibujos del coche: sombreado de noche (cielo, franja de ciudad, farolas) y trazado."""
from coche3d import *; from traza import *
def luz(g, lamp=0.0, key=(-.45, .75, -.35), city=.55, strip=.85, rim=None, amb=.05, seed=3):
    """tono 0..1 de una chapa brillante de noche. lamp: desfase de las farolas que pasan."""
    R, N, y = g.r, g.n, g.r[..., 1]; az = np.arctan2(R[..., 0], R[..., 2]); fr = .30 + .70 * (1 - g.nv) ** 3
    sky = .10 * np.clip(y * 1.6 + .2, 0, 1); hz = np.exp(-((y - .10) / .085) ** 2) * (.70 + .30 * np.sin(az * 9 + seed)); hz2 = .35 * np.exp(-((y - .27) / .05) ** 2) * (np.sin(az * 5 + seed * 2) > .1)
    st = 0
    for s in (-1, 1): u = np.abs(R[..., 0] / np.maximum(y, .05) - s * .62); st = st + np.exp(-(u / .11) ** 4) * (y > .25)
    k = A(key, float); k /= np.linalg.norm(k); d = np.clip(N @ k, 0, 1); sp = np.clip(R @ k, 0, 1) ** 30; T = amb + .22 * d + .10 * np.clip(N[..., 1], 0, 1) + (city * (hz + hz2) + strip * st) * fr * 1.25 + sky + .5 * sp
    if rim is not None: r = A(rim, float); r /= np.linalg.norm(r); T = T + .8 * np.clip(N @ r, 0, 1) ** 2 * (1 - g.nv) ** 1.5
    dn = np.clip((g.p[..., 1] - .12) / .45, 0, 1); return T * (.45 + .55 * dn)
def ventana(V, cam, mg=2):
    q = V[(V - cam.p) @ cam.d > .1] if not cam.ortho else V; S = cam(q); return (math.floor(S[:, 0].min() - mg), math.floor(S[:, 1].min() - mg), math.ceil(S[:, 0].max() + mg), math.ceil(S[:, 1].max() + mg))
def coche(win, cam, res=8, spin=.1, steer=0, tol=.25, amin=1.6, wheels=True, wing=True, light=None, near=.05, tonos=(.07, .15, .26, .40, .58, .78), umbral=(.12, .22, .34, .50, .72), pos=(0, 0, 0), yaw=0, extra=None, simple=False, fins=True):
    """win None: se calcula. extra(g, m, T, D): capas adicionales (reflejos que pasan)."""
    M = car(spin, steer, wing, wheels, fins); R = rot(yaw=yaw)
    if yaw or any(pos): M = M.moved(yaw=yaw, pos=pos)
    win = win or ventana(M.join()[0], cam); g = GBuf(M, cam, win, res, near); on = g.id >= 0; m = np.zeros(g.m.shape, np.uint8); m[on] = zonas((g.p[on] - A(pos, float)) @ R, g.m[on]); T = luz(g, **(light or {})); D = Dib(); L = lambda *k: np.isin(m, k)
    levels(D, g, T, on, 'base', (), (.015,), tol, amin)                                                            # silueta casi negra: las juntas se leen solas
    levels(D, g, T, L(9), 'interior', (.2,), (.05, .12), tol, amin) if not simple else None
    levels(D, g, T, L(1), 'chapa', umbral, tonos, tol, amin)
    levels(D, g, T, L(2), 'cristal', *(((.32,), (.05, .20)) if simple else ((.20, .38, .62), (.045, .12, .26, .55))), tol, amin * (2 if simple else 1))
    levels(D, g, T, L(3, 8, 4), 'negro', (.24, .42), (.02, .075, .16), tol, amin) if not simple else levels(D, g, T, L(3, 8), 'negro', (.42,), (.12,), tol, amin * 1.5, base=False)
    levels(D, g, T * 1.3 + .12, L(5, 11, 13), 'llanta', *(((.45,), (.12, .50)) if simple else ((.30, .50), (.10, .30, .62))), tol * .8, amin * (.9 if simple else .5), sm=.15)
    levels(D, g, T, L(10), 'matricula', (), (.72,), tol, amin); levels(D, g, T, L(6), 'faro', (), (.55,), tol, amin); levels(D, g, T, L(12), 'drl', (), (1,), tol, amin * .6); levels(D, g, T, L(7), 'piloto', (), (.9,), tol, amin * .6)
    if extra: extra(g, m, T, D)
    return D, g, m
def png(D, fn, win, res=4, skin=None, bg=(10, 14, 36)):
    """vista rapida sin pasar por el nivel"""
    from PIL import Image, ImageDraw; import colorsys
    R = {'chapa': [(0, (0, 1, 5)), (.18, (2, 6, 40)), (.42, (6, 30, 150)), (.62, (20, 80, 250)), (.80, (110, 170, 255)), (1, (235, 245, 255))], 'gris': [(0, (1, 2, 5)), (.2, (8, 12, 28)), (.5, (50, 70, 120)), (.8, (150, 180, 235)), (1, (240, 248, 255))]}
    def c(tag, v):
        if tag == 'piloto': return (255, 40, 100)
        if tag in ('faro', 'drl', 'matricula'): return (200, 225, 255) if tag != 'drl' else (255, 255, 255)
        r = R['chapa' if tag == 'chapa' else 'gris']
        for (a, p), (b, q) in zip(r, r[1:]):
            if v <= b: k = (v - a) / (b - a); return tuple(int(x + (y - x) * k) for x, y in zip(p, q))
        return r[-1][1]
    W, H = int((win[2] - win[0]) * res), int((win[3] - win[1]) * res); im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im); P = lambda x, y: ((x - win[0]) * res, (win[3] - y) * res)
    for q in D.L:
        for t in q.get('T', ()): d.polygon([P(*t[0:2]), P(*t[2:4]), P(*t[4:6])], fill=c(q['tag'], q['v']))
        if 'P' in q: d.line([P(*p) for p in q['P']], fill=c(q['tag'], q['v']), width=max(1, int(q['w'] * res)))
    im.save(fn); return im
if __name__ == '__main__':
    import time
    from PIL import Image; I = []
    for n, yaw, d, h, ly, f in (('tras', 0, 6.2, 1.15, .62, 330), ('tras2', -14, 6.2, 1.1, .62, 330), ('front', 180, 6.2, .8, .62, 330), ('tq', 215, 7.5, 1.3, .6, 330)):
        a = math.radians(yaw); cam = Cam((-math.sin(a) * d, h, -math.cos(a) * d), look=(0, ly, 0), f=f); win = (-100, -45, 100, 45)
        for j, k in enumerate((dict(tol=.32, amin=4, tonos=(.07, .17, .30, .48, .72), umbral=(.13, .25, .40, .64)), dict(tol=.45, amin=6, tonos=(.08, .20, .38, .70), umbral=(.15, .30, .56)))): D, g, m = coche(win, cam, **k); print(n, j, D.n()); I.append(png(D, f'../ver/tz_{n}.png', win))
    w, h = I[0].size; o = Image.new('RGB', (4 * w // 2, 2 * h // 2)); [o.paste(q.resize((w // 2, h // 2), Image.LANCZOS), ((i // 2) * w // 2, (i % 2) * h // 2)) for i, q in enumerate(I)]; o.save('../ver/tz.png')
