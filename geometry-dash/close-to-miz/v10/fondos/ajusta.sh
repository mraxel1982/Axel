#!/bin/bash
# ajusta.sh [planos...]: convierte cada plano dibujado en pinceladas del juego (../fit), 4 a la vez, y elige las del modo ligero
cd "$(dirname "$0")"; export PY=${PY:-python3} NT=1
g++ -O3 -march=native -ffast-math -std=c++17 -pthread -o pincel pincel.cpp || exit 1
[ $# -gt 0 ] || set -- av_a av_b con_a con_b club_a club_b tun_a tun_b aurora saturno corazon adn papel bahia bahiaF r_av r_con r_club r_sat r_tun
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c '$PY fit.py {}'; $PY fino.py
