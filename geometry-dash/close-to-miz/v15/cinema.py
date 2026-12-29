"""Cinematica nueva (91.43-107.4 s): escenarios nitidos en tres planos de profundidad, con todo en movimiento. Catorce tomas, la carrera, el derrape de 180 grados que tapa la pantalla y el cubo que rompe el vidrio."""
from vidrio import *
from derrape2 import *
from heroe import t_heroe
TOMAS = (t_heroe, t_pista, t_mujer, t_cabina, juez, t_rueda, t_arranca, t_sale, verde, t_caza, t_lado, t_rebasa, t_derrape, t_vidrio, recuerdo, rodaje)
def bandas(sh, BA=14, H=130):
    """bandas de cine: siempre del mismo alto en pantalla aunque la camara se acerque. Cada toma tiene las suyas, quietas en su escenario, asi no hay nada que las pueda dejar fuera de su sitio."""
    L, T = sh.L, sh.T; ch = L.channel((0, 0, 0)); y = lambda z: (160 - BA) / z; n = 0
    for F in sorted(sh.fijas, key=lambda F: F.t0):
        Z = sorted((q for q in sh.zooms if F.t0 - .03 < q[0] < F.t1 - .03), key=lambda q: q[0]); la, g = plano(sh, F.t0, F.t1 - .02, zl=9, ch=ch); up, dn = L.group(), L.group(); cur = y(Z[0][2])
        la.rect(0, cur + H / 2, 1500, H, None, gr=up, zo=95); la.rect(0, -cur - H / 2, 1500, H, None, gr=dn, zo=95)
        for a_, b_, z0, z1, *e in Z:
            b = y(z1)
            h = 0 if len(e) > 2 else .02                                          # tramos seguidos de un mismo zoom largo: sin pausa entre uno y otro
            if abs(b - cur) > .05: T.move(a_ + h, up, 0, b - cur, b_ - a_ - 2 * h, *(e[:2] or (2, 2.2))); T.move(a_ + h, dn, 0, cur - b, b_ - a_ - 2 * h, *(e[:2] or (2, 2.2))); n += 2
            cur = b
    print('bandas: movimientos', n)
def velo(sh):
    """el destello de la entrada se desvanece encima de la primera toma. La pieza que tapa la pantalla va con el jugador y aqui la camara esta quieta en otro lugar: necesita la suya."""
    la, g = plano(sh, tq(48), tq(48) + .26, zl=11, ch=21); la.rect(0, 0, 800, 460, None, zo=95)
def destellos(sh, a=91.3, b=106.8):
    """los golpes de luz de entrada y salida eran azules: ahora son de luz calida."""
    L = sh.L; n = 0
    for o in L.objs:
        if o['1'] == '899' and int(f(o, 23)) == 21 and a < L.t(f(o, 2)) < b: v = (255, 226, 208) if f(o, 35) > .1 else (190, 60, 50); o['7'], o['8'], o['9'] = map(str, v); n += 1
    print('destellos calidos', n)
def s7(sh):
    sh.zooms = []; T = sh.T; zona(sh); T.at(2015, B0, k68=0, k10=0)
    destellos(sh); guion(sh); sh.ligero = True                                   # las camaras de cada toma; lo que si va con el juego usa Move pegado al jugador
    for fn in TOMAS: n0 = len(sh.L.new); fn(sh); print(f'  {fn.__name__:10} objetos {sum(o["1"] not in TRIG for o in sh.L.new[n0:]):6} triggers {sum(o["1"] in TRIG for o in sh.L.new[n0:]):4}')
    velo(sh); sh.aparca([sh.rec[n] for n in LUGAR if n in sh.rec]); bandas(sh); T.at(1914, sh.rec['derrape'], k71=21, k10=0, k212=1, k213=1); sh.ligero = False      # con la pantalla en negro, la camara vuelve con el jugador
