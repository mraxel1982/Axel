"""calle15.py: el fondo y el suelo de la calle: cielo con nubes, luna, asfalto y banquetas (sacados de las imagenes). La calle son tres lugares, el cruce, el callejon y el muelle, y los edificios de cerca tapan el cambio de uno al siguiente."""
from placa import *
KM = 1.                                                                        # la luna y el cielo no se acercan nunca
def fondo(s):
    s.cuenta = []; s.pl = pl = {}; p = lambda n, *a, nom=None, **q: pl.__setitem__(nom or n, placa(s, n, *a, **q))
    p('cielo', KM, 0, -5, -990, ancho=9999, poco=.30); s.capas = [(g, 'fija' if g == pl['cielo'].g else z) for g, z in s.capas + [(pl['cielo'].g, 0)]]
    s.casas = getattr(s, 'casas', {})
def piedra_(pl, i):
    """un tramo del bordillo con su tira de neon."""
    pega(pl, 'bordillo', 3, -990, ancho=0); f = Foto(pl, 3, -968); f.box(1, 621.4, 80, 629.6, (.030, .016, .022)); f.box(3, 623, 78, 628, NEO, ch=pl.C.lz.r); f.box(4, 624.4, 77, 626.2, (1, .60, .66), ch=pl.C.lz.r); f.glow(40, 626, 62, 17, NEO, .42); f.glow(40, 641, 50, 13, NEO, .30)
def suelo(s):
    """de abajo hacia arriba: agua que refleja el cielo, asfalto aspero, rayas gastadas, bordillo y banqueta. Lo que se refleja de las casas esta en reflejos15.py."""
    pb = Plano(s, KM, 0, -80, 1445, 1); k = Foto(pb, 1, -999); W0, W1 = -90, 1455
    for a, b, c in ((497, 700, (.142, .150, .178)), (497, 515.6, (.170, .172, .194))): k.box(W0, a, W1, b, c)
    k.lin((W0, 610), (W1, 610), (W0, 515), (.080, .084, .102), .76); k.k.z += 495; k.lin((W1, 515.6), (W0, 515.6), (W1, 556), (.052, .054, .066), .58); k.k.z -= 495; s.pl['luna'] = pb
    pr = Plano(s, 0, 0, -90, 5400, 1); r = random.Random(21)
    for i in range(4): pega(pr, 'asf%d' % (1 + i % 2), 1, -500, dq=-120 + 1396 * i, ch=s.ve(.58), ancho=360, poco=.3)
    for j in range(-1, 14):                                                    # rayas de la calle gastadas y granitos que brillan, por tramos
        q0 = 400 * j; f = Foto(pr, 1, -470, tramo=(q0, q0 + 400))
        if not f.vive: continue
        for y, c, lo, hi in ((520.8, (.46, .46, .50), 70, 200), (600.2, (.52, .53, .57), 60, 180)):
            q = q0 + r.uniform(0, 8)
            while q < q0 + 392: w = min(r.uniform(lo, hi), q0 + 398 - q); f.box(q, y, q + w, y + 2.2, c, ch=s.ve(.58), step=0); q += w + r.uniform(2, 9)
        for i in range(3): a = q0 + 133.3 * i + 20; f.quad((a + 1, 551), (a + 52, 551), (a + 54, 553.4), (a, 553.4), (.50, .50, .54), ch=s.ve(.30), step=0)
        for _ in range(16): y = r.uniform(524, 598); f.sub(hd=True).disc(q0 + r.uniform(0, 400), y, r.uniform(.7, 1.7), (.62, .66, .74), ry=.62, ch=s.ve(.42), step=0)
    noria14(s, -.62, 492, 5, 3, piedra_); noria14(s, -.80, 492, 5, 3, lambda pl, i: pega(pl, 'banqueta', 3, -999, ancho=0))
def cuentas(s): [print('  %-10s piezas %5d trozos %d capa %2d escalon %d..%d  de %.2f a %.2f s' % q) for q in s.cuenta]
