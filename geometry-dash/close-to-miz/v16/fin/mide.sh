#!/bin/bash
# mide.sh NIVEL SALIDA : cuanto se ve cada pieza en todo el nivel (24 tramos, 4 a la vez; mas cuadros por segundo donde los dibujos duran un instante)
export D="$(cd "$(dirname "$(realpath "$0")")/.." && pwd)"
L=$(realpath "$1"); O=$(realpath -m "$2"); cd $D/../gdsim; export L O
printf '%s\n' "98.9 99.8 160" "99.8 100.8 160" "100.8 102.4 100" "104.4 105.2 160" "105.2 106.0 160" "106.0 107.0 160" "102.4 104.4 60" "83.8 86.4 60" "86.4 89 60" "89 91.6 60" "91.6 95 60" "95 98.9 60" "0 8 30" "8 16 30" "16 25 30" "25 35 30" "35 48 30" "48 60 30" "60 72 30" "72 83.8 30" "107 115 40" "115 126 40" "126 138 40" "138 156.4 30" | awk '{print NR-1,$0}' | OMP_NUM_THREADS=1 xargs -P 4 -L 1 bash -c '$D/../gdsim/gdsim_visg --level $L --w 1008 --h 432 --quieto --t0 $1 --t1 $2 --fps $3 --vis $O.$0 --out /dev/null >/dev/null 2>&1'
python3 -I - "$O" <<'PY'
import sys
O=sys.argv[1]; D={}; G={}
for k in range(24):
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
print('piezas medidas',len(D),'que se ven',sum(q[1]>=.012 for q in D.values()))
PY
rm -f "${O:?}".[0-9] "${O:?}".[0-9][0-9] "${O:?}".[0-9].grad "${O:?}".[0-9][0-9].grad
