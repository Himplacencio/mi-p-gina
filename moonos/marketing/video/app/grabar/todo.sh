#!/bin/bash
# TRABAJO=… ICONOS=… bash todo.sh <pantallas> [cuadros por segundo=60]      Graba todas las pantallas del video: fotos .png y clips en <pantallas>/<clip>/00001.jpg.
set -e
A=$(cd "$(dirname "$0")"; pwd); P=${1:?}; mkdir -p "$P" "$TRABAJO/sal" "$TRABAJO/log"
una() {  # nombre y opciones
  local n=$1; shift; echo "graba $n"; timeout 900 bash "$A/graba.sh" clip="$n" "$@" > "$TRABAJO/log/$n.txt" 2>&1 && grep -q '^OK' "$TRABAJO/log/$n.txt" || { echo "$n: falló"; tail -30 "$TRABAJO/log/$n.txt"; return 1; }
  [ -f "$TRABAJO/sal/$n.mp4" ] || return 0
  mkdir -p "$P/$n"; ffmpeg -v error -y -i "$TRABAJO/sal/$n.mp4" -q:v 2 -pix_fmt yuvj444p "$P/$n/%05d.jpg" < /dev/null; rm "$TRABAJO/sal/$n.mp4"; echo "$n: $(ls "$P/$n" | wc -l) cuadros"
}
export -f una; export A P
C="fps=${2:-60} sal=$TRABAJO/sal"; F="fotos=0 sal=$P"; Z="escala=1.6 $C"
printf '%s\n' "casas $F" "dias $F" "limpia fondo=eclipse $F" "iconos fondo=eclipse ladoicono=460 escala=2 $F" "apps $C" "fondos $C" "centro $C" "cuenta $C" "cambios $C" \
  "cerca-centro fondo=aurora ladoicono=300 $Z" "cerca-dock fondo=rojo ladoicono=380 $Z" "cerca-buscar fondo=atardecer ladoicono=300 $Z" "cerca-isla fondo=bosque ladoicono=300 $Z" | xargs -P "${A_LA_VEZ:-3}" -I{} bash -c 'set -o pipefail; una {}'
