"""sync16.py nivel [ref.npy] : cambio de imagen en cada semicorchea frente a lo que suena de verdad (bombo, palma, platillo, acorde, arpegio)."""
import sys,os,subprocess,numpy as np; RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,RAIZ+'/v10')
from song import *
from concurrent.futures import ThreadPoolExecutor
R0=RAIZ+'/gdsim'; W,H,FPS=224,126,60; T0=.013
def seg(a):
    lvl,t0,t1=a; p=subprocess.run(['./gdsim','--level',lvl,'--t0',str(t0),'--t1',str(t1),'--fps',str(FPS),'--w',str(W),'--h',str(H)],capture_output=True,cwd=R0).stdout
    n=len(p)//(W*H*3); F=np.frombuffer(p[:n*W*H*3],np.uint8).reshape(n,H,W,3).astype(np.float32).mean(3); d=np.abs(np.diff(F,axis=0)).mean((1,2)); return round(t0*FPS),d
def energy(l):
    l=os.path.abspath(l); c=l[:-4]+'_sync.npy'
    if os.path.exists(c) and os.path.getmtime(c)>os.path.getmtime(l): return np.load(c)
    C=(0,19,38,57,76,95,114,133,152.6); E=np.zeros(9300)
    with ThreadPoolExecutor(4) as ex:
        for f0,d in ex.map(seg,[(l,max(0,a-.1),b) for a,b in zip(C,C[1:])]): E[f0+1:f0+1+len(d)]=d
    np.save(c,E); return E
SEC=[('S1',2,7),('S2',8,16),('S3',16,24),('S4',24,32),('S5',32,39),('S6',40,48),('S7',48,55),('S8',56,60),('S9',60,64),('S10',64,66),('rec',66,72),('S11',72,79)]
def ev(b):
    P={}
    for q in range(16): P[q]='-'
    for q in (pluck(b) or ([0,3,6,8,11,14] if b<7 or 48<=b<55 else [])): P[q]='a'
    for q in hat(b): P[q]='h'
    for q in stab(b): P[q]='s'
    for q in kick(b): P[q]='K'
    for q in clap(b): P[q]='C'
    return P
if __name__=='__main__':
    LV=sys.argv[1:]; EE=[energy(l) for l in LV]; print('energia por tipo de sonido / silencio (mas alto = mas clavado). K bombo, C palma, h platillo, s acorde, a arpegio')
    for n,a,b in SEC:
        s=f'{n:4s}'
        for E in EE:
            D={}
            for bar in range(a,b):
                for q,k in ev(bar).items():
                    f0=(tq(bar,q))*FPS; i=int(round(f0)); D.setdefault(k,[]).append(E[i:i+6].max())
            base=np.mean(D['-']); s+='  |  '+' '.join(f"{k} {np.mean(D[k])/base:4.2f}" if k in D else '      ' for k in 'KCsha')+f"  (silencio {base:4.1f})"
        print(s)
