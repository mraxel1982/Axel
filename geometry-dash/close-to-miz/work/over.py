"""over.py nivel t1,t2..: que objetos gastan mas pantalla (sobredibujo) en cada instante."""
import os; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import subprocess,sys,re,os
from collections import defaultdict
sys.path.insert(0,RAIZ + '/lib'); sys.path.insert(0,RAIZ + '/v9')
W,H=640,360; lvl=sys.argv[1]; T=sys.argv[2]
D=RAIZ + '/work/ov'
subprocess.run(['./gdsim','--level',lvl,'--times',T,'--w',str(W),'--h',str(H),'--noshader','--dump',D],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
NM={}
try:
    import gen; L=gen.build(); NM={v:k for k,v in L.names.items()}
except Exception as e: print('sin nombres',e)
for k,t in enumerate(T.split(',')):
    A=defaultdict(float); N=defaultdict(int); tot=0
    for l in open(f'{D}_{k}.txt'):
        m=re.match(r'(\d+) (\d+) zl(-?\d+) zo(-?\d+) c(\d+) a([\d.]+) \(([-\d.]+),([-\d.]+)\) sc\(([-\d.]+),([-\d.]+)\) px\[([-\d]+) ([-\d]+) ([-\d]+) ([-\d]+)\] rgb\(([\d.]+) ([\d.]+) ([\d.]+)\) add(\d) g(.*)',l)
        if not m: continue
        q=m.groups(); x0,y0,x1,y1=[float(v) for v in q[10:14]]; w=max(0,min(W,x1)-max(0,x0)); h=max(0,min(H,y1)-max(0,y0)); bb=max(1,(x1-x0)*(y1-y0))
        z=0.9*W/568  # px por unidad aprox
        full=abs(float(q[8])*float(q[9]))*(900 if q[1] not in('1888',) else 3600)*z*z; a=w*h*min(1,full/bb)/(W*H); tot+=a
        c=int(q[4]); key=(NM.get(c,c),q[1],q[2],q[17]); A[key]+=a; N[key]+=1
    print('t',t,'total %.1f'%tot); print('   '+'  '.join(f'{a}:{A[a]:.1f}({N[a]})' for a in sorted(A,key=lambda q:-A[q])[:16]))
