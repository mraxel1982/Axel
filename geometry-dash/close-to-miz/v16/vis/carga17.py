"""carga17.py NIVEL[,NIVEL2] [partes] : cuanto trabaja el juego en cada parte (piezas activas, relleno, ms por cuadro; estimado)."""
import os
import subprocess, sys, json
from concurrent.futures import ThreadPoolExecutor
S=os.path.dirname(os.path.abspath(__file__)) + '/../'; NN=sys.argv[1].split(','); Q=sys.argv[2].split(',') if len(sys.argv)>2 else None
W=[('inicio',.1,15),('cloaca',15,20.4),('vecindad',20.4,30.4),('aeropuerto',30.5,38),('avion',38.1,45.7),('paracaidas',45.8,53.2),('bosque',53.4,60.9),('casas',61,64.8),('fiesta',64.9,76.1),('autobus',76.2,83.8),('calle',83.9,91.4),('cinematica',91.44,106.14),('vidrio',106.14,107.4),('espacio',107.4,112.4),('campo',112.4,121.9),('pums',122,137.1),('final',137.2,147.6),('manos',147.6,156)]
def f(a):
    n,(k,t0,t1)=a; w=max(.42,round((t1-t0)/12,2)); r=subprocess.run([S+'vis/tabla.sh',n,str(t0),str(t1),str(w)],capture_output=True,text=True).stdout.split('\n'); return n,k,[list(map(float,l.split())) for l in r[1:] if l and l[0]!='u' and l.split()[0][0].isdigit()]
J=[(n,w) for w in W for n in NN if not Q or w[0] in Q]
with ThreadPoolExecutor(3) as ex: R=list(ex.map(f,J))
print('%-11s %-10s %7s %6s %6s %8s %8s %6s %6s'%('parte','version','activas','relleno','reord','trabajo','peor','ms','peor'))
for n,k,r in R:
    if not r: print(k,'sin datos'); continue
    m=lambda i: sum(x[i] for x in r)/len(r); M=lambda i: max(x[i] for x in r); print('%-11s %-10s %7d %6.1f %6d %8d %8d %6.1f %6.1f'%(k,n.split('/')[-1][:-4],m(2),m(10),m(11),m(13),M(13),m(12),M(12)))
