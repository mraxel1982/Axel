"""pinchos.py nivel.txt salida.png : recorta cada pincho del nivel justo cuando se acerca el jugador y mide la separacion con su bloque."""
import os; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys,subprocess,math,numpy as np
sys.path.insert(0,RAIZ + '/lib')
import gmd
from v8 import TimeMap
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
LV,OUT=sys.argv[1:3]; hd,ob=gmd.parse_objs(open(LV).read()); TM=TimeMap(ob,0)
f=lambda o,k,d=0: float(o.get(str(k),d))
S=[(i,o) for i,o in enumerate(ob) if o['1']=='8']; print('pinchos',len(S))
small=[(i,o) for i,o in S if f(o,128,f(o,32,1))<3 and f(o,129,f(o,32,1))<3]; big=[(i,o) for i,o in S if (i,o) not in small]
print('normales',len(small),'grandes (agua o suelo mortal)',len(big),sorted({(round(f(o,3)),o.get('128'),o.get('129')) for _,o in big})[:12])
BL=[o for o in ob if o['1'] in('1','1755')]
W,H=1280,720
def cam(ts):
    o=subprocess.run(['./gdsim','--level','../'+LV if not LV.startswith('/') else LV,'--times',','.join('%.3f'%t for t in ts),'--cam'],capture_output=True,text=True).stdout.split('\n'); R=[]
    for l in o:
        q=l.split()
        if len(q)>=10: R.append((float(q[2]),float(q[4]),float(q[6]),float(q[8]),float(q[10])))
    return R
def fr(ts):
    return np.frombuffer(subprocess.run(['./gdsim','--level','../'+LV if not LV.startswith('/') else LV,'--times',','.join('%.3f'%t for t in ts)],capture_output=True).stdout,np.uint8).reshape(len(ts),H,W,3)
small.sort(key=lambda e:f(e[1],2)); T=[round(max(.05,TM.t(f(o,2)-70)),3) for _,o in small]
parts=[list(range(i,len(T),4)) for i in range(4)]
with ThreadPoolExecutor(4) as ex: C=list(ex.map(lambda p:cam([T[i] for i in p]),parts)); F=list(ex.map(lambda p:fr([T[i] for i in p]),parts))
CW,CH=300,230; cols=9; im=Image.new('RGB',(cols*CW,math.ceil(len(T)/cols)*CH)); d=ImageDraw.Draw(im); bad=0
for p,c,fs in zip(parts,C,F):
    for j,i in enumerate(p):
        o=small[i][1]; x,y=f(o,2),f(o,3); r=round(f(o,6))%360; sy=f(o,129,f(o,32,1)); sx=f(o,128,f(o,32,1)); px,cx,cy,z,rot=c[j]
        # cara de apoyo: la base del pincho esta a 15*sy del centro, abajo si r=0 y arriba si r=180 o volteado
        up=(r==180)!=(o.get('5')=='1'); base=y+(15*sy if up else -15*sy); g=[]
        for b in BL:
            bw,bh=30*abs(f(b,128,f(b,32,1))),30*abs(f(b,129,f(b,32,1)))
            if round(f(b,6))%180==90: bw,bh=bh,bw
            if abs(f(b,2)-x)<=bw/2+2: face=f(b,3)-bh/2 if up else f(b,3)+bh/2; g.append(abs(face-base))
        gap=min(g) if g else 999; bad+=gap>1.5
        k=H/320*z; a=-math.radians(rot); dx,dy=x-cx,y-cy; X=W/2+(dx*math.cos(a)-dy*math.sin(a))*k; Y=H/2-(dx*math.sin(a)+dy*math.cos(a))*k
        q=Image.fromarray(fs[j]).crop((int(X-95),int(Y-73),int(X+95),int(Y+73))).resize((CW-4,CH-4),Image.LANCZOS)
        xx,yy=(i%cols)*CW,(i//cols)*CH; im.paste(q,(xx,yy)); d.text((xx+4,yy+4),f"{T[i]:.2f}s {'TECHO' if up else 'suelo'} gap {gap:.1f}",fill=(255,60,60) if gap>1.5 else (255,255,0))
im.save(OUT); print(im.size,'separados de su bloque',bad)
