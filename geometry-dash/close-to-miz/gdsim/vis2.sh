#!/bin/bash
# vis.sh nivel salida: visibilidad de cada objeto en 4 tramos a la vez
# (las rutas se leen desde la carpeta gdsim)
L=$1; O=$2; cd "$(dirname "$0")"
i=0; for r in "0 48" "48 91" "91 124" "124 153.3"; do set -- $r; ./gdsim_vis --level $L --t0 $1 --t1 $2 --fps 30 --w 960 --h 432 --vis $O.$i --out /dev/null > $O.log.$i 2>&1 & i=$((i+1)); done; wait
python3 -I - "$O" <<'PY'
import sys
O=sys.argv[1]; D={}
for k in range(4):
    for l in open(f'{O}.{k}'):
        i,id_,b,s,n,a,z=l.split(); i=int(i); b,s,n,a,z=float(b),float(s),int(n),float(a),float(z)
        if i not in D: D[i]=[id_,b,s,n,a,z]
        else:
            q=D[i]; q[1]=max(q[1],b); q[2]=max(q[2],s); q[3]+=n
            if a>=0: q[4]=a if q[4]<0 else min(q[4],a); q[5]=max(q[5],z)
with open(O,'w') as fo:
    for i in sorted(D): q=D[i]; fo.write(f"{i} {q[0]} {q[1]:.4f} {q[2]:.1f} {q[3]} {q[4]:.3f} {q[5]:.3f}\n")
PY
