"""costuras.py nivel [paso] [salida.png] : busca lineas finas (1-2 px) rectas y largas en zonas lisas: uniones mal tapadas entre piezas."""
import subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
LV=sys.argv[1]; ST=float(sys.argv[2]) if len(sys.argv)>2 else .5; OUT=sys.argv[3] if len(sys.argv)>3 else None
W,H=1600,900; LEN=36
def lines(Y):
    """mascara de pixeles que forman parte de una linea fina casi vertical y larga; signo +1 clara, -1 oscura."""
    c=Y[:,3:-3]; a=Y[:,:-6]; b=Y[:,6:]; a2=Y[:,1:-5]; b2=Y[:,5:-1]; d=c-.5*(a+b); s=np.abs(a-b); f=np.abs(a-a2)+np.abs(b-b2)
    M=np.zeros(Y.shape,np.int8); ok=(np.abs(d)>2.2)&(s<np.abs(d)*.8+.6)&(f<np.abs(d)*.7+.8); out=np.zeros(Y.shape,np.int8)
    for sg in (1,-1):
        m=ok&(np.sign(d)==sg); w=m.copy(); w[:,1:]|=m[:,:-1]; w[:,:-1]|=m[:,1:]
        cs=np.cumsum(np.vstack([np.zeros((1,w.shape[1]),np.int32),w.astype(np.int32)]),0); r=cs[LEN:]-cs[:-LEN]; good=r>=LEN-2
        g=np.zeros(w.shape,np.int32); g[:good.shape[0]]+=good; 
        cg=np.cumsum(np.vstack([np.zeros((1,w.shape[1]),np.int32),g]),0); e=cg[1:].copy(); e[LEN:]-=cg[1:-LEN]; hit=(e>0)&m
        out[:,3:-3][hit]=sg
    return out
def seg(ts):
    p=subprocess.run(['./gdsim','--level',LV,'--times',','.join('%.4f'%t for t in ts),'--w',str(W),'--h',str(H)],capture_output=True).stdout
    F=np.frombuffer(p,np.uint8).reshape(len(ts),H,W,3); R=[]
    for t,f in zip(ts,F):
        Y=f.astype(np.float32)@np.array([.3,.5,.2],np.float32); v=lines(Y); h=lines(Y.T.copy()).T
        R.append((t,int((v>0).sum()),int((v<0).sum()),int((h>0).sum()),int((h<0).sum()),f.copy() if OUT else None,(v,h) if OUT else None))
    return R
T=np.arange(.25,153.5,ST); K=max(4,len(T)//12); C=[T[i::K] for i in range(K)]
with ThreadPoolExecutor(4) as ex: R=sorted((r for q in ex.map(lambda c: seg(list(c)),C) for r in q),key=lambda r:r[0])
B=60/126; SC=[('S1',0,32),('S2',32,64),('S3',64,96),('S4',96,128),('S5',128,160),('S6',160,192),('S7',192,224),('S8',224,240),('S9',240,256),('S10',256,264),('REC',264,288),('S11',288,330)]
best=[]
for n,a,b in SC:
    q=[r for r in R if a*B<=r[0]<b*B]
    if not q: continue
    m=[np.mean([r[i] for r in q]) for i in range(1,5)]; w=max(q,key=lambda r:r[2]+r[4]); best.append((n,w)); w2=max(q,key=lambda r:r[1]+r[3])
    print(f'{n:4s} medias: vert claras {m[0]:6.0f} oscuras {m[1]:6.0f} | horiz claras {m[2]:6.0f} oscuras {m[3]:6.0f} | peor oscura t={w[0]:.2f} ({w[2]},{w[4]}) peor clara t={w2[0]:.2f} ({w2[1]},{w2[3]})')
if OUT:
    S=Image.new('RGB',(960*2,540*((len(best)+1)//2))); d=ImageDraw.Draw(S)
    for i,(n,w) in enumerate(best):
        f=(w[5]*.55).astype(np.uint8); 
        for M in w[6]:
            for sg,c in ((-1,(255,40,40)),(1,(255,220,0))):
                m=M==sg; m=m|np.roll(m,1,0)|np.roll(m,1,1); f[m]=c
        S.paste(Image.fromarray(f).resize((960,540),Image.LANCZOS),(960*(i%2),540*(i//2))); d.text((960*(i%2)+5,540*(i//2)+5),f'{n} {w[0]:.2f}',fill=(255,255,0))
    S.save(OUT); print(S.size)
