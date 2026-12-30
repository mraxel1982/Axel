#!/bin/bash
# final.sh PREFIJO LISTA.json : arma, quita lo podado, mide, ordena. Deja PREFIJOt.txt
export D="$(cd "$(dirname "$(realpath "$0")")/.." && pwd)"
set -e; S=$D; X=$S/sal/$1; P=${PYTHON:-python3}; cd $S
$P -W ignore todo17.py $X | grep -E "vivo|total"
$P -I $S/vis/quita.py -a $X.txt ${X}q.txt $2
fin/mide.sh ${X}q.txt $S/sal/$1.vis
SIN=calle,tapadas,guarda $P -W ignore fin/orden17.py ${X}q.txt $S/sal/$1.vis ${X}t.txt $X.seg.json > ${X}t.log; tail -1 ${X}t.log
python3 fin/redondea.py ${X}t.txt ${X}r.txt; cp ${X}.cubo ${X}q.cubo; cp ${X}.cubo ${X}t.cubo; cp ${X}.cubo ${X}r.cubo; echo LISTO
