"""escribe.py nivel.txt salida.gmd : mete el nivel final en un .gmd con la misma envoltura que la version 9 y lo relee para comprobarlo."""
import os; RAIZ = os.environ.get('RAIZ', os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import sys, re, zlib, struct, base64, hashlib, xml.etree.ElementTree as ET
sys.path.insert(0, RAIZ + '/lib')
import gmd
from collections import Counter
V9 = RAIZ + '/entrada/Close_to_Miz_version_9.gmd'
NAME = 'Close to Miz'
DESC = 'De una ciudad al espacio al ritmo de Close to Me (my!lane): aeropuerto, bosque, fiesta, carrera y arte nuevo en cada golpe. 3 monedas. Cancion 80273 desde el segundo 0 (Jukebox).'
def pack(s):
    d = s.encode('ascii'); c = zlib.compressobj(9, zlib.DEFLATED, -15)
    return base64.urlsafe_b64encode(b'\x1f\x8b\x08\0\0\0\0\0\0\x0b' + c.compress(d) + c.flush() + struct.pack('<II', zlib.crc32(d), len(d))).decode()
def celdas(lvl, tope=3000):
    """al terminar de cargar, el juego cuenta los objetos de cada cuadro de 100x100 y con mas de 4000 en uno saca del nivel (solo al jugar, no en el editor)."""
    C = Counter()
    for o in lvl.strip(';').split(';')[1:]: v = o.split(','); d = dict(zip(v[::2], v[1::2])); C[int(max(0, float(d['2'])) // 100), int(max(0, float(d['3'])) // 100)] += 1
    (a, b), n = C.most_common(1)[0]; print('cuadro mas lleno: x', a * 100, 'y', b * 100, 'con', n, 'objetos'); assert n <= tope, 'demasiados objetos juntos: el juego sacaria del nivel'
def main(src, out):
    lvl = open(src).read().strip(); raw = gmd.read_gmd(V9); old = gmd.load(V9)[2]
    lvl = lvl.rstrip(';') + ';' if old.endswith(';') else lvl.rstrip(';')
    assert len(DESC) <= 180 and DESC.isascii()
    celdas(lvl)
    k4, k3 = pack(lvl), base64.urlsafe_b64encode(DESC.encode()).decode()
    def put(s, k, v):
        r, n = re.subn(r'(<k>%s</k><s>)[^<]*(</s>)' % k, lambda m: m.group(1) + v + m.group(2), s); assert n == 1, k; return r
    new = put(put(put(raw, 'k4', k4), 'k3', k3), 'k2', NAME); poco = sum(',103,1,' in ',' + o + ',' for o in lvl.split(';')[1:])
    if poco: assert new.count('</dict></plist>') == 1 and '<k>k72</k>' not in new; new = new.replace('</dict></plist>', '<k>k72</k><t /></dict></plist>')      # el nivel trae piezas de alto detalle: el juego lo anuncia y deja apagarlas
    open(out, 'w', newline='').write(new); print('piezas que se quitan con el modo de poco detalle:', poco)
    # --- relectura, como si fuera el juego
    back = open(out, 'rb').read().decode('utf-8'); d = ET.fromstring(back)[0]; q = list(d); kv = {q[i].text: q[i + 1].text for i in range(0, len(q), 2)}
    s = gmd.decode_level(kv['k4']); h, o = gmd.parse_objs(s); h0, o0 = gmd.parse_objs(open(src).read())
    assert s == lvl and h == h0 and o == o0, 'no coincide'
    kv9 = {a.text: b.text for a, b in zip(*[iter(list(ET.fromstring(raw)[0]))] * 2)}
    print('nombre', repr(kv['k2']), '| cancion', kv['k45'], '| objetos', len(o), '| MB', round(len(back) / 1e6, 2), '| texto', base64.urlsafe_b64decode(kv['k3']).decode(), len(DESC))
    print('claves iguales a la v9:', [k for k in kv if k != 'k72'] == list(kv9), '| modo de poco detalle anunciado:', 'k72' in kv, {k: (kv9[k], kv[k]) for k in kv if k not in ('k4', 'k3', 'k72') and kv[k] != kv9[k]}, '| prefijo', kv['k4'][:16], kv9['k4'][:16], '| final v9', repr(old[-1]), 'nuevo', repr(s[-1]))
    print('sha256', hashlib.sha256(back.encode()).hexdigest()[:16])
main(*sys.argv[1:3])
