#!/bin/bash
# Prueba la app en un celular virtual ya encendido: probar.sh app.apk carpeta
# Toca todo como lo haría una persona, guarda capturas y un video, y falla si la app se cae.
APK=$1; S=$2; mkdir -p "$S"; P=com.moonoslinux.inicio; n=0
foto() { n=$((n + 1)); adb exec-out screencap -p > "$S/$(printf %02d $n)-$1.png"; }
t() { adb shell input "$@"; }
adb install -r "$APK" || exit 1
adb shell wm size 1080x2404; adb shell wm density 440; adb shell cmd overlay enable com.android.internal.display.cutout.emulation.tall >/dev/null 2>&1; sleep 3; adb logcat -c; adb logcat -b crash -c
adb shell cmd uimode night yes >/dev/null; adb shell am start -W -n $P/.Inicio >/dev/null; sleep 4; foto recien-instalada          # con el aviso para ponerla de inicio
adb shell cmd package set-home-activity $P/.Inicio; t keyevent HOME; sleep 4; foto escritorio
adb shell screenrecord --bit-rate 12000000 --time-limit 100 /sdcard/v.mp4 & V=$!; sleep 1
t swipe 540 1500 540 700 180; sleep 1.6; foto apps; t tap 540 185; sleep 1.2; t text se; sleep 1.2; foto buscar; t keyevent BACK; sleep .7; t keyevent BACK; sleep .7; t keyevent BACK; sleep 1.2
adb shell "input motionevent DOWN 130 2250; for x in 190 250 320 390 460 530 600 680 760 840 900 820 740 660 600; do input motionevent MOVE \$x 2250; done"; sleep .4; foto dock; adb shell input motionevent UP 600 1500; sleep .8
t tap 420 2250; sleep 2.5; foto app-abierta; t keyevent HOME; sleep 1.5; foto de-vuelta
t swipe 300 1300 300 1300 700; sleep 1; foto menu; t keyevent BACK; sleep .8
t swipe 800 1300 300 1300 160; sleep 1.5; foto fondos; t swipe 760 1050 380 1050 140; sleep 1.2; foto fondos-2; t tap 540 1050; sleep 2.2; foto fondo-nuevo
t tap 800 60; sleep 1.2; foto controles; t tap 540 210; sleep 1.2; foto monitor; t tap 860 210; sleep 1; foto juegos; t tap 540 1700; sleep .8
t tap 335 75; sleep 1.2; foto isla; t tap 335 240; sleep 1.5; foto cuenta; t tap 540 1840; sleep 3.2; foto fuegos; t keyevent BACK; sleep 1
t swipe 300 1000 300 1000 700; sleep .8; t tap 420 1560; sleep 1.4; foto ajustes; t keyevent BACK; sleep .8; t swipe 300 900 300 1500 160; sleep 1.4; foto notificaciones; t keyevent BACK; sleep .8
adb shell pkill -2 screenrecord; wait $V; sleep 1; adb pull /sdcard/v.mp4 "$S/recorrido.mp4" >/dev/null
adb shell dumpsys gfxinfo $P | grep -E "Total frames|Janky|percentile" | head -8 | tee "$S/fluidez.txt"; adb shell dumpsys meminfo $P | grep -E "TOTAL PSS|TOTAL:" | tee -a "$S/fluidez.txt"
adb logcat -d -b crash > "$S/caidas.txt"; adb logcat -d | grep -E "$P|AndroidRuntime" | tail -150 > "$S/registro.txt"
if grep -q "$P" "$S/caidas.txt"; then echo "La app se cayó:"; head -40 "$S/caidas.txt"; exit 1; fi
adb shell pidof $P >/dev/null || { echo "La app no sigue viva"; exit 1; }; echo "Sin caídas"
