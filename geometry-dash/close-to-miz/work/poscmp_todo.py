"""poscmp_todo.py a.txt b.txt : como poscmp.py (donde esta cada objeto que se toca cuando el jugador pasa), pero ensena todas las diferencias."""
import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]; SEG=[(0.05,40),(40,80),(80,115),(115,153.5)]
def run(a):
    l,(t0,t1)=a; o=subprocess.run(['./gdsim_pos','--level',l,'--t0',str(t0),'--t1',str(t1),'--fps','20','--cam'],capture_output=True,text=True).stdout
    F=[]; 
    for s in o.splitlines():
        if s[0]=='T': F.append((float(s.split()[1]),[]))
        else: q=s.split(); F[-1][1].append((int(q[0]),float(q[1]),float(q[2]),round(float(q[3])%360,1)%360,float(q[4]),float(q[5]),int(q[6])))
    return F
with ThreadPoolExecutor(4) as ex: R=list(ex.map(run,[(l,s) for s in SEG for l in (A,B)]))
bad={}; n=0; tot=0
for i in range(0,len(R),2):
    for (t,a),(u,b) in zip(R[i],R[i+1]):
        n+=1; a=sorted(a); b=sorted(b); tot+=len(a)
        if len(a)!=len(b): 
            # puede ser un objeto justo en el borde de la ventana
            ka=[x for x in a if x not in b]; kb=[x for x in b if x not in a]; bad.setdefault('cantidad',[]).append((t,ka[:3],kb[:3])); continue
        for p,q in zip(a,b):
            d=max(abs(p[1]-q[1]),abs(p[2]-q[2])); r=abs((p[3]-q[3]+180)%360-180)
            if p[0]!=q[0] or d>.35 or r>.6 or abs(p[4]-q[4])>.02 or abs(p[5]-q[5])>.02 or p[6]!=q[6]: bad.setdefault(p[0],[]).append((t,p,q))
print('instantes',n,'objetos comparados',tot,'distintos',{k:len(v) for k,v in bad.items()})
for k,v in bad.items():
    print(k); 
    for e in v: print('    ',e)
