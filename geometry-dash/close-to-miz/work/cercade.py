"""cercade.py nivel : por cada pincho normal, las piezas dibujadas a menos de R unidades"""
import sys,collections
L=open(sys.argv[1]).read().split(';'); R=float(sys.argv[2]) if len(sys.argv)>2 else 17; pick=[float(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else None
O=[]
for s in L[1:]:
    a=s.split(',')
    if len(a)>3: O.append(dict(zip(a[::2],a[1::2])))
f=lambda o,k,d=0: float(o.get(str(k),d))
S=[o for o in O if o['1']=='8' and f(o,128,1)<3 and f(o,129,1)<3]
for o in sorted(S,key=lambda o:f(o,2)):
    x,y=f(o,2),f(o,3)
    if pick and not any(abs(x-p)<3 for p in pick): 
        if pick: continue
    N=[q for q in O if q is not o and abs(f(q,2)-x)<R and abs(f(q,3)-y)<R and q['1'] in ('211','693','3621','1764','1888','1886','1887','1011','503')]
    print('PINCHO x %.1f y %.1f sc %s/%s rot %s g %s'%(x,y,o.get('128'),o.get('129'),o.get('6'),o.get('57')))
    if pick:
        for q in sorted(N,key=lambda q:(int(q.get('24','0')),int(q.get('25','0')))): print('   ',{k:v for k,v in q.items() if k not in('155','64','67','20','121','116','41')},'rel %.1f %.1f'%(f(q,2)-x,f(q,3)-y))
