#!/bin/bash
# prueba-lanzador.sh <carpeta de armar.sh>: el lanzador de MoonOS (moonos-casa-eclipse) descarga el juego, lo abre, no acepta un archivo cambiado, deja que el
# juego se actualice solo y cambia el motor cuando hace falta. Todo contra un sitio de mentira en este equipo. Necesita Xvfb, python3-pyqt6 y OpenGL por programa.
set -uo pipefail
s="$(cd "$1" && pwd)"; aqui="$(cd "$(dirname "$0")" && pwd)"; L="$aqui/../moonos/profile/airootfs/usr/local/bin/moonos-casa-eclipse"; t="$(mktemp -d)"; trap 'kill $w 2>/dev/null; rm -rf "$t"' EXIT; mal=0
revisa(){ if eval "$2"; then echo "PRUEBA $1 bien"; else echo "PRUEBA $1 MAL"; mal=1; fi; }
mkdir -p "$t/sitio" "$t/datos"; for f in "$s"/*; do ln -s "$f" "$t/sitio/"; done; rm "$t/sitio/casa.json"; cp "$s/casa.json" "$t/buena.json"
(cd "$t/sitio" && exec python3 -m http.server 8932 --bind 127.0.0.1 >"$t/pedidos" 2>&1) & w=$!
export XDG_DATA_HOME="$t/datos" CASA_ACTUALIZA="http://127.0.0.1:8932/" CASA_ACEPTA=1 QT_QPA_PLATFORM=offscreen GALLIUM_DRIVER=llvmpipe; unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY
C="$t/datos/moonos/casa-eclipse"; sleep 1
abre(){ timeout 70 xvfb-run -a -s "-screen 0 800x500x24" python3 "$L" --resolution 640x360 --rendering-driver opengl3 --audio-driver Dummy --quit-after "${1:-60}" 2>&1; }
h(){ sha256sum < "$1" | cut -d' ' -f1; }
cambia(){ python3 -I - "$t/buena.json" "$t/sitio/casa.json" "$1" <<'P'
import json,sys
d=json.load(open(sys.argv[1]));exec(sys.argv[3]);json.dump(d,open(sys.argv[2],"w"))
P
}
revisa "sin nada publicado avisa y no deja nada a medias" '! python3 "$L" --descargar 2>/dev/null && [ ! -e "$C/casa-de-eclipse" ]'
cambia 'd["programa"]["sha256"]="0"*64'
revisa "un archivo cambiado no se instala" '! python3 "$L" --descargar 2>/dev/null && [ ! -e "$C/casa-de-eclipse" ]'
cambia 'pass'; sale=$(abre)
revisa "descarga con su ventana y abre el juego" 'grep -q "^VERSION" <<<"$sale" && ! grep -q "SCRIPT ERROR" <<<"$sale" && [ -x "$C/casa-de-eclipse" ]'
: > "$t/pedidos"; cp "$C/casa-de-eclipse.pck" "$t/v.pck"; printf x >> "$t/v.pck"; cp "$t/v.pck" "$t/sitio/casa-99.pck"
cambia "d['version']=99;d['sha256']='$(h "$t/v.pck")'"; abre >/dev/null
revisa "el juego se actualiza solo, sin bajar todo de nuevo" '[ $(h "$C/casa-de-eclipse.pck") = $(h "$t/v.pck") ] && ! grep -q "tar.xz" "$t/pedidos"'
echo viejo > "$C/motor.sha256"; mkdir "$C/voz"; cambia 'pass'; abre >/dev/null
revisa "si cambia el motor lo pone al cerrar y respeta la voz" '[ -d "$C/voz" ] && [ "$(cat "$C/motor.sha256")" = "$(h "$C/casa-de-eclipse")" ] && cmp -s "$C/casa-de-eclipse.pck" "$s"/casa-[0-9]*.pck'
kill $w; w=; sale=$(abre); revisa "sin internet se juega igual" 'grep -q "^VERSION" <<<"$sale"'
exit $mal
