#!/bin/bash
# Mide cuánto gasta la app en un celular virtual ya encendido: medir.sh app.apk nombre archivo.txt   (EDICION=completa le da sus permisos)
APK=$1; P=com.moonoslinux.inicio; T=$(mktemp -d); MAL=(); AQUI=$(cd "$(dirname "$0")" && pwd); . "$AQUI/comunes.sh"
{
echo "== $2"; adb uninstall $P >/dev/null 2>&1; adb install -r "$APK" >/dev/null || exit 1
adb shell cmd package set-home-activity $P/.Inicio >/dev/null
if [ "$EDICION" = completa ]; then adb shell settings put secure enabled_accessibility_services $P/$P.Sistema; adb shell settings put secure accessibility_enabled 1; adb shell appops set $P WRITE_SETTINGS allow; adb shell cmd notification allow_listener $P/$P.Avisos; fi
mem() { adb shell dumpsys meminfo $P | tr -d '\r' > "$T/m"; echo "$1: $(grep -oE 'TOTAL PSS: +[0-9]+' "$T/m" | grep -oE '[0-9]+') KB ($(grep -E '^ +(Java Heap|Native Heap|Code|Graphics|Private Other|System):' "$T/m" | awk '{gsub(/ +/," "); print $0}' | sed -E 's/^ ?([A-Za-z ]+): ([0-9]+).*/\1 \2/' | paste -sd, ))"; }
ticks() { adb shell "cat /proc/\$(pidof $P)/stat" | awk '{print $14 + $15}'; }
gasto() { local a b q; a=$(ticks); q=$(cuadros 10); b=$(ticks); echo "$1: $q cuadros y $(( (b - a) * 10 )) ms de procesador en 10 segundos"; }
t keyevent HOME; sleep 10; mem "Memoria en el inicio"; gasto "Quieto en el inicio"
t swipe 540 1500 540 700 180; sleep 3; t keyevent BACK; sleep 2; mem "Memoria después de abrir todas las apps"
adb shell am start -W -n com.moonoslinux.prueba/.Juego --ez normal true >/dev/null; sleep 4; gasto "Con música, encima de otra app"; mem "Memoria detrás de otra app"
t keyevent HOME; sleep 9; gasto "Con música, en el inicio"; adb shell am force-stop com.moonoslinux.prueba
adb shell am start -W -a android.settings.SETTINGS >/dev/null; sleep 3; gasto "Detrás de otra app, sin música"
if [ "$EDICION" = completa ] && [ "${API:-0}" -ge 30 ]; then adb shell 'for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do cmd notification post -S bigtext -t Descarga nDescarga "Van $i de 20" >/dev/null 2>&1; done' & gasto "Con un aviso que cambia a cada rato"; wait $!; fi
t keyevent 26; sleep 6; gasto "Con la pantalla apagada"; t keyevent 224; sleep 1; adb shell wm dismiss-keyguard; sleep 1
} | tee -a "$3"
