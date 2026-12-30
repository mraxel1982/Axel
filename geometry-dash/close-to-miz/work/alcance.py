"""alcance.py NIVEL CUBO...: con el recorrido del robot, dice en que momentos se apoya, muere o cambia con una pieza cuyo centro queda fuera de las casillas (100x100) vecinas del jugador: el juego no la revisa."""
import sys, bisect
B={'1':(15,15),'8':(3,6),'12':(17,43),'13':(17,43),'660':(17,43),'10':(12.5,37.5),'11':(12.5,37.5),'747':(12.5,37.5),'35':(12.5,2.5),'36':(18,18),'1329':(20,20)}
O=[]
for l in open(sys.argv[1]).read().split(';')[1:]:
    if not l: continue
    q=l.split(','); d=dict(zip(q[::2],q[1::2]))
    if d.get('121')=='1' or d['1'] not in B: continue
    a,b=[abs(float(d.get(k,d.get('32',1)))) for k in ('128','129')]
    if abs(float(d.get('6',0))%180-90)<1: a,b=b,a
    O.append((d['1'],float(d['2']),float(d['3']),a*B[d['1']][0],b*B[d['1']][1]))
R=[tuple(map(float,l.split()[:3])) for f in sys.argv[2:] for l in open(f) if len(l.split())<6 or l.split()[5]=='0']; R.sort(key=lambda r:r[1]); X=[r[1] for r in R]; mal={}; n=0
for i,(t,ox,oy,w,h) in enumerate(O):
    for k in range(bisect.bisect_left(X,ox-w-15),bisect.bisect_right(X,ox+w+15)):
        T,x,y=R[k]
        if abs(y-oy)<=h+15.5:
            n+=1
            if abs(int(x//100)-int(ox//100))>1 or abs(int(y//100)-int(oy//100))>1: mal.setdefault((t,round(ox),round(oy),round(w),round(h)),[]).append(T)
print('contactos',n,'| piezas con contacto fuera de alcance',len(mal))
for k,v in sorted(mal.items(),key=lambda q:q[1][0])[:60]: print(k,'%.2f-%.2f'%(min(v),max(v)))
print('no portales:',sum(k[0] in '18' for k in mal))

print('portales: altura del jugador al llegar')
g={}
for t,ox,oy,w,h in O:
    if t in ('12','13','660','10','11','747'): g.setdefault((t,round(ox)),[]).append((oy,h))
for (t,ox),q in sorted(g.items(),key=lambda e:e[0][1]):
    k=bisect.bisect_left(X,ox-28)
    if k<len(X) and abs(X[k]-ox)<60: y=R[k][2]; ok=[o for o,h in q if abs(y-o)<=h+15 and abs(int(y//100)-int(o//100))<=1]; print(t,ox,'jugador y %.0f'%y,'portal %.0f..%.0f'%(min(o-h for o,h in q),max(o+h for o,h in q)),'BIEN' if ok else 'NO LO TOCA')
