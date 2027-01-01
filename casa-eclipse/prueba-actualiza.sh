#!/bin/bash
# prueba-actualiza.sh <godot>: arma el juego y una versión 99, la sirve en este equipo y mira que se actualice sola, y que un archivo malo no cambie nada.
set -uo pipefail
g="$1"; aqui="$(cd "$(dirname "$0")" && pwd)"; t="$(mktemp -d)"; trap 'kill $w 2>/dev/null; rm -rf "$t"' EXIT; mal=0
revisa(){ if eval "$2"; then echo "PRUEBA $1 bien"; else echo "PRUEBA $1 MAL"; mal=1; fi; }
mkdir -p "$t/a" "$t/sitio" "$t/j" "$t/datos"; cp -r "$aqui" "$t/b"; sed -i 's/^const VERSION := .*/const VERSION := 99/' "$t/b/actualiza.gd"
"$g" --headless --path "$aqui" --export-release Linux "$t/j/casa-de-eclipse" >/dev/null 2>&1 & e=$!
"$g" --headless --path "$t/b" --export-pack Linux "$t/sitio/casa-99.pck" >/dev/null 2>&1; wait $e
vieja=$(sha256sum < "$t/j/casa-de-eclipse.pck" | cut -d' ' -f1); nueva=$(sha256sum < "$t/sitio/casa-99.pck" | cut -d' ' -f1)
revisa "las dos versiones se arman" '[ -s "$t/j/casa-de-eclipse.pck" ] && [ -s "$t/sitio/casa-99.pck" ] && [ $vieja != $nueva ]'
(cd "$t/sitio" && exec python3 -m http.server 8931 --bind 127.0.0.1 >/dev/null 2>&1) & w=$!
export XDG_DATA_HOME="$t/datos" CASA_ACTUALIZA="http://127.0.0.1:8931/"; unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY
juega(){ timeout 60 xvfb-run -a -s "-screen 0 640x360x24" "$t/j/casa-de-eclipse" --resolution 640x360 --rendering-driver opengl3 --audio-driver Dummy --quit-after "$1" 2>&1 | grep -E "VERSION|SCRIPT ERROR|ERROR: .*(pck|resource)"; }
huella(){ sha256sum < "$t/j/casa-de-eclipse.pck" | cut -d' ' -f1; }
juega 60; revisa "sin nada publicado no cambia" '[ $(huella) = $vieja ]'
echo "{\"version\": 99, \"nombre\": \"9.9\", \"godot\": \"4.8\", \"sha256\": \"$(printf 0%.0s {1..64})\"}" > "$t/sitio/casa.json"; juega 60
revisa "un archivo que no coincide no se usa" '[ $(huella) = $vieja ] && [ -z "$(ls "$t/j" | grep -E "parte|nuevo")" ]'
echo "{\"version\": 99, \"nombre\": \"9.9\", \"godot\": \"4.8\", \"sha256\": \"$nueva\"}" > "$t/sitio/casa.json"; juega 60
revisa "se actualiza al salir" '[ $(huella) = $nueva ] && [ -f "$t/j/casa-de-eclipse.pck.anterior" ]'
ve=$(juega 60); revisa "la nueva abre y no vuelve a bajar nada" '[ "$ve" = "VERSION 99" ] && [ $(huella) = $nueva ] && [ ! -f "$t/j/casa-de-eclipse.pck.nuevo" ]'
ls -la "$t/j" | awk '{print $5, $9}'; exit $mal
