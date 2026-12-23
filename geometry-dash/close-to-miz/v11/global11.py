"""Pasada global de la version 11: apertura de cine, segunda moneda en el tunel, luces de borde a la mitad y los arreglos de la 10 que siguen valiendo
(destellos, aros finos, monedas sin marco, tonos, pinchos del planeta, camara al ritmo y margen de brillo)."""
from shot import *
import e_c, e_g, e_s
C2 = (25355, 300)                                              # hueco de arriba del pilar de 67.2 s: se ve desde lejos y hay sitio por los cuatro lados
def moneda2(L):
    """la segunda moneda estaba en la cueva, que ahora es la cinematica de la carrera: pasa al tunel, en la parte alta de un hueco."""
    vieja = lambda o: o['1'] in ('1049', '1268') and o.get('11') == '1' and abs(f(o, 2) - 37330) < 12 and abs(f(o, 3) - 760) < 12
    n = len(L.objs); L.objs = [o for o in L.objs if not vieja(o)]; assert not [o for o in L.objs if o['1'] == '1329' and 37000 < f(o, 2) < 37700]
    L.objs.append({'1': '1329', '2': num(C2[0]), '3': num(C2[1]), '24': '5', '25': '40', '64': '1', '67': '1', '20': '1'}); return n - len(L.objs) + 1
def bordes(L, k=.5):
    """luces de los lados: eran manchas borrosas de media pantalla sobre los fondos nuevos. Quedan como un reflejo suave."""
    n = 0
    for o in L.objs:
        if o['1'] == '1888' and o.get('24') == '7' and 22 in groups(o) and 438 <= int(f(o, 21)) <= 459: o['41'] = '1'; o['43'] = f'0a1a{num(k)}a0a0'; n += 1
    return n
def sin_borrones(L):
    """fuera los siete difuminados de pantalla completa de la v9 (2914): tapaban los fondos y son lo mas caro para un celular."""
    n = len(L.objs); L.objs = [o for o in L.objs if o['1'] != '2914']; return n - len(L.objs)
def todo(sh):
    L = sh.L; print('difuminados de pantalla fuera', sin_borrones(L))
    e_c.curtain(sh, .06, tq(8) + .6, [(.05, 26, 0, 0, 2), (tq(4), 22, 3.0, 13, 2), (tq(7), 40, .9, 3, 2.4), (tq(7, 12), 54, .40, 2, 2), (tq(8) - .03, -140, .42, 12, 2)])
    print('moneda 2: toques viejos fuera', moneda2(L)); e_g.glob(sh); print('luces de borde a la mitad', bordes(L))
    print('camara', e_s.camera(sh), 'con margen', e_s.headroom(sh, [47, 61, 82, 147, 124, 159, 160, 173, 174, 185]))
