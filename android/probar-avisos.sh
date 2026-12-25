#!/bin/bash
# Prueba (edición completa) que un aviso nuevo se vea arriba, lo asome Android o MoonOS: probar-avisos.sh app.apk carpeta
APK=$1; S=$2; mkdir -p "$S"; P=com.moonoslinux.inicio; Q=com.moonoslinux.prueba; n=0; AQUI=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); MAL=(); API=$(adb shell getprop ro.build.version.sdk | tr -d '\r')
. "$AQUI/comunes.sh"
adb() { timeout 60 adb "$@"; }
sis() { adb shell dumpsys activity service $P/.Sistema 2>/dev/null | grep -oE "MoonOS panel=.*" | tr -d '\r' | head -1; }
dato() { sis | grep -oE " $1=[0-9,]+" | head -1 | cut -d= -f2; }
es() { local e; for _ in $(seq 1 16); do e=$(sis); [[ " $e " == *" $1 "* ]] && return 0; sleep .4; done; MAL+=("$2: se esperaba «$1» y está «$e»"); return 1; }
adb shell settings put secure enabled_accessibility_services '""'; adb uninstall $P >/dev/null; adb uninstall $Q >/dev/null; adb install -r "$APK" >/dev/null || exit 1
bash "$AQUI/prueba/construir.sh" "$T/prueba.apk" >/dev/null && adb install -r "$T/prueba.apk" >/dev/null || exit 1; [ "$API" -ge 33 ] && adb shell pm grant $Q android.permission.POST_NOTIFICATIONS
adb shell wm size 1080x2404; adb shell wm density 440; sleep 2; adb logcat -c; adb logcat -b crash -c; adb shell cmd package set-home-activity $P/.Inicio; adb shell am start -W -n $P/.Inicio >/dev/null
adb shell settings put secure enabled_accessibility_services $P/$P.Sistema; adb shell settings put secure accessibility_enabled 1; if [ "$API" -ge 28 ]; then adb shell cmd notification allow_listener $P/$P.Avisos; else adb shell settings put secure enabled_notification_listeners $P/$P.Avisos; fi; sleep 5; es "panel=0" "el servicio está puesto"
adb shell am broadcast -f 0x10000020 -n $Q/.Manda --ei importa 2 --es titulo Nada --es texto Nada >/dev/null; sleep 1          # la primera vez Android tarda en encender la app
donde() { if [ "$1" = app ]; then adb shell am start -W -n $Q/.Juego --ez normal true >/dev/null; else t keyevent HOME; fi; sleep 2.5; }
manda() { adb shell "am broadcast -f 0x10000020 -n $Q/.Manda --ei importa $1 --ei id $2 --es titulo '$3' --es texto '$4' $5" >/dev/null; }
# cuánto cambió la parte de arriba de la pantalla, debajo de la barra, en cada momento
mira() { adb shell 'for i in 1 2 3 4; do screencap /sdcard/a$i.raw; sleep .6; done'; local r= i; for i in 1 2 3 4; do adb pull /sdcard/a$i.raw "$T/a$i" >/dev/null 2>&1; r="$r $(python3 "$AQUI/comparar.py" --franja 180 330 "$T/sin" "$T/a$i" | cut -d. -f1)"; done; echo $r; }
id=10
# aviso <nombre> <app|inicio> <importancia> <1 si se tiene que ver> <qué hacer justo antes>
aviso() {
    adb shell am force-stop $Q; donde $2; adb exec-out screencap > "$T/sin"; id=$((id + 1)); eval "$5"; adb logcat -c; manda $3 $id "Ana $id" "¿Jugamos en la noche?"; sleep .7; local v x s=0; v=$(mira); x=$(sis); for q in $v; do [ "$q" -ge 15 ] && s=$((s + 1)); done
    echo "Aviso «$1» ($2, importancia $3): se ve en $s de 4 capturas ($v) · $(grep -oE 'panel=[01]|asoma=[0-9]|suyos=[0-9]+|nuestros=[0-9]+' <<< "$x" | tr '\n' ' ')· $(adb logcat -d -s MoonOS:I | grep -cE 'guarda el de Android') veces se guardó lo de Android"
    python3 "$AQUI/comparar.py" --png "$T/a2" "$S/$1-$2.png"; [[ " $x " == *" panel=0 "* ]] || { MAL+=("«$1» ($2): se abrió el panel solo"); t keyevent BACK; sleep 1; }
    if [ $4 = 1 ]; then [ $s -ge 3 ] || MAL+=("«$1» ($2): el aviso no se vio arriba ($s de 4)"); else [ $s = 0 ] || MAL+=("«$1» ($2): se asomó y no tenía que hacerlo"); fi
}
arriba='t tap 300 14; sleep .3'; panel='t swipe 540 12 540 1700 260; es "x=100" "el panel"; t keyevent BACK; es "puesto=0" "cerrar el panel"'
for d in app inicio; do
    aviso alto $d 4 1; aviso alto-tocando-arriba $d 4 1 "$arriba"; aviso alto-tras-el-panel $d 4 1 "$panel"; aviso medio $d 3 1; aviso medio-tocando-arriba $d 3 1 "$arriba"
done
aviso bajo app 2 0
adb logcat -d -s MoonOS:I > "$S/moonos.txt"; adb logcat -d -b crash > "$S/caidas.txt"; adb shell am force-stop $Q; printf '%s\n' "${MAL[@]}" > "$S/fallas.txt"
if grep -q "$P" "$S/caidas.txt"; then echo "La app se cayó:"; head -40 "$S/caidas.txt"; exit 1; fi
[ ${#MAL[@]} = 0 ] || { echo "Algo no respondió:"; printf ' - %s\n' "${MAL[@]}"; exit 1; }; echo "Los avisos se ven arriba"
