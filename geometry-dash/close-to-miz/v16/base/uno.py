"""uno.py: al salir del vidrio queda UN cubo (no los dos de antes) y cae donde empieza el espacio: en el centro de la camara, 10 arriba. Quita tambien los ultimos dos pasitos de camara de antes."""
import sys, json; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../../v15', os.path.dirname(os.path.abspath(__file__)) + '/../../v11']
from core import *
B = os.path.dirname(os.path.abspath(__file__)) + '/../base/'; L = Level(B + 'base17.txt'); n0 = len(L.objs); q = []; tr = lambda o: o['1'] in TRIG or o['1'] == '2899'
MAL = {'3437', '3439', '3442', '3443'}; D = 0.; n = 0
for o in L.objs:
    G = set(o.get('57', '').split('.')); t = L.t(f(o, 2))
    if o['1'] == '2903' and t > 106.6: continue                                # degradados de los bloques de los duales viejos
    if '6405' in G or o.get('51') == '6405': continue                       # brillo de orilla de la parte vieja
    if (o.get('51') in MAL and tr(o)) or (not tr(o) and G & MAL): continue
    if o['1'] == '901' and o.get('51') in ('21', '5150') and 106.6 < t < 107.2: continue
    if o['1'] == '901' and o.get('51') == '3436' and o.get('29') == '-134.5': o['29'] = '-12'; n += 1
    if not tr(o) and G & {'3440', '3441'}: o['3'] = num(round(f(o, 3) + 131.5, 3))
    if o['1'] == '901' and o.get('51') == '21' and 83.77 < t < 107.2: D += f(o, 29)
    q.append(o)
assert n == 1; L.objs = q; L.save_txt(B + 'base17u.txt'); J = json.load(open(B + 'base17.json')); J['dcam'] = round(D, 3); json.dump(J, open(B + 'base17u.json', 'w')); print(n0, '->', len(q), 'la camara termina', D, '->', 868.344 + D)
