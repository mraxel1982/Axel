"""aros.py nivel : aros hechos con cuartos (1835/1836/1837): cuanto se montan o se separan sus piezas."""
import sys,math
from collections import defaultdict,Counter
s=open(sys.argv[1]).read().strip().strip(';').split(';')
O=[]
for q in s[1:]:
    a=q.split(','); O.append(dict(zip(a[::2],a[1::2])))
f=lambda o,k,d=0.0: float(o.get(k,d))
Q=[o for o in O if o['1'] in ('1835','1836','1837')]
print('cuartos',len(Q),Counter(o['1'] for o in Q))
def corner(o):
    sx,sy=f(o,'128',1),f(o,'129',1)
    if '32' in o and '128' not in o: sx=sy=f(o,'32',1)
    if o.get('4')=='1': sx=-sx
    if o.get('5')=='1': sy=-sy
    if '131' in o: rx,ry=math.radians(f(o,'131')),math.radians(f(o,'132'))
    else: rx=ry=math.radians(f(o,'6'))
    h=15 if o['1']!='1836' else 7.5; u,v=h*sx,-h*sy                        # esquina inferior derecha = centro del aro
    x=u*math.cos(ry)+v*math.sin(rx); y=-u*math.sin(ry)+v*math.cos(rx)
    return f(o,'2')+x,f(o,'3')+y,abs(sx)*30,abs(sy)*30
R=defaultdict(list)
for o in Q:
    x,y,a,b=corner(o); r=max(a,b)
    R[(o['1'],o.get('57',''),o.get('21'),round(x/6),round(y/6),round(r))].append((o,x,y,a,b))
n=Counter(); big=[]
for k,v in R.items():
    n[len(v)]+=1
    if len(v)>=2:
        dx=max(p[1] for p in v)-min(p[1] for p in v); dy=max(p[2] for p in v)-min(p[2] for p in v); big.append((round(max(dx,dy),2),k[0],round(v[0][3],1),round(v[0][4],1),len(v),k[2],k[1],round(v[0][1]),round(v[0][2])))
print('piezas por aro',sorted(n.items())); C=Counter(b[0] for b in big); print('desajuste (unidades): aros',sorted(C.items())[:40])
big.sort(reverse=True)
for b in big[:14]: print(b)
