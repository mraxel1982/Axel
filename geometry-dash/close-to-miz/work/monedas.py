"""monedas.py nivel.txt : con la fisica de la nave/swing, cuanto margen queda en el camino normal y cogiendo cada moneda (tramos completos)."""
import os; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, runpy
sys.path.insert(0,RAIZ + '/lib')
import gmd
from concurrent.futures import ProcessPoolExecutor
B=RAIZ + '/work/reach.py'
LV=sys.argv[1]
def load():
    g=runpy.run_path(B); hd,ob=gmd.parse_objs(open(LV).read()); g['solve'].__globals__['ob']=ob; return g['solve'],ob
SEC=[('moneda 1, nave',('ship',10720,13570,300,120,450,387.42),(285,40),None,(11700,12700)),
     ('moneda 2, swing',('swing',34400,37660,850,600,1050,251.16),(870,40),(850,80),(37000,37600)),
     ('moneda 3, nave',('ship',45330,46495,640,500,900,311.58),(645,40),(660,60),(46300,46500))]
def one(a):
    i,m=a; solve,ob=load(); n,s,goal,st,(xa,xb)=SEC[i]
    c=[(float(o['2']),float(o['3'])) for o in ob if o['1']=='1329' and xa<float(o['2'])<xb]; assert len(c)==1,(n,c)
    return i,m,c[0],solve(*s,c[0],goal,m,start=st)
if __name__=='__main__':
    M=(0,6,12,18,21,24,27,30); J=[(i,m) for i in range(3) for m in M]; R={}
    with ProcessPoolExecutor(4) as ex:
        for i,m,c,(p,q) in ex.map(one,J): R.setdefault((i,c),[]).append((m,p,q))
    for (i,c),r in sorted(R.items()): print(SEC[i][0],'en',c,'| margen camino normal',max([m for m,p,q in r if p],default=None),'| margen con la moneda',max([m for m,p,q in r if q],default=None))
