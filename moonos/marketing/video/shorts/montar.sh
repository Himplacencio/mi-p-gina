#!/bin/bash
# montar.sh <partes.txt> <voz.wav> <musica.wav> <salida.mp4>: junta la imagen con la voz y la música propia (../que-distro/musica.py), muy baja bajo la voz
D=$(sed "s/^file '\(.*\)'/\1/" "$1" | while read -r f; do ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"; done | paste -sd+ | bc)
ffmpeg -v error -y -f concat -safe 0 -i "$1" -i "$2" -i "$3" -filter_complex "[1:a]aformat=channel_layouts=stereo,apad,asplit[v][k];[2:a]volume=0.16,afade=t=out:st=$(echo "$D-0.8" | bc):d=0.8[m];[m][k]sidechaincompress=threshold=0.03:ratio=3:attack=60:release=700[b];[v][b]amix=2:normalize=0,alimiter=limit=0.87:level=disabled[a]" -map 0:v -map "[a]" -t "$D" -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$4"
