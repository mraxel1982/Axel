"""mide textura falsa (puntitos) en zonas que en el dibujo original son lisas"""
import numpy as np, glob, os, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as G
F=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'+(sys.argv[1] if len(sys.argv)>1 else 'fit')+'/'; W=[]
for d in sorted(os.listdir(F)):
    I=np.asarray(Image.open(F+d+'/ver.jpg').convert('RGB'),np.float32).max(-1); h,w=I.shape; t,f=I[h//2:,:w//2],I[h//2:,w//2:]
    bp=lambda a:G(a,2)-G(a,7); e=lambda a:np.sqrt(G(bp(a)**2,9)); et,ef=e(t),e(f); m=et<1.6; q=np.where(m,ef-et,0); W.append((float((q>1.2).mean()*100),d,float(np.percentile(q[m],97)) if m.any() else 0,int(np.argmax(G(q,12))%q.shape[1]),int(np.argmax(G(q,12))//q.shape[1])))
for r in sorted(W,reverse=True): print('%-9s %5.1f %% de la imagen con textura falsa  p97 %.2f  peor en %d,%d'%(r[1],r[0],r[2],r[3],r[4]))
