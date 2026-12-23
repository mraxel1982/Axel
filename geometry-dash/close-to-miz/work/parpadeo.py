"""parpadeo.py video.mp4 : cuadros sueltos raros (distintos del anterior y del siguiente, que entre si son iguales) y zonas que aparecen o desaparecen de golpe fuera del ritmo."""
import subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
V=sys.argv[1]; W,H=320,180; FPS=30; BEAT=60/126
def seg(a):
    t0,d=a; p=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(t0),'-t',str(d),'-i',V,'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-threads','1','-'],capture_output=True).stdout
    F=np.frombuffer(p,np.uint8); n=len(F)//(W*H*3); F=F[:n*W*H*3].reshape(n,H,W,3).astype(np.int16)
    B=lambda X: X.reshape(X.shape[0],H//12,12,W//16,16,3).mean((2,4,5)) if len(X) else X
    d1=np.abs(np.diff(F,axis=0)); d2=np.abs(F[2:]-F[:-2]); b1=B(d1); b2=B(d2)
    return t0,b1,b2
S=[(i*12.8,12.9) for i in range(12)]
with ThreadPoolExecutor(4) as ex: R=list(ex.map(seg,S))
G=[]
for t0,b1,b2 in R:
    for i in range(1,len(b1)):
        g=np.minimum(b1[i-1],b1[i])-1.5*b2[i-1]          # cambia y vuelve: el cuadro i es distinto y los vecinos no
        m=g.max(); 
        if m>10: y,x=np.unravel_index(g.argmax(),g.shape); G.append((round(float(m),1),round(t0+i/FPS,2),int((g>8).sum()),(int(x*16*3+24),int(y*12*3+18))))
G.sort(reverse=True); print('cuadros sueltos raros',len(G)); 
TU=lambda t: 60.8<t<76.3 or 133.3<t<137.3
Z=[g for g in G if not TU(g[1])]; print('fuera del tunel',len(Z))
for g in Z[:18]: print('  ',g)
Z.sort(key=lambda g:-g[2]); print('por zona mas grande')
for g in Z[:14]: print('  ',g)
