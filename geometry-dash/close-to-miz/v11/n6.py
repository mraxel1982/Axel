"""Escena 6 (76.2-83.9 s): el planeta del pueblo de la v9, con dos coches que dan vueltas por su calle persiguiendose y nubes nitidas en dos distancias.
En el primer anillo rojo (83.9 s) el planeta desaparece y empieza la parte de noche (previa.py)."""
from ciudad import *
A6, B6 = 76.19, 83.90
def vuelta(sh, k0, sk, t, dur, a0, a1, lz, ad, s=.36, R=397, ease=0, rate=2):
    """un coche recorre la calle del planeta: gira alrededor del centro 3335 mientras este sigue a la camara."""
    L, T = sh.L, sh.T; px = L.cam(t)[0]; cx, cy = 29587.804 + px - L.cam(76.18)[0], 392.0; la = Lay(L, (cx, cy), [], zl=1, ch=k0); g = L.group(); U_ = 38 * s; m = [L.group(), L.group()]; k = Ink(la, 95).sub(gr=g); k.disc(0, R + .6, 2.3 * U_, (.002, .004, .016), ry=1.4); k.dib('r_lado', 0, R + .62 * U_, s, col=dict(chapa=sk), ch=dict(piloto=lz.tl, faro=lz.hl, drl=lz.hl), amin=3.0, vmin=.12, gain=1.45)
    for z in (-1.30, 1.34): k.disc(z * U_, R + .345 * U_, .36 * U_, (.002, .004, .014)); k.disc(z * U_, R + .345 * U_, .23 * U_, sc(ICEC, .62)); k.disc(z * U_, R + .345 * U_, .09 * U_, (.02, .04, .14))
    h = Ink(la.sub(ch=ad, zl=1), 200).sub(gr=g); x = 2.25 * U_; y = R + .60 * U_; h.tri((x, y), (x + 74, y - 13), (x + 74, y + 3), (.10, .17, .34)); h.tri((x, y), (x + 40, y - 7), (x + 40, y + 2), (.16, .24, .42))
    for j in range(3): k.rect(-2.5 * U_ - 12 * j - 12, R + 5 + 3.6 * j, 24 - 5 * j, 1.1, sc(AZC if sk == 'azul' else PKC, .9), rot=0, ch=lz.tl)
    T.toggle(.06, g, False); T.rot(.10, g, 3335, 0, 0) if 0 else None; T.toggle(t, g, True); T.follow(t, g, 1, 0, dur + .05); T.rot(t, g, 3335, a1 - a0, dur, ease, rate); T.toggle(t + dur + .02, g, False)
    # posicion inicial: ya girado a a0 (se construye girado para no gastar un trigger)
    ca, sa = math.cos(math.radians(a0)), math.sin(math.radians(a0))
    for o in L.new:
        if o['1'] not in TRIG and g in groups(o):
            dx, dy = f(o, 2) - cx, f(o, 3) - cy; o['2'] = num(cx + dx * ca + dy * sa); o['3'] = num(cy - dx * sa + dy * ca)
            if '131' in o: o['131'] = num((f(o, 131) + a0) % 360); o['132'] = num((f(o, 132) + a0) % 360)
            else: o['6'] = num((f(o, 6) + a0) % 360)
    return g
def s6(sh):
    L, T = sh.L, sh.T; rnd = random.Random(66); lz = Luces(L); c0 = L.channel(red(1)); ad = L.channel(red(1), blend=True); L.strip([6296]); body, rim = (.016, .040, .170), (.07, .21, .70)
    for kx, zo, C in ((.955, -14, ((-430, 92, 120), (-262, 62, 96), (-60, 132, 110), (96, 46, 92), (250, 118, 104), (420, 74, 130), (585, 128, 110))), (.90, -8, ((-520, 30, 110), (-330, 138, 130), (60, 84, 78), (330, 34, 96), (640, 100, 140)))):
        la, g = plano(sh, A6, B6, kx, .97, ch=c0); k = Ink(la, zo)
        for x, y, w in C: k.z = zo; nubecita(k, x / .9, y / .95, w * .86, body, rim, rnd, rnd.choice([-1, 1]))
    vuelta(sh, c0, 'azul', 78.75, 3.3, -50, 50, lz, ad); vuelta(sh, c0, 'rosa', 79.25, 3.0, -50, 50, lz, ad)
    ht = sh.macro([('pulse', lz.tl, 1.6, .03, .25)]); [sh.fire(tq(b, s), ht) for b in (41, 42) for s in (0, 4, 8, 12)]
