#!/bin/bash
# vis.sh nivel salida: cuanto se ve de verdad cada objeto y cada degradado (20 tramos, 4 a la vez).
# Se mira a 60 cuadros por segundo, y a 160 donde hay dibujos que duran 25 ms (derrape y vidrio): lo que no sale en ningun cuadro, tidy.py lo quita.
L=$(realpath "$1"); O=$(realpath -m "$2"); cd "$(dirname "$0")/../gdsim"
printf '%s\n' "104.7 105.5 160" "105.5 106.2 160" "106.2 107.0 160" "107.0 107.8 160" "83.8 87.7 60" "87.7 91.5 60" "91.5 95.2 60" "95.2 98.5 60" "98.5 101.4 60" "101.4 104.7 60" "0 11 60" "11 22 60" "22 33 60" "33 45 60" "45 57 60" "57 70 60" "70 83.8 60" "107.8 122 60" "122 137 60" "137 153.3 60" | awk '{print NR-1, $0}' | xargs -P 4 -L 1 sh -c './gdsim_visg --level "'"$L"'" --t0 $1 --t1 $2 --fps $3 --w 1008 --h 432 --vis "'"$O"'.$0" --out /dev/null > "'"$O"'.log.$0" 2>&1'
python3 -I - "$O" <<'PY'
import sys
O=sys.argv[1]; D={}; G={}
for k in range(20):
    for l in open(f'{O}.{k}'):
        i,id_,b,s,n,a,z=l.split(); i=int(i); b,s,n,a,z=float(b),float(s),int(n),float(a),float(z)
        if i not in D: D[i]=[id_,b,s,n,a,z]
        else:
            q=D[i]; q[1]=max(q[1],b); q[2]=max(q[2],s); q[3]+=n
            if a>=0: q[4]=a if q[4]<0 else min(q[4],a); q[5]=max(q[5],z)
    for l in open(f'{O}.{k}.grad'):
        g,m,s=l.split(); a=G.setdefault(int(g),[0,0]); a[0]=max(a[0],float(m)); a[1]=max(a[1],float(s))
with open(O,'w') as fo:
    for i in sorted(D): q=D[i]; fo.write(f"{i} {q[0]} {q[1]:.4f} {q[2]:.1f} {q[3]} {q[4]:.3f} {q[5]:.3f}\n")
with open(O+'.grad','w') as fo:
    for g in sorted(G): fo.write(f"{g} {G[g][0]:.4f} {G[g][1]:.1f}\n")
PY
