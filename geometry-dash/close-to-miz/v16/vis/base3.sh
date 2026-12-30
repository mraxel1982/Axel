#!/bin/bash
# base3.sh NIVEL PREFIJO : la calle, las tomas y el derrape, cada uno de una sola vez (las piezas que se comparten entre tomas se deciden juntas)
export D="$(cd "$(dirname "$(realpath "$0")")/.." && pwd)"
cd $D/vis; export NIV=$1 PRE=$2 OMP_NUM_THREADS=1
cat <<L | xargs -P 4 -L 1 bash -c 'S=$(date +%s); python3 -I poda17.py $NIV $1 $2 $3 $PRE$0 $4 $5 $6 0 126118 > $PRE$0.log 2>&1; echo "$0 $(wc -l < $PRE$0) de $(wc -l < $PRE$0.can) en $(( $(date +%s)-S )) s"' > ${2}base3.log 2>&1
calle 83.85 91.47 .1,.3,.6 9 1 .03
derra 98.95 106.95 .1,.3,.8,1.3 40 1 .035
cine 91.4 99.05 .1,.3,.8,1.3 9 1 .035
L
echo LISTO >> ${2}base3.log
