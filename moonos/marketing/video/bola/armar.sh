#!/bin/bash
# Junta los cuadros, los textos y el sonido: armar.sh <cuadros> <textos> <sonido.wav> <salida.mp4> [fps=60] [calidad=16]
set -e
C=$1 T=$2 W=$3 O=$4 F=${5:-60} Q=${6:-16}
ffmpeg -hide_banner -loglevel error -y -framerate "$F" -pattern_type glob -i "$C/*.png" -framerate "$F" -pattern_type glob -i "$T/*.png" -i "$W" \
  -filter_complex "[0:v]format=gbrp[f];[1:v]format=gbrap[t];[f][t]overlay=format=gbrp:shortest=1,noise=alls=2:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" \
  -map "[v]" -map 2:a -c:v libx264 -preset slow -crf "$Q" -r "$F" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t 19.2 -movflags +faststart "$O"
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,nb_frames,duration -of csv=p=0 "$O"
