"""poda17.py NIVEL t0 t1 METAS SALIDA [fps cada topecuadrito]: que piezas decorativas de un tramo se pueden quitar sin que se note (compara siempre con la imagen original)."""
import sys, subprocess, os
D = os.path.dirname(os.path.abspath(__file__)); NIV, t0, t1, ME, OUT = sys.argv[1:6]; fps, cada, tope, ia, ib = (sys.argv[6:] + ['12', '3', '.035', '0', '999999'][len(sys.argv[6:]):])[:5]; ia, ib = int(ia), int(ib)
DEC = {'211', '693', '3621', '1888', '1886', '1887', '1011', '1012', '3637'}
S = open(NIV).read().split(';'); can = []; SO = os.environ.get('SOLO'); SO = {int(l) for l in open(SO)} if SO else None
for i, l in enumerate(S[1:]):
    if not ia <= i < ib or SO is not None and i not in SO: continue
    q = l.split(','); d = dict(zip(q[::2], q[1::2]))
    if d.get('1') in DEC and d.get('121') == '1' and d.get('135') != '1':
        a = 30 * abs(float(d.get('128', d.get('32', 1)))); b = 30 * abs(float(d.get('129', d.get('32', 1)))); m = min(a, b); sua = d['1'] in ('1888', '1886', '1887', '1012'); tc = .3 if sua and m > 60 else .5 if sua and m > 26 else .12 if m > 22 and not sua else None
        can.append('%d %g' % (i, tc) if tc else str(i))
open(OUT + '.can', 'w').write('\n'.join(map(str, can))); cubo = NIV[:-4] + '.cubo'; py = []
if os.path.exists(cubo): open(OUT + '.py', 'w').write(''.join('%s %s\n' % (l.split()[0], l.split()[2]) for l in open(cubo) if len(l.split()) < 6 or l.split()[5] == '0')); py = ['--py', OUT + '.py']
r = subprocess.run(['./gdsim_visg', '--w', '1008', '--h', '432', '--out', '/dev/null', '--level', NIV, '--quieto', '--t0', t0, '--t1', t1, '--fps', fps, '--cada', cada, '--candidatas', OUT + '.can', '--metas', ME, '--ritmo', os.environ.get('RITMO', '10'), '--tope', tope, '--poda', OUT] + py, cwd=D + '/../../gdsim', stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
print(len(can), 'candidatas'); print(r.stderr[-1500:])
