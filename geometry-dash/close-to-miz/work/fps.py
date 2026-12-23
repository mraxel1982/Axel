"""fps.py nivel [paso] [t0 t1] : FPS que se esperan en el juego, con un modelo aproximado (cuesta lo que se ve, las capas encimadas y lo que se escala o gira)"""
import subprocess,re,sys,os
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/gdsim'
from concurrent.futures import ThreadPoolExecutor
LV=os.path.abspath(sys.argv[1]); st=float(sys.argv[2]) if len(sys.argv)>2 else .5; a=float(sys.argv[3]) if len(sys.argv)>3 else 0; b=float(sys.argv[4]) if len(sys.argv)>4 else 152.2
T=[round(a+.25+i*st,3) for i in range(int((b-a-.25)/st)+1)]
def run(k):
    ts=T[k::1][:0] or T[len(T)*k//4:len(T)*(k+1)//4]
    if not ts: return []
    q=[]
    for t in ts: q+=[max(.01,t-.05),t]
    e=subprocess.run(['./gdsim_perf','--level',LV,'--times',','.join('%.3f'%t for t in q),'--w','400','--h','180','--stats','--noshader'],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,cwd=G).stderr
    R=[list(map(float,re.findall(r'(-?[\d.]+)',l))) for l in e.splitlines() if l.startswith('T ')]
    return R[1::2]
def ms(r): return 2.49+3.16*r[1]/1000+.2*r[3]+.03*r[7]/1000+4.81*r[8]/1000+.6*r[7]/1000
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex: R=[x for v in ex.map(run,range(4)) for x in v]
    out=[(r[0],1000/max(7.9,ms(r)),r) for r in R]
    for i in range(0,len(out),4*max(1,int(.5/st+.5)) if len(sys.argv)<4 else 1):
        t,fp,r=min(out[i:i+4*max(1,int(.5/st+.5))],key=lambda q:q[1]) if len(sys.argv)<4 else out[i]; print(f'{t:6.1f}s {fp:4.0f} fps  objs {r[1]:5.0f} capas {r[3]:4.1f} escalando {r[8]:5.0f} girando {r[7]:5.0f}')
    print('peor',min(out,key=lambda q:q[1])[:2],'medio %.0f'%(sum(q[1] for q in out)/len(out)))
