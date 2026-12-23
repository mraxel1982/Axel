"""sheets.py nivel prefijo t0 t1 dt cols ancho filas [--w --h ...]: hojas densas en paralelo."""
import subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
lvl,pre,t0,t1,dt,cols,w,rows=sys.argv[1:9]; ex=sys.argv[9:]; t0,t1,dt=float(t0),float(t1),float(dt); cols,w,rows=int(cols),int(w),int(rows)
W,H=1280,720
if '--w' in ex: W=int(ex[ex.index('--w')+1])
if '--h' in ex: H=int(ex[ex.index('--h')+1])
T=[round(t0+i*dt,3) for i in range(int((t1-t0)/dt+1e-6)+1)]; h=w*H//W; per=cols*rows
def job(k):
    ts=T[k*per:(k+1)*per]; n=W*H*3; S=Image.new('RGB',(cols*w,rows*h)); d=ImageDraw.Draw(S)
    p=subprocess.Popen(['./gdsim','--level',lvl,'--times',','.join(map(str,ts))]+ex,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    for i,t in enumerate(ts):
        a=np.frombuffer(p.stdout.read(n),np.uint8).reshape(H,W,3); im=Image.fromarray(a).resize((w,h),Image.LANCZOS); x,y=(i%cols)*w,(i//cols)*h
        S.paste(im,(x,y)); d.rectangle([x,y,x+40,y+11],fill=(0,0,0)); d.text((x+2,y),f"{t:.2f}",fill=(255,255,0))
    S.save(f'{pre}{k}.jpg',quality=86); return k
with ThreadPoolExecutor(3) as e: print(list(e.map(job,range((len(T)+per-1)//per))))
