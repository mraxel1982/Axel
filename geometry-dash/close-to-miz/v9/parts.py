"""Piezas de los fondos: edificios desenfocados, ventanas, faroles bokeh, reflejos, coches, lluvia, vineta."""
from prim import *
ICE, CYAN, AZURE, BLUE, DEEP, VIO, PINK, WARM = ((.80, .91, 1), (.20, .70, 1), (.16, .50, 1), (.06, .24, 1), (.03, .10, .62), (.30, .20, 1), (1, .20, .56), (1, .62, .30))
def dim(c, k): return tuple(v * k for v in c)

def soft_box(la, x, y0, y1, w, rgb, e=5, zo=0, top=True, **k):
    """silueta con bordes desenfocados: cuerpo + bordes con degradado lineal."""
    h = y1 - y0; c = (x, (y0 + y1) / 2)
    la.rect(x, c[1], max(1, w - 2 * e) + 1, h, rgb, zo=zo, **k)
    la.lin(x - w / 2 + .5, c[1], h, e * 2, rgb, rot=270, zo=zo, **k)
    la.lin(x + w / 2 - .5, c[1], h, e * 2, rgb, rot=90, zo=zo, **k)
    if top: la.lin(x, y1 + e - .6, max(1, w - 2 * e) + 1, e * 2, rgb, zo=zo, **k)

def fill_gap(la, prev, x, w, h, y0, rgb, **k):
    """tapa la rendija entre dos edificios vecinos (si no, la luna y los rayos se cuelan como rayas)."""
    if prev:
        a, b = prev[0] + prev[1] / 2, x - w / 2
        if b - a > -4: la.rect((a + b) / 2, y0 + min(h, prev[2]) * .4, b - a + 7, min(h, prev[2]) * .8 + 6, rgb, **k)
    return (x, w, h)

def windows(la, rnd, x, y0, y1, w, chs, dx, dy, r, cols, p=.45, shape='glow', hd=.0, **k):
    """ventanas desenfocadas en rejilla, repartidas en varios canales de luz."""
    nx = max(1, int((w - dx * .6) / dx)); ny = max(1, int((y1 - y0) / dy)); n = 0
    colr = [rnd.random() < .72 for _ in range(nx)]
    for j in range(ny):
        row = rnd.random()
        for i in range(nx):
            if not colr[i] or rnd.random() > p * (.45 + row): continue
            px = x + (i - (nx - 1) / 2) * dx + rnd.uniform(-.06, .06) * dx; py = y0 + (j + .5) * dy
            c = dim(rnd.choice(cols), rnd.uniform(.45, 1)); ch = rnd.choice(chs)
            if shape == 'glow': la.glow(px, py, r * rnd.uniform(1.1, 1.5), r * rnd.uniform(.9, 1.2), c, ch=ch, hd=rnd.random() < hd, **k)
            else: la.disc(px, py, r * rnd.uniform(.85, 1.1), dim(c, .75), ch=ch, hd=rnd.random() < hd, **k)
            n += 1
    return n

def bokeh(la, x, y, r, rgb, v=.55, halo=2.6, **k):
    """luz desenfocada: disco plano + nucleo suave + halo."""
    la.disc(x, y, r, dim(rgb, v), **k)
    la.glow(x, y, r * 1.05, r * 1.05, dim(mix(rgb, (1, 1, 1), .35), v * .9), **k)
    if halo: la.glow(x, y, r * halo, r * halo, dim(rgb, v * .42), **k)

def reflect(la, rnd, x, y, r, rgb, v, h, n=3, **k):
    """reflejo vertical en suelo mojado: columna suave + trazos horizontales rotos."""
    la.glow(x, y - h * .46, r * 1.15, h * .62, dim(rgb, v), **k)
    yy = y - 2
    for i in range(n):
        yy -= h / n * rnd.uniform(.55, 1.0); a = 1 - (y - yy) / (h * 1.25)
        la.glow(x + rnd.uniform(-1, 1) * r * .5, yy, r * rnd.uniform(1.1, 2.0) * (1 + (1 - a) * .7), rnd.uniform(1.6, 2.6), dim(mix(rgb, (1, 1, 1), .2), v * 1.15 * a), **k)

def vignette(la, W, H, a_top=1, a_bot=1, th=70, bh=80, rgb=(0, 0, 0), side=60, **k):
    """vineta que tambien cubre pantallas anchas de celular (20:9) y camaras inclinadas: degradado + macizo por fuera."""
    X, Y = 760, 440; hw, hh = W / 2 + 14, H / 2
    la.lin(0, hh - th / 2 + 1, 2 * X, th, rgb, rot=180, **k); la.rect(0, (hh - 3 + Y) / 2, 2 * X, Y - hh + 3, rgb, **k)
    if bh: la.lin(0, -hh + bh / 2 - 1, 2 * X, bh, rgb, **k); la.rect(0, -(hh - 3 + Y) / 2, 2 * X, Y - hh + 3, rgb, **k)
    if side:
        w = side + 14
        for s in (-1, 1): la.lin(s * (hw - w / 2), 0, 2 * Y, w, rgb, rot=90 if s < 0 else 270, **k); la.rect(s * (hw - 3 + X) / 2, 0, X - hw + 3, 2 * Y, rgb, **k)

def pole(la, x, w, H, rgb=(.002, .004, .012), rim=None, rch=None, **k):
    """poste desenfocado de primer plano."""
    la.rect(x, 0, w * .55, H, rgb, **k); la.lin(x - w * .39, 0, H, w * .24, rgb, rot=270, **k); la.lin(x + w * .39, 0, H, w * .24, rgb, rot=90, **k)

def car(dk, li, x, y, s, d=1, ch=None, tail=None, col=ICE, k=1.0):
    """coche de noche desenfocado: mancha negra + brillos suaves de carroceria, faros y pilotos. d=1 mira a la derecha."""
    X = lambda u: x + u * s * d
    dk.glow(x, y + 6 * s, 86 * s, 36 * s, (0, 0, .004)); dk.glow(x, y + 4 * s, 70 * s, 26 * s, (0, 0, .004)); dk.glow(x, y + 14 * s, 52 * s, 30 * s, (0, 0, .004))
    st = [(-58, 15, -42, 17, .30), (-42, 17, -24, 29, .45), (-24, 30, 12, 31, .85), (12, 30, 32, 17, .55), (32, 16, 60, 11, .60), (-56, 6, 56, 5, .30), (60, 10, 63, 0, .35), (-20, 25, 10, 26, .28)]
    for a, b, c, e, v in st:
        L2 = math.hypot(c - a, e - b) * s; rot = -math.degrees(math.atan2((e - b), (c - a) * d))
        li.glow(X((a + c) / 2), y + (b + e) / 2 * s, L2 * .78, 3.4 * s + .8, dim(col, v * k * .55), rot=rot, ch=ch); li.glow(X((a + c) / 2), y + (b + e) / 2 * s - 3 * s, L2 * .8, 7 * s, dim(AZURE, v * k * .30), rot=rot, ch=ch)
    li.glow(X(-6), y + 22 * s, 24 * s, 6 * s, dim(BLUE, .5 * k), ch=ch)
    for u in (-36, 38): li.glow(X(u), y - 8 * s, 8 * s, 8 * s, dim(BLUE, .28 * k), ch=ch)
    li.disc(X(61), y + 4 * s, 4.6 * s, dim(col, .95 * k), ch=ch); li.glow(X(61), y + 4 * s, 30 * s, 24 * s, dim(col, .75 * k), ch=ch); li.glow(X(96), y + 1 * s, 62 * s, 9 * s, dim(col, .5 * k), ch=ch)
    t = tail or PINK
    li.disc(X(-61), y + 6 * s, 3.6 * s, dim(t, .85 * k), ch=ch); li.glow(X(-61), y + 6 * s, 20 * s, 15 * s, dim(t, .7 * k), ch=ch)
    li.glow(X(62), y - 40 * s, 7 * s, 30 * s, dim(col, .5 * k), ch=ch); li.glow(X(-61), y - 36 * s, 6 * s, 26 * s, dim(t, .45 * k), ch=ch)
    li.glow(X(0), y - 17 * s, 60 * s, 4 * s, dim(BLUE, .4 * k), ch=ch)

def droplets(dk, li, rnd, n, W, H, ch, avoid=None, k=1.0):
    """gotas en el cristal: menisco oscuro arriba, luna brillante abajo y un punto de luz."""
    for i in range(n):
        x, y = rnd.uniform(-W / 2, W / 2), rnd.uniform(-H / 2, H / 2); r = rnd.choice([1.6, 2.0, 2.4, 3.0, 4.2]) * rnd.uniform(.85, 1.15)
        dk.disc(x, y + r * .18, r, (.004, .010, .03), ry=r * 1.12)
        li.glow(x, y - r * .45, r * 1.25, r * .75, dim(ICE, 1.0 * k), ch=ch); li.glow(x + r * .1, y - r * .1, r * .95, r * 1.05, dim(AZURE, .7 * k), ch=ch)
        if r > 2.6: li.glow(x - r * .3, y + r * .5, r * .34, r * .34, dim(ICE, .9 * k), ch=ch)

def trickle(dk, li, rnd, x, y0, y1, ch, k=1.0):
    y = y0; w = rnd.uniform(1.0, 1.7)
    while y > y1:
        d = rnd.uniform(9, 20); li.glow(x, y - d / 2, w * .9, d * .62, dim(AZURE, .42 * k), ch=ch); li.glow(x + w * .5, y - d / 2, w * .35, d * .5, dim(ICE, .5 * k), ch=ch)
        x += rnd.uniform(-1.5, 1.5); y -= d * .92
    dk.disc(x, y, w * 1.9, (.004, .010, .03), ry=w * 2.5); li.glow(x, y - w, w * 1.9, w * 1.5, dim(ICE, .9 * k), ch=ch)

def rainfall(la, rnd, n, W, H, ch, slant=.10, ln=(16, 34), k=.5):
    for i in range(n):
        x, y = rnd.uniform(-W / 2, W / 2), rnd.uniform(-H / 2, H / 2); l = rnd.uniform(*ln)
        la.glow(x, y, l, rnd.uniform(.45, .8), dim(mix(AZURE, ICE, rnd.random()), k * rnd.uniform(.5, 1)), rot=-90 + math.degrees(math.atan(slant)), ch=ch, hd=i % 2 == 0)

def sign(la, rnd, x, y, w, h, c, ch, v=.8):
    """rotulo de neon desenfocado."""
    la.glow(x, y, w * 1.7, h * 1.4, dim(c, v * .55), ch=ch)
    for i in range(max(2, int(h / 9))):
        yy = y - h / 2 + (i + .5) * h / max(2, int(h / 9)); la.glow(x, yy, w * .62, 3.6, dim(mix(c, (1, 1, 1), .25), v * rnd.uniform(.55, 1)), ch=ch)

def cloud(dk, li, rnd, x, y, w, h, body=(.010, .022, .070), lit=AZURE, k=1.0, ch=None, lx=0, ly=1, n=None):
    """nube suave: manchas oscuras en normal + borde iluminado en aditivo hacia (lx,ly)."""
    n = n or max(5, int(w / 22))
    for i in range(n):
        u = (i + .5) / n * 2 - 1; r = h * (1.15 - .75 * u * u) * rnd.uniform(.8, 1.2); px, py = x + u * w * .5, y + rnd.uniform(-.18, .22) * h
        if dk: dk.glow(px, py, r * 1.9, r * 1.05, body)
        li.glow(px + lx * r * .5, py + ly * r * .32, r * 1.7, r * .62, dim(lit, .34 * k * rnd.uniform(.6, 1.1)), ch=ch)
    if dk: dk.glow(x, y - h * .25, w * .62, h * .8, body)

def lamp_post(dk, li, x, ytop, H, ch, c=ICE, w=9, k=1.0):
    """farola de primer plano desenfocada con destello."""
    dk.lin(x - w * .5, ytop - H / 2, H, w, (.003, .007, .022), rot=270); dk.lin(x + w * .5, ytop - H / 2, H, w, (.003, .007, .022), rot=90)
    li.lin(x - w * .34, ytop - H / 2, H, w * .5, dim(AZURE, .45 * k), rot=90, ch=ch)
    dk.glow(x + 22, ytop + 1, 34, 6, (.003, .007, .022))
    li.disc(x + 40, ytop - 4, 10, dim(c, .9 * k), ch=ch); li.glow(x + 40, ytop - 4, 90, 80, dim(c, .55 * k), ch=ch); li.glow(x + 40, ytop - 4, 260, 4.5, dim(c, .8 * k), ch=ch)

def search(la, x, y, g, c, L, w, ang, ch, k=1.0, src=True):
    """reflector: haz volumetrico con nucleo."""
    la.beam(x, y, ang, L, w * .4, w, dim(c, .42 * k), ch=ch, gr=g); la.beam(x, y, ang, L * .8, w * .15, w * .45, dim(mix(c, (1, 1, 1), .3), .40 * k), ch=ch, gr=g)
    if src: la.glow(x, y, w * .5, w * .5, dim(c, .8 * k), ch=ch)

def cone(la, x, y, ang, L, w, spread, rgb, k=1.0, n=3, **kw):
    """haz volumetrico que se abre: abanico de n degradados desde el foco."""
    for i in range(n):
        u = (i - (n - 1) / 2) / max(1, (n - 1) / 2) if n > 1 else 0
        la.beam(x, y, ang + u * spread, L * (1 - .10 * abs(u)), w, w, dim(rgb, k * (.62 if u == 0 else .46)), **kw)

def laser(la, x, y, ang, L, rgb, k=1.0, w=2.2, **kw):
    la.beam(x, y, ang, L, w * 2.6, w * 2.6, dim(rgb, .42 * k), **kw); la.beam(x, y, ang, L * .96, w * .7, w * .7, dim(mix(rgb, (1, 1, 1), .55), .95 * k), **kw)

def smoke(la, rnd, x0, x1, y, h, rgb, n, k=.5, **kw):
    """humo bajo: manchas anchas superpuestas."""
    for i in range(n):
        x = x0 + (i + rnd.random()) * (x1 - x0) / n; r = h * rnd.uniform(.8, 1.5)
        la.glow(x, y + rnd.uniform(-.25, .25) * h, r * rnd.uniform(1.6, 2.6), r, dim(rgb, k * rnd.uniform(.6, 1)), **kw)

def plane(L, T, t0, t1, f, name, fy=None):
    g = L.group(name); T.follow(t0, g, f, f if fy is None else fy, t1 - t0 + .05); return g

def loopfall(T, gs, t0, t1, per, dx, dy, span):
    """dos copias que caen sin fin (se recolocan al terminar su vuelta)."""
    q = 0; t = t0
    while t < t1:
        for g in gs: T.move(t, g, dx, dy, per * .995)
        T.move(t + per * .998, gs[q % 2], span[0], span[1], 0); q += 1; t += per

def ring(la, x, y, r, rgb, ry=None, parts=(0, 1, 2, 3), **k):
    """aro (cuartos 1835, grosor ~10% del radio). parts: 0 arriba-izq, 1 arriba-der, 2 abajo-der, 3 abajo-izq."""
    ry = ry or r
    for q in parts:
        sx, sy = ((-1, 1), (1, 1), (1, -1), (-1, -1))[q]
        a, b = (r / 30, ry / 30) if q % 2 == 0 else (ry / 30, r / 30)
        la.put(1835, x + sx * r / 2, y + sy * ry / 2, a, b, rgb, rot=90 * q, **k)

def person(la, rnd, x, y, h, rgb, arms=None, **k):
    """silueta de publico: cabeza, torso y brazos en alto."""
    r = h * .11; la.disc(x, y + h * .90, r, rgb, ry=r * 1.15, **k)
    la.disc(x, y + h * .68, h * .215, rgb, ry=h * .11, **k); la.rect(x, y + h * .34, h * .36, h * .70, rgb, **k)
    a = rnd.choice([0, 0, 1, 2]) if arms is None else arms
    for s in ((), (rnd.choice([-1, 1]),), (-1, 1))[a]:
        u = rnd.uniform(.12, .26); la.line(x + s * h * .17, y + h * .68, x + s * h * (u + .05), y + h * rnd.uniform(1.04, 1.24), h * .085, rgb, **k)

def stars(la, rnd, n, W, H, chs, dy=0, k=1.0, big=.12):
    """cielo estrellado: puntos y destellos en varios canales que titilan."""
    for i in range(n):
        x, y = rnd.uniform(-W / 2, W / 2), dy + rnd.uniform(-H / 2, H / 2); c = rnd.choice([ICE, ICE, AZURE, CYAN]); ch = rnd.choice(chs); s = rnd.uniform(.8, 1.7)
        if rnd.random() < big:
            la.glow(x, y, 9 * s, .9, dim(c, .8 * k), ch=ch); la.glow(x, y, .9, 9 * s, dim(c, .8 * k), ch=ch); la.glow(x, y, 4 * s, 4 * s, dim(c, .7 * k), ch=ch)
        else: la.glow(x, y, 2.1 * s, 2.1 * s, dim(c, rnd.uniform(.5, 1) * k), ch=ch, hd=i % 3 == 0)

def aurora(la, rnd, x0, x1, base, h, cols, ch, grs, step=15, k=1.0, amp=22, wl=210, ph=0.0):
    """cortina de aurora: rayos de luz suaves (sin un solo borde duro) que nacen de una linea ondulada brillante y se apagan hacia arriba."""
    rr = random.Random(int(abs(x0) * 7 + h)); m = len(grs)
    def Y(x):
        u = (x - x0) / (x1 - x0); y = base(u) if callable(base) else base
        return y + amp * math.sin(x / wl * 2 * math.pi + ph) + amp * .4 * math.sin(x / wl * 5.1 * math.pi + ph * 2)
    x = x0; n = 0
    while x < x1:
        u = (x - x0) / (x1 - x0); y = Y(x); s = (Y(x + step) - Y(x - step)) / 2; t = -math.degrees(math.atan2(s, step)); d = math.hypot(s, step)
        e = math.sin(math.pi * min(1, max(0, u))) ** .6; a = e * k * (.62 + .38 * math.sin(x / 37 + ph) ** 2); r = rr.uniform(.45, 1.25)
        hh = h * (.65 + .55 * math.sin(x / 61 + ph * 3) ** 2) * rr.uniform(.78, 1.22)
        q = int(u * m * 2) % (2 * m); g = grs[q if q < m else 2 * m - 1 - q]          # vecinos con fase vecina: la cortina no se corta
        if n % 4 == 0: la.glow(x + step * 1.5, y + hh * .66, step * 5.2, hh * 1.5, dim(cols[1], a), ch=ch, gr=g)            # velo alto (pocos y anchos: poco peso)
        la.glow(x + rr.uniform(-4, 4), y + hh * .40, step * rr.uniform(.62, 1.15), hh * 1.12, dim(mix(cols[0], cols[1], .30), .92 * a * r), ch=ch, gr=g)   # rayo
        la.glow(x, y + 12, d * 2.4, 38, dim(cols[0], .78 * a), rot=t, ch=ch, gr=g)                                         # base
        la.glow(x, y + 2, d * 2.1, 10, dim(mix(cols[0], (1, 1, 1), .35), .50 * a), rot=t, ch=ch, gr=g); x += step; n += 1  # borde vivo

def outline(la, discs, rects, col, light=None, k=1.0, w=1.0, step=6.5, amb=.25, **kw):
    """contorno iluminado de una union de discos y rectangulos (borde de papel recortado). light=(x,y): de donde viene la luz."""
    n0 = la.n
    for i, (x, y, r) in enumerate(discs):
        n = max(8, int(2 * math.pi * r / step))
        for q in range(n):
            a = 2 * math.pi * (q + .5) / n; px, py = x + r * math.cos(a), y + r * math.sin(a)
            if any(j != i and (px - X) ** 2 + (py - Y) ** 2 < (R - .4) ** 2 for j, (X, Y, R) in enumerate(discs)): continue
            if any(abs(px - X) < W / 2 - .3 and abs(py - Y) < H / 2 - .3 for X, Y, W, H in rects): continue
            v = 1.0
            if light:
                dx, dy = light[0] - px, light[1] - py; d = math.hypot(dx, dy) or 1; v = amb + (1 - amb) * max(0, (dx * math.cos(a) + dy * math.sin(a)) / d)
            la.glow(px, py, 2 * math.pi * r / n * 1.30, w, dim(col, k * v), rot=-math.degrees(a) + 90, **kw)
    return la.n - n0
