#!/bin/bash
# montar.sh <imagen.mp4> <voz.wav> <salida.mp4>: junta la imagen con la voz y una música muy baja, que baja más mientras se habla
A=$(mktemp -d); D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"); python3 "$(dirname "$0")/musica.py" "$D" $A/m.wav
ffmpeg -v error -y -i "$1" -i "$2" -i $A/m.wav -filter_complex "[1:a]aformat=channel_layouts=stereo,apad,asplit[v][k];[2:a]volume=-17dB[m];[m][k]sidechaincompress=threshold=0.03:ratio=3:attack=60:release=700[b];[v][b]amix=2:normalize=0,alimiter=limit=0.87:level=disabled[a]" -map 0:v -map "[a]" -t "$D" -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$3"; rm -r $A
