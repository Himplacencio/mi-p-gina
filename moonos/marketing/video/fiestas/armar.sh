#!/bin/bash
# Junta las tomas 3D, las escenas planas y el sonido: armar.sh <3d> <2d> <sonido.wav> <salida.mp4> [fps=60] [calidad=16]
set -e
A=$(realpath "$1") B=$(realpath "$2") W=$3 O=$4 F=${5:-60} Q=${6:-16}; T=$(mktemp -d); P=$((60 / F))
i=0
# tramo: desde, hasta (en cuadros de 60 por segundo), de dónde sale
for x in "0 360 3d" "360 810 2d" "810 900 3d" "900 960 2d" "960 1080 3d" "1080 1410 2d"; do
  read -r d h q <<< "$x"; i=$((i + 1))
  for ((f = d; f < h; f += P)); do
    k=$(printf %05d $f); s="$B/$k.jpg"; [ $q = 3d ] && s="$A/$k.png"
    [ -s "$s" ] || { echo "Falta el cuadro $k ($q)"; exit 1; }
    ln -s "$s" "$T/$i-$(printf %05d $(((f - d) / P))).${s##*.}"
  done
  if [ $q = 3d ]; then e=png; v="format=gbrp,split[a][b];[b]curves=all='0/0 0.80/0 1/0.85',gblur=sigma=18:steps=3[c];[a][c]blend=all_mode=screen:all_opacity=0.42"   # el resplandor de las luces
  else e=jpg; v="format=gbrp"; fi
  ffmpeg -hide_banner -loglevel error -y -framerate "$F" -i "$T/$i-%05d.$e" -filter_complex "[0:v]${v}[v]" -map "[v]" -c:v ffv1 "$T/$i.mkv"
  echo "file '$T/$i.mkv'" >> "$T/lista.txt"
done
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$T/lista.txt" -i "$W" \
  -vf "noise=alls=2:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -map 0:v -map 1:a -c:v libx264 -preset slow -crf "$Q" -r "$F" \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t 23.5 -movflags +faststart "$O"
rm -rf "$T"; ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,nb_frames,duration -of csv=p=0 "$O"
