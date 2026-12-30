#!/bin/bash
# dos.sh NIVEL PREFIJO parte... : aligera solo esas partes
export D="$(cd "$(dirname "$(realpath "$0")")/.." && pwd)"
cd $D/vis; export NIV=$1 PRE=$2 OMP_NUM_THREADS=1; shift 2
python3 -c "
import json,sys
for k,(a,b,t0,t1) in json.load(open('${NIV%.txt}.tramos.json')).items():
    if k in sys.argv[1:]: print(k,a,b,round(max(0,t0-.05),3),round(t1+.1,3))" $* | xargs -P 4 -L 1 bash -c 'python3 -I poda17.py $NIV $3 $4 .1,.3,.8,1.3 $PRE$0 12 3 .035 $1 $2 > $PRE$0.log 2>&1; echo "$0 $(wc -l < $PRE$0)"' > ${PRE}t.log 2>&1; echo LISTO >> ${PRE}t.log
