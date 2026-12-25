#!/bin/bash
# bash juntar.sh <tomas 3D> <pantallas> <sonido.wav> <salida.mp4> [ancho] [cuadros por segundo] [calidad]      Monta el video por tramos y le pone el sonido.
set -e
A=$(cd "$(dirname "$0")"; pwd); D3=$1 PAN=$2 SON=$3 SAL=$4 AN=${5:-1080} FPS=${6:-60} CRF=${7:-17}; TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT; PY=${PY:-python3}
read -r TOTAL P < <(cd "$A"; "$PY" -c "from ritmo import DUR, rejilla; print(round(DUR * rejilla($FPS)), rejilla($FPS) // $FPS)"); N=${TRAMOS:-24}; export A D3 PAN AN FPS TMP PY
for i in $(seq 0 $((N - 1))); do echo "$(printf %02d $i) $((TOTAL * i / N)):$((TOTAL * (i + 1) / N))"; done | xargs -P "${A_LA_VEZ:-4}" -L 1 bash -c '"$PY" "$A/montar.py" --d3 "$D3" --pan "$PAN" --ancho "$AN" --fps "$FPS" --cuadros "$1" --sal "$TMP/$0.mkv" < /dev/null'
for f in "$TMP"/*.mkv; do echo "file '$f'"; done > "$TMP/lista.txt"; test "$(wc -l < "$TMP/lista.txt")" -eq "$N"
ffmpeg -v error -y -f concat -safe 0 -i "$TMP/lista.txt" -i "$SON" -map 0:v -map 1:a -c:v libx264 -preset slow -crf "$CRF" -pix_fmt yuv420p -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$SAL"
Q=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$SAL"); echo "video: $Q cuadros, $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SAL") s, $(du -h "$SAL" | cut -f1)"; test "$Q" -eq $(((TOTAL + P - 1) / P))
