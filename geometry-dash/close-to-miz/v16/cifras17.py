"""cifras17.py NIVEL_FINAL : busca los numeros verdaderos que salen en las esquinas (objetos, triggers, grupos, colores): escribir otro numero cambia cuantas piezas se usan, asi que se repite hasta que lo escrito y lo real coinciden."""
import sys, json, io, contextlib, os
import nivel17
HERE = os.path.dirname(os.path.abspath(__file__))
def cuenta(D):
    json.dump(D, open(HERE + '/datos.json', 'w')); f = os.path.dirname(os.path.abspath(__file__)) + '/sal/cif%d.txt' % os.getpid()
    with contextlib.redirect_stdout(io.StringIO()): nivel17.arma(f, ['manos'])
    n = open(f).read().count(',20,5,'); os.remove(f); return n
if __name__ == '__main__':
    S = [l for l in open(sys.argv[1]).read().split(';')[1:] if l]; g = set(); c = set(); tr = 0; n5 = 0
    TR = set('29 30 32 33 899 901 1006 1007 1049 1268 1346 1347 1520 1595 1611 1616 1811 1814 1815 1817 1818 1819 1912 1913 1914 1915 1916 1917 1932 1934 1935 2015 2016 2062 2066 2067 2068 2899 2900 2901 2903 3600 3662'.split()) | {str(i) for i in range(2904, 2926)}
    for l in S:
        q = l.split(','); d = dict(zip(q[::2], q[1::2])); g |= set(d.get('57', '').split('.')) - {''}; tr += d['1'] in TR; n5 += d.get('20') == '5'
        if '43' in d: c.add((d.get('21'), d['43']))
    base = len(S) - n5; D = dict(objetos=len(S), triggers=tr, grupos=len(g), escenas=31, colores=len(c), segundos=156); V = {}
    for k in range(9):
        n = base + cuenta(D); print(D, '->', n)
        if n == D['objetos']: print('COINCIDE'); break
        if D['objetos'] in V: D['objetos'] = max(V); D['marcas'] = max(V) - V[max(V)]      # da vueltas: se queda con el mayor y completa con guiones
        else: V[D['objetos']] = n; D['objetos'] = n
