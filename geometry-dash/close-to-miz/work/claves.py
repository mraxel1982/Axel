"""claves.py nivel.txt : lo que el juego real hace con los colores y un simulador sencillo no ve. Falla si encuentra:
 1) claves de color (155/156) compartidas por piezas de distinto color: el juego pinta todas con el color de la primera que este en pantalla;
 2) dibujos en los canales 1005, 1006 o 1007: el juego siempre los dibuja como luz, por debajo de las piezas normales;
 3) canales que pasan de mezcla normal a luz (o al reves) a mitad del nivel."""
import sys,collections
o=open(sys.argv[1]).read().strip(';').split(';'); D=[]; h=o[0].split(','); hd=dict(zip(h[::2],h[1::2]))
for s in o[1:]:
    v=s.split(','); D.append(dict(zip(v[::2],v[1::2])))
TR={'899','901','1346','2067','1347','1007','1049','1006','1268','1913','1914','1916','2015','1520','2903','2899','1616','1811','1815','1912','2062','3600','1934','3602','22','24','23','1935','2066','1814','3006','3007','3008','3009','3010','3016'}|{str(i) for i in range(2904,2925)}
def txt(d,c,a,b): return d.get(c,'*')+('.'+d[b] if d.get(a)=='1' and b in d else '')
dic,K,sig={},collections.defaultdict(collections.Counter),1; mal=0
for d in D:
    ks=[int(d.get('155',0)),int(d.get('156',0))]; T=[txt(d,'21','41','43')]+([txt(d,'22','42','44')] if '22' in d and d['1'] not in TR else [])
    if ks[0]>0: sig=max(sig,*ks); [K[q].update([t+('' if d['1'] not in TR else ' (trigger)')]) for q,t in zip(ks,T) if q>0]
    else:
        for t in T:
            if t not in dic: dic[t]=sig; sig+=1
            K[dic[t]].update([t])
lio={k:c for k,c in K.items() if len(c)>1}
for k,c in list(lio.items())[:6]: print('clave',k,'compartida por',c.most_common(4))
if lio: mal+=1
print('claves compartidas por colores distintos:',len(lio),'de',len(K))
P=collections.Counter(d[q] for d in D if d['1'] not in TR for q in ('21','22') if d.get(q) in ('1005','1006','1007')); print('piezas en canales del jugador:',dict(P)); mal+=bool(P)
ini={}
for c in hd['kS38'].split('|'):
    if c: q=c.split('_'); z=dict(zip(q[::2],q[1::2])); ini[int(z['6'])]=z.get('5','0')
C=collections.defaultdict(list)
for d in D:
    if d['1']=='899': C[int(d['23'])].append((float(d['2']),d.get('17','0')))
f=[c for c,L in C.items() if len({b for _,b in sorted(L)}|{ini.get(c,'0')})>1]; print('canales que cambian de mezcla:',f); mal+=bool(f)
print('BIEN' if not mal else 'MAL'); sys.exit(1 if mal else 0)
