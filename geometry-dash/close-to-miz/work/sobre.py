"""sobre.py nivel t1,t2,... : reparto del sobredibujo por canal/id (16:9 y objetos nuevos o de la v9)."""
import sys,subprocess,re,os,tempfile
from collections import defaultdict
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/gdsim'; W,H=800,360; lvl=os.path.abspath(sys.argv[1]); T=sys.argv[2]; D=tempfile.mkdtemp()+'/d'
R={'1888':30,'1886':20,'1887':10}
subprocess.run(['./gdsim','--level',lvl,'--times',T,'--w',str(W),'--h',str(H),'--noshader','--dump',D,'--out','/dev/null'],cwd=G,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for k,t in enumerate(T.split(',')):
    A=defaultdict(float); N=defaultdict(int); tot=0; new=0; inv=0
    for l in open(f'{D}_{k}.txt'):
        m=re.match(r'(\d+) (\d+) zl(-?\d+) zo(-?\d+) c(\d+) a([\d.]+) \(([-\d.]+),([-\d.]+)\) sc\(([-\d.]+),([-\d.]+)\) px\[([-\d]+) ([-\d]+) ([-\d]+) ([-\d]+)\] rgb\(([\d.]+) ([\d.]+) ([\d.]+)\) add(\d) g(.*)',l)
        if not m: continue
        q=m.groups(); x0,y0,x1,y1=[float(v) for v in q[10:14]]; w=max(0,min(W,x1)-max(0,x0)); h=max(0,min(H,y1)-max(0,y0)); bb=max(1,(x1-x0)*(y1-y0)); z=H/320
        full=abs(float(q[8])*float(q[9]))*(4*R.get(q[1],15)**2)*z*z; a=w*h*min(1,full/bb)/(W*H); tot+=a; c=int(q[4])
        if max(float(v) for v in q[14:17])*float(q[5])<.012: inv+=a
        if c>=470: new+=a
        A[(c,q[2],q[17])]+=a; N[(c,q[2],q[17])]+=1
    os.remove(f'{D}_{k}.txt')
    print('t',t,'total %.1f'%tot,'fondos nuevos %.1f'%new,'casi invisibles %.1f'%inv); print('   '+'  '.join(f'c{a[0]}/zl{a[1]}{"+" if a[2]=="1" else ""}:{A[a]:.1f}({N[a]})' for a in sorted(A,key=lambda q:-A[q])[:18]))
