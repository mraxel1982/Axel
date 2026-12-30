"""s05.py [cielo|fila|cosas ...]: la vecindad al amanecer."""
from b3 import *; from casas import *
que = sys.argv[1] if len(sys.argv) > 1 else 'fila'; D, U = 30., 30
S = Esc(41); r = S.rnd; pinturas(S); S.mundo([(-1, (.10, .075, .06)), (-.02, (.30, .20, .15)), (.06, (.95, .58, .34)), (.3, (.62, .50, .46)), (1, (.26, .30, .40))], .62); S.sol((.62, .60, -.30), (1, .66, .38), 4.6, 1.2)
HC = 130 / 30.
if que in ('fila', 'fila2'):
    # fila de casas del otro lado de la calle: a 18 m (q = 30/48 = .625)
    a = -28.; k = 0 if que == 'fila' else 50; cl = ['mostaza', 'terracota', 'turquesa', 'crema', 'rosa', 'verde', 'ocre', 'blanco']; r.shuffle(cl) if k else None; i = 0; S.capa = 'fila'
    while a < 27.5:
        w = r.choice((5.2, 6.4, 7.4, 4.6)); w = min(w, 28.2 - a); w = 28.2 - a if 28.2 - a - w < 3 else w; pi = (1, 2, 1, 1, 2, 1, 2)[(i + k) % 7]; h = 3.1 * pi + r.uniform(-.1, .5); yy = 18 + r.uniform(-.5, .8); casa(S, a, a + w - .06, yy, -.25, h, 'p_' + cl[i % 8], i + k, pi, 'teja' if (i + k) % 3 == 1 else 'pretil')
        z = -.25 + h + .12
        if (i + k) % 3 != 1: tinaco(S, a + w * r.uniform(.25, .4), yy + 1.2, z, r.uniform(.9, 1.15)); antena(S, a + w * .75, yy + 1., z, r.uniform(1.6, 2.4))
        if i % 3 == 0: bugambilia(S, a + w - .4, yy, 1.2 if pi == 1 else 2.6, 2.6, 2.4, 1100)
        for q in range(2): matab(S, a + r.uniform(.6, w - .6), yy - .35, -.25, r.uniform(.25, .42), r.choice((None, 'bugam', 'bugam2')), 120, .07)
        a += w; i += 1
    S.caja('losa_', -40, 40, 16.2, 18.5, -.6, -.25); S.caja('zoc', -40, 40, 16.1, 16.2, -.6, -.27); S.mat('adoq', (.17, .145, .125), .7, tex='concreto', esc=1.2, bump=.6); S.caja('adoq', -40, 40, 2.6, 16.2, -.8, -.6)
    S.camara(0, HC, D, U, 1050, 400, yh=-5); S.rinde('v_' + que, ['fila'], px=1.8, n=40, luz=.25); sys.exit()
# ---- lo que se pisa y lo que pica, cada cosa por su lado
C = {}
def cosa(n, x, w, up, dn, fn): S.capa = n; fn(); C[n] = (x, w, up, dn)
def bloque(x, m, sem, w=8., alto=3.):
    """azotea que se pisa: casa vista de frente, con pretil y losa."""
    casa(S, x - w / 2, x + w / 2, .15, -alto - .9, alto + .72, m, sem, 1, 'x', True, 4.); S.caja('losa_', x - w / 2 - .10, x + w / 2 + .10, -.10, 4, -.26, 0); S.caja(m, x - w / 2, x + w / 2, -.02, 4, -.62, -.26); [S.viga('oxido', (x + sg * (w / 2 - .25) + q * .12, .5, 0), (x + sg * (w / 2 - .25) + q * .16, .5, .5 + .1 * q), .018, 5) for sg in (-1, 1) for q in range(-1, 2)]
def piso(x, w=12.):
    """banqueta con guarnicion y adoquin en corte."""
    S.mat('adoq', (.20, .165, .140), .65, tex='concreto', esc=1.2, bump=.6); n = 20; S.caja('losa_', x - 8, x + 8, -.12, 3, -.24, 0); [S.caja('zoc', x - w / 2 + i * w / 6 - .012, x - w / 2 + i * w / 6 + .012, -.13, 3, -.23, .003) for i in range(7)]; S.caja('zoc', x - w / 2, x + w / 2, .02, .3, -3.6, -.24)
    for j in range(8):
        for i in range(n + 1): a = x - w / 2 + (i - (j % 2) * .5) * w / n; cajab(S, 'adoq', max(x - w / 2, a) + .015, min(x + w / 2, a + w / n) - .015, r.uniform(-.09, -.02), .3, -.26 - (j + 1) * .40 + .02, -.26 - j * .40, .05) if min(x + w / 2, a + w / n) - max(x - w / 2, a) > .1 else 0
cosa('v_azul', 0, 240, 24, 126, lambda: bloque(0, 'p_turquesa', 3)); cosa('v_rojo', 30, 240, 24, 126, lambda: bloque(30, 'p_terracota', 8)); cosa('v_amar', 60, 240, 24, 126, lambda: bloque(60, 'p_mostaza', 5)); cosa('v_rosa', 90, 180, 24, 126, lambda: bloque(90, 'p_rosa', 12, 6.)); cosa('v_piso', 120, 360, 14, 106, lambda: piso(120))
cosa('v_nopal3', 150, 66, 44, 5, lambda: nopalera(S, 150, 3)); cosa('v_nopal2', 160, 50, 44, 5, lambda: nopalera(S, 160, 2)); cosa('v_vidrio3', 170, 66, 32, 5, lambda: vidrios(S, 170, 3)); cosa('v_vidrio2', 180, 48, 32, 5, lambda: vidrios(S, 180, 2))
cosa('v_tinaco', 190, 62, 66, 5, lambda: tinaco(S, 190, 0, 0, 1.03)); cosa('v_cajas', 200, 70, 36, 5, lambda: [cajon(S, 200 + q * 1.04 - .52, 200 + q * 1.04 + .50, 0, 1) for q in (-.5, .5)]); cosa('v_mata', 210, 44, 60, 5, lambda: matab(S, 210, 0, 0, .5, 'bugam', 420)); cosa('v_antena', 220, 60, 80, 5, lambda: antena(S, 220, .6, 0, 2.3)); cosa('v_lavadero', 230, 100, 36, 5, lambda: (S.caja('cemento', 228.5, 231.5, -.3, .8, 0, .98), S.caja('losa_', 228.4, 231.6, -.38, .85, .90, 1.0), S.caja('zoc', 228.8, 229.9, -.32, .2, .1, .8), S.caja('zoc', 230.1, 231.2, -.32, .2, .1, .8), [S.viga('losa_', (228.7 + i * .12, -.37, .93), (228.7 + i * .12, -.37, .99), .03, 5) for i in range(22)]))
cosa('v_toldo', 240, 100, 20, 40, lambda: (toldo(S, 240, .5, .25, 3., 'p_blanco', 'p_terracota', 1.), [S.viga('hierro', (240 + sg * 1.45, .4, -1.2), (240 + sg * 1.45, -.5, -.2), .025, 5) for sg in (-1, 1)]))
sel = sys.argv[2:]
for n, (x, w, up, dn) in C.items():
    if sel and n not in sel: continue
    c = (up - dn) / 2; S.camara(x, HC, D, U, w, up + dn, yh=HC * U - c); S.rinde('m_' + n, [n], px=2.4 if w < 170 else 2.0, n=40, luz=.25, recorte=(5, 200))
