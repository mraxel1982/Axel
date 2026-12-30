"""censo.py nivel : cuantos triggers hay en cada toma de la parte nueva, por tipo, y cuantos tocan algo que no existe."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/v11')
import core
from collections import Counter,defaultdict
L=core.Level(); N={'899':'color','901':'mover','1346':'girar','2067':'escalar','1347':'seguir','1007':'transp','1049':'aparecer','1006':'pulso','1268':'llamar','1913':'zoom','1914':'camara','1916':'camara2','1520':'temblor','2903':'degradado','2015':'giro cam','2899':'opcion','2062':'camara3'}
O=[]; G=Counter(); C=Counter()
for t in open(sys.argv[1]).read().split(';')[1:]:
    v=t.split(',')
    if len(v)<4: continue
    o=dict(zip(v[::2],v[1::2])); O.append(o)
    for g in o.get('57','').split('.'):
        if g: G[g]+=1
    if o['1'] not in N:
        for k in('21','22'):
            if k in o: C[o[k]]+=1
P=[('previa 1',83.8,85.7),('previa 2',85.7,87.6),('previa 3',87.6,89.5),('previa 4',89.5,91.4),('frente',91.4,93.3),('tras',93.3,95.2),('pista',95.2,96.65),('calle',96.65,98.07),('mujer',98.07,99.02),('cabina',99.02,99.97),('salida',99.97,100.93),('rueda',100.93,101.4),('arranque',101.4,101.88),('caza',101.88,102.83),('lado',102.83,103.78),('rebasa',103.78,104.74),('derrape',104.74,106.1),('vidrio',106.1,107.8)]
T=defaultdict(Counter); vac=[]
for o in O:
    i=o['1']
    if i not in N: continue
    if i in('901','1346','2067','1347','1007','1049','1268') and o.get('51') and not G[o['51']]: vac.append((i,o['2'],o['51']))
    if o.get('62')=='1' or o.get('11')=='1': continue
    t=L.t(float(o['2']))
    for n,a,b in P:
        if a<=t<b: T[n][N[i]]+=1
for n,a,b in P: print(f"{n:9s} {sum(T[n].values()):4d}  ",dict(T[n].most_common()))
print('total nueva parte',sum(sum(c.values()) for c in T.values()),'| apuntan a un grupo vacio (todo el nivel):',len(vac),vac[:8])
