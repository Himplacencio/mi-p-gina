#!/bin/bash
# preparar.sh <escenas grabadas> <capturas de la casa de Eclipse> <salida>: junta el material de video.html
# Las escenas (.mp4 y .json) son las de moonos-video-que-distro.yml; ventana.png es el cuadro 11,5 s de «ventanas».
E="$1" C="$2" M="$3" R="$(cd "$(dirname "$0")/../../.." && pwd)"; T="$R/test-results"; mkdir -p "$M/c"
cp "$C"/{2-casa,3-adentro,6-eclipse}.png "$M/"; cp "$T/12-bloqueo.png" "$M/bloqueo.png"; cp "$R/marketing/arranque-arreglado/falla-uefi.png" "$M/falla.png"
cp "$T/calamares-uefi/3-instalando-01.png" "$M/i1.png"; cp "$T/calamares-uefi/4-calamares-final.png" "$M/i2.png"; cp "$T/calamares-bios/2-calamares-bienvenida.png" "$M/v-bios.png"
cp "$T/calamares-dual-uefi/2-calamares-junto-a-windows-elegida.png" "$M/v-dual-uefi.png"; cp "$T/calamares-dual-bios/2-calamares-instalando.png" "$M/v-dual-bios.png"
ffmpeg -v error -y -ss 11.5 -i "$E/ventanas.mp4" -frames:v 1 "$M/ventana.png"
for n in escritorio ventanas dock fondos; do v=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['vel'])" "$E/$n.json"); mkdir -p "$M/c/$n"; ffmpeg -v error -y -i "$E/$n.mp4" -vf "setpts=PTS/$v,fps=30,scale=in_color_matrix=bt601:in_range=tv:out_range=pc" -q:v 3 "$M/c/$n/%04d.jpg"; done
echo "Faltan a mano: menu.png (captura del menú de pantallas) y otra.jpg (miniatura del video que se recomienda al final)"
