"""valida.py nivel.txt : revisa el formato objeto por objeto como lo leeria el juego."""
import os; RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys,math
sys.path.insert(0,RAIZ + '/lib')
import gmd
from collections import Counter,defaultdict
hd,ob=gmd.parse_objs(open(sys.argv[1]).read()); E=Counter(); X=defaultdict(list)
def err(k,o,extra=''): 
    E[k]+=1
    if len(X[k])<4: X[k].append((o.get('1'),o.get('2'),o.get('3'),extra))
h=hd.split(','); H={h[i]:h[i+1] for i in range(0,len(h)-1,2)}; CH=set(); 
for c in H['kS38'].split('|'):
    if c:
        q=c.split('_'); d=dict(zip(q[::2],q[1::2])); i=int(d['6'])
        if i in CH: print('canal repetido',i)
        CH.add(i)
        for k in ('1','2','3'):
            if not 0<=int(float(d[k]))<=255: print('color fuera de rango',i,d)
        if not 0<=float(d.get('7',1))<=1: print('opacidad rara',i,d)
G=defaultdict(int); GT=defaultdict(int); GP=defaultdict(int)
TRIG={'899','901','1006','1007','1049','1346','1347','2067','1268','1520','1913','2015','2903','2914','2904','2905','2909','2910','2911','2912','2913','2915','2916','2917','2919','2920','2921','2922','2923','2924','1616','2899','1814','1585','2062','2066','3016','3033','1595','1611','1912','1914','1916','2925','1615','1811','1817','3600'}
for o in ob:
    g=[int(v) for v in o.get('57','').split('.') if v]
    if len(g)>10: err('mas de 10 grupos',o,len(g))
    if len(set(g))!=len(g): err('grupo repetido',o,g)
    if any(not 1<=v<=9999 for v in g): err('grupo fuera de rango',o,g)
    for v in g:
        (GT if o['1'] in TRIG else G)[v]+=1
    for v in (int(q) for q in o.get('274','').split('.') if q): GP[v]+=1
C1=dict(m=Counter(),d=Counter())
for o in ob:
    for k,v in o.items():
        if not k.isdigit() and not k.startswith('k'): err('clave rara',o,k)
        if k in('31','43','44','49','57','52x','152','203','204','205','206'): continue
        try:
            z=float(v)
            if math.isnan(z) or math.isinf(z): err('nan',o,k)
        except ValueError:
            if not set(v)<=set('0123456789.-'): err('valor no numerico',o,(k,v[:30]))
    x,y=float(o.get('2',0)),float(o.get('3',0))
    if x<0 or x>60000: err('x fuera',o)
    if y<-3000 or y>9000: err('y fuera',o)
    for k in('21','22'):
        if k in o and int(o[k]) not in CH and int(o[k]) not in(1000,1001,1002,1003,1004,1005,1006,1007,1009,1010,1011,1012,1013,1014): err('canal sin definir',o,(k,o[k]))
    for k in('43','44','49'):
        if k in o:
            q=o[k].split('a')
            if len(q)!=5: err('hsv mal formado',o,o[k]); continue
            a,s,v=float(q[0]),float(q[1]),float(q[2])
            if not -180<=a<=180: err('tono fuera',o,o[k])
            if q[3]=='1': 
                if not -1<=s<=1: err('S fuera',o,o[k])
            elif not 0<=s<=2: err('S fuera',o,o[k])
            if q[4]=='1':
                if not -1<=v<=1: err('V fuera',o,o[k])
            elif not 0<=v<=2: err('V fuera',o,o[k])
    for a,b in (('41','43'),('42','44')):
        if a in o and b not in o: err('hsv activado sin valor',o,a)
        if b in o and o.get(a)!='1' and o[b]!='0a1a1a0a0': err('hsv sin activar',o,(b,o[b]))
    for k in('128','129','32'):
        if k in o and (abs(float(o[k]))<1e-4 or abs(float(o[k]))>70): err('escala rara',o,(k,o[k]))
    if o['1'] in TRIG:
        t=o['1']
        for k in('10',):
            if k in o and float(o[k])<0: err('duracion negativa',o)
        tg=int(float(o.get('51','0')))
        if t in('901','1007','1346','1347','2067','1049') or (t=='1006' and o.get('52')=='1'):
            if not tg: err('sin objetivo '+t,o)
            elif G[tg]+GT[tg]==0: err('objetivo vacio '+t,o,tg)
        if t=='1268' and (not tg or GT[tg]==0): err('spawn sin disparadores',o,tg)
        if t in('899',) and int(float(o.get('23','0'))) not in CH and int(float(o.get('23','0')))<1000: err('color a canal sin definir',o,o.get('23'))
        if t=='1006' and o.get('52')!='1' and tg not in CH and tg<1000: err('pulso a canal sin definir',o,tg)
        if t in('1346','2067','1347') or (t=='901' and '71' in o and o.get('100')=='1'):
            c=int(float(o.get('71','0')))
            if c:
                n=G[c]+GT[c]
                if n==0: err('centro vacio '+t,o,c)
                elif n>1 and not GP[c]: err('centro con varios objetos '+t,o,(c,n))
            elif t!='1347': err('sin centro '+t,o)
        if t=='1913' and not .3<=float(o.get('371','1'))<=3.2: err('zoom raro',o,o.get('371'))
        if t=='1520' and float(o.get('75','0'))>6: err('temblor fuerte',o,o.get('75'))
        if o.get('62')=='1' and not o.get('57'): err('spawn sin grupo',o)
print('objetos',len(ob),'canales',len(CH),'max canal',max(CH),'grupos usados',len(set(G)|set(GT)),'max grupo',max(max(G),max(GT)))
print('fallos',dict(E))
for k,v in X.items(): print('  ',k,v)
