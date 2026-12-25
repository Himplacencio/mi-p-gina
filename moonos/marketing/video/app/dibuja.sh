#!/bin/bash
# bash dibuja.sh <pantallas> <salida> <partes> <parte> [opciones de escena.py]      dibuja su parte de las tomas 3D (PY: el Python con bpy; FPS y SOLO: opcionales)
A=$(cd "$(dirname "$0")"; pwd); PAN=$1 SAL=$2 N=$3 K=$4; shift 4; set -e
python3 "$A/plan.py" --partes "$N" --parte "$K" --fps "${FPS:-60}" --solo "$SOLO" | while read -r toma tiempos; do
  "${PY:-python3}" "$A/escena.py" --toma "$toma" --pan "$PAN" --sal "$SAL/$toma" --fps "${FPS:-60}" --t "$tiempos" --sigue 1 "$@" < /dev/null
done
