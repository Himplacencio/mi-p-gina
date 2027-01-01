#!/bin/bash
# prueba.sh <carpeta>: con Windows ya preparado, abre Word, Excel y PowerPoint en una pantalla de mentira y saca fotos. Corre en un contenedor de Arch con --net host.
d="$1"; export DISPLAY=:7 LANG=es_MX.UTF-8; mkdir -p "$d"; Xvfb :7 -screen 0 1600x900x24 >/dev/null 2>&1 & sleep 2; openbox >/dev/null 2>&1 & xsetroot -solid '#1d3050'
foto() { import -window root "$d/$1.png"; xwininfo -root -tree | grep -i "moonos-" | head -20 > "$d/$1.txt"; cat "$d/$1.txt"; }
mkdir -p "$HOME/Documentos"; printf 'producto,precio\npan,10\nqueso,25\n' > "$HOME/Documentos/compras.csv"
for a in word excel powerpoint; do echo "== $a"; python3 "$(dirname "$0")/moonos-oficina" abrir $a > "$d/$a.log" 2>&1 & p=$!; for s in 30 60 90; do sleep 30; foto "$a-$s"; done; tail -15 "$d/$a.log"; kill $p; pkill xfreerdp; sleep 8; done
echo "== archivo"; python3 "$(dirname "$0")/moonos-oficina" abrir excel "$HOME/Documentos/compras.csv" > "$d/archivo.log" 2>&1 & sleep 60; foto archivo; tail -5 "$d/archivo.log"
