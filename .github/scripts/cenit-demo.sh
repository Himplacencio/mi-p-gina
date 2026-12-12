#!/bin/bash
# Grabación de Cenit para los videos: abre Cenit en la pantalla virtual y hace un recorrido con el teclado
# (inicio → buscar → pestañas → agregar un acceso → tema oscuro), mientras ffmpeg graba la pantalla.
# Uso: cenit-demo.sh <carpeta>   (como usuario normal, con Xvfb en $DISPLAY a 1920x1080)
set -u
OUT="$1"; mkdir -p "$OUT"
PERFIL="$HOME/.local/share/moonos/cenit"
ventana() {  # la ventana grande de la clase pedida (Firefox también tiene ventanas ocultas chicas)
    for i in $(seq 40); do
        for w in $(xdotool search --classname "^${1:-cenit}\$" 2>/dev/null); do
            a=$(xdotool getwindowgeometry "$w" 2>/dev/null | sed -n 's/.*Geometry: \([0-9]*\)x.*/\1/p')
            [ "${a:-0}" -gt 300 ] && { echo "$w"; return; }
        done; sleep 1
    done; }
escribir() { xdotool type --delay 70 "$1"; }
marca() { echo "$(date +%s.%N) $1" >> "$OUT/momentos.txt"; }   # para calzar la voz después
cerrar() { pkill -f "firefox.*moonos/cenit"; sleep 4; pkill -9 -f "firefox.*moonos/cenit"; }

# Primera vez sin grabar: Firefox crea el perfil y deja todo listo
cenit >/dev/null 2>&1 & W=$(ventana); sleep 15; cerrar; rm -f "$PERFIL/sessionstore.jsonlz4" "$PERFIL"/sessionstore-backups/* 2>/dev/null

ffmpeg -loglevel error -f x11grab -framerate 30 -video_size 1920x1080 -i "$DISPLAY" -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p "$OUT/cenit-claro.mp4" &
FF=$!; sleep 1; : > "$OUT/momentos.txt"; marca inicio-grabacion
cenit >/dev/null 2>&1 & W=$(ventana); xdotool windowsize "$W" 1920 1080 windowmove "$W" 0 0; marca ventana; sleep 6
marca buscar; escribir "juegos gratis en steam"; sleep 1; xdotool key Return; marca resultado; sleep 6
marca pestana-nueva; xdotool key ctrl+t; sleep 3
marca direccion; xdotool key ctrl+l; escribir "moonoslinux.com"; xdotool key Return; sleep 7
marca cambiar-pestana; xdotool key ctrl+Page_Up; sleep 3; xdotool key ctrl+Page_Down; sleep 3
# (Agregar un acceso: se suma con el mouse cuando se sepa su posición exacta por las capturas)
marca fin-claro; cerrar; sleep 1; kill -INT $FF; wait $FF

echo 'user_pref("ui.systemUsesDarkTheme", 1);' > "$PERFIL/user.js"
ffmpeg -loglevel error -f x11grab -framerate 30 -video_size 1920x1080 -i "$DISPLAY" -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p "$OUT/cenit-oscuro.mp4" &
FF=$!; sleep 1
cenit >/dev/null 2>&1 & W=$(ventana); xdotool windowsize "$W" 1920 1080 windowmove "$W" 0 0; sleep 10
cerrar; sleep 1; kill -INT $FF; wait $FF; rm -f "$PERFIL/user.js"
ls -la "$OUT"
