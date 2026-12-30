"""beatsync.py nivel : energia de cambio de imagen por fase del compas (60 fps, 256x144, 4 procesos)."""
import os; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
B=60/126; W,H=256,144; FPS=60
def seg(a):
    lvl,t0,t1=a
    p=subprocess.run(['./gdsim','--level',lvl,'--t0',str(t0),'--t1',str(t1),'--fps',str(FPS),'--w',str(W),'--h',str(H)],capture_output=True,cwd=RAIZ + '/gdsim').stdout
    n=len(p)//(W*H*3); F=np.frombuffer(p[:n*W*H*3],np.uint8).reshape(n,H,W,3).astype(np.float32).mean(3)
    d=np.abs(np.diff(F,axis=0)).mean((1,2)); lum=F.mean((1,2)); return t0,d,lum
def run(lvl):
    S=[(lvl,a,b) for a,b in ((0,38),(37.9,76),(75.9,114),(113.9,153))]
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(seg,S))
    E={}
    Lm={}
    for t0,d,lum in R:
        for i,v in enumerate(d): E[round((t0+(i+1)/FPS)*FPS)]=v
        for i,v in enumerate(lum): Lm[round((t0+i/FPS)*FPS)]=v
    return E,Lm
SEC=[('S1',16,32),('S2',32,64),('S3',64,96),('S4',96,128),('S5',128,160),('S6',160,192),('S7',192,224),('S8',224,240),('S9',240,256),('S10',256,264),('rec',264,288),('S11',288,317)]
if __name__=='__main__':
    for lvl in sys.argv[1:]:
        E,Lm=run(lvl); print(lvl)
        for n,a,b in SEC:
            on=[];off=[];up=[]
            for k in range(a,b):
                f0=round(k*B*FPS)
                on.append(max(E.get(f0+j,0) for j in range(0,6))); off.append(np.median([E.get(f0+j,0) for j in range(9,28)]))
                up.append(np.mean([Lm.get(f0+j,0) for j in range(3,7)])-np.mean([Lm.get(f0-j,0) for j in range(1,4)]))
            print(f"  {n:4s} golpe {np.mean(on):6.2f}  entre golpes {np.mean(off):5.2f}  contraste {np.mean(on)/max(.01,np.mean(off)):5.2f}  golpes claros {sum(o>1.6*f for o,f in zip(on,off))}/{b-a}  subida de luz {np.mean(up):+.2f}")
