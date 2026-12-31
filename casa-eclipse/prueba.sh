#!/bin/bash
# prueba.sh <godot> <carpeta> <modo> [hora]: corre la casa sin pantalla y saca fotos (necesita Xvfb).
# Modos: fotos, vida, charla, voz (con CASA_VOZ=<carpeta de la voz>), siente, ayuda, micasa, plaza, trabajos, camina, camina2 y camina3
set -euo pipefail
g="$1"; d="$(realpath -m "$2")"; m="$3"; h="${4:-15}"; aqui="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$d"
# cada corrida con su propia carpeta de datos, para no tocar los recuerdos de la persona, y con un motor de mentira
export XDG_DATA_HOME="$(mktemp -d)"; trap 'rm -rf "$XDG_DATA_HOME"' EXIT
export HOME="$XDG_DATA_HOME" CASA_MOTOR="$aqui/prueba-motor.py" CASA_MODELO="$XDG_DATA_HOME/modelo.gguf" MOONOS_BIN="$aqui/../moonos/profile/airootfs/usr/local/bin"; touch "$CASA_MODELO"
timeout "${TOPE:-100}" xvfb-run -a -s "-screen 0 1600x900x24" "$g" --path "$aqui" --rendering-driver opengl3 --audio-driver Dummy -s res://prueba.gd -- "--hora=$h" "--foto=$d" "--modo=$m" 2>&1 | grep -vE "^(Godot Engine|OpenGL API|$)|V-Sync|set_use_vsync" | awk '{print} /SCRIPT ERROR|Parse Error/{e++} END{if(e) print "PRUEBA sin errores del programa MAL " e}' || true
