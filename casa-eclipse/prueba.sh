#!/bin/bash
# prueba.sh <godot> <carpeta> <modo> [hora]: corre la casa sin pantalla y saca fotos (necesita Xvfb). Modos: fotos, vida, charla y camina
set -euo pipefail
g="$1"; d="$(realpath -m "$2")"; m="$3"; h="${4:-15}"; aqui="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$d"
# cada corrida con su propia carpeta de datos, para no tocar los recuerdos de la persona
export XDG_DATA_HOME="$(mktemp -d)"; trap 'rm -rf "$XDG_DATA_HOME"' EXIT
timeout "${TOPE:-100}" xvfb-run -a -s "-screen 0 1600x900x24" "$g" --path "$aqui" --rendering-driver opengl3 --audio-driver Dummy -s res://prueba.gd -- "--hora=$h" "--foto=$d" "--modo=$m" 2>&1 | grep -vE "^(Godot Engine|OpenGL API|$)|V-Sync|set_use_vsync" || true
