"""cmpq.py a b fps : como cmp.py pero con el nivel partido en 8 tramos, 2 a la vez (4 nucleos)."""
import os,subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
R0=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/gdsim'; A,Bv=map(os.path.abspath,sys.argv[1:3]); FPS=float(sys.argv[3]); W,H=480,216
C=(0,30,56,76,96,112,126,140,153.2) if len(sys.argv)<6 else (float(sys.argv[4]),float(sys.argv[5]))
def seg(a):
    P=[subprocess.Popen(['./gdsim','--level',l,'--t0',str(a[0]),'--t1',str(a[1]),'--fps',str(FPS),'--w',str(W),'--h',str(H)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,cwd=R0) for l in (A,Bv)]; n=W*H*3; R=[]; k=0
    while True:
        q=[p.stdout.read(n) for p in P]
        if len(q[0])<n or len(q[1])<n: break
        x,y=[np.frombuffer(v,np.uint8).reshape(H,W,3).astype(np.int16) for v in q]; d=np.abs(x-y).max(2); b=d[:H//12*12,:W//12*12].reshape(H//12,12,W//12,12).mean((1,3)); i=np.unravel_index(b.argmax(),b.shape); R.append((a[0]+k/FPS,d.mean(),b.max(),i[1]*12+6,i[0]*12+6)); k+=1
    return R
with ThreadPoolExecutor(2) as ex: R=sum(ex.map(seg,list(zip(C,C[1:]))),[])
m=np.array(R); print('cuadros',len(m),'dif media %.3f'%m[:,1].mean(),'cuadros con bloque>12:',int((m[:,2]>12).sum())); run=[]
for r in R+[(1e9,0,0,0,0)]:
    if r[2]>12 and run and r[0]-run[-1][0]<1.5/FPS: run.append(r)
    else:
        if run: p=max(run,key=lambda q:q[1]); print('  %.3f-%.3f n%d peor %.3f media %.2f bloque %.0f en %d,%d'%(run[0][0],run[-1][0],len(run),p[0],p[1],p[2],p[3],p[4]))
        run=[r] if r[2]>12 else []
