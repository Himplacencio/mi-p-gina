#!/bin/bash
# Prueba (edición completa) los gestos de MoonOS en un celular con los tres botones: probar-gestos.sh app.apk carpeta
APK=$1; S=$2; mkdir -p "$S"; P=com.moonoslinux.inicio; Q=com.moonoslinux.prueba; n=0; AQUI=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); MAL=(); API=$(adb shell getprop ro.build.version.sdk | tr -d '\r')
. "$AQUI/comunes.sh"
adb() { timeout 60 adb "$@"; }
sis() { adb shell dumpsys activity service $P/.Sistema 2>/dev/null | grep -oE "MoonOS panel=.*" | tr -d '\r' | head -1; }
dato() { sis | grep -oE " $1=[0-9,-]+" | head -1 | cut -d= -f2; }
es() { local e; for _ in $(seq 1 16); do e=$(sis); [[ " $e " == *" $1 "* ]] && return 0; sleep .4; done; MAL+=("$2: se esperaba «$1» y está «$(grep -oE 'gestos=.*recientes=[0-9]+' <<< "$e")»"); return 1; }
encima() { local f; for _ in $(seq 1 14); do f=$(adb shell dumpsys window | tr -d '\r' | grep mCurrentFocus | tail -1); grep -qE "$1" <<< "$f" && return 0; sleep .4; done; MAL+=("$2: arriba está «$f»"); return 1; }
ajustes() { adb shell am start -W -a android.settings.SETTINGS >/dev/null; encima 'com.android.settings' "abrir los ajustes de Android"; sleep 1.5; }
negra() { local x r g b; adb exec-out screencap > "$T/p"; for x in 200 270 330 760 810 880; do read -r r g b < <(python3 "$AQUI/comparar.py" --punto $x $((2404 - ${1:-60})) "$T/p"); [ $(( ${r:-99} + ${g:-99} + ${b:-99} )) -le 30 ] || { MAL+=("$2: se ven los botones de Android (x=$x: $r $g $b)"); return; }; done; }
adb shell settings put secure enabled_accessibility_services '""'; adb uninstall $P >/dev/null; adb uninstall $Q >/dev/null; adb install -r "$APK" >/dev/null || exit 1; bash "$AQUI/prueba/construir.sh" "$T/prueba.apk" >/dev/null && adb install -r "$T/prueba.apk" >/dev/null || exit 1
[ "$API" -ge 29 ] && adb shell cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton; adb shell wm size 1080x2404; adb shell wm density 440; sleep 3; adb logcat -c; adb logcat -b crash -c; adb shell cmd package set-home-activity $P/.Inicio; adb shell am start -W -n $P/.Inicio >/dev/null
adb shell settings put secure enabled_accessibility_services $P/$P.Sistema; adb shell settings put secure accessibility_enabled 1; sleep 5; es "gestos=0" "vienen apagados"; foto con-botones
interruptor() { t keyevent HOME; sleep 2; t swipe 300 1000 300 1000 700; sleep 1.5; t tap 420 1560; sleep 2; t tap $(fila "Gestos de MoonOS"); sleep 1.2; foto "ajustes-$1"; t keyevent BACK; sleep 1.5; }
interruptor encender; es "gestos=1" "se encienden en los ajustes de MoonOS"; f=$(dato franja); echo "Franja de abajo: $f px, navegación $(adb shell settings get secure navigation_mode | tr -d '\r')"; [ "${f:-0}" -ge 80 ] || MAL+=("la franja no tapa los botones ($f px)")
sleep 2; foto inicio; quieto "el inicio con los gestos puestos"
ajustes; foto en-otra-app; negra $((f / 2)) "en otra app"; quieto "otra app con los gestos puestos"
# desde los lados se vuelve; si el dedo no llega lejos, no
t swipe 3 1000 60 1000 200; sleep 1; es "volver=0" "un roce en el lado no vuelve"; encima 'com.android.settings' "un roce no cambia de app"
adb shell "input swipe 3 1000 330 1010 900 & sleep .75; screencap /sdcard/f.raw; wait"; adb pull /sdcard/f.raw "$T/f" >/dev/null 2>&1; python3 "$AQUI/comparar.py" --png "$T/f" "$S/flecha.png"; es "volver=1" "desde la izquierda se vuelve"; encima "$P" "volver desde la izquierda"
ajustes; t swipe 1077 1000 660 1010 160; es "volver=2" "desde la derecha se vuelve"; encima "$P" "volver desde la derecha"
# desde la línea se va al inicio; ahí mismo, abre y cierra las apps
ajustes; t swipe 540 2380 540 1700 160; es "casa=1" "subir desde la línea"; encima "$P" "ir al inicio"; sleep 2; base; t swipe 540 2380 540 1700 160; abre apps-desde-la-linea; t swipe 540 2380 540 1700 160; vuelve apps-desde-la-linea
# con el dedo quieto, las apps recientes
ajustes; if [ "$API" -ge 30 ]; then adb shell 'input motionevent DOWN 540 2380; input motionevent MOVE 540 2250; input motionevent MOVE 540 2080; sleep 1; input motionevent UP 540 2080'; else t swipe 540 2380 540 2140 8000; fi; es "recientes=1" "subir y dejar el dedo quieto"; sleep 1.5; foto recientes; encima 'Recents|recents|quickstep|launcher|Launcher' "las apps recientes"; t keyevent HOME; sleep 2
# en un juego a pantalla completa o de lado, no estorban
adb shell am start -W -n $Q/.Juego >/dev/null; es "gestos=0" "a pantalla completa se quitan"; t keyevent HOME; es "gestos=1" "al salir del juego vuelven"
ajustes; adb shell settings put system accelerometer_rotation 0; adb shell settings put system user_rotation 1; es "gestos=0" "con el celular de lado se quitan"; adb shell settings put system user_rotation 0; es "gestos=1" "al enderezarlo vuelven"; sleep 1.5; negra $((f / 2)) "al enderezarlo"
# el panel sigue funcionando, y con la pantalla apagada no queda nada encima
t swipe 540 12 540 1700 260; es "panel=1" "el panel se abre con los gestos puestos"; sleep 1; foto panel; t keyevent BACK; es "puesto=0" "cerrar el panel"
t keyevent 26; es "gestos=0" "con la pantalla apagada se quitan"; t keyevent 224; sleep 1.5; adb shell wm dismiss-keyguard; t swipe 540 1900 540 500 200; es "gestos=1" "al desbloquear vuelven"
t keyevent HOME; sleep 2; t swipe 540 1500 540 700 180; sleep 1.5; t tap 540 185; sleep 2.5; foto con-teclado; t keyevent BACK; sleep .8; t keyevent BACK
interruptor apagar; es "gestos=0" "se apagan en los ajustes"; foto apagados; ajustes; foto botones-de-vuelta
adb logcat -d -s MoonOS:I > "$S/moonos.txt"; adb logcat -d -b crash > "$S/caidas.txt"; adb shell am force-stop $Q; printf '%s\n' "${MAL[@]}" > "$S/fallas.txt"
if grep -q "$P" "$S/caidas.txt"; then echo "La app se cayó:"; head -40 "$S/caidas.txt"; exit 1; fi
[ ${#MAL[@]} = 0 ] || { echo "Algo no respondió:"; printf ' - %s\n' "${MAL[@]}"; exit 1; }; echo "Los gestos funcionan"
