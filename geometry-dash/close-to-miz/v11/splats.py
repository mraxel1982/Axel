"""Pone en el nivel las pinturas ajustadas (splat) como objetos de luz del juego."""
from parts import *
def load(path): return [tuple(map(float, l.split())) for l in open(path)]
def place(la, sp, W, H, u=1.0, k=1.0, zo0=-900, zstep=6, dx=0, dy=0, min_v=.012, order=True, **kw):
    """la: capa Lay. sp: lista de (x,y,rx,ry,ang,r,g,b,op). u: unidades por pixel."""
    n = 0; c0 = la.L.new
    for i, (x, y, rx, ry, th, r, g, b, o) in enumerate(sp):
        c = (r * k, g * k, b * k)
        if max(c) < min_v and not order: continue
        X, Y = (x - W / 2) * u + dx, (H / 2 - y) * u + dy; m = max(rx, ry) * u; oid, rr = (GLOW, 30) if m > 14 else (GLOWM, 20) if m > 7 else (GLOWS, 10)
        la.put(oid, X, Y, rx * u / rr, ry * u / rr, c, rot=math.degrees(th) % 180, zo=(zo0 + i // zstep) if order else kw.get('zo', la.zo), **{a: v for a, v in kw.items() if a != 'zo'}); n += 1
    return n
