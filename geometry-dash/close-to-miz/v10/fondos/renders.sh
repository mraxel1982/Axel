#!/bin/bash
# renders.sh [planos...]: dibuja las escenas 3D (procedurales, sin archivos ajenos) y guarda cada luz por separado en ../ren
# hace falta: pip install bpy OpenEXR numpy scipy Pillow   (PY=ruta del python que los tenga)
cd "$(dirname "$0")"; mkdir -p ../ren; PY=${PY:-python3}
while read -r n s q v; do { [ $# -gt 0 ] && [[ " $* " != *" $n "* ]]; } && continue; [ -f ../ren/$n.npz ] && continue; $PY b_$s.py ../ren/$n 760 420 $q $v | tail -1; done <<L
bahia bahia 32
av_a avenida 36
av_b avenida 36 b
con_a concierto 32
con_b concierto 32 b
club_a club 32
club_b club 32 b
tun_a tunel 32
tun_b tunel 32 b
aurora aurora 36
saturno saturno 48
corazon corazon 32
adn adn 36
papel papel 32
bahiaF bahia 32 final
L
