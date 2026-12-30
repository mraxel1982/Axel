#!/bin/bash
# tabla.sh ABS_NIVEL t0 t1 [ventana] : coste por ventana, columnas cortas. u = trabajo por paso en 'movimientos' (escala x3.8, giro x1.4, seguir x.6)
D="$(cd "$(dirname "$(realpath "$0")")" && pwd)"
python3 $D/../../work/coste.py $1 $2 $3 ${4:-.5} | awk 'NR==1{printf "%6s %6s %5s %5s %4s %5s %5s %6s %5s %5s %5s %5s %5s %6s\n","t0","t1","act","rev","ent","segu","movE","movC","gira","esca","rell","corr","ms","u/paso";next} $1=="media"{next} {printf "%6.2f %6.2f %5d %5d %4d %5d %5d %6d %5d %5d %5.1f %5d %5.1f %6d\n",$1,$2,$3,$4,$5,$7,$8,$9,$10,$11,$13,$15,$17,$8+3.8*$11+1.4*$10+.6*$7; m+=$8+3.8*$11+1.4*$10+.6*$7; k++; if($8+3.8*$11+1.4*$10+.6*$7>x)x=$8+3.8*$11+1.4*$10+.6*$7} END{printf "u media %d max %d\n",m/k,x}'
