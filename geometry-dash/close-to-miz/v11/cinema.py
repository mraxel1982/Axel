"""Cinematica nueva (91.44-107.4 s): arte geometrico de noche. Trece tomas, la carrera, el derrape de 180 grados que tapa la pantalla y el cubo que rompe el vidrio."""
from carrera import *
from vidrio import *
# toma y cuantas semicorcheas se corre: la carrera gana tiempo a los planos generales
TOMAS = ((t_frente, 0), (t_tras, 0), (t_pista, 0), (t_calle, -4), (t_mujer, -8), (t_cabina, -8), (t_salida, -8), (t_rueda, -8), (t_caza, -8), (t_lado, -8), (t_rebasa, -4), (t_derrape, 0), (t_vidrio, 0))
def bandas(sh, BA=14, H=130):
    """bandas de cine: siempre del mismo alto en pantalla aunque la camara se acerque."""
    L, T = sh.L, sh.T; ch = L.channel((0, 0, 0)); up, dn = L.group(), L.group(); te = sh.rec['derrape'] + .02; la, g = plano(sh, B0, te, zl=9, ch=ch); y = lambda z: (160 - BA) / z; c0 = y(1.0); la.rect(0, c0 + H / 2, 1500, H, None, gr=up, zo=95); la.rect(0, -c0 - H / 2, 1500, H, None, gr=dn, zo=95); cur = c0; n = 0
    Z = sorted(sh.zooms, key=lambda q: q[0])
    for a_, b_, z0, z1, *e in Z:
        if a_ >= te - .03: continue
        a, b = y(z0), y(z1); e = e or (2, 2.2)
        if abs(a - cur) > .05: T.move(a_ - .02, up, 0, a - cur, 0); T.move(a_ - .02, dn, 0, cur - a, 0); n += 2
        if abs(b - a) > .05: T.move(a_ + .02, up, 0, b - a, b_ - a_ - .04, *e); T.move(a_ + .02, dn, 0, a - b, b_ - a_ - .04, *e); n += 2
        cur = b
    print('bandas: movimientos', n)
def destellos(sh, a=91.3, b=106.8):
    """los golpes de luz de entrada y salida eran azules: ahora son de luz calida."""
    L = sh.L; n = 0
    for o in L.objs:
        if o['1'] == '899' and int(f(o, 23)) == 21 and a < L.t(f(o, 2)) < b: v = (255, 226, 208) if f(o, 35) > .1 else (190, 60, 50); o['7'], o['8'], o['9'] = map(str, v); n += 1
    print('destellos calidos', n)
def s7(sh):
    sh.zooms = []; T = sh.T; zona(sh); T.at(2015, B0, k68=0, k10=0)
    destellos(sh)
    for fn, d in TOMAS: n0 = len(sh.L.new); DESF[0] = d; C = fn(sh); DESF[0] = 0; print(f'  {fn.__name__:10} objetos {sum(o["1"] not in TRIG for o in sh.L.new[n0:]):6} triggers {sum(o["1"] in TRIG for o in sh.L.new[n0:]):4}')
    bandas(sh)
