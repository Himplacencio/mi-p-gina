#!/bin/bash
# preparar.sh <carpeta con las escenas .mp4 y .json> <salida>: saca los cuadros de cada escena, ya a su velocidad normal
mkdir -p "$2"; for f in "$1"/*.mp4; do n=$(basename "$f" .mp4); [ -s "$1/$n.json" ] || continue; v=$(python3 -c "import json;print(json.load(open('$1/$n.json'))['vel'])"); rm -rf "$2/$n"; mkdir -p "$2/$n"; cp "$1/$n.json" "$2/$n/mouse.json"
  echo "ffmpeg -v error -y -i '$f' -vf 'setpts=PTS/$v,fps=30,scale=in_color_matrix=bt601:in_range=tv:out_range=pc' -q:v 2 '$2/$n/c%05d.jpg'"; done | xargs -P 3 -I{} bash -c "{}"; du -sh "$2"
