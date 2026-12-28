"""cubo12.py salida.txt fps t0 t1 : recorrido del cubo en la calle (83.90-91.40) y de los dos cubos al salir del vidrio, con la fisica del juego, para dibujarlo en los videos de muestra."""
import sys, os; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[RAIZ+'/v12',RAIZ+'/v11']
from core import Level; from ruta import *
L=Level(); OUT,FPS,T0,T1=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); r=ruta(L); M=mundo(r); W=[]
v,ev,tr=corre(M,31940.,840.,r['clics'],r['X'](63.76),suelo=True,traza=True); assert v,ev[-3:]; print('calle: vivo,',len(tr),'pasos'); A=[(L.t(x),x,y,g) for x,y,g in tr]
def cae(t,y,xs,fin,sg):
    """los dos cubos despues del vidrio: caminan por su piso o por su techo y saltan una vez."""
    R=[]; vy=0.; su=True; g=0.; y0=y; sal=list(xs); dt=1/240
    while t<fin:
        x=L.x(t)
        if su and sal and x>=sal[0]: vy=VJ; su=False; sal.pop(0)
        if not su:
            vy=max(-VMAX,vy-G*dt); y+=sg*vy*dt; g+=sg*415.4*dt
            if (y-y0)*sg<=0 and vy<0: y=y0; su=True
        else: g+=(round(g/90)*90-g)*min(1,dt*28)
        R.append((t,x,y,g)); t+=dt
    return R
import bisect
SER=[(A,83.9,91.40,0)]+[(cae(L.t(38150),y,(38635,),108.3,sg),107.14,108.3,.35) for y,sg in ((575.,1),(765.,-1))]
for k in range(int(round(T0*FPS)),int(round(T1*FPS))+1):
    t=k/FPS+.001
    for R,a,b,f in SER:
        if a<=t<b: i=min(len(R)-1,bisect.bisect_left(R,(t,))); q=R[i]; W.append('%.6f %.3f %.3f %.2f %.3f'%(t,q[1],q[2],q[3],min(1,(b-t)/f) if f else 1))
open(OUT,'w').write('\n'.join(W)+'\n'); print(len(W),'filas')
