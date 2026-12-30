"""Transiciones: antes de cada golpe el FONDO se apaga (lo jugable sigue visible) y el golpe abre con un destello azul corto."""
from prim import *
RAMPS = [(30, 32, .90), (63, 64, .80), (94, 96, .90), (126, 128, .90), (157.5, 160, .96), (190.6, 192, .92), (221.5, 224, .97), (239, 240, .70), (253.5, 256, .94), (262.5, 264, .95), (267.4, 268, .85), (271.4, 272, .85), (275.4, 276, .85), (285.5, 288, .96)]
# luces (canales aditivos) que se apagan ANTES que el fondo: asi se van de blanco a azul y a negro, sin quedarse grises. (lista, volver a encender en el golpe?)
LIGHTS = [('s1_moon 29 s1_haze 31 s1_beam 35', 0), ('s2_sky s2_beam', 1), ('s3_sky s3_b0 s3_b1 83 81 s3_las', 1), ('s4_ray s4_sky s4_ar0 s4_ar1 s4_ar2 s4_ar3 s4_ball s4_co3 103', 1),
          ('s5_ray s5_core 114 117', 1), ('s6_atm s6_au0 s6_au1 s6_neb', 0), ('s7_ray s7_sun s7_neb s7_fog s7_glint', 1), ('s8_ray s8_halo s8_ring s8_fray s8_love', 2),
          ('s8_ray s8_core s8_halo s8_scan s8_cell', 0), ('s10_sky s10_ray s10_rim s10_lamp s10_rim2 s10_lan', 0), ('s2_sky', 0), ('s3_las s3_sky s3_b0 s3_b1', 0), ('s4_ray s4_sky s4_ar0 s4_ar1 s4_ar2 s4_ar3 s4_ball', 0), ('s5_ray s5_core 249', 0)]
def patch(L):
    out = []
    for o in L.objs:
        if o['1'] == '899' and int(f(o, 23)) == 21:
            op, d = f(o, 35), f(o, 10)
            if op > 0 and d > .1: continue                      # subidas largas: fuera
            if op >= .7: o['35'] = '0.76'; o['7'], o['8'], o['9'] = '130', '190', '255'
            elif op > 0: o['35'] = num(op * .85); o['7'], o['8'], o['9'] = '70', '140', '255'
            else: o['10'] = num(min(d, .40)); o['7'], o['8'], o['9'] = '10', '50', '220'
        out.append(o)
    L.objs = out
    for o in L.objs:                                             # brillo del tunel del recuerdo 5: la v8 lo reenciende en cada golpe
        if o['1'] == '899' and o['23'] == '251':
            b = L.t(f(o, 2)) / BEAT
            if b > 284.9: o['35'] = '0.1'
            if 284.9 < b < 285.5: o['10'] = '0.36'
def build(L, T):
    bo = L.channel((0, .008, .040), False, 0, 'apagon')
    L.new.append({'1': '211', '2': '77', '3': '60', '128': '64', '129': '36', '21': str(bo), '24': '-3', '25': '99', '57': '22', '64': '1', '67': '1', '96': '1', '121': '1', '116': '1', '20': '2'})
    for a, b, k in RAMPS:
        T.color(a * BEAT, bo, (0, .008, .040), (b - a) * BEAT * .92, op=k); T.color(b * BEAT, bo, (0, .008, .040), 0, op=0)
    for (a, b, k), (names, back) in zip(RAMPS, LIGHTS):
        for n in names.split():
            c = int(n) if n.isdigit() else L.names[n]; q = L.chan[c]; rgb = [int(q[i]) / 255 for i in '123']; op = float(q.get('7', 1))
            lead = .55 if 's5_core' in names else 0              # el centro del tunel es blanco puro: tiene que irse antes o queda como un disco gris
            T.color((a - lead) * BEAT, c, rgb, (b - a) * BEAT * (.30 if 's7_ray' in names else .36 if lead else .62), op=round(op * (.30 if back == 2 else .12), 3), blend=True)
            if back: T.color((b + (0 if back == 2 else .12)) * BEAT, c, rgb, 0, op=op, blend=True)
