#!/bin/bash
# Prueba la edición completa (panel propio y barra en todas las apps): probar-completa.sh app.apk carpeta
APK=$1; S=$2; mkdir -p "$S"; P=com.moonoslinux.inicio; n=0; AQUI=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); MAL=(); API=$(adb shell getprop ro.build.version.sdk | tr -d '\r')
. "$AQUI/comunes.sh"
# ninguna orden puede quedarse pegada: a los 40 segundos se corta y queda anotada
adb() { case "$*" in *"screenrecord --"*|install*) command adb "$@"; return;; esac; timeout 40 adb "$@"; local r=$?; [ $r = 124 ] && { echo "Se quedó pegado: adb $*" >&2; echo "se quedó pegado: adb $*" >> "$T/pegados"; }; return $r; }
sis() { adb shell dumpsys activity service $P/.Sistema 2>/dev/null | grep -oE "MoonOS panel=.*" | tr -d '\r' | head -1; }
es() { local e; for _ in $(seq 1 16); do e=$(sis); [[ " $e " == *" $1 "* ]] && return 0; sleep .4; done; MAL+=("$2: se esperaba «$1» y está «$e»"); return 1; }
donde() { sis | grep -oE " $1=[0-9]+,[0-9]+" | cut -d= -f2 | tr , ' '; }
vale() { local v; for _ in $(seq 1 16); do v=$(adb shell settings get $1 $2 | tr -d '\r'); [ "$v" != "$3" ] && return 0; sleep .4; done; MAL+=("tocar $4 no cambió nada ($2 sigue en $v)"); return 1; }
como() { { echo "== $1  $(adb shell date +%T | tr -d '\r')"; adb shell dumpsys window | tr -d '\r' | grep -m1 mCurrentFocus; [ "$API" -ge 33 ] && adb shell dumpsys activity service com.android.systemui/.SystemUIService NotificationPanelViewController 2>/dev/null | tr -d '\r' | grep -E "^ *(mExpandedFraction|mTracking|mClosing|mExpandedHeight|mBarState|isFullyCollapsed|mIsFullWidth|mTouchDisabled|mPanelExpanded|mExpanding|isFullyExpanded)" | tr -s ' ' | paste -sd' '; } >> "$S/sombra.txt"; }
solo() { como "$1"; local f; for _ in 1 2 3 4 5 6; do f=$(adb shell dumpsys window | tr -d "\r" | grep -m1 mCurrentFocus); case "$f" in *NotificationShade*|*StatusBar*) sleep .5;; *) return;; esac; done; MAL+=("$1: el panel de Android quedó abierto detrás"); foto "sombra-$n"; }
baja() { t swipe 540 12 540 1700 260; }
adb install -r "$APK" || exit 1
bash "$AQUI/prueba/construir.sh" "$T/prueba.apk" && adb install -r "$T/prueba.apk" || exit 1
adb shell wm size 1080x2404; adb shell wm density 440; adb shell cmd overlay enable com.android.internal.display.cutout.emulation.tall >/dev/null 2>&1; sleep 3; adb logcat -c; adb logcat -b crash -c; adb shell cmd uimode night yes >/dev/null
# los permisos que la persona da en los ajustes del celular
adb shell cmd package set-home-activity $P/.Inicio; adb shell am start -W -n $P/.Inicio >/dev/null; sleep 3; foto falta-el-panel; t tap 480 1960; sleep 2; [ -n "$(fila "Panel y barra")" ] || MAL+=("el aviso «Activar la barra y el panel» no abre la guía"); t keyevent BACK; sleep 1.5; t swipe 300 1000 300 1000 700; sleep 1.5; t tap 420 1560; sleep 2; foto ajustes; t tap $(fila "Panel de MoonOS"); sleep 2.5; foto guia-sin-permisos; t keyevent BACK; sleep 1; t keyevent BACK
adb shell settings put secure enabled_accessibility_services $P/$P.Sistema; adb shell settings put secure accessibility_enabled 1; adb shell appops set $P WRITE_SETTINGS allow; if [ "$API" -ge 28 ]; then adb shell cmd notification allow_listener $P/$P.Avisos; else adb shell settings put secure enabled_notification_listeners $P/$P.Avisos; fi; sleep 4
if [ "$API" -ge 30 ]; then for k in "Ana|¿Jugamos en la noche? Ya instalé MoonOS en el notebook y quedó buenísimo, después te muestro" "Correo|Tu pedido va en camino" "Discord|Quantum: subí la barra nueva"; do adb shell "cmd notification post -S bigtext -t '${k%%|*}' 'n${k%%|*}' '${k#*|}'" >/dev/null 2>&1; done; fi
adb shell screenrecord --bit-rate 12000000 --time-limit 170 /sdcard/v.mp4 & V=$!; sleep 2
es "tira=2" "en la pantalla de inicio, solo el borde"; es "oculta=1" "en el inicio no se ve la barra de Android"
adb shell am start -W -a android.settings.SETTINGS >/dev/null; es "tira=1" "la barra de MoonOS encima de otra app"; es "oculta=0" "sabe que la app no está en pantalla completa"; sleep 1.5; foto barra-en-otra-app; quieto "la barra encima de otra app"
baja; es "panel=1" "deslizar desde arriba abre el panel de MoonOS"; es "x=100" "el panel baja entero"; como "primer panel"; sleep 1.2; foto panel
a=$(adb shell settings get global wifi_on | tr -d '\r'); t tap $(donde wifi); vale global wifi_on "$a" "Wi-Fi"; sleep 1; foto panel-wifi; t tap $(donde wifi)
if [ "$API" -ge 33 ]; then a=$(adb shell settings get global bluetooth_on | tr -d '\r'); t tap $(donde bluetooth); vale global bluetooth_on "$a" "Bluetooth"; t tap $(donde bluetooth); fi
a=$(adb shell settings get system accelerometer_rotation | tr -d '\r'); t tap $(donde giro); vale system accelerometer_rotation "$a" "Giro"
read -r x y < <(donde brillo); a=$(adb shell settings get system screen_brightness | tr -d '\r'); t swipe $((x - 150)) $y $((x + 120)) $y 300; vale system screen_brightness "$a" "el brillo"; sleep 1; foto panel-cambiado
if [ "$API" -ge 30 ]; then c=$(sis | grep -oE "avisos=[0-9]+" | cut -d= -f2); [ "${c:-0}" -ge 3 ] || MAL+=("los avisos no llegan al panel (hay ${c:-0})"); read -r x y < <(donde aviso); t swipe 300 $y 1000 $y 160; es "avisos=$((c - 1))" "deslizar un aviso lo borra"; sleep .8; foto aviso-borrado; fi
t keyevent BACK; es "puesto=0" "la tecla atrás cierra el panel"; solo "al cerrar con atrás"
baja; es "x=100" "el panel se vuelve a abrir"; como "segundo panel"; read -r x y < <(donde tirador); t swipe $x $y $x 700 260; es "puesto=0" "empujarlo hacia arriba desde el borde lo cierra"
baja; es "x=100" "el panel se abre otra vez"; read -r x y < <(donde brillo); t swipe 540 $((y - 110)) 540 $((y - 700)) 400; es "puesto=0" "empujarlo un poco hacia arriba también lo cierra"
# varias veces, porque a Android a veces se le olvida guardar el suyo
if [ "$API" -ge 28 ]; then for v in 1 2 3 4; do adb shell cmd statusbar expand-notifications; es "panel=1" "si se abre el panel de Android, sale el nuestro ($v)"; sleep 1.5; [ $v = 1 ] && foto en-vez-del-de-android; t keyevent BACK; es "puesto=0" "cerrar ese panel ($v)"; solo "después de cambiarlo por el nuestro ($v)"; done; fi
t keyevent HOME; es "tira=2" "al volver al inicio"; sleep 2; foto inicio; baja; es "panel=1" "el panel en la pantalla de inicio"; sleep 1.5; foto panel-en-inicio; t keyevent HOME; es "puesto=0" "la tecla de inicio lo cierra"; solo "en el inicio"
adb shell am start -W -a android.settings.SETTINGS >/dev/null; es "tira=1" "otra vez en una app"; a=$(adb shell settings get system accelerometer_rotation | tr -d '\r'); adb shell settings put system accelerometer_rotation 0; adb shell settings put system user_rotation 1; sleep 3; foto app-de-lado; t swipe 1200 6 1200 900 260; es "x=100" "el panel con el celular de lado"; sleep 1.2; foto panel-de-lado; t keyevent BACK; es "puesto=0" "cerrar el panel de lado"; adb shell settings put system user_rotation 0; sleep 3
# un juego a pantalla completa que además pone música
adb shell am start -W -n com.moonoslinux.prueba/.Juego >/dev/null; es "tira=2" "en un juego a pantalla completa la barra se esconde"; es "oculta=1" "reconoce la pantalla completa"; sleep .5; foto juego
t swipe 540 6 540 1700 260; es "x=100" "el panel sobre un juego"; es "musica=2" "la música sale en el panel"; sleep 1; foto musica; t tap $(donde pausa); es "musica=1" "el botón de pausa funciona"; read -r x y < <(donde pausa); t tap $((x + 124)) $y; sleep 1.5; foto musica-siguiente; t keyevent BACK; es "puesto=0" "cerrar el panel sobre el juego"; solo "en el juego"; es "tira=2" "el juego sigue a pantalla completa"
adb shell am force-stop com.moonoslinux.prueba; adb shell am start -W -a android.settings.SETTINGS >/dev/null; es "tira=1" "al salir del juego vuelve la barra"
# con música sonando de verdad, la isla se mueve un poco, pero sin dibujar todo a cada rato
adb shell am start -W -n com.moonoslinux.prueba/.Juego --ez normal true >/dev/null; es "tira=1" "la barra encima de la app que pone música"; sleep 3; foto musica-en-otra-app; q=$(cuadros 8); echo "Con música: $q cuadros en 8 segundos"; [ "${q:-999}" -ge 8 ] && [ "$q" -le 60 ] || MAL+=("con música, la barra se dibujó $q veces en 8 segundos (entre 8 y 60)"); adb shell am force-stop com.moonoslinux.prueba; adb shell am start -W -a android.settings.SETTINGS >/dev/null
# bloqueado con un PIN de verdad: nada nuestro puede quedar encima
adb shell locksettings set-disabled false >/dev/null; adb shell locksettings set-pin 1234 >/dev/null; sleep 1; t keyevent 26; sleep 2; es "tira=0" "con la pantalla apagada no va nada nuestro encima"; t keyevent 224; sleep 2.5; foto bloqueado; es "tira=0" "con el celular bloqueado no va nada nuestro encima"; t swipe 540 12 540 1700 260; sleep 1.5; es "puesto=0" "bloqueado, el panel no se abre"; foto bloqueado-deslizando
adb shell wm dismiss-keyguard; sleep 2; t text 1234; t keyevent 66; sleep 2; adb shell am start -W -a android.settings.SETTINGS >/dev/null; es "tira=1" "al desbloquear vuelve"; adb shell locksettings clear --old 1234 >/dev/null; sleep 1
adb shell am start -W -n $P/.Inicio >/dev/null; sleep 2; t swipe 300 1000 300 1000 700; sleep 1.5; t tap 420 1560; sleep 2; t tap $(fila "Panel de MoonOS"); sleep 2.5; foto guia-lista
adb shell pkill -2 screenrecord; wait $V; sleep 1; adb pull /sdcard/v.mp4 "$S/recorrido.mp4" >/dev/null
adb shell dumpsys meminfo $P | grep -E "TOTAL PSS|TOTAL:" | tee "$S/fluidez.txt"; adb logcat -d -b crash > "$S/caidas.txt"; adb logcat -d | grep -E "$P|AndroidRuntime| MoonOS *:|transfer touch" | tail -150 > "$S/registro.txt"; [ -f "$T/pegados" ] && while read -r l; do MAL+=("$l"); done < "$T/pegados"; printf '%s\n' "${MAL[@]}" > "$S/fallas.txt"
if grep -q "$P" "$S/caidas.txt"; then echo "La app se cayó:"; head -40 "$S/caidas.txt"; exit 1; fi
[ ${#MAL[@]} = 0 ] || { echo "Algo no respondió:"; printf ' - %s\n' "${MAL[@]}"; exit 1; }; echo "El panel propio funciona y no se cae"
