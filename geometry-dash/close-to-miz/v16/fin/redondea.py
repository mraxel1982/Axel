"""redondea.py NIVEL SALIDA : los adornos con los decimales justos (posicion 0.1, angulo segun lo larga que es la pieza, color 0.01): se ve igual y el archivo pesa menos. Triggers, bloques y todo lo que se toca quedan como estan."""
import sys
DEC = {'211', '693', '3621', '1888', '1886', '1887', '1011', '1012', '3637', '1764', '1835', '1836'}
SUA = {'1888', '1886', '1887', '1012'}
def r(v, n): s = '%.*f' % (n, float(v)); s = s.rstrip('0').rstrip('.') if '.' in s else s; return '0' if s in ('-0', '') else s
def paso(v, p): return r(round(float(v) / p) * p, 2)
CRECE = set()          # grupos que un trigger de escala agranda: ahi un error chico tambien crece
def pieza(l):
    q = l.split(','); d = dict(zip(q[::2], q[1::2]))
    if d.get('1') not in DEC or d.get('121') != '1': return l
    m = max(abs(float(d.get('128', 1))), abs(float(d.get('129', 1))))
    fino = not CRECE.isdisjoint(d.get('57', '').split('.'))
    n = 30 * min(abs(float(d.get('128', 1))), abs(float(d.get('129', 1)))); pd = .01 if fino else .1 if n > 2.4 or d['1'] in SUA else .05       # medio paso son 0.05 unidades: 0.17 puntos en una pantalla de 1080
    for k in ('2', '3'): d[k] = paso(d[k], pd)
    a = 13.7 / max(1, 30 * m); a = 1 if a >= 1 else .5 if a >= .5 else .2 if a >= .2 else .1 if m < 5 else .05; a = min(a, .1) if fino else a     # el angulo, tan fino como para que la punta de la pieza no se corra mas que eso
    for k in ('6', '131', '132'):
        if k in d: d[k] = paso(d[k], a)
    for k in ('128', '129'):
        if k in d: d[k] = r(d[k], 2 if abs(float(d[k])) >= .3 or d['1'] in SUA and abs(float(d[k])) >= .12 else 3)
    if '43' in d: a = d['43'].split('a'); a[1:3] = [r(x, 2) for x in a[1:3]]; d['43'] = 'a'.join(a)
    return ','.join(w for p in d.items() for w in p)
if __name__ == '__main__':
    S = open(sys.argv[1]).read().split(';'); CRECE |= {l.split(',51,')[1].split(',')[0] for l in S[1:] if l.startswith('1,2067,') and ',51,' in l}; T = ';'.join([S[0]] + [pieza(l) if l else l for l in S[1:]]); open(sys.argv[2], 'w').write(T); print('texto %.1f -> %.1f MB' % (len(';'.join(S)) / 1e6, len(T) / 1e6))
