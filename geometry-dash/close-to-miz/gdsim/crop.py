"""crop.py nivel salida "t:x:y:r;t:x:y:r" : recorta alrededor de un punto del mundo (usa --cam para ubicarlo)."""
import subprocess,sys,numpy as np,math
from PIL import Image,ImageDraw
lvl,out,spec=sys.argv[1:4]; ex=sys.argv[4:]; W,H=2560,1440
Q=[tuple(float(v) for v in s.split(':')) for s in spec.split(';')]; Q.sort(); ts=','.join(f"{q[0]:g}" for q in Q)
c=subprocess.run(['./gdsim','--level',lvl,'--times',ts,'--cam'],capture_output=True).stdout.decode().splitlines()
C=[[float(v) for v in (l.split()[4],l.split()[6],l.split()[8],l.split()[10])] for l in c if 'cx' in l]
p=subprocess.run(['./gdsim','--level',lvl,'--times',ts,'--w',str(W),'--h',str(H)]+ex,capture_output=True).stdout
S=[]
for i,(t,x,y,r) in enumerate(Q):
    a=np.frombuffer(p[i*W*H*3:(i+1)*W*H*3],np.uint8).reshape(H,W,3); cx,cy,z,ro=C[i]; k=H/320*z; an=-ro*math.pi/180
    dx,dy=x-cx,y-cy; rx=dx*math.cos(an)-dy*math.sin(an); ry=dx*math.sin(an)+dy*math.cos(an); px,py=W/2+rx*k,H/2-ry*k; R=r*k
    im=Image.fromarray(a).crop((int(px-R),int(py-R),int(px+R),int(py+R))).resize((460,460),Image.LANCZOS); ImageDraw.Draw(im).text((4,4),f"{t:g} ({x:g},{y:g})",fill=(255,255,0)); S.append(im)
n=len(S); co=min(4,n); ro=(n+co-1)//co; M=Image.new('RGB',(co*460,ro*460))
for i,im in enumerate(S): M.paste(im,((i%co)*460,(i//co)*460))
M.save(out,quality=92); print(M.size)
