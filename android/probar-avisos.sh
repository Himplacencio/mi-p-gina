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
donde() { if [ "$1" = ajustes ]; then adb shell am start -W -a android.settings.SETTINGS >/dev/null; elif [ "$1" = app ]; then adb shell am start -W -n $Q/.Juego --ez normal true >/dev/null; else t keyevent HOME; fi; sleep 2.5; }
manda() { adb shell "am broadcast -f 0x10000020 -n $Q/.Manda --ei importa $1 --ei id $2 --es titulo '$3' --es texto '$4' $5" >/dev/null; }
# cuánto cambió la parte de arriba de la pantalla, debajo de la barra, en cada momento
mira() { adb shell 'for i in 1 2 3 4; do screencap /sdcard/a$i.raw; sleep .6; done'; local r= i; for i in 1 2 3 4; do adb pull /sdcard/a$i.raw "$T/a$i" >/dev/null 2>&1; r="$r $(FINO=10 python3 "$AQUI/comparar.py" --franja 180 330 "$T/sin" "$T/a$i" | cut -d. -f1)"; done; echo $r; }
id=10
# aviso <nombre> <app: la misma que lo manda|ajustes: otra app|inicio> <importancia> <1 si se tiene que ver> <qué hacer justo antes>
aviso() {
    adb shell am force-stop $Q; donde $2; adb exec-out screencap > "$T/sin"; id=$((id + 1)); eval "$5"; adb logcat -c; manda $3 $id "Ana $id" "¿Jugamos en la noche?"; sleep .7; local v x s=0; v=$(mira); x=$(sis); for q in $v; do [ "$q" -ge 15 ] && s=$((s + 1)); done
    echo "Aviso «$1» ($2, importancia $3): se ve en $s de 4 capturas ($v) · $(grep -oE 'panel=[01]|asoma=[0-9]|suyos=[0-9]+|nuestros=[0-9]+' <<< "$x" | tr '\n' ' ')· $(adb logcat -d -s MoonOS:I | grep -cE 'guarda el de Android') veces se guardó lo de Android"
    python3 "$AQUI/comparar.py" --png "$T/a2" "$S/$1-$2.png"; [[ " $x " == *" panel=0 "* ]] || { MAL+=("«$1» ($2): se abrió el panel solo"); t keyevent BACK; sleep 1; }
    if [ $4 = 1 ]; then [ $s -ge 3 ] || MAL+=("«$1» ($2): el aviso no se vio arriba ($s de 4)"); else [ $s = 0 ] || MAL+=("«$1» ($2): se asomó y no tenía que hacerlo"); fi
}
# deslizar la isla hacia arriba no hace nada, pero cuenta como tocar el borde
arriba='t swipe 450 72 450 4 90; sleep .3'; panel='t swipe 540 12 540 1700 260; es "x=100" "el panel"; t keyevent BACK; es "puesto=0" "cerrar el panel"'
for d in ajustes inicio; do
    aviso alto $d 4 1; aviso alto-tocando-arriba $d 4 1 "$arriba"; aviso alto-tras-el-panel $d 4 1 "$panel"; aviso medio $d 3 1; aviso medio-tocando-arriba $d 3 1 "$arriba"
done
aviso bajo ajustes 2 0; aviso alto app 4 1; aviso medio app 3 0          # la que lo manda ya está a la vista: solo los urgentes, que asoma Android
# cada uno lo muestra uno solo: los urgentes Android, los comunes MoonOS (antes de Android 11 no siempre se sabe)
[ "$API" -lt 30 ] || { [ "$(dato suyos)" -ge 6 ] && [ "$(dato nuestros)" = 4 ]; } || MAL+=("no se repartieron bien: $(sis | grep -oE 'suyos=.*bajos=[0-9]+')")
# una descarga que cambia a cada rato no se asoma
q=$(dato nuestros); donde ajustes; for v in 10 20 30; do manda 3 90 Mapa "Van $v" "--ei baja $v"; sleep .4; done; sleep 2; [ "$(dato nuestros)" = "$q" ] || MAL+=("una descarga se asoma arriba")
# tocarlo abre la app; hacia arriba se va; hacia abajo trae el panel
encima() { local f; for _ in $(seq 1 12); do f=$(adb shell dumpsys window | tr -d '\r' | grep -m1 mCurrentFocus); [[ "$f" == *"$1"* ]] && return; sleep .4; done; MAL+=("$2: adelante está «$f»"); }
sale() { manda 3 $1 "Ana $1" "Ya instalé MoonOS en el notebook y quedó buenísimo, después te muestro cómo se ve todo con el fondo nuevo"; es "asoma=1" "sale el aviso ($2)"; sleep .8; }
adb shell am force-stop $Q; donde inicio; sale 71 "para tocarlo"; foto cartel-inicio; t tap $(dato cartel | tr , ' '); encima $Q "tocar el aviso abre la app"; es "asoma=0" "al tocarlo se va"; donde app; adb shell am start -W -a android.settings.SETTINGS >/dev/null; sleep 1.5
sale 72 "para subirlo"; foto cartel-app; read -r x y < <(dato cartel | tr , ' '); t swipe $x $y $x $((y - 120)) 120; es "asoma=0" "hacia arriba se va"; [ -n "$(adb shell dumpsys notification | grep -m1 "pkg=$Q")" ] || MAL+=("al subirlo se borró el aviso")
sleep 1; sale 80 "para que llegue otro"; adb shell "input swipe $x $y $x $((y - 120)) 120; am broadcast -f 0x10000020 -n $Q/.Manda --ei importa 3 --ei id 79 --es titulo Luis --es texto Hola" >/dev/null; es "asoma=1" "el que llega mientras el otro se va no se pierde"; es "asoma=0" "ese también se va solo"
sale 73 "para bajarlo"; t swipe $x $y $x $((y + 700)) 200; es "x=100" "hacia abajo trae el panel"; es "asoma=0" "con el panel no queda el aviso"; manda 3 74 "Ana 74" "Con el panel abierto"; sleep 2; es "asoma=0" "con el panel abierto no se asoma"; t keyevent BACK; es "puesto=0" "cerrar el panel"
sale 75 "para esperarlo"; sleep 6; es "asoma=0" "se va solo"; quieto "después de un aviso"
manda 3 75 "Ana 75" "Ya instalé MoonOS en el notebook y quedó buenísimo, después te muestro cómo se ve todo con el fondo nuevo"; sleep 2; es "asoma=0" "el mismo aviso otra vez no molesta"
# en silencio y con el celular bloqueado, nada arriba
if [ "$API" -ge 28 ]; then adb shell cmd notification set_dnd priority; sleep 1; a=$(dato callados); manda 3 76 "Ana 76" "En silencio"; sleep 2; es "asoma=0" "en silencio no se asoma"; [ "$(dato callados)" -gt "$a" ] || MAL+=("en silencio no se contó como callado"); adb shell cmd notification set_dnd off; sleep 1; fi
sale 77 "antes de apagar"; t keyevent 26; sleep 1.5; es "asoma=0" "al apagar la pantalla se quita"; manda 3 78 "Ana 78" "Bloqueado"; t keyevent 224; sleep 2.5; es "asoma=0" "con el celular bloqueado no se asoma"; adb shell wm dismiss-keyguard; sleep 1; t swipe 540 1900 540 500 200; sleep 2
adb logcat -d -s MoonOS:I > "$S/moonos.txt"; adb logcat -d -b crash > "$S/caidas.txt"; adb shell am force-stop $Q; printf '%s\n' "${MAL[@]}" > "$S/fallas.txt"
if grep -q "$P" "$S/caidas.txt"; then echo "La app se cayó:"; head -40 "$S/caidas.txt"; exit 1; fi
[ ${#MAL[@]} = 0 ] || { echo "Algo no respondió:"; printf ' - %s\n' "${MAL[@]}"; exit 1; }; echo "Los avisos se ven arriba"
