"""s12.py: la calle donde para el autobus: edificios de ladrillo con tiendas prendidas, asfalto mojado, el autobus y las cosas de la banqueta. 1 m = 30 u en el plano de juego."""
from b3 import *; from util import *
D, U, HC = 30., 30, 2.57; S = Esc(61); r = S.rnd; que = sys.argv[1:]; todo = not que; S.mundo([(-1, (.010, .011, .013)), (0, (.060, .066, .085)), (.3, (.030, .038, .056)), (1, (.012, .016, .028))], .9)
for n, c, k2 in (('lad1', (.155, .062, .042), (.075, .062, .056)), ('lad2', (.115, .050, .040), (.06, .05, .045)), ('lad3', (.165, .092, .058), (.09, .075, .062)), ('lad4', (.080, .050, .046), (.05, .045, .042))): S.mat(n, c, .72, tex='ladrillo', esc=1., bump=.6, k=.4, k2=k2)
S.mat('piedra', (.20, .185, .165), .75, tex='concreto', esc=.7, bump=.3); S.mat('piedra2', (.115, .108, .10), .75, tex='concreto', esc=.8, bump=.35); S.mat('oscuro', (.018, .018, .021), .4, .3); S.mat('fierro', (.030, .031, .035), .45, .7); S.mat('metal', (.30, .30, .31), .3, .9); S.mat('vid', (.020, .026, .038), .07); S.mat('marco', (.075, .070, .066), .5); S.mat('mad', (.13, .065, .035), .55, tex='madera', esc=1.2, bump=.2); S.mat('hoja', (.030, .055, .020), .7); S.mat('hoja2', (.060, .085, .026), .7); S.mat('tronco', (.07, .05, .035), .9, tex='corteza', esc=1.5, bump=.8)
S.mat('asfalto', (.030, .031, .034), .34, tex='mojado', esc=.8, bump=.12); S.mat('banqueta', (.120, .115, .108), .36, tex='concreto', esc=.8, bump=.3); S.mat('cort', (.42, .30, .19), .8); S.mat('pared_in', (.42, .27, .15), .8)
for n, c, f in (('v_calida', (1, .56, .20), 1.25), ('v_ambar', (1, .42, .12), 1.1), ('v_fria', (.45, .62, 1), .8), ('tienda', (1, .66, .34), 4.4), ('foco', (1, .70, .38), 30), ('rojo', (1, .07, .06), 11), ('verde', (.08, 1, .35), 8), ('azul', (.10, .45, 1), 10), ('rosa', (1, .12, .42), 11), ('ambar', (1, .50, .10), 11), ('blanca', (1, .90, .76), 9)): S.emi('e_' + n, c, f)
REG = dict(vent=[], letras=[], esc=[])
def letra(t, m, x, y, z, h, prof=.05, ancho=None):
    """letrero con la letra del programa, hecho malla."""
    if y > 10: REG['letras'].append((t, m, round(x, 3), round(z, 3), h, round(ancho or 99, 2))); return 0
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = h * 1.4; c.extrude = prof; c.offset = h * .022; c.align_x = 'CENTER'; o = bpy.data.objects.new('t', c); S.sc.collection.objects.link(o); me = o.to_mesh(); V = [v.co.copy() for v in me.vertices]; w = max(v.x for v in V) - min(v.x for v in V); k = 1. if not ancho or w <= ancho else ancho / w; S.malla(m, [(x + v.x * k, y - v.z, z + v.y) for v in V], [tuple(p.vertices) for p in me.polygons]); o.to_mesh_clear(); bpy.data.objects.remove(o); return w * k
def ventana(x, y, z, w, h, q, m='marco', arco=False):
    if y > 10: luz = q.random(); REG['vent'].append((round(x, 3), round(z, 3), w, h, 1 if luz < .36 else 2 if luz < .46 else 3 if luz < .50 else 0, round(q.random(), 3))); return
    S.caja('oscuro', x - w / 2, x + w / 2, y - .02, y + .3, z, z + h); luz = q.random(); e = 'e_v_calida' if luz < .30 else 'e_v_ambar' if luz < .46 else 'e_v_fria' if luz < .50 else 'vid'; S.caja(e, x - w / 2 + .05, x + w / 2 - .05, y - .035, y, z + .05, z + h - .05); [S.caja(m, a - .035, a + .035, y - .07, y + .06, z, z + h) for a in (x - w / 2 + .035, x + w / 2 - .035)]; S.caja(m, x - w / 2, x + w / 2, y - .07, y + .06, z + h * .5 - .03, z + h * .5 + .03); S.caja(m, x - .02, x + .02, y - .065, y + .06, z, z + h)
    S.caja('piedra', x - w / 2 - .14, x + w / 2 + .14, y - .13, y + .02, z - .14, z); S.caja('piedra', x - w / 2 - .12, x + w / 2 + .12, y - .09, y + .02, z + h, z + h + .22)
    if e != 'vid':
        k = q.random()
        if k < .45: [S.caja('cort', x + sg * w * .36 - w * .10, x + sg * w * .36 + w * .10, y - .05, y - .036, z + .05, z + h - .05) for sg in (-1, 1)]
        elif k < .7: S.caja('cort', x - w / 2 + .05, x + w / 2 - .05, y - .05, y - .036, z + h * .55, z + h - .05)
        elif k < 0: S.bola('oscuro', (x + .1, y - .04, z + h * .32), .13, 8, 6, sy=.1); S.caja('oscuro', x - .10, x + .30, y - .05, y - .036, z + .05, z + h * .25)     # alguien asomado
    elif q.random() < .22: S.caja('metal', x - .32, x + .32, y - .45, y + .02, z + .02, z + .50); [S.caja('oscuro', x - .28, x + .28, y - .46, y - .44, z + .08 + i * .09, z + .11 + i * .09) for i in range(4)]
def escalera(x, y, z0, pisos, hp, w=3.0):
    """escalera de incendios."""
    if y > 10: REG['esc'].append((round(x, 3), z0, pisos, hp, w)); return
    for j in range(pisos):
        z = z0 + j * hp; S.caja('fierro', x - w / 2, x + w / 2, y - 1.0, y, z - .05, z); [S.viga('fierro', (x - w / 2, y - 1., z + q), (x + w / 2, y - 1., z + q), .022, 5) for q in (.5, .95)]; [S.viga('fierro', (a, y - 1., z), (a, y - 1., z + .95), .014, 4) for a in np.arange(x - w / 2, x + w / 2 + .01, .25)]
        if j < pisos - 1: sg = 1 if j % 2 else -1; [S.viga('fierro', (x - sg * w * .36, y - d_, z), (x + sg * w * .36, y - d_, z + hp), .03, 5) for d_ in (.30, .85)]; [S.caja('fierro', x - sg * w * .36 + sg * w * .72 * i / 9 - .10, x - sg * w * .36 + sg * w * .72 * i / 9 + .10, y - .85, y - .30, z + hp * i / 9 - .015, z + hp * i / 9 + .015) for i in range(1, 9)]
def toldo_(x, y, z, w, a, b, f=1.1):
    n = int(w / .42)
    for i in range(n): u, v = x - w / 2 + i * w / n, x - w / 2 + (i + 1) * w / n; S.malla(a if i % 2 else b, [(u, y, z), (v, y, z), (v, y - f, z - .52), (u, y - f, z - .52), (v, y - f - .02, z - .74), ((u + v) / 2, y - f - .02, z - .82), (u, y - f - .02, z - .74)], [(0, 1, 2, 3), (3, 2, 4, 5, 6)])
def tienda(x0, x1, y, tipo, nom, luz, col, q):
    """planta baja: aparadores con cosas adentro, puerta, letrero y toldo."""
    w = x1 - x0; xm = (x0 + x1) / 2; S.caja('piedra2', x0, x1, y - .10, y + .3, 0, .45); S.caja('piedra2', x0, x1, y - .22, y + .2, 3.25, 4.15); [S.caja('piedra2', a - .22, a + .22, y - .20, y + .2, 0, 3.3) for a in (x0 + .22, x1 - .22)]; p = x0 + w * (.5 if tipo != 1 else .74); S.caja('pared_in', x0 + .3, x1 - .3, y + 1.9, y + 2.0, 0, 3.3); S.caja('mad', x0 + .3, x1 - .3, y + .3, y + 2, .0, .05); S.caja('e_tienda', x0 + .6, x1 - .6, y + .6, y + 1.7, 3.12, 3.16); S.punto((xm, y + 1.0, 2.7), (1, .68, .36), 150, .3)
    k = CO.get(nom, 'cine')
    if k == 'barra':                                                            # barra con lamparas y gente cenando
        S.caja('mad', x0 + .5, x1 - .5, y + .95, y + 1.3, 0, 1.12); S.caja('piedra', x0 + .5, x1 - .5, y + .9, y + 1.35, 1.12, 1.18)
        for i, a in enumerate(np.arange(x0 + 1., x1 - .8, 1.05)):
            S.viga('oscuro', (a, y + 1, 3.1), (a, y + 1, 2.72), .012, 4); torno(S, 'hid_', a, y + 1, [(.03, 2.74), (.20, 2.56), (.21, 2.54)], 12) if S.mat('hid_', (.32, .035, .025), .4) else 0; S.bola('foco', (a, y + 1, 2.52), .06, 6, 4) if 0 else S.bola('e_tienda', (a, y + 1, 2.52), .10, 8, 6)
            if i % 3 != 1: c = 'r%d' % (i % 4); S.mat(c, ((.30, .06, .05), (.07, .14, .22), (.32, .24, .12), (.10, .10, .11))[i % 4], .8); S.prisma(c, [(a - .24, .7), (a + .24, .7), (a + .27, 1.25), (a + .16, 1.52), (a - .16, 1.52), (a - .27, 1.25)], y + .5, y + .74); S.bola('piel' if S.mat('piel', (.42, .25, .17), .7) else 0, (a, y + .62, 1.70), .145, 10, 8); S.bola('oscuro', (a, y + .60, 1.75), .15, 10, 8, sz=.85)
    elif k == 'flores':
        for i in range(int(w * 5)): a = q.uniform(x0 + .6, x1 - .6); z = q.choice((.55, .95, 1.4)); fl = 'f%d' % q.randrange(5); S.mat(fl, ((.72, .10, .16), (.80, .45, .10), (.72, .60, .55), (.50, .14, .42), (.80, .32, .30))[int(fl[1])], .7); follaje(S, 'hoja2', (a, y + .4 + z * .5, z + .30), .20, 16, .07); [S.bola(fl, (a + q.uniform(-.17, .17), y + .28 + z * .5, z + .42 + q.uniform(-.1, .2)), q.uniform(.035, .065), 6, 5) for _ in range(6)]; torno(S, 'metal', a, y + .4 + z * .5, [(.09, z - .05), (.12, z + .20)], 10)
        [S.caja('mad', x0 + .5, x1 - .5, y + .2 + z * .5, y + .62 + z * .5, z - .10, z - .05) for z in (.55, .95, 1.4)]
    elif k == 'cine':                                                           # taquilla, puertas y carteles
        [(S.caja('hid_', a - .62, a + .62, y + .10, y + .2, .05, 2.5) if S.mat('hid_', (.32, .035, .025), .4) else 0, S.caja('e_v_calida', a - .42, a + .42, y + .06, y + .1, .9, 2.2), S.viga('metal', (a + .5, y, 1.), (a + .5, y, 1.5), .02, 5)) for a in np.linspace(xm - 2.1, xm + 2.1, 4)]
        for i, a in enumerate((x0 + 1.3, x1 - 1.3)): S.caja('e_blanca', a - .62, a + .62, y - .12, y - .02, .75, 2.75); S.caja(('hid_', 'verd_')[i] if S.mat('verd_', (.03, .09, .06), .5, .3) else 0, a - .52, a + .52, y - .15, y - .12, .85, 2.65); S.bola(('cort', 'e_v_ambar')[i], (a, y - .15, 2.0), .27, 14, 8, sy=.1); S.caja('oscuro', a - .40, a + .40, y - .17, y - .15, 1.05, 1.3)
    else:
        for j in range(3):
            z = .9 + j * .72; S.caja('mad', x0 + .5, x1 - .5, y + 1.5, y + 1.88, z, z + .05); a = x0 + .6
            while a < x1 - .7:
                if k == 'libros': b, h = q.uniform(.05, .10), q.uniform(.34, .52)
                elif k == 'pan': b, h = q.uniform(.24, .40), q.uniform(.12, .20)
                elif k == 'cajas': b, h = q.uniform(.12, .24), q.uniform(.16, .40)
                elif k == 'relojes': b, h = .36, .40
                else: b, h = q.uniform(.12, .34), q.uniform(.16, .5)
                if q.random() < .10: a += .35; continue
                PA = dict(pan=((.52, .28, .09), (.60, .36, .14), (.42, .20, .06)), cajas=((.62, .62, .58), (.16, .42, .30), (.20, .36, .55), (.60, .60, .60), (.55, .16, .12)), libros=((.34, .06, .05), (.07, .16, .26), (.38, .26, .08), (.09, .20, .11), (.42, .38, .30), (.20, .08, .06))).get(k, ((.45, .07, .05), (.08, .22, .36), (.50, .33, .08), (.10, .28, .14), (.50, .46, .38), (.30, .10, .26))); i = q.randrange(len(PA)); m = f'c_{k}{i}'; S.mat(m, PA[i], .6)
                if k == 'pan': S.bola(m, (a + b / 2, y + 1.62, z + .05 + h * .5), b / 2, 10, 7, sy=.8, sz=h / b * 1.3)
                elif k == 'relojes': S.bola('mad', (a + b / 2, y + 1.6, z + .26), .18, 16, 8, sy=.3); S.bola('piedra', (a + b / 2, y + 1.55, z + .26), .145, 16, 8, sy=.2); S.caja('oscuro', a + b / 2 - .01, a + b / 2 + .01, y + 1.50, y + 1.52, z + .26, z + .36)
                else: S.caja(m, a, a + b, y + 1.52, y + 1.8, z + .05, z + .05 + h)
                a += b + (.008 if k == 'libros' else q.uniform(.03, .12))
    for a, b in ((x0 + .45, p - .62), (p + .62, x1 - .45)):
        if b - a < .5: continue
        [S.caja('fierro', c - .04, c + .04, y - .06, y + .04, .45, 3.25) for c in np.linspace(a, b, max(2, round((b - a) / 1.7) + 1))]; S.caja('fierro', a, b, y - .06, y + .04, 2.55, 2.62); S.caja('fierro', a, b, y - .06, y + .04, .45, .53)
    S.caja('fierro', p - .62, p - .54, y - .08, y + .05, 0, 3.25); S.caja('fierro', p + .54, p + .62, y - .08, y + .05, 0, 3.25); S.caja('mad', p - .54, p + .54, y - .04, y + .02, .0, .85); S.caja('mad', p - .54, p + .54, y - .04, y + .02, 2.30, 2.50); [S.caja('mad', p + sg * .48 - .06, p + sg * .48 + .06, y - .04, y + .02, .8, 2.4) for sg in (-1, 1)]; S.viga('metal', (p + .34, y - .10, 1.0), (p + .34, y - .10, 1.5), .02, 6)
    S.mat('t_' + col, dict(roja=(.42, .04, .03), verde=(.04, .18, .09), azul=(.04, .10, .26), crema=(.55, .47, .34), mostaza=(.46, .27, .05))[col], .7); S.mat('t_crema', (.55, .47, .34), .7)
    if tipo != 2: toldo_(xm, y - .22, 3.22, w - .5, 't_' + col, 't_crema' if tipo == 0 else 't_' + col)
    if nom: letra(nom, luz, xm, y - .27, 3.46, .46, .04, w - 1.2); S.punto((xm, y - 1.1, 3.7), S.col[luz], 70, .3)
CO = dict(LIBROS='libros', FLORES='flores', FARMACIA='cajas', TACOS='barra', PANADERIA='pan', JUGUETES='mixto', RAMEN='barra', RELOJERIA='relojes', HELADOS='barra', ZAPATOS='mixto', GUITARRAS='mixto')
S.col = dict(e_rojo=(1, .15, .10), e_verde=(.15, 1, .4), e_azul=(.2, .5, 1), e_rosa=(1, .2, .5), e_ambar=(1, .6, .2), e_blanca=(1, .9, .75))
def edif(x0, x1, y, pisos, m, sem, tipo, nom, luz, col, hp=3.35, vw=1.25, incend=False, extra=None):
    q = random.Random(sem); w = x1 - x0; h = 4.15 + pisos * hp + .7; d = 11; S.caja(m, x0, x1, y, y + .28, 4.15, h); S.caja(m, x0, x0 + .3, y, y + d, 0, h); S.caja(m, x1 - .3, x1, y, y + d, 0, h); S.caja('oscuro', x0, x1, y + 2.1, y + d, 0, h - .3); S.caja('oscuro', x0, x1, y, y + 2.2, 4.0, 4.2); tienda(x0, x1, y, tipo, nom, luz, col, q); n = max(2, int(w / 2.35)); W = [(x0 + (i + .5) * w / n) for i in range(n)]
    for j in range(pisos): [ventana(a, y, 4.15 + .85 + j * hp, vw, 1.85, q) for a in W]
    if pisos > 2: S.caja('piedra', x0 - .02, x1 + .02, y - .10, y + .1, 4.15 + hp * (pisos - 1) + .10, 4.15 + hp * (pisos - 1) + .28)
    S.caja('piedra2', x0 - .10, x1 + .10, y - .40, y + .4, h - .42, h - .14); S.caja('piedra2', x0 - .18, x1 + .18, y - .55, y + .4, h - .14, h + .06); [S.caja('piedra2', a - .09, a + .09, y - .36, y, h - .80, h - .40) for a in np.arange(x0 + .4, x1 - .2, .85)]; S.caja(m, x0, x1, y, y + .3, h, h + .55); S.caja('piedra2', x0 - .05, x1 + .05, y - .06, y + .36, h + .55, h + .66)
    if incend: escalera(W[0] + (W[1] - W[0]) / 2, y - .02, 4.15 + .62, pisos, hp, min(3.6, (W[1] - W[0]) + 1.6))
    a = x0 + w * q.uniform(.25, .75); S.caja('oscuro', a - 1.2, a + 1.2, y + 4, y + 6.4, h, h + 2.2)
    if q.random() < .55: b = x0 + w * q.uniform(.15, .85); [S.viga('fierro', (b + sx, y + 3 + sy, h), (b + sx * .8, y + 3 + sy * .8, h + 1.8), .07, 5) for sx in (-.8, .8) for sy in (-.8, .8)]; S.viga('mad', (b, y + 3, h + 1.7), (b, y + 3, h + 3.9), 1.15, 16); S.viga('oscuro', (b, y + 3, h + 3.9), (b, y + 3, h + 4.8), 1.25, 16, .05)
    if extra: extra(x0, x1, y, h)
def colgado(t, m):
    """letrero vertical que sale de la pared."""
    def f(x0, x1, y, h): x = x0 + .9; n = len(t); S.caja('oscuro', x - .42, x + .42, y - 1.25, y - .95, 5.0, 5.0 + n * .72 + .3); [letra(c, m, x, y - 1.28, 5.0 + (n - 1 - i) * .72 + .20, .46, .02) for i, c in enumerate(t) if c != " "]; S.punto((x, y - 1.8, 5 + n * .36), S.col[m], 130, .3)
    return f
def cine(x0, x1, y, h):
    xm = (x0 + x1) / 2; w = x1 - x0; S.caja('oscuro', x0 + .6, x1 - .6, y - 2.4, y, 3.35, 4.75); S.caja('e_blanca', x0 + .8, x1 - .8, y - 2.44, y - 2.40, 3.62, 4.48); letra('FUNCION DE NOCHE', 'oscuro', xm, y - 2.47, 3.88, .40, .01, w - 2.6); [S.bola('e_foco', (a, y - 2.45, z), .06, 6, 4) for a in np.arange(x0 + .7, x1 - .6, .36) for z in (3.46, 4.64)]; S.caja('oscuro', xm - .9, xm + .9, y - 1.3, y - .7, 5.1, 5.1 + 4 * 1.5 + .4); [letra(c, 'e_rojo', xm, y - 1.33, 5.35 + (3 - i) * 1.48, 1.02, .02) for i, c in enumerate('CINE')]; S.punto((xm, y - 2.4, 8), (1, .2, .12), 420, .5); S.punto((xm, y - 3., 3.0), (1, .8, .55), 380, .5)
def lampara(x, y, h=6.4):
    torno(S, 'fierro', x, y, [(.20, 0), (.20, .3), (.11, .45), (.07, 1.2), (.05, h)], 12); S.tubo('fierro', [(x, y, h), (x + .3, y - .3, h + .35), (x + 1.0, y - .9, h + .45)], .035, 6); S.caja('fierro', x + .75, x + 1.45, y - 1.05, y - .75, h + .40, h + .52); S.caja('e_foco', x + .82, x + 1.38, y - 1.02, y - .78, h + .37, h + .40); S.foco((x + 1.1, y - .9, h + .3), (x + 1.1, y - .9, 0), (1, .66, .34), 1500, 125, .9)
def calle(a):
    Y = 20.; S.caja('banqueta', -40, 40, 15.6, 34, -.2, .14); S.cuad('asfalto', (-60, .9, 0), (60, .9, 0), (60, 15.6, 0), (-60, 15.6, 0)); S.caja('piedra2', -40, 40, 15.4, 15.62, -.2, .15)
    if a == 'a':
        edif(-33.5, -23.6, Y, 2, 'lad1', 3, 0, 'LIBROS', 'e_ambar', 'verde', incend=True); edif(-23.4, -15.2, Y, 1, 'lad3', 5, 1, 'FLORES', 'e_rosa', 'crema'); edif(-15.0, -3.6, Y, 3, 'lad2', 7, 0, 'FARMACIA', 'e_verde', 'azul', extra=colgado('24 H', 'e_verde')); edif(1.6, 12.4, Y, 2, 'lad4', 11, 2, None, 'e_blanca', 'roja', extra=cine); edif(12.6, 21.8, Y, 3, 'lad1', 13, 1, 'TACOS', 'e_rojo', 'mostaza', incend=True); edif(22., 33.5, Y, 2, 'lad3', 17, 0, 'PANADERIA', 'e_ambar', 'roja'); L = (-17.2, .9, 24.4); A = (-23.5, -3.1, 21.9)
        S.caja('oscuro', -3.6, 1.6, 33, 34, 0, 9); S.caja('fierro', -3.6, 1.6, 27, 27.1, 0, 2.6); S.caja('verd_' if S.mat('verd_', (.03, .09, .06), .5, .3) else '', -2.8, -.4, 22, 23.6, 0, 1.5); S.punto((-1, 25, 4.5), (1, .6, .3), 160, .2)
    else:
        edif(-33.5, -22.4, Y, 1, 'lad4', 23, 1, 'JUGUETES', 'e_azul', 'azul'); edif(-22.2, -13.4, Y, 3, 'lad1', 29, 0, 'RAMEN', 'e_rojo', 'roja', incend=True, extra=colgado('BANOS', 'e_azul')); edif(-13.2, -2.0, Y, 2, 'lad3', 31, 0, 'RELOJERIA', 'e_ambar', 'verde'); edif(-1.8, 7.6, Y, 1, 'lad2', 37, 1, 'HELADOS', 'e_rosa', 'crema'); edif(12.6, 22.6, Y, 3, 'lad1', 41, 0, 'ZAPATOS', 'e_blanca', 'azul', incend=True); edif(22.8, 33.5, Y, 2, 'lad4', 43, 1, 'GUITARRAS', 'e_verde', 'mostaza'); L = (-26.0, -3.6, 15.2); A = (-22.3, 8.2, 22.7); S.caja('oscuro', 7.6, 12.6, 38, 39, 0, 12); S.punto((10, 27, 4.5), (1, .6, .3), 200, .2); escalera(10, 33, 4.5, 3, 3.2)
    [lampara(x, 16.2) for x in L]; [arbol(S, x, 16.6, .1, 4.0, 'tronco', 'hoja', .62, 220, 2, ['hoja2'], .15) for x in A]
    for x in np.arange(-31, 32, 7.3): torno(S, 'fierro', x, 16.0, [(.09, .1), (.09, .9), (.02, 1.0)], 8)
    for x, m in ((-24.6, 'rojo'), (5.4, 'azul')): S.mat('hid', (.32, .035, .025), .4); torno(S, 'hid', x, 16.1, [(.16, .14), (.14, .2), (.14, .7), (.19, .74), (.12, .92), (.03, .98)], 12)
    S.area((0, 6, 15), (0, 20, 5), (.62, .60, .72), 5200, 70, 6)
def bus(x):
    """autobus de ciudad visto del lado de las puertas; va a la derecha. 11.6 m; el piso de la cabina a .62 m."""
    S.mat('chapa', (.40, .39, .36), .22, .35, coat=.8); S.mat('franja', (.36, .035, .030), .22, .35, coat=.8); S.mat('franja2', (.045, .050, .060), .25, .4, coat=.6); S.mat('hule', (.012, .012, .013), .8); S.mat('asiento', (.05, .11, .20), .7); S.mat('interior', (.36, .30, .22), .6); S.emi('tubo_luz', (1, .84, .60), 6); S.mat('cristal', (.75, .82, .85), .02, trans=1., alpha=.10); S.emi('faro', (1, .90, .70), 14); S.emi('cala', (1, .05, .03), 7); S.emi('cuarto', (1, .42, .05), 6)
    L_, H = 5.8, 3.12; y0, y1 = -1.15, 1.25; P1, P2 = (2.95, 4.30), (-1.55, -.20); zz = .40
    V = [(-5.55, -4.55), (-4.42, -3.05), (-2.92, -1.72), (-.05, 1.35), (1.48, 2.80)]                          # ventanas
    def muro(a, b, z0, z1, m, q=.10): S.caja(m, x + a, x + b, y0 - max(0, q - .10), y0 + .10, z0, z1)
    for a, b in ((-L_, P2[0]), (P2[1], P1[0]), (P1[1], L_)): muro(a, b, zz, 1.12, 'chapa'); muro(a, b, zz, zz + .22, 'franja2', .11); muro(a, b, .74, .98, 'franja', .115); muro(a, b, 1.10, 1.14, 'metal', .12)
    muro(-L_, L_, 2.42, 2.95, 'chapa'); muro(-L_, L_, 2.40, 2.46, 'franja2', .12); S.prismax('chapa', [(y0, 2.95), (y0 + .22, H), (y1 - .22, H), (y1, 2.95)], x - L_ + .1, x + L_ - .15); [S.caja('chapa', x + a, x + b, -.5, .6, H, H + .22) for a, b in ((-4.6, -2.8), (1.2, 2.6))]
    c = [-L_] + [e for v in V for e in v] + [P1[0]]
    for a, b in ((-L_, V[0][0]), (V[0][1], V[1][0]), (V[1][1], V[2][0]), (V[2][1], P2[0]), (P2[1], V[3][0]), (V[3][1], V[4][0]), (V[4][1], P1[0]), (P1[1], P1[1] + .22), (L_ - .22, L_)): muro(a, b, 1.12, 2.42, 'franja2')
    for a, b in V + [(P1[1] + .22, L_ - .22)]: S.caja('hule', x + a, x + b, y0 - .01, y0 + .04, 1.12, 1.17); S.caja('hule', x + a, x + b, y0 - .01, y0 + .04, 2.37, 2.42); S.caja('hule', x + a, x + b, y0 - .005, y0 + .03, 2.02, 2.05) if b - a > .9 and a < 4 else 0; S.cuad('cristal', (x + a, y0 + .02, 1.15), (x + b, y0 + .02, 1.15), (x + b, y0 + .02, 2.4), (x + a, y0 + .02, 2.4)); S.cuad('brillo_', (x + a + (b - a) * .55, y0 - .012, 1.18), (x + a + (b - a) * .70, y0 - .012, 1.18), (x + a + (b - a) * .95, y0 - .012, 2.38), (x + a + (b - a) * .80, y0 - .012, 2.38)) if S.mat('brillo_', (.5, .55, .6), .1, alpha=.08) else 0
    S.caja('interior', x - L_ + .1, x + L_ - .1, y1 - .08, y1, .5, 2.95); S.caja('interior', x - L_ + .1, x + L_ - .1, y0, y1, 2.88, 2.95); S.caja('oscuro', x - L_ + .1, x + L_ - .1, y0, y1, .52, .60); [S.caja('tubo_luz', x + a, x + a + 1.5, -.5, -.3, 2.84, 2.88) for a in (-5.2, -3.2, -1.3, .7, 2.6)]; [S.punto((x + a, -.2, 2.6), (1, .80, .52), 26, .2) for a in (-4.6, -2.4, -.6, 1.4, 3.4, 5.)]
    [S.caja('vid', x + a, x + b, y1 - .10, y1 - .07, 1.2, 2.4) for a, b in V]; S.viga('metal', (x - 5.4, -.55, 2.55), (x + 4.4, -.55, 2.55), .025, 6); [S.viga('metal', (x + a, -.55, .6), (x + a, -.55, 2.8), .025, 6) for a in (-3.7, -1.65, -.1, 1.4, 2.85)]
    for i, a in enumerate((-5.0, -4.15, -3.3, -2.45, .35, 1.2, 2.0)):          # asientos y pasajeros
        S.caja('asiento', x + a - .22, x + a - .10, .1, .9, 1.0, 1.75); S.caja('asiento', x + a - .22, x + a + .28, .1, .9, .95, 1.06)
        if i not in (1, 5): m = 'ab%d' % (i % 4); S.mat(m, ((.24, .05, .05), (.06, .12, .10), (.28, .20, .10), (.08, .08, .12))[i % 4], .8); S.prisma(m, [(x + a - .12, 1.05), (x + a + .22, 1.05), (x + a + .24, 1.45), (x + a + .12, 1.72), (x + a - .06, 1.72)], .25, .7); S.bola('piel' if S.mat('piel', (.42, .25, .17), .7) else 0, (x + a + .06, .45, 1.90), .135, 12, 9, sz=1.15); S.bola(('oscuro', 'mad')[i % 2], (x + a + .02, .47, 1.97), .145, 12, 9)
    S.mat('chofer', (.07, .10, .16), .8); S.prisma('chofer', [(x + 4.72, 1.0), (x + 5.05, 1.0), (x + 5.10, 1.5), (x + 4.96, 1.75), (x + 4.76, 1.75)], .2, .7); S.bola('piel', (x + 4.92, .4, 1.93), .135, 12, 9, sz=1.15); S.caja('chofer', x + 4.78, x + 5.12, .28, .52, 2.02, 2.10); S.viga('chofer', (x + 5.0, .1, 1.5), (x + 5.38, .15, 1.42), .05, 8); aro(S, 'oscuro', (x + 5.42, .4, 1.42), .20, .02, 16, 5)
    for a, b in (P1, P2): S.caja('hule', x + a - .04, x + a, y0 - .02, y0 + .1, zz, 2.46); S.caja('hule', x + b, x + b + .04, y0 - .02, y0 + .1, zz, 2.46); S.caja('metal', x + a, x + b, y0, y0 + .5, .30, .42); S.caja('oscuro', x + a, x + b, y0 + .3, y0 + .5, .42, .60)
    S.caja('oscuro', x + .15, x + 2.55, y0 - .02, y0 + .02, 2.54, 2.84); letra('7  CENTRO', 'e_ambar', x + 1.35, y0 - .03, 2.60, .17, .01)
    for c_ in (-3.55, 1.75): S.viga('hule', (x + c_, y0 - .015, .50), (x + c_, y0 + .5, .50), .62, 30); S.caja('hule', x + c_ - .62, x + c_ + .62, y0 - .014, y0 + .4, .30, .50)
    S.caja('oscuro', x - L_, x + L_, y0 + .06, y1, .30, .44); S.prisma('faro', [(x + 5.50, .72), (x + 5.79, .72), (x + 5.79, .92), (x + 5.44, .92)], y0 - .02, y0 + .05); S.caja('cuarto', x + 5.40, x + 5.48, y0 - .02, y0 + .04, .72, .92); S.caja('cala', x - 5.79, x - 5.68, y0 - .02, y0 + .05, .80, 1.25); [S.caja('cuarto', x + a, x + a + .10, y0 - .015, y0 + .02, 1.02, 1.07) for a in (-4.9, -2.0, .6, 2.6)]; S.tubo('oscuro', [(x + 5.75, y0 + .1, 2.7), (x + 6.05, y0 - .05, 2.65), (x + 6.05, y0 - .05, 2.3)], .025, 5); S.caja('oscuro', x + 5.95, x + 6.13, y0 - .1, y0, 1.85, 2.32)
def hoja(x):
    """una hoja de la puerta del autobus."""
    S.caja('hule', x - .34, x + .34, -.03, .02, 0, 2.02); S.caja('franja2', x - .31, x + .31, -.045, -.02, .03, 1.99); S.caja('hor_' if S.mat('hor_', (.20, .22, .23), .06, e=(1, .86, .66), ef=.30) else 0, x - .25, x + .25, -.055, -.04, .30, 1.90); S.viga('metal', (x + .18, -.09, .8), (x + .18, -.09, 1.3), .018, 6); S.caja('franja2', x - .25, x + .25, -.06, -.04, .95, 1.0)
def rueda(x):
    c = lambda q: ((x, -.08 - q, .5), (x, .2, .5)); S.viga('hule', *c(0), .50, 40); S.mat('rin', (.36, .35, .34), .3, .8); S.viga('rin', *c(.03), .33, 32); S.viga('oscuro', *c(.035), .27, 28); S.viga('rin', *c(.05), .13, 18)
    for i in range(8): t = i * math.pi / 4; S.viga('rin', (x + .12 * math.cos(t), -.125, .5 + .12 * math.sin(t)), (x + .28 * math.cos(t), -.115, .5 + .28 * math.sin(t)), .035, 6); S.bola('metal', (x + .20 * math.cos(t + .39), -.12, .5 + .20 * math.sin(t + .39)), .022, 6, 4)
def parada(x):
    """parabus: techo, vidrios, banca y mapa."""
    [S.viga('fierro', (x + a, b, 0), (x + a, b, 2.62), .045, 8) for a in (-1.9, 1.9) for b in (.2, 1.3)]; S.caja('fierro', x - 2.2, x + 2.2, -.15, 1.5, 2.62, 2.74); S.caja('e_blanca', x - 1.7, x + 1.7, .3, .5, 2.58, 2.61); S.mat('vidrio_p', (.30, .38, .42), .05, alpha=.16); S.cuad('vidrio_p', (x - 1.85, 1.3, .3), (x + .8, 1.3, .3), (x + .8, 1.3, 2.4), (x - 1.85, 1.3, 2.4)); [S.caja('fierro', x - 1.9, x + 1.9, 1.27, 1.33, z, z + .05) for z in (.3, 2.4)]; S.caja('fierro', x + .80, x + 1.86, 1.1, 1.28, .5, 2.4); S.caja('e_blanca', x + .88, x + 1.78, 1.07, 1.1, .6, 2.3); S.mat('mapa', (.30, .34, .32), .6); S.caja('mapa', x + .93, x + 1.73, 1.05, 1.07, .65, 2.25); [S.tubo(m, [(x + 1. + a, 1.04, .8 + b), (x + 1.2 + a * .5, 1.04, 1.3 + b), (x + 1.6, 1.04, 1.6 + b * .6)], .022, 5) for m, a, b in (('e_rojo', 0, 0), ('e_azul', .2, .2), ('e_verde', -.02, .5))]
    [S.caja('mad', x - 1.5, x + .5, .75 + i * .13, .85 + i * .13, .46, .50) for i in range(3)]; [S.viga('fierro', (x + a, .9, 0), (x + a, .9, .46), .03, 6) for a in (-1.2, .2)]; S.punto((x, .3, 2.4), (1, .88, .70), 60, .2)
def banqueta(x):
    S.caja('banqueta', x - 9, x + 9, -1.0, 1.4, -.18, 0); [S.caja('oscuro', x - 6 + i * 1.5 - .012, x - 6 + i * 1.5 + .012, -1.005, 1.4, -.19, .002) for i in range(9)]; S.caja('oscuro', x - 9, x + 9, .19, .21, -.1, .002); S.caja('piedra', x - 9, x + 9, -1.35, -1.0, -.4, -.015); [S.caja('oscuro', x - 6 + i * 3 - .015, x - 6 + i * 3 + .015, -1.36, -1.0, -.4, -.010) for i in range(5)]; S.cuad('asfalto', (x - 12, -16, -.22), (x + 12, -16, -.22), (x + 12, -1.3, -.22), (x - 12, -1.3, -.22))
def cajitas(x):
    """puestos de periodico: escalon de un cubo."""
    for i, (m, c) in enumerate((('pz1', (.34, .035, .03)), ('pz2', (.05, .14, .26)), ('pz3', (.40, .26, .04)))): a = x - 1. + i; S.mat(m, c, .35, .3, coat=.5); S.caja(m, a - .46, a + .46, -.35, .35, .22, 1.); S.caja('oscuro', a - .36, a + .36, -.37, -.35, .50, .92); S.mat('papel', (.60, .57, .50), .8); S.caja('papel', a - .32, a + .32, -.38, -.36, .54, .88); [S.caja('oscuro', a - .26, a + .26 - .1 * (j % 2), -.385, -.38, .60 + j * .065, .625 + j * .065) for j in range(4)]; S.caja('metal', a - .22, a + .22, -.40, -.36, .42, .46); [S.viga('oscuro', (a + sg * .3, 0, 0), (a + sg * .3, 0, .24), .05, 6) for sg in (-1, 1)]; S.caja(m, a - .48, a + .48, -.38, .36, .965, 1.)
def conten(x):
    """contenedor de basura: dos cubos de alto."""
    S.mat('verd2', (.035, .10, .070), .45, .4, tex='metal', esc=1.2, k=.6); S.prisma('verd2', [(x - 1.38, .16), (x + 1.38, .16), (x + 1.5, 1.72), (x - 1.5, 1.72)], -.55, .9); [S.caja('verd2', x + a - .05, x + a + .05, -.64, -.5, .2, 1.72) for a in (-1.3, -.65, 0, .65, 1.3)]; S.caja('verd2', x - 1.55, x + 1.55, -.66, -.5, 1.55, 1.74); S.prismax('oscuro', [(-.68, 1.74), (.95, 1.74), (.95, 2.0), (-.5, 1.96)], x - 1.56, x + 1.56); [S.viga('hule', (x + a, -.5, .10), (x + a, -.35, .10), .10, 12) for a in (-1.1, 1.1)] if S.mat('hule', (.012, .012, .013), .8) else 0; S.mat('papel', (.60, .57, .50), .8); S.caja('papel', x - .5, x - .1, -.57, -.55, .9, 1.3); S.caja('papel', x + .3, x + .52, -.57, -.55, 1.0, 1.35)
def rejap(x):
    """pedazo de reja de hierro tirada, con las puntas para arriba."""
    for i in range(7): a = x - .66 + i * .22; h = (.95, .72, .88, .70, .98, .74, .86)[i]; d = r.uniform(-.06, .06); S.viga('fierro', (a, 0, 0), (a + d, 0, h - .18), .032, 7); S.viga('metal', (a + d, 0, h - .22), (a + d, 0, h - .13), .075, 8, .06); S.viga('metal', (a + d, 0, h - .13), (a + d, 0, h), .06, 8, .004)
    [S.viga('fierro', (x - .78, 0, z), (x + .78, 0, z + .05), .03, 7) for z in (.22, .52)]; S.caja('piedra2', x - .8, x + .8, -.12, .14, 0, .10)
def cosa(n, x, w, up, dn, fn, px=2.4, luz=1.0, ns=40):
    if todo or n in que: S.capa = n; fn(x); C.append((n, x, w, up, dn, px, luz, ns))
C = []; S.capa = 'x'
cosa('u_bus', 0, 372, 104, 4, bus, 2.0, .9, 48); cosa('u_puerta', 100, 26, 64, 2, hoja, 3.); cosa('u_rueda', 110, 34, 34, 2, rueda, 3.); cosa('u_parada', 130, 140, 90, 4, parada, 2.2); cosa('u_piso', 170, 360, 6, 114, banqueta, 1.9); cosa('u_cajas', 200, 98, 32, 4, cajitas); cosa('u_conten', 220, 100, 64, 4, conten, 2.2); cosa('u_reja', 240, 54, 32, 4, rejap)
for x in (C and [c[1] for c in C]) or []: S.area((x, -5, 6), (x, 0, 1.4), (1, .74, .46), 420, 7, 1.); S.area((x - 7, -3, 3), (x, 0, 1.2), (.40, .54, .90), 160, 3, 2); S.foco((x + 5, -2.5, 6), (x, 0, .8), (1, .64, .34), 520, 60, .6)
for n, x, w, up, dn, px, luz, ns in C: c = (up - dn) / 2; S.camara(x, HC, D, U, w, up + dn, yh=HC * U - c); S.rinde(n, [n], px=px, n=ns, luz=luz, recorte=(5, 200))
for k in 'ab':
    if todo or 'u_calle_' + k in que: S.capa = 'c' + k; [v.clear() for v in REG.values()]; calle(k); import json; json.dump(REG, open('../pz/u_calle_%s.json' % k, 'w')); S.camara(0, HC, D, U, 1206, 296, yh=-68); S.w = 1206; S.rinde('u_calle_' + k, ['c' + k], px=1.5, n=36, luz=1.15, recorte=(30, 200))
