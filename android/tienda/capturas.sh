#!/bin/bash
# Capturas de la app para la ficha de la Play Store: capturas.sh app.apk carpeta
# Necesita encendido un celular virtual con el Android libre (imagen «default»): sus íconos son del propio Android, así no salen los de otras marcas.
APK=$1; S=$2; mkdir -p "$S"; P=com.moonoslinux.inicio; AQUI=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d); n=0; MAL=()
. "$AQUI/comunes.sh"
sa() { adb exec-out screencap -p > "$S/$1.png"; }
# en español, y con una fecha cualquiera del año (en diciembre la isla cuenta los días)
adb root >/dev/null; sleep 3; adb wait-for-device; adb shell setprop persist.sys.locale es-CL; adb shell "stop; start"; sleep 25; adb wait-for-device; for _ in $(seq 1 40); do [ "$(adb shell getprop init.svc.bootanim | tr -d '\r')" = stopped ] && break; sleep 3; done; sleep 12
adb shell wm size 1080x2280; adb shell wm density 440; adb shell settings put global auto_time 0; adb shell settings put system time_12_24 24; adb shell date 012010282027.00 >/dev/null; adb shell cmd uimode night yes >/dev/null; adb shell dumpsys battery unplug; adb shell dumpsys battery set level 82
# sin los tres botones de Android y sin las apps de prueba que trae el celular virtual
adb shell cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.gestural; for a in org.chromium.webview_shell com.android.quicksearchbox com.android.stk; do adb shell pm disable-user --user 0 $a; done; sleep 4
adb install -r "$APK" || exit 1; adb shell cmd package set-home-activity $P/.Inicio; t keyevent HOME; sleep 6; sa prueba
sa 1-inicio
t swipe 540 1400 540 600 180; sleep 2.5; sa 2-apps; t keyevent BACK; sleep 2
t swipe 800 1200 300 1200 160; sleep 2.5; t swipe 760 1000 380 1000 140; sleep 2.5; sa 3-fondos; t keyevent BACK; sleep 2
t tap 960 45; sleep 2.5; sa 4-controles; t tap 540 210; sleep 2; sa 5-monitor; t keyevent BACK; sleep 2
adb shell "input motionevent DOWN 130 2130; for x in 190 250 320 390 460 530 600 610 615; do input motionevent MOVE \$x 2130; done"; sleep 1; sa 6-dock; adb shell input motionevent UP 600 1400; sleep 2
t tap 540 60; sleep 2; sa 7-isla; sleep 7
a_ajustes 1560; sleep 1; sa 8-ajustes; t tap $(fila "Aligerar el celular"); sleep 3; sa 9-aligerar; adb shell dumpsys activity $P/.Inicio | grep -E "MoonOS|«" | head -5; adb logcat -d -b crash | grep -A12 "$P"; ls -la "$S"; [ ${#MAL[@]} = 0 ] || printf ' - %s\n' "${MAL[@]}"
