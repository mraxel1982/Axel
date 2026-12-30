"""dibujos.py nivel : que dibujo del derrape se ve en cada instante (cada 12.5 ms) y avisa si en alguno no hay coche."""
import re,subprocess,sys,os
from collections import Counter
LV=os.path.abspath(sys.argv[1]); G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/gdsim'; D=G+'/_e%d'%os.getpid(); T=[104.80+i*.0125 for i in range(106)]
subprocess.run(['./gdsim','--level',LV,'--times',','.join('%.4f'%t for t in T),'--w','266','--h','120','--noshader','--dump',D,'--out','/dev/null'],cwd=G,stderr=subprocess.DEVNULL)
P=None; mal=[]; sec=[]
for k,t in enumerate(T):
    C=Counter(); f=f'{D}_{k}.txt'
    for l in open(f):
        z=l.split(' ')
        if 'zl' in l:
            for g in l.rsplit(' g',1)[1].strip().strip('.').split('.'): C[g]+=1
    os.remove(f); sec.append(C)
N=[sum(c.values()) for c in sec]; B=Counter()
for c in sec: B.update(set(c))
dib=[g for g,n in B.items() if n<=4 and max(c[g] for c in sec)>45]; dib=set(dib)
for t,c in zip(T,sec):
    v=[(g,c[g]) for g in c if g in dib]; 
    if not v and 105.24<t<106.10: mal.append(round(t,4))
print(sys.argv[1],'dibujos',len(dib),'instantes sin coche',mal)
