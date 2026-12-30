"""nivel17.py SALIDA [lugares]: arma el nivel completo con la base (calle y cinematica) y los lugares nuevos."""
import os
import time
from vida17 import *
import esc01, esc02, esc03, esc04, esc05, esc06, esc07, esc08, esc09, esc10, esc11, esc12, esc13, esc14, esc15
MONEDAS = [(8551, 457), (20541, 449), (40480, 671)]                             # vecindad, bosque y espacio: fuera del camino normal, siempre se alcanzan (moneda17.py)
def arma(sal, que=None, base=os.path.dirname(os.path.abspath(__file__)) + '/base/base17u.txt'):
    L = Nivel(base).ritmos([(Bt(80), 468), (Bt(96), 251.16), (Bt(112), 468), (Bt(123.0559), 387.42)]); sh = Show(L); sh.T.y = 1500; T = sh.T; cam = Camara(L, T, 130, 1.); M = Mundo(); LU = []; TR = {}; velo = Velo(sh, cam); sh.velo = velo
    o21 = next(o for o in L.objs if o['1'] == '211' and '21' in o.get('57', '').split('.')); o21['3'] = '130'; cam.de_base([(106., 868.344 + json.load(open(base[:-4] + '.json'))['dcam'])], [(106.162, .74, 0), (106.791, .92, .7)])
    [o.update({'10': '175'}) for o in L.objs if o['1'] in ('901', '1347') and o.get('51') in ('21', '22') and o.get('10') == '155']      # lo que lleva a la camara duraba 155 s: ahora llega hasta despues del ultimo fundido
    for n, f in (('inicio', esc01.inicio), ('cloaca', esc02.cloaca), ('vecindad', esc03.vecindad), ('aeropuerto', esc04.aeropuerto), ('avion', esc05.avion), ('paracaidas', esc06.paracaidas), ('bosque', esc07.bosque), ("casas", esc08.casas), ("fiesta", esc09.fiesta), ("autobus", esc10.autobus), ("espacio", esc11.espacio), ("caida1", esc12.caida1), ("caida2", esc12.caida2), ("campo", esc12.campo), ("pums", esc13.pums), *esc13.ESTILOS, ('final', esc14.final), ('manos', esc15.manos)):
        if que and n not in que: continue
        t = time.time(); a = len(L.new); lu, J = f(sh, cam, M); cierra_ciclos(lu); LU.append(lu); q = L.new[a:]; TR[n] = [len(L.objs) + a, len(L.objs) + len(L.new), lu.t0, lu.t1]; print(f'{n:10s} {len(q):6d} objetos, {sum(o["1"] in TRIG for o in q)} triggers, {time.time() - t:.1f}s'); [print('    %-12s %5d piezas %d trozos  capa %s z %d..%d' % c) for c in lu.cuenta] if os.environ.get('VER') else None
    for i, (x, y) in enumerate(MONEDAS): que or L.new.append({'1': '1329', '2': str(x), '3': str(y), '24': '5', '25': '40', '64': '1', '67': '1', '20': '1', '12': str(i + 1)})
    L.new += L.__dict__.get('resto', [])                                        # los demas trozos de los bloques largos
    cierra(sh, cam, LU + [velo.lu]); L.save_txt(sal); json.dump(TR, open(sal[:-4] + '.tramos.json', 'w')); json.dump(dict(seg=L.seg, res=L.res), open(sal[:-4] + '.seg.json', 'w')); print('total', len(L.objs) + len(L.new) if L.new else len(L.objs)); return L, M, LU
if __name__ == '__main__': arma(sys.argv[1], sys.argv[2:] or None)
