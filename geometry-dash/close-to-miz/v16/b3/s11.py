"""s11.py: la fiesta por dentro: escenario con DJ y pantallas, barra, bocinas, columnas, pista que refleja, bloques y obstaculos."""
from b3 import *; from util import *
S = Esc(52); r = S.rnd; S.mundo([(-1, (.012, .008, .014)), (0, (.030, .018, .034)), (1, (.012, .010, .018))], 1.); C = {}
S.mat('muro', (.20, .10, .075), .75, tex='ladrillo', esc=.9, bump=.7, k=.5, k2=(.10, .08, .075)); S.mat('negro', (.016, .015, .018), .45); S.mat('negro2', (.040, .038, .044), .5, tex='metal', esc=2.); S.mat('piso', (.020, .018, .024), .10, coat=.6); S.mat('metal', (.42, .42, .45), .28, .95); S.mat('malla', (.030, .030, .034), .7); S.mat('cono_', (.055, .055, .060), .35); S.mat('madera', (.17, .085, .040), .35, tex='madera', esc=1.2, coat=.4); S.mat('cortina', (.20, .020, .035), .8); S.mat('piel', (.22, .030, .045), .35, coat=.2); S.mat('vidrio', (.75, .85, .9), .05, trans=.8); S.mat('cromo', (.65, .65, .68), .12, 1.); S.mat('caja_', (.050, .052, .058), .55, tex='metal', esc=1.5); S.mat('led_off', (.010, .010, .014), .25)
for n, c, f in (('l_ambar', (1, .52, .14), 6), ('l_rosa', (1, .10, .42), 5), ('l_azul', (.10, .42, 1), 5), ('l_blanco', (1, .86, .66), 9), ('l_verde', (.10, 1, .35), 5), ('b_1', (1, .55, .12), 1.6), ('b_2', (.30, .9, .45), .9), ('b_3', (.9, .22, .12), 1.1), ('b_4', (.85, .9, 1), 1.1)): S.emi(n, c, f)
def armadura(x0, x1, y, z, a=.36):
    """viga de celosia de aluminio."""
    P = [(y, z), (y + a, z), (y, z + a), (y + a, z + a)]; [S.viga('metal', (x0, p, q), (x1, p, q), .032, 6) for p, q in P]; n = int((x1 - x0) / (a * 1.1)); d = (x1 - x0) / n
    for i in range(n): u, v = x0 + i * d, x0 + (i + 1) * d; S.viga('metal', (u, y, z), (v, y, z + a) if i % 2 else (u + d, y, z + a), .016, 5); S.viga('metal', (u, y, z + a) if i % 2 else (u, y, z), (v, y, z) if i % 2 else (v, y, z + a), .016, 5); S.viga('metal', (u, y, z), (u, y + a, z), .014, 5)
def bocina(x, y, z, w, h, n=2, m='negro2'):
    cajab(S, m, x - w / 2, x + w / 2, y, y + w * .9, z, z + h, .02); S.caja('malla', x - w / 2 + .04, x + w / 2 - .04, y - .012, y, z + .04, z + h - .04); rr = min(w * .40, h / n * .42)
    for i in range(n): c = z + (i + .5) * h / n; aro(S, 'metal', (x, y - .02, c), rr, .022, 26, 5); S.viga('cono_', (x, y - .02, c), (x, y + .02, c), rr * .93, 24, rr * .4); S.bola('metal', (x, y - .02, c), rr * .30, 12, 8, sy=.4); aro(S, 'malla', (x, y - .03, c), rr * .66, .016, 22, 5)
    [S.bola('metal', (x + a * (w / 2 - .06), y - .02, z + b), .018, 6, 4) for a in (-1, 1) for b in (.06, h - .06)]
def botella(x, y, z, h, m): torno(S, m, x, y, [(.035, z), (.038, z + h * .55), (.014, z + h * .75), (.014, z + h)], 8)
def escena():
    """1 m = 46 u a 16 m de la camara; pista de y=-3 a 8."""
    S.caja('piso', -22, 22, -4, 9, -.3, 0); S.caja('muro', -22, 22, 8.6, 9.2, 0, 8)
    for i in range(23): S.caja('l_rosa' if i % 2 else 'l_ambar', -20.9 + i * 1.9 - .02, -20.9 + i * 1.9 + .02, -4, 8.5, .0, .004) if i % 1 == 0 else 0
    [S.caja('negro', -22, 22, a - .012, a + .012, .0, .006) for a in np.arange(-3.5, 8.4, 1.4)]
    # tarima del DJ, pantallas y bocinas colgadas
    cajab(S, 'negro', -4.6, 4.6, 5.0, 8.5, 0, .95, .03); S.caja('l_ambar', -4.6, 4.6, 4.97, 4.99, .88, .93); S.caja('l_rosa', -4.6, 4.6, 4.97, 4.99, .04, .08); cajab(S, 'negro2', -1.9, 1.9, 5.3, 6.1, .95, 1.98, .04); S.caja('led_off', -1.8, 1.8, 5.28, 5.3, 1.03, 1.90)
    [(S.viga('negro', (a, 5.65, 1.98), (a, 5.65, 2.06), .26, 24), S.viga('metal', (a, 5.65, 2.06), (a, 5.65, 2.075), .23, 24)) for a in (-.95, .95)]; S.caja('negro', -.42, .42, 5.4, 5.9, 1.98, 2.10); [S.caja(('l_verde', 'l_ambar', 'l_rosa')[i % 3], -.34 + i * .1, -.30 + i * .1, 5.38, 5.40, 2.02, 2.06) for i in range(7)]; S.caja('negro', 1.35, 1.75, 5.7, 5.74, 2.06, 2.34)
    for a, b in ((-3.9, 3.9),): S.caja('negro', a - .12, b + .12, 8.3, 8.55, 2.15, 5.75); S.caja('led_off', a, b, 8.27, 8.3, 2.27, 5.63)
    for sg in (-1, 1): S.caja('negro', sg * 5.9 - .95, sg * 5.9 + .95, 7.9, 8.3, 1.7, 5.4); S.caja('led_off', sg * 5.9 - .86, sg * 5.9 + .86, 7.87, 7.9, 1.8, 5.3); [bocina(sg * 7.75, 6.6 + j * .03, 5.55 - j * .52, 1.15, .50, 1) for j in range(6)]; S.viga('metal', (sg * 7.75, 7, 6.1), (sg * 7.75, 7, 7.2), .03, 5); bocina(sg * 5.7, 5.2, 0, 1.25, 1.3, 1); bocina(sg * 5.7, 5.3, 1.3, 1.15, 1.0, 1)
    armadura(-17, 17, 4.2, 6.35); armadura(-20, 20, 7.2, 6.75); [armadura(a, a + .01, 4.4, 6.35) for a in ()]; [S.viga('metal', (a, 4.4, 6.7), (a, 4.4, 8), .02, 5) for a in (-12, -4, 4, 12)]
    for i, a in enumerate(np.linspace(-12.6, 12.6, 10)): S.caja('negro', a - .14, a + .14, 4.2, 4.5, 6.1, 6.36); S.bola('negro', (a, 4.35, 5.95), .20, 12, 8, sz=1.15); S.viga('l_blanco', (a, 4.2, 5.8), (a, 4.12, 5.74), .10, 14)
    # cortina, sillones, barra a la izquierda y salida a la derecha
    for a in np.arange(-19, -8.8, .24): S.viga('cortina', (a, 8.45, .1), (a, 8.45, 6), .15, 8)
    S.caja('madera', -13.6, -9.0, 5.6, 6.3, 0, 1.12); cajab(S, 'negro', -13.7, -8.9, 5.45, 6.4, 1.12, 1.20, .02); S.caja('l_ambar', -13.6, -9.0, 5.57, 5.59, .08, .13); S.caja('l_ambar', -13.6, -9., 5.50, 5.56, 1.05, 1.09)
    for z in (1.75, 2.35, 2.95): S.caja('vidrio', -13.4, -9.2, 7.8, 8.2, z, z + .03); S.caja('l_ambar', -13.4, -9.2, 8.22, 8.25, z + .04, z + .10); [botella(a, 8., z + .04, r.uniform(.30, .44), r.choice(('b_1', 'b_2', 'b_3', 'b_4'))) for a in np.arange(-13.2, -9.3, .20)]
    S.caja('negro', -13.6, -9., 8.25, 8.4, 1.5, 3.6)
    for a in (-12.6, -11.4, -10.2): S.viga('cromo', (a, 4.7, 0), (a, 4.7, .74), .03, 6); S.viga('piel', (a, 4.7, .74), (a, 4.7, .84), .20, 16); S.viga('cromo', (a, 4.7, .0), (a, 4.7, .03), .22, 16)
    S.caja('negro', 10.6, 12.8, 8.45, 8.6, 0, 2.75); S.caja('l_blanco', 10.75, 12.65, 8.40, 8.45, .02, 2.6); S.caja('negro', 10.75, 12.65, 8.36, 8.41, 0, 2.6); S.caja('negro', 11.1, 12.3, 8.3, 8.45, 2.9, 3.3); [cajab(S, 'piel', 8.3 + i * .98, 9.2 + i * .98, 6.6, 7.5, .1, .5, .06) for i in range(2)]; cajab(S, 'piel', 8.25, 10.25, 7.4, 7.7, .1, 1.05, .08)
    S.area((-6, 2, 6.2), (-5, 4, 0), (1, .16, .50), 520, 4, 1.); S.area((6, 2, 6.2), (5, 4, 0), (1, .50, .16), 560, 4, 1.); S.area((0, 7.4, 6.4), (0, 8.4, 2), (.16, .40, 1), 160, 8, .4); S.foco((-11, 3, 5.6), (-11, 7, 1), (1, .66, .34), 500, 70, .8); S.foco((11.5, 3.5, 5.6), (11.6, 8, 1.2), (.7, .9, 1), 420, 60, .8); S.area((0, -6, 5), (0, 4, 2), (.8, .55, .75), 260, 18, 2)
def cosa(n, x, w, up, dn, fn): S.capa = n; fn(x); C[n] = (x, w, up, dn)
def suelo(x):
    S.caja('piso', x - 7, x + 7, -.05, 3, -.2, 0); S.caja('metal', x - 7, x + 7, -.07, -.03, -.06, .0); S.caja('negro2', x - 7, x + 7, -.03, .4, -4, -.06); [S.caja('metal', x - 6 + i * 1.5 - .02, x - 6 + i * 1.5 + .02, -.05, 0, -4, -.42) for i in range(9)]; [S.bola('metal', (x - 6 + i * .75, -.05, z), .022, 6, 4) for i in range(17) for z in (-.50, -1.0)]; [S.caja('negro', x - 6 + i * 1.5 + .07, x - 6 + (i + 1) * 1.5 - .07, -.045, .0, -.36, -.12) for i in range(8)]
def caseta(x, w, h): cajab(S, 'caja_', x - w / 2 + .02, x + w / 2 - .02, -.45, .5, .03, h, .02); [S.viga('metal', (a, -.47, .03), (a, -.47, h), .035, 6) for a in (x - w / 2 + .03, x + w / 2 - .03)]; [S.viga('metal', (x - w / 2, -.47, z), (x + w / 2, -.47, z), .035, 6) for z in (.05, h - .03)]; [cajab(S, 'metal', a - .13, a + .13, -.49, -.44, h * .5 - .09, h * .5 + .09, .015) for a in ((x - w * .28, x + w * .28) if w > 1.5 else (x,))]; [S.bola('metal', (x + a * (w / 2 - .05), -.47, z), .075, 10, 6) for a in (-1, 1) for z in (.07, h - .05)]
def subs(x, w, n): [bocina(x - w / 2 + (i + .5) * w / n, -.45, 0, w / n - .03, 1., 1) for i in range(n)]
def torre(x): bocina(x, -.45, 0, 1.45, 1.2, 1); bocina(x, -.45, 1.2, 1.4, .8, 2) if 0 else (bocina(x - .36, -.45, 1.2, .70, .80, 1), bocina(x + .36, -.45, 1.2, .70, .80, 1))
def mesa(x):
    S.viga('negro', (x, 0, .93), (x, 0, 1.), 1.45, 40); aro(S, 'l_ambar', (x, 0, .90), 1.40, .022, 40, 5, 'z'); S.viga('cromo', (x, 0, 0), (x, 0, .93), .09, 14); S.viga('cromo', (x, 0, 0), (x, 0, .05), .55, 26)
def copas(x, n=3):
    """vasos y botellas rotas."""
    for i in range(n * 5): a = x + (i + .5) / (n * 5) * n * .5 - n * .25; h = r.uniform(.25, .62); d = r.uniform(-.10, .10); w = r.uniform(.05, .10); y = r.uniform(-.1, .12); S.prisma(r.choice(('b_1', 'b_2', 'b_4', 'vidrio')), [(a - w, 0), (a + w, 0), (a + d + .01, h), (a + d - .02, h * .93)], y, y + .03)
    S.caja('vidrio', x - n * .25, x + n * .25, -.15, .15, 0, .02)
def lanza(x): cajab(S, 'negro2', x - .24, x + .24, -.25, .25, 0, .24, .03); S.viga('metal', (x, 0, .24), (x, 0, .33), .10, 12); aro(S, 'metal', (x, 0, .33), .10, .02, 14, 5, 'z'); S.caja('l_rosa', x - .12, x + .12, -.27, -.25, .10, .14)
def columna(x):
    """columna, mesita alta y bocinas: lo que pasa a media distancia."""
    S.caja('muro', x - .75, x + .75, 0, 1.5, 0, 12); S.caja('negro', x - .9, x + .9, -.1, 1.6, 0, .5); S.caja('negro', x - .9, x + .9, -.1, 1.6, 4.6, 4.8); [S.caja('l_rosa' if sg < 0 else 'l_ambar', x + sg * .80 - .035, x + sg * .80 + .035, -.05, .0, .6, 12) for sg in (-1, 1)]; bocina(x + 3.2, 0, 0, 1.8, 1.8, 1); bocina(x + 3.2, .05, 1.8, 1.6, 1.4, 2)
    for a in (x - 3.4,): S.viga('negro', (a, 0, 1.14), (a, 0, 1.2), .62, 26); S.viga('cromo', (a, 0, 0), (a, 0, 1.14), .05, 10); S.viga('cromo', (a, 0, 0), (a, 0, .04), .38, 20); [botella(a + e, 0, 1.2, h, m) for e, h, m in ((-.2, .40, 'b_1'), (.12, .34, 'b_3'), (.34, .24, 'b_4'))]
def bola(x): S.bola('cromo', (x, 0, 2.), .9, 26, 18); [S.caja('negro', x - .95, x + .95, -.95, .95, 9, 9.01) for _ in ()]; S.viga('metal', (x, 0, 2.9), (x, 0, 3.2), .05, 8)
que = sys.argv[1:]; todo = not que
if todo or 'd_escena' in que: S.capa = 'd_escena'; escena(); S.camara(0, 1.96, 16., 46, 1100, 330, yh=35); S.rinde('d_escena', ['d_escena'], px=1.6, n=40, luz=.9, recorte=(6, 60))
cosa('d_piso', 100, 360, 8, 120, suelo); cosa('d_case', 120, 96, 34, 4, lambda x: caseta(x, 3., 1.)); cosa('d_case2', 128, 66, 64, 4, lambda x: caseta(x, 2., 2.)); cosa('d_subs', 136, 96, 34, 4, lambda x: subs(x, 3., 3)); cosa('d_torre', 144, 50, 64, 4, torre); cosa('d_mesa', 152, 96, 34, 4, mesa); cosa('d_copas', 160, 54, 24, 4, copas); cosa('d_copas2', 168, 38, 24, 4, lambda x: copas(x, 2)); cosa('d_lanza', 176, 20, 14, 4, lanza)
for n, (x, w, up, dn) in C.items(): k = 3 if w < 300 else 14; S.area((x - 5, -5, 5), (x, .5, .6), (1, .22, .46), (520 if w < 300 else 1300), k, 2); S.area((x + 5, -5, 5), (x, .5, .6), (1, .56, .20), (560 if w < 300 else 1300), k, 2); S.area((x, -7, 2.), (x, .5, .6), (.70, .72, .95), (70 if w < 300 else 280), k, 2)
S.capa = 'd_col'; columna(200); S.area((194, -6, 7), (200, 0, 3), (1, .28, .50), 620, 4, 3); S.area((208, -6, 7), (202, 0, 3), (1, .60, .26), 700, 4, 3)
for n, (x, w, up, dn) in C.items():
    if que and n not in que: continue
    c = (up - dn) / 2; S.camara(x, 3.4, 30, 30, w, up + dn, yh=3.4 * 30 - c); S.rinde(n, [n], px=2.0 if w > 300 else 2.7, n=36, luz=-.1, recorte=(5, 200))
if todo or 'd_col' in que: S.camara(200, 3.4, 30, 30, 270, 330, yh=3.4 * 30 - 160); S.rinde('d_col', ['d_col'], px=1.7, n=36, luz=.2, recorte=(5, 200))
