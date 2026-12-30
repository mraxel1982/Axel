"""cmp.py a.txt b.txt [fps] : diferencia de imagen entre dos niveles, por bloques, en todo el nivel."""
import os; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
A,Bv=sys.argv[1:3]; FPS=float(sys.argv[3]) if len(sys.argv)>3 else 8; W,H=640,288
CUT=(0,30,56,78,96,112,126,140,153.2)
def seg(a):
    P=[subprocess.Popen(['./gdsim','--level',l,'--t0',str(a[0]),'--t1',str(a[1]),'--fps',str(FPS),'--w',str(W),'--h',str(H)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,cwd=RAIZ + '/gdsim') for l in (A,Bv)]
    n=W*H*3; R=[]; k=0
    while True:
        q=[p.stdout.read(n) for p in P]
        if len(q[0])<n or len(q[1])<n: break
        x,y=[np.frombuffer(v,np.uint8).reshape(H,W,3).astype(np.int16) for v in q]; d=np.abs(x-y).max(2)
        b=d[:H//16*16,:W//16*16].reshape(H//16,16,W//16,16).mean((1,3)); i=np.unravel_index(b.argmax(),b.shape)
        R.append((a[0]+k/FPS,d.mean(),b.max(),i[1]*16+8,i[0]*16+8)); k+=1
    return R
with ThreadPoolExecutor(3) as ex: R=sum(ex.map(seg,list(zip(CUT,CUT[1:]))),[])
m=np.array(R); print('cuadros',len(m),'dif media',m[:,1].mean().round(3),'peor cuadro',m[:,1].max().round(2),'peor bloque',m[:,2].max().round(1),'bloques>12:',int((m[:,2]>12).sum()))
Z={}
for r in R:
    if r[2]>9: Z.setdefault(int(r[0]//2),[]).append(r)
for z,v in Z.items():
    r=max(v,key=lambda q:q[2]); print(f"   zona {z*2}-{z*2+2}s n{len(v)} peor t {r[0]:.3f} media {r[1]:.2f} bloque {r[2]:.0f} px {r[3]},{r[4]}")
for r in sorted(R,key=lambda q:-q[2])[:3]: print(f"t {r[0]:7.3f} media {r[1]:5.2f} bloque {r[2]:5.1f} en px {r[3]:.0f},{r[4]:.0f}")
