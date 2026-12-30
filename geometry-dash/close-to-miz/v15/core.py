"""Nucleo del generador v10: carga la v9, tiempo musical, colores, creacion de objetos, limpieza y salida."""
import sys, os, math, colorsys
HERE = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(HERE)
sys.path.insert(0, RAIZ + '/lib')          # malla/, placas/ y arte/ los prepara build.sh
import gmd
BASE, CAM = RAIZ + '/v10/datos/v9.txt', RAIZ + '/v10/datos/cam.txt'          # los crea ../v10/prepara.sh
SPD = {200: 251.16008, 201: 311.58, 202: 387.42014, 203: 468.0, 1334: 576.0002}
BEAT = 60 / 126; BAR = 4 * BEAT
RES = [.0132, .0384, .0430, .0092, -.0159, .0703, .0333, .0803, .0933, .0420]   # residuo de la rejilla musical por tramo de velocidad
TRIG = {'899', '901', '1346', '2067', '1347', '1007', '1049', '1006', '1268', '1913', '1914', '1916', '2015', '1520', '2903', '2899', '1616', '1811', '1815', '1912', '2062', '3600', '1934', '3602', '22', '24', '23', '1935', '3662', '2066', '1814', '3006', '3007', '3008', '3009', '3010', '3016'} | {str(i) for i in range(2904, 2925)}
def f(o, k, d=0.0):
    try: return float(o.get(str(k), d))
    except ValueError: return d
_PINCEL = set('put _c quad tri poly poly_ rect box disc line path glow lin junta aff beam sub build s7 build hace'.split())
def groups(o): return [int(g) for g in o.get('57', '').split('.') if g]
def num(v):
    if isinstance(v, str): return v
    if isinstance(v, bool): return '1' if v else '0'
    if isinstance(v, int): return str(v)
    s = f"{v:.3f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s
def hsv2rgb(h, s, v): return colorsys.hsv_to_rgb((h % 360) / 360, min(1, max(0, s)), min(1, max(0, v)))
def rgb2hsv(c):
    h, s, v = colorsys.rgb_to_hsv(*[min(1, max(0, x)) for x in c]); return h * 360, s, v
def hsv_from_red(c):
    """HSV relativo a (255,0,0) que da el color c (0..1), escrito como lo escribe el juego: tono entero, 2 decimales."""
    h, s, v = rgb2hsv(c); h = (h + 180) % 360 - 180
    return f"{int(round(h))}a{num(round(s, 2))}a{num(round(v, 2))}a0a0"
def luma(c): return .299 * c[0] + .587 * c[1] + .114 * c[2]
def mix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
class Level:
    def __init__(s, path=BASE):
        s.fix = path == BASE
        head, s.objs = gmd.parse_objs(open(path).read()); h = head.split(',')
        s.hd = [(h[i], h[i + 1]) for i in range(0, len(h) - 1, 2)]; s.hdr = dict(s.hd); s.chan = {}; s.chorder = []
        for c in s.hdr['kS38'].split('|'):
            if c: q = c.split('_'); d = dict(zip(q[::2], q[1::2])); s.chan[int(d['6'])] = d; s.chorder.append(int(d['6']))
        pts = [(4789.97, 387.42014), (22494.93, 468.0), (29617.22, 311.58), (34365.68, 251.16008), (38212.09, 468.0), (45324.78, 311.58), (46524.18, 468.0), (50089.36, 576.0002), (52266.08, 311.58)]; s.seg = [(0.0, 0.0, 311.58)]      # rejilla musical: portales de la v9
        for x, v in pts: x0, t0, vv = s.seg[-1]; s.seg.append((x, t0 + (x - x0) / vv, v))
        s.new = []; s._ch = 470; s._gr = 6700; s.names = {}; s.retime()
        C = []
        for l in open(CAM) if os.path.exists(CAM) else ():
            p = l.split(); C.append((float(p[0]), float(p[2]), float(p[4]), float(p[6]), float(p[8]), float(p[10])))
        s.C = C
    def retime(s):
        """los portales de velocidad (invisibles) se corren unas unidades para que todo el nivel caiga justo en el golpe: en la v9 el
        ritmo se iba adelantando (17 ms desde el tunel, 37 ms al final). Se cuenta la caja real de cada portal y la del jugador."""
        W = {200: 35, 201: 33, 202: 51, 203: 65, 1334: 69}; s.moved = []; last = 0.0
        P = sorted((o for o in s.objs if o['1'].isdigit() and int(o['1']) in SPD), key=lambda o: f(o, 2))
        for i, o in enumerate(P):
            v1, v2 = s.seg[i][2], s.seg[i + 1][2]; k = 1 / v2 - 1 / v1; want = .0130 - RES[i + 1]; dx = 15 + W[int(o['1'])] / 2 - (want - last) / k; last = want
            if s.fix: o['2'] = num(f(o, 2) + dx)
            s.moved.append((int(o['1']), round(dx, 1)))
    def x(s, t):
        for i in range(len(s.seg) - 1, -1, -1):
            x0, t0, v = s.seg[i]; xx = x0 + (t + RES[i] - t0) * v
            if xx >= x0 - 1e-6 or i == 0: return xx
    def t(s, x):
        for i in range(len(s.seg) - 1, -1, -1):
            x0, t0, v = s.seg[i]
            if x >= x0 or i == 0: return t0 + (x - x0) / v - RES[i]
    def xb(s, b): return s.x(b * BEAT)
    def cam(s, t):
        """(px, cx, cy, zoom, rot) de la camara real en t."""
        t += .0135; i = max(0, min(len(s.C) - 2, int(t * 60))); a, b = s.C[i], s.C[i + 1]; k = min(1, max(0, (t - a[0]) / (b[0] - a[0]))); return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    def channel(s, rgb=(1, 0, 0), blend=False, op=1.0, name=None):
        c = s._ch; s._ch += 1; assert c < 1000; r, g, b = [int(round(max(0, min(1, v)) * 255)) for v in rgb]
        d = {'1': str(r), '2': str(g), '3': str(b), '11': '255', '12': '255', '13': '255', '4': '-1', '6': str(c)}
        if blend: d['5'] = '1'
        d.update({'7': num(op), '15': '1', '18': '0', '8': '1'}); s.chan[c] = d; s.chorder.append(c)
        if name: s.names[name] = c
        return c
    def copia(s, src):
        """canal normal que copia a otro. Los canales del jugador (1005 y 1006) el juego los dibuja siempre como luz, por debajo de las piezas normales: nunca se ponen directo en un objeto."""
        q = s.__dict__.setdefault('_cop', {})
        if src not in q: c = q[src] = s.channel((1, 1, 1)); s.chan[c]['9'] = str(src)
        return q[src]
    def group(s, name=None):
        g = s._gr; s._gr += 1
        if g > 9999:                                             # se acabaron los numeros altos: se usan los que la v9 dejo libres
            if '_lib' not in s.__dict__: us = {int(float(v)) for o in s.objs + s.new for k, v in o.items() if k in ('51', '71', '395', '100', '401', '402') and v.replace('.', '', 1).isdigit()} | {q for o in s.objs + s.new for q in groups(o)}; s._lib = [q for q in range(6699, 60, -1) if q not in us]
            if s._lib: g = s._lib.pop()
            else: g = s._alto = s.__dict__.get('_alto', 10000) + 1                      # tampoco quedan: numero de paso, que compacta() cambia al final por uno que nadie use
        if s.__dict__.get('apunta') is not None: fr = sys._getframe(1); q = []; [(q.append(fr.f_code.co_name), fr := fr.f_back) for _ in range(5) if fr]; s.apunta[g] = '<'.join(x for x in q if x not in ('<listcomp>', '<module>', 'build', 's7'))      # quien pidio cada grupo (solo para medir)
        if name: s.names[name] = g
        return g
    def firma(s, o):
        """para medir (gen11 con AUTOR=archivo): apunta que funciones hicieron cada pieza."""
        if s.__dict__.get('autor') is None: return
        fr = sys._getframe(2); q = []
        while fr and len(q) < 24:
            n = fr.f_code.co_name
            if n[0] != '<' and n not in _PINCEL and (not q or q[-1] != n): q.append(n)
            if n == 'previa': break                                  # la calle: aunque la cadena sea larga, se sabe de que lugar es
            fr = fr.f_back
        s.autor[id(o)] = (o, '<'.join(q[:4] + q[-2:] if len(q) > 6 and q[-1] == 'previa' else q[:6]))
    def strip(s, gs, keep=lambda o: False):
        """quita los dibujos (no triggers) de los grupos dados."""
        gs = set(gs); n = len(s.objs); s.objs = [o for o in s.objs if o['1'] in TRIG or keep(o) or not gs.intersection(groups(o))]; return n - len(s.objs)
    def prune(s):
        """quita triggers que ya no mueven nada: su grupo o canal no tiene objetos, o nadie los activa."""
        tot = 0
        while True:
            al = s.objs + s.new; G = set(); used = set()
            for o in al:
                if o['1'] in TRIG and o.get('62') != '1' : pass
                G.update(groups(o))
                for k in ('21', '22'):
                    if k in o and o['1'] not in TRIG: used.add(int(f(o, k)))
            refs = set()
            for d in s.chan.values():
                if '9' in d: used.add(int(d['9']))
            called = {int(f(o, 51)) for o in al if o['1'] in ('1268', '1049', '1811', '1815', '1616', '1912')}
            def bad(o):
                i = o['1']
                if i not in TRIG: return False
                if i in ('901', '1346', '2067', '1347', '1007', '1049', '1268') and int(f(o, 51)) not in G: return True
                if i == '1347' and int(f(o, 71)) not in G: return True
                if i == '899' and int(f(o, 23)) not in used and int(f(o, 23)) < 1000: return True
                if i == '1006' and ((int(f(o, 51)) not in G) if o.get('52') == '1' else (int(f(o, 51)) not in used)): return True
                if o.get('62') == '1' and not called.intersection(groups(o)): return True
                return False
            a = [o for o in s.objs if not bad(o)]; b = [o for o in s.new if not bad(o)]; d = len(s.objs) + len(s.new) - len(a) - len(b); s.objs, s.new = a, b; tot += d
            if not d: return tot
    def compacta(s):
        """al final, ya con todo hecho: los adornos sueltan los grupos que ningun trigger nombra (casi todos vienen de la v9) y esos numeros pasan a los grupos que se salieron de 9999."""
        n = s.__dict__.get('_alto', 10000) - 10000
        if n <= 0: return 0
        al = s.objs + s.new; ref, fijo, toca = set(range(61)), set(), {}
        for o in al:
            tr = o['1'] in TRIG or '51' in o or '71' in o
            if tr: ref.update(int(float(v)) for k, v in o.items() if k not in ('2', '3', '57') and isinstance(v, str) and v.replace('.', '', 1).replace('-', '', 1).isdigit())
            if tr or o.get('121') != '1': fijo.update(groups(o))
            else:
                for g in groups(o): toca.setdefault(g, []).append(o)
        for v in s.names.values(): isinstance(v, int) and ref.add(v)
        suelta = [g for g in toca if g not in ref and g not in fijo and g < 10000]
        for g in suelta:
            for o in toca[g]:
                q = [x for x in groups(o) if x != g]
                if q: o['57'] = '.'.join(map(str, q))
                else: o.pop('57', None)
        usa = {g for o in al for g in groups(o)} | ref; lib = [g for g in range(61, 10000) if g not in usa]; altos = sorted({g for g in usa if 10000 < g <= 10000 + n}); assert len(altos) <= len(lib), ('faltan grupos', len(altos), len(lib)); M = dict(zip(altos, lib))
        for o in al:
            if '57' in o: o['57'] = '.'.join(str(M.get(g, g)) for g in groups(o))
            for k in ('51', '71', '_m'):
                if k in o and str(o[k]).isdigit() and int(o[k]) in M: o[k] = type(o[k])(M[int(o[k])])
        if s.__dict__.get('apunta'): s.apunta = {M.get(g, g): v for g, v in s.apunta.items()}
        print('grupos de mas', len(altos), '| sueltos', len(suelta), '| quedan', len(lib) - len(altos)); return n
    def header(s):
        ks = '|'.join('_'.join(f"{k}_{v}" for k, v in s.chan[c].items()) for c in s.chorder) + '|'; out = []
        for k, v in s.hd: out += [k, ks if k == 'kS38' else s.hdr[k]]
        return ','.join(out)
    def text(s):
        # claves de color (155/156): que las ponga el juego. Escritas a mano hacen que piezas sin nada que ver compartan color y opacidad (la pantalla blanca de la v11)
        for o in s.objs + s.new: o.pop('155', None); o.pop('156', None)
        return s.header() + ';' + ';'.join(','.join(f"{k},{v}" for k, v in o.items()) for o in s.objs + s.new) + ';'
    def save_txt(s, path): open(path, 'w').write(s.text())
