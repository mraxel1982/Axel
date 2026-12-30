#!/bin/bash
# rev17.sh NIVEL : las comprobaciones cortas sobre el archivo final
export D="$(cd "$(dirname "$(realpath "$0")")" && pwd)"
S=$D; export S N=$(realpath $1) L=$S/sal/chk; mkdir -p $L; cd $D/../gdsim
corre() { n=$1; shift; s=$(date +%s); timeout 110 "$@" > $L/$n 2>&1; echo "$n salida $? en $(( $(date +%s) - s )) s"; }; export -f corre
printf '%s\n' 'corre pinchos python3 -I ../work/pinchos.py $N $L/pinchos.png' 'corre claves python3 -I ../work/claves.py $N' 'corre censo python3 -I ../work/censo.py $N' 'corre dibujos python3 -I ../work/dibujos.py $N' 'corre muerte python3 -I ../work/muerte.py $N 84 91' 'corre celdas python3 -I ../work/celdas.py $N' 'corre valida python3 -I ../work/valida.py $N' 'corre lejos python3 -I ../work/lejos.py $N 84 107 .25' 'corre limites python3 -I ../work/limites.py $N' | xargs -P 3 -I{} bash -c '{}'
for f in pinchos claves censo dibujos muerte celdas valida lejos limites; do echo "=== $f"; tail -5 $L/$f | cut -c1-330; done
