#!/bin/bash
# Prueba la app en un celular virtual ya encendido: probar.sh app.apk carpeta
# Toca todo como lo haría una persona, guarda capturas y un video, y falla si la app se cae o si algo no se abre o no se cierra.
APK=$1; S=$2; mkdir -p "$S"; P=com.moonoslinux.inicio; n=0; AQUI=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); MAL=()
foto() { n=$((n + 1)); adb exec-out screencap -p > "$S/$(printf %02d $n)-$1.png"; }
t() { adb shell input "$@"; }
# así se ve el escritorio sin nada abierto; espera a que la pantalla quede quieta (dos capturas iguales), por si algo se sigue animando
base() { adb exec-out screencap > "$T/base"; for _ in $(seq 1 12); do sleep .8; [ "$(cambio)" -le 1 ] && return; mv "$T/ahora" "$T/base"; done; MAL+=("la pantalla no se queda quieta"); }
cambio() { adb exec-out screencap > "$T/ahora"; python3 "$AQUI/comparar.py" "$T/base" "$T/ahora"; }
abre() { local c; for _ in $(seq 1 14); do c=$(cambio); [ "$c" -ge 6 ] && { sleep 1.2; foto "$1"; return; }; sleep .4; done; foto "$1"; MAL+=("no se abrió: $1 (cambió $c %)"); }
vuelve() { local c; for _ in $(seq 1 14); do c=$(cambio); [ "$c" -le 3 ] && return; sleep .4; done; foto "sin-cerrar-$1"; MAL+=("no se cerró: $1 (queda $c %)"); }
estado() { adb shell dumpsys activity $P/.Inicio | grep -oE "MoonOS barra=[0-9]+ android=[01] levantado=[01] centro=[01]" | head -1; }
barra() { local e; for _ in $(seq 1 20); do e=$(estado); case "$e" in *"$1"*) return;; esac; sleep .4; done; MAL+=("barra de arriba, $2: «$e» en vez de «$1»"); }          # cuál de las dos barras se ve
claro() { local a b c; adb exec-out screencap > "$T/p"; read -r a b c < <(python3 "$AQUI/comparar.py" --punto $1 $2 "$T/p"); [ "${a:-0}" -gt 215 ] && [ "${b:-0}" -gt 215 ] && [ "${c:-0}" -gt 215 ] && MAL+=("$3 está en blanco ($a $b $c)"); return 0; }
texto() {          # toca lo que diga ese texto en una ventana de Android
    adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; local p; p=$(adb exec-out cat /sdcard/u.xml | python3 -c 'import re,sys
for n in re.findall(r"<node [^>]*>", sys.stdin.read()):
    a = dict(re.findall(r"([a-z-]+)=\"([^\"]*)\"", n))
    if a.get("text", "").lower() == sys.argv[1].lower():
        x, y, z, w = map(int, re.findall(r"\d+", a["bounds"])); print((x + z) // 2, (y + w) // 2); break' "$1"); [ -n "$p" ] && t tap $p; }
adb install -r "$APK" || exit 1
adb shell wm size 1080x2404; adb shell wm density 440; adb shell cmd overlay enable com.android.internal.display.cutout.emulation.tall >/dev/null 2>&1; sleep 3; adb logcat -c; adb logcat -b crash -c
# recién instalada: se abre desde su ícono, sale el aviso para ponerla de inicio y se pone
adb shell cmd uimode night yes >/dev/null; adb shell am start -W -n $P/.Inicio >/dev/null; sleep 4; foto recien-instalada
if [ "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" -ge 30 ]; then          # como lo haría una persona: tocar el aviso y elegir MoonOS
    t tap 480 1960; sleep 3; foto elegir-inicio; texto MoonOS; sleep 1.5
    # apps que cambian justo mientras se cierra la primera pantalla de MoonOS (así se caía la 0.1.1)
    adb shell 'for i in 1 2 3 4 5 6 7 8 9 10 11 12; do pm disable-user --user 0 com.google.android.youtube; pm enable com.google.android.youtube; done' >/dev/null 2>&1 & C=$!
    texto "Set as default"; wait $C; sleep 4; foto elegida
    adb shell cmd role holders android.app.role.HOME 2>/dev/null | grep -q "$P" || adb shell cmd role get-role-holders android.app.role.HOME 2>/dev/null | grep -q "$P" || adb shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME | grep -q "$P" || MAL+=("tocar el aviso no dejó a MoonOS como inicio")
fi
adb shell cmd package set-home-activity $P/.Inicio; t keyevent HOME; sleep 5; foto escritorio; base
v=$(adb shell dumpsys activity activities | grep -oE "ActivityRecord\{[0-9a-f]+ u0 $P/\.Inicio" | sort -u | wc -l); [ "$v" = 1 ] || MAL+=("hay $v pantallas de MoonOS abiertas en vez de una")
read -r r _ < <(python3 "$AQUI/comparar.py" --punto 335 40 "$T/base"); ISLA=420; [ "${r:-99}" -lt 12 ] && ISLA=335; echo "Isla en x=$ISLA"          # con muesca es más ancha
adb shell screenrecord --bit-rate 12000000 --time-limit 170 /sdcard/v.mp4 & V=$!; sleep 1
# al deslizar desde el borde de arriba, Android baja su barra: la de MoonOS se quita y después vuelve (nunca las dos juntas)
barra "barra=100 android=0" "en el escritorio"
adb shell "input swipe 940 3 940 600 150; for i in 1 2 3 4 5 6 7 8 9 10; do dumpsys activity $P/.Inicio | grep MoonOS; [ \$i = 3 ] && screencap /sdcard/u.raw; done" > "$T/barras"; cat "$T/barras"; adb pull /sdcard/u.raw "$T/u" >/dev/null 2>&1; python3 "$AQUI/comparar.py" --png "$T/u" "$S/una-sola-barra.png"
grep -q "barra=0 android=1" "$T/barras" || MAL+=("al deslizar desde arriba, la barra de MoonOS no le dejó el lugar a la de Android")
barra "barra=100 android=0 levantado=0 centro=1" "un rato después de deslizar desde arriba"; foto barra-de-vuelta; t keyevent BACK; vuelve controles-desde-arriba
t swipe 540 1500 540 700 180; abre apps; t tap 540 185; sleep 1.2; foto teclado; claro 30 12 "la barra de arriba con el teclado"; claro 850 185 "el buscador con el teclado"; t text se; sleep 1.5; foto buscar; claro 30 12 "la barra de arriba al escribir"; claro 850 185 "el buscador al escribir"; barra "barra=100 android=0" "con el teclado abierto"; t keyevent BACK; sleep .8; t keyevent BACK; sleep .8; t keyevent BACK; vuelve apps
if [ "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" -ge 30 ]; then          # antes de Android 11 no se puede dejar el dedo puesto desde aquí
    adb shell "input motionevent DOWN 130 2250; for x in 190 250 320 390 460 530 600 680 760 840 900 820 740 660 600; do input motionevent MOVE \$x 2250; done"; sleep .4; foto dock; adb shell input motionevent UP 600 1500; vuelve dock
fi
t tap 420 2250; sleep 2; abre app-abierta; t keyevent HOME; vuelve app-abierta; foto de-vuelta; barra "barra=100 android=0 levantado=0" "al volver de una app"
t swipe 300 1300 300 1300 700; abre menu; t keyevent BACK; vuelve menu
t swipe 800 1300 300 1300 160; abre fondos; t swipe 760 1050 380 1050 140; sleep 1.5; foto fondos-2; t tap 540 1050; sleep 3.5; foto fondo-nuevo; base
t tap 960 60; abre controles; t tap 540 210; sleep 1.2; foto monitor; t tap 860 210; sleep 1.2; foto juegos; t tap 540 1700; vuelve controles
t tap $ISLA 75; abre isla; vuelve isla          # se cierra sola a los 7 segundos
adb shell "input tap $ISLA 75; sleep 2; input tap $ISLA 240"; sleep 1; abre cuenta; t tap 540 1840; sleep 3.2; foto fuegos; t keyevent BACK; vuelve cuenta
t swipe 300 1000 300 1000 700; sleep 1.2; t tap 420 1560; sleep .6; abre ajustes; t keyevent BACK; vuelve ajustes; t swipe 300 900 300 1500 160; abre notificaciones; t keyevent BACK; sleep .8
adb shell pkill -2 screenrecord; wait $V; sleep 1; adb pull /sdcard/v.mp4 "$S/recorrido.mp4" >/dev/null
adb shell dumpsys gfxinfo $P | grep -E "Total frames|Janky|percentile" | head -8 | tee "$S/fluidez.txt"; adb shell dumpsys meminfo $P | grep -E "TOTAL PSS|TOTAL:" | tee -a "$S/fluidez.txt"
adb logcat -d -b crash > "$S/caidas.txt"; adb logcat -d | grep -E "$P|AndroidRuntime" | tail -150 > "$S/registro.txt"; printf '%s\n' "${MAL[@]}" > "$S/fallas.txt"
if grep -q "$P" "$S/caidas.txt"; then echo "La app se cayó:"; head -40 "$S/caidas.txt"; exit 1; fi
adb shell pidof $P >/dev/null || { echo "La app no sigue viva"; exit 1; }
[ ${#MAL[@]} = 0 ] || { echo "Algo no respondió:"; printf ' - %s\n' "${MAL[@]}"; exit 1; }; echo "Sin caídas, y todo se abre y se cierra"
