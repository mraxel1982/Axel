"""limites.py nivel: grupos por pieza, numero de grupo mas alto, x mas alta y triggers fuera de rango."""
import sys
from collections import Counter
s=open(sys.argv[1]).read().split(';'); mg=0; mx=0; ngr=Counter(); ids=Counter(); raro=[]
for r in s[1:]:
    if not r: continue
    k=r.split(','); o=dict(zip(k[::2],k[1::2])); ids[o['1']]+=1
    g=[int(x) for x in o.get('57','').split('.') if x]; ngr[len(g)]+=1; mg=max([mg]+g); mx=max(mx,float(o.get('2',0)))
    if o['1'] in ('901','1049','1006','1007','1346','2067','1268','1347','3662','1585','1914'):
        for q in ('51','71'):
            if q in o and int(float(o[q]))>9999: raro.append((o['1'],q,o[q]))
print('grupo mas alto',mg,'| grupos por pieza, maximo',max(ngr),'| x mas alta',round(mx),'| triggers a grupos fuera de rango',raro[:3]); print('enlaces de vista',ids['3662'])
