"""quien.py nivel t x0 y0 x1 y1 [w] [minimo]: que objetos se dibujan en esa zona (px de una imagen de ancho w) y de que grupos son."""
import sys, subprocess, re, collections, os, tempfile
A=[a for a in sys.argv if not a.startswith('--')]
L,t=A[1:3]; b=list(map(float,A[3:7])); w=int(A[7]) if len(A)>7 else 960; mn=int(A[8]) if len(A)>8 else 1; h=round(w*9/20) if '--209' in sys.argv else round(w*9/16)
L=os.path.abspath(L)
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/gdsim'; d=tempfile.mkdtemp()+'/d'
subprocess.run(['./gdsim','--level',L,'--times',t,'--w',str(w),'--h',str(h),'--noshader','--dump',d,'--out','/dev/null'],cwd=G,capture_output=True)
C=collections.OrderedDict()
for l in open(d+'_0.txt'):
    m=re.match(r'(\d+) (\d+) zl(-?\d+) zo(-?\d+) c(\d+) a([\d.]+) \((\S+),(\S+)\) sc\((\S+),(\S+)\) px\[(\S+) (\S+) (\S+) (\S+)\] rgb\((\S+) (\S+) (\S+)\) add(\d) g(.*)',l)
    if not m: continue
    q=m.groups(); x0,y0,x1,y1=map(float,q[10:14])
    if '--dentro' in sys.argv:
        if x0<b[0]-2 or y0<b[1]-2 or x1>b[2]+2 or y1>b[3]+2: continue
    elif x1<b[0] or x0>b[2] or y1<b[1] or y0>b[3]: continue
    if float(q[5])<.02: continue
    k=(q[1],q[2],q[4],q[18]); C.setdefault(k,[]).append((q,x0,y0,x1,y1))
os.remove(d+'_0.txt')
for k,v in C.items():
    if len(v)<mn: continue
    q=v[0][0]; print(len(v),'id',k[0],'zl',k[1],'ch',k[2],'g',k[3],'| zo',q[3],'a',q[5],'xy',q[6],q[7],'sc',q[8],q[9],'px',[int(z) for z in v[0][1:]],'rgb',q[14:17],'add',q[17])
