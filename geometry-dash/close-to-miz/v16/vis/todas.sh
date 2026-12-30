#!/bin/bash
# todas.sh NIVEL PREFIJO : aligera todas las partes nuevas, tres a la vez
export D="$(cd "$(dirname "$(realpath "$0")")/.." && pwd)"
cd $D/vis; export NIV=$1 PRE=$2 OMP_NUM_THREADS=1
python3 -c "
import json,sys;d=json.load(open('${1%.txt}.tramos.json'))
for k,(a,b,t0,t1) in sorted(d.items(),key=lambda q:-(q[1][1]-q[1][0])):
    if k!='pums': print(k,a,b,round(max(0,t0-.05),3),round(t1+.1,3))" | xargs -P 4 -L 1 bash -c 'S=$(date +%s); python3 -I poda17.py $NIV $3 $4 .1,.3,.8,1.3 $PRE$0 12 3 .035 $1 $2 > $PRE$0.log 2>&1; echo "$0 $(wc -l < $PRE$0) de $(($2-$1)) en $(( $(date +%s)-S )) s"' > ${2}todas.log 2>&1; echo LISTO >> ${2}todas.log
