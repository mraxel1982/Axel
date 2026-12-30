"""reach.py: busca (con la fisica de la nave) si una moneda se puede coger y luego seguir hasta el portal, y con cuanto margen.
Conservador: cualquier contacto con bloque o pincho = muerte."""
import os; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, math, numpy as np
sys.path.insert(0,RAIZ + '/lib')
from v8 import lev,f,groups,TimeMap
try: hd,ob=lev('v8')
except FileNotFoundError: hd,ob={},[]                       # solo hace falta al usarlo suelto; monedas.py pone el nivel que se revisa
HB={'1':(30,30),'1755':(30,30),'8':(6,12)}
def rects(x0,x1):
    R=[]
    for o in ob:
        if o['1'] not in HB or o.get('121')=='1': continue
        w,h=HB[o['1']]; sx,sy=abs(f(o,128,f(o,32,1))),abs(f(o,129,f(o,32,1))); w*=sx; h*=sy; x,y=f(o,2),f(o,3)
        if round(f(o,6))%180==90: w,h=h,w
        if x+w/2>x0 and x-w/2<x1: R.append((x-w/2,x+w/2,y-h/2,y+h/2))
    return R
def solve(kind,x0,x1,y0,ylo,yhi,v,coin,goal,m,mini=1.0,start=None):
    """m = margen extra alrededor de los obstaculos. Devuelve si hay camino que toca la moneda y llega a la meta."""
    R=rects(x0-60,x1+60); dt=1/120; dy=.5; dv=6; Y=np.arange(ylo,yhi,dy); V=np.arange(-432,433,dv); half=15*mini
    ny,nv=len(Y),len(V); S=np.zeros((2,ny,nv),bool)
    yy=np.abs(Y[:,None]-y0)<20 if start is None else np.abs(Y[:,None]-start[0])<start[1]
    S[0]=yy&(np.abs(V)[None,:]<120)
    VY,YY=np.meshgrid(V,Y); x=x0
    def acc(h):
        if kind=='ship': return np.where(VY<=103.485,1397.05,1117.64) if h else np.where(VY>=103.485,-1341.17,-894.11)
        return np.full_like(VY,1.,dtype=float)*(1000. if h else -1000.)
    T=[]
    for h in (1,0):
        nvv=np.clip(VY+acc(h)*dt,-345.6 if kind=='ship' else -400,432 if kind=='ship' else 400); nyy=YY+nvv*dt
        T.append((np.clip(np.rint((nyy-ylo)/dy).astype(int),0,ny-1),np.clip(np.rint((nvv+432)/dv).astype(int),0,nv-1)))
    # redondeo: acumular error con pasos mas largos
    k=6; dtk=dt*k; T=[]
    for h in (1,0):
        vv=VY.astype(float).copy(); pos=YY.astype(float).copy()
        for _ in range(k):
            a=np.where(vv<=103.485,1397.05,1117.64) if (h and kind=='ship') else np.where(vv>=103.485,-1341.17,-894.11) if kind=='ship' else (1000. if h else -1000.)
            vv=np.clip(vv+a*dt,-345.6 if kind=='ship' else -400,432 if kind=='ship' else 400); pos=pos+vv*dt
        T.append((np.rint((pos-ylo)/dy).astype(int),np.rint((vv+432)/dv).astype(int)))
    while x<x1:
        xn=x+v*dtk; N=np.zeros_like(S)
        for q in T:
            iy,iv=q; ok=(iy>=0)&(iy<ny)&(iv>=0)&(iv<nv)
            for c in (0,1):
                src=S[c]&ok; N[c][iy[src],iv[src]]=True
        # obstaculos en el tramo x..xn
        bad=np.zeros(ny,bool)
        for a,b,c_,d in R:
            if a-m<xn+half and b+m>x-half: bad|=(Y+half>c_-m)&(Y-half<d+m)
        N[:,bad,:]=False
        if coin and coin[0]-20<xn+half and coin[0]+20>x-half:
            t=(Y+half>coin[1]-20)&(Y-half<coin[1]+20); N[1][t]|=N[0][t]
        S=N; x=xn
        if not S.any(): return False,False
    g=(np.abs(Y-goal[0])<goal[1]); return bool(S[0][g].any()),bool(S[1][g].any())
def solve_wave(x0,x1,ylo,yhi,v,coin,goal,m,mini=False,start=None,half=6):
    """la ola: siempre sube o baja a 45 grados (el doble si es mini). Tocar suelo, techo o pilar = muerte (en el juego en suelo y techo se desliza)."""
    R=rects(x0-60,x1+60); dx=v/240; q=16 if mini else 8; dy=dx*(2 if mini else 1)/q; Y=np.arange(ylo,yhi,dy); ny=len(Y); S=np.zeros((2,ny),bool)
    S[0]=np.ones(ny,bool) if start is None else np.abs(Y-start[0])<start[1]; x=x0
    while x<x1:
        N=np.zeros_like(S); N[:,q:]|=S[:,:-q]; N[:,:-q]|=S[:,q:]; xn=x+dx; bad=np.zeros(ny,bool)
        for a,b,c_,d in R:
            if a-m<xn+half and b+m>x-half: bad|=(Y+half>c_-m)&(Y-half<d+m)
        N[:,bad]=False
        if coin and coin[0]-20<xn+half and coin[0]+20>x-half:
            t=(Y+half>coin[1]-20)&(Y-half<coin[1]+20); N[1][t]|=N[0][t]
        S=N; x=xn
        if not S.any(): return False,False
    g=np.abs(Y-goal[0])<goal[1]; return bool(S[0][g].any()),bool(S[1][g].any())
if __name__=='__main__':
    TM=TimeMap(ob,0)
    for name,a in {'moneda 1 (nave)':('ship',11700,12700,280,180,420,387.42,(12204,302),(285,60)),
                   'moneda 2 (swing)':('swing',36900,37660,850,700,1000,251.16,(37330,760),(870,30)),
                   'moneda 3 (nave)':('ship',46100,46495,690,560,860,311.58,(46445,771),(645,40)),
                   'moneda 3 nueva':('ship',46100,46495,690,560,860,311.58,(46430,744),(645,40))}.items():
        res=[(m,solve(*a,m)) for m in (0,2,4,6,8,10,12,14,18,22)]
        print(name,'margen maximo camino normal:',max([m for m,(p,q) in res if p],default=None),' con moneda:',max([m for m,(p,q) in res if q],default=None))
