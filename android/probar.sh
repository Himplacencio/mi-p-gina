#!/bin/bash
# Prueba la app en un celular virtual ya encendido: probar.sh app.apk carpeta
# Toca todo como lo haría una persona, guarda capturas y un video, y falla si la app se cae o si algo no se abre o no se cierra.
APK=$1; S=$2; mkdir -p "$S"; P=com.moonoslinux.inicio; n=0; AQUI=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); MAL=()
. "$AQUI/comunes.sh"
adb shell settings put secure show_ime_with_hard_keyboard 1          # Android 16 esconde el teclado si cree que hay uno de verdad conectado
adb install -r "$APK" || exit 1; [ "$EDICION" = tienda ] && TIENDA=1
bash "$AQUI/prueba/construir.sh" "$T/prueba.apk" && adb install -r "$T/prueba.apk" || exit 1          # una app instalada por la persona, para «Aligerar el celular»
adb shell wm size 1080x2404; adb shell wm density 440; adb shell cmd overlay enable com.android.internal.display.cutout.emulation.tall >/dev/null 2>&1; sleep 3; adb logcat -c; adb logcat -b crash -c
# recién instalada: se abre desde su ícono, sale el aviso para ponerla de inicio y se pone
adb shell cmd uimode night yes >/dev/null; adb shell am start -W -n $P/.Inicio >/dev/null; sleep 4; foto recien-instalada
if [ "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" -ge 30 ]; then          # como lo haría una persona: tocar el aviso y elegir MoonOS
    es_inicio() { adb shell cmd role holders android.app.role.HOME 2>/dev/null | grep -q "$P" || adb shell cmd role get-role-holders android.app.role.HOME 2>/dev/null | grep -q "$P" || adb shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME | grep -q "$P"; }
    for v in 1 2; do          # la ventana es de Android: en un celular recién encendido puede tardar, y a veces se cierra sola mientras termina de prepararse. Se avisa y se toca otra vez, como haría cualquiera
        t tap 480 1960; for i in $(seq 1 8); do sleep 1.5; adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; adb exec-out cat /sdcard/u.xml | grep -qi 'text="Set as default"' && break; done; foto elegir-inicio; texto MoonOS; sleep 1.5
        # apps que cambian justo mientras se cierra la primera pantalla de MoonOS (así se caía la 0.1.1)
        adb shell 'for i in 1 2 3 4 5 6 7 8 9 10 11 12; do pm disable-user --user 0 com.google.android.youtube; pm enable com.google.android.youtube; done' >/dev/null 2>&1 & C=$!
        texto "Set as default"; wait $C; sleep 4; foto elegida; es_inicio && break
        echo "OJO: la ventana de Android se cerró sin dejar a MoonOS como inicio (vez $v; tardó $i en salir)"; adb logcat -d | grep -iE "ActivityTaskManager|ActivityManager|Role|AndroidRuntime: [^UV]|MoonOS" | grep -v "Updating user" | tail -90 > "$S/elegir-inicio-$v.txt"
    done
    es_inicio || MAL+=("tocar el aviso no dejó a MoonOS como inicio")
fi
adb shell cmd package set-home-activity $P/.Inicio; t keyevent HOME; sleep 5; foto escritorio; base; quieto "la pantalla de inicio"
v=$(adb shell dumpsys activity activities | grep -oE "ActivityRecord\{[0-9a-f]+ u0 $P/\.Inicio" | sort -u | wc -l); [ "$v" = 1 ] || MAL+=("hay $v pantallas de MoonOS abiertas en vez de una")
read -r r _ < <(python3 "$AQUI/comparar.py" --punto 335 40 "$T/base"); ISLA=420; [ "${r:-99}" -lt 12 ] && ISLA=335; echo "Isla en x=$ISLA"          # con muesca es más ancha
adb shell screenrecord --bit-rate 12000000 --time-limit 170 /sdcard/v.mp4 & V=$!; sleep 1
# al deslizar desde el borde de arriba, Android baja su barra: la de MoonOS se quita y después vuelve (nunca las dos juntas)
barra "barra=100 android=0" "en el escritorio"
# desde Android 12, si el dedo va rápido, el sistema a veces se lo lleva y baja su propio panel (o apenas lo asoma y lo guarda): la edición normal no lo puede evitar, así que se cierra y se prueba otra vez
for v in 1 2 3; do adb shell "input swipe 940 3 940 600 150; for i in 1 2 3 4 5 6 7 8 9 10; do dumpsys activity $P/.Inicio | grep MoonOS; dumpsys window | grep -m1 mCurrentFocus; [ \$i = 3 ] && screencap /sdcard/u.raw; done" > "$T/barras"; grep MoonOS "$T/barras"; grep -q NotificationShade "$T/barras" || break; echo "Android se llevó el dedo para su propio panel (vez $v)"; t keyevent BACK; sleep 4; done; adb pull /sdcard/u.raw "$T/u" >/dev/null 2>&1; python3 "$AQUI/comparar.py" --png "$T/u" "$S/una-sola-barra.png"
grep -q "barra=0 android=1" "$T/barras" || MAL+=("al deslizar desde arriba, la barra de MoonOS no le dejó el lugar a la de Android")
barra "barra=100 android=0 levantado=0 centro=1" "un rato después de deslizar desde arriba"; foto barra-de-vuelta; t keyevent BACK; vuelve controles-desde-arriba
t swipe 540 1500 540 700 180; abre apps; t tap 540 185; sleep 1.2; foto teclado; claro 30 12 "la barra de arriba con el teclado"; claro 850 185 "el buscador con el teclado"; t text se; sleep 1.5; foto buscar; claro 30 12 "la barra de arriba al escribir"; claro 850 185 "el buscador al escribir"; barra "barra=100 android=0" "con el teclado abierto"; t keyevent BACK; sleep .8; t keyevent BACK; sleep .8; t keyevent BACK; vuelve apps
if [ "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" -ge 30 ]; then          # antes de Android 11 no se puede dejar el dedo puesto desde aquí
    adb shell "input motionevent DOWN 130 2250; for x in 190 250 320 390 460 530 600 680 760 840 900 820 740 660 600; do input motionevent MOVE \$x 2250; done"; sleep .4; foto dock; adb shell input motionevent UP 600 1500; vuelve dock
fi
t tap 420 2250; sleep 2; abre app-abierta; asienta; t keyevent HOME; for i in 1 2 3 4 5; do adb exec-out screencap > "$T/v$i"; done; for i in 1 2 3 4 5; do python3 "$AQUI/comparar.py" --png "$T/v$i" "$S/volviendo-$i.png"; done; vuelve app-abierta; foto de-vuelta; barra "barra=100 android=0 levantado=0" "al volver de una app"
# llega un aviso estando en el inicio, o abren el panel de Android: él muestra su barra sin decirlo, y la nuestra le deja el lugar (Android 8 no da cómo saberlo)
if [ "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" -ge 30 ]; then
    adb shell pm grant com.moonoslinux.prueba android.permission.POST_NOTIFICATIONS 2>/dev/null; adb shell am start -W -n com.moonoslinux.prueba/.Juego --ez normal true --ez asoma true >/dev/null; t keyevent HOME; sleep 1.6; cp "$T/base" "$T/sin"; llego=0; juntas=0          # se compara con el inicio quieto de antes: en un celular lento, a esta altura todavía puede verse la otra app
    for i in $(seq 1 16); do adb exec-out screencap > "$T/con"; e=$(estado); h=$(python3 "$AQUI/comparar.py" --franja 180 330 "$T/sin" "$T/con"); echo "Aviso en el inicio, $i: abajo cambió $h %, $e"; [ "${h%.*}" -ge 15 ] && { llego=$((llego + 1)); python3 "$AQUI/comparar.py" --png "$T/con" "$S/aviso-$i.png"; [ $llego -gt 1 ] && [[ "$e" != *"barra=0 "* ]] && juntas=$((juntas + 1)); }; [ $llego -gt 0 ] && [ "${h%.*}" -lt 15 ] && python3 "$AQUI/comparar.py" --png "$T/con" "$S/aviso-$i-despues.png"; sleep .5; done
    [ $llego -gt 1 ] || echo "OJO: el aviso no se asomó en el inicio, no se pudo mirar"; [ $juntas -le 1 ] || { [ "$API" -lt 31 ] && echo "Este Android no dice que está mostrando su barra ($juntas de $llego)"; } || MAL+=("con un aviso asomado se ven las dos barras juntas ($juntas de $llego capturas)"); barra "barra=100 android=0" "después de un aviso"; adb logcat -d -s MoonOS:I | grep "su barra" | tail -8
    adb shell cmd statusbar expand-notifications; sleep 2; e=$(estado); echo "Con el panel de Android abierto: $e"; [[ "$e" == *"barra=0 "* ]] || MAL+=("con el panel de Android abierto sigue nuestra barra ($e)"); foto panel-de-android; adb shell cmd statusbar collapse; barra "barra=100 android=0" "al cerrar el panel de Android"; adb shell am force-stop com.moonoslinux.prueba; base
fi
t swipe 300 1300 300 1300 700; abre menu; t keyevent BACK; vuelve menu
t swipe 800 1300 300 1300 160; abre fondos; t swipe 760 1050 380 1050 140; sleep 1.5; foto fondos-2; t tap 540 1050; sleep 3.5; foto fondo-nuevo; base
t tap 960 60; abre controles; t tap 540 210; sleep 1.2; foto monitor; t tap 860 210; sleep 1.2; foto juegos; t tap 540 1700; vuelve controles
t tap $ISLA 75; abre isla; vuelve isla          # se cierra sola a los 7 segundos
menu; t tap 420 1361; sleep 1; abre cuenta; t tap 540 1840; sleep 3.2; foto fuegos; t keyevent BACK; vuelve cuenta
t swipe 300 1000 300 1000 700; sleep 1.2; t tap 420 1560; sleep .6; abre ajustes; t tap $(fila "Aligerar el celular"); sleep .6; abre aligerar; l=$(adb shell dumpsys activity $P/.Inicio | tr -d '\r' | grep -oE "ligero=1 cuantas=[0-9]+ quitar=[0-9]+,[0-9]+"); echo "Aligerar: $l"; [[ "$l" =~ cuantas=([0-9]+)\ quitar=([0-9]+),([0-9]+) ]] && [ "${BASH_REMATCH[1]}" -ge 5 ] && [ "${BASH_REMATCH[2]}" -gt 0 ] || MAL+=("«Aligerar» no muestra las apps ($l)")
t tap ${BASH_REMATCH[2]} ${BASH_REMATCH[3]}; sleep 2.5; adb shell dumpsys window | grep mCurrentFocus | grep -qiE "packageinstaller|uninstall" || MAL+=("«Quitar» no abre la pregunta de Android"); foto quitar-app; t keyevent BACK; sleep 1; t swipe 540 1900 540 900 200; sleep 1.2; foto aligerar-abajo; t keyevent BACK; vuelve aligerar
t swipe 300 1000 300 1000 700; sleep 1.2; t tap 420 1560; sleep 1.5; if [ -n "$TIENDA" ]; then [ -z "$(fila "Buscar actualización")" ] || MAL+=("la edición de la Play Store no puede ofrecer «Buscar actualización»"); [ -n "$(fila "Barra de MoonOS")" ] || MAL+=("no es la edición de la Play Store"); foto ajustes-de-la-tienda; else t tap $(fila "Buscar actualización"); sleep 4; adb logcat -d | grep -qE "VIEW dat=https://moonoslinux.com" || MAL+=("«Buscar actualización» no abre la página"); foto buscar-actualizacion; fi; t keyevent HOME; vuelve ajustes; t swipe 300 900 300 1500 160; abre notificaciones; t keyevent BACK; sleep .8; barra "barra=100 android=0" "al cerrar las notificaciones"; sleep .5
# la isla se puede quitar: sin ella, tocar ahí no abre nada; y vuelve al encenderla
interruptor() { t swipe 300 1000 300 1000 700; sleep 1.2; t tap 420 1560; sleep 1.5; t tap $(fila "$1"); sleep 1; foto "ajuste-$2"; t keyevent BACK; sleep 1.5; }
negro() { local a b c; adb exec-out screencap > "$T/p"; read -r a b c < <(python3 "$AQUI/comparar.py" --punto $ISLA 40 "$T/p"); echo "Isla $1: $a $b $c"; [ $((a + b + c)) -lt 36 ]; }
negro "encendida" || MAL+=("no se ve la isla antes de quitarla"); interruptor Isla sin-isla; foto sin-isla; negro "apagada" && MAL+=("la isla sigue ahí después de quitarla"); base; t tap $ISLA 75; sleep 1.5; vuelve toque-sin-isla
interruptor Isla con-isla; negro "otra vez" || MAL+=("la isla no volvió al encenderla"); base
interruptor "Íconos pequeños" iconos-pequenos; foto dock-pequeno; t swipe 540 1500 540 700 180; abre apps-pequenas; t keyevent BACK; sleep 1.5; interruptor "Íconos pequeños" iconos-grandes; vuelve iconos-pequenos
# un teclado que pinta de casi blanco el lugar de la barra de arriba (pasa en celulares con muesca, como el del dueño): MoonOS lo tapa
# (a veces Android pone encima su cartel de «pantalla completa», que tapa el teclado: se cierra)
if [ "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" -ge 30 ]; then
    K=com.moonoslinux.prueba/.Teclado; I=$(adb shell settings get secure default_input_method | tr -d '\r'); adb shell ime enable $K >/dev/null; adb shell ime set $K >/dev/null; sleep 1; adb shell am start -W -n com.moonoslinux.prueba/.Juego --ez escribe true >/dev/null; for v in 1 2 3; do for _ in $(seq 1 12); do adb shell dumpsys input_method | grep -q "mInputShown=true" && break 2; sleep .5; done; echo "El teclado de prueba no se abrió (vez $v)"; adb shell am force-stop com.moonoslinux.prueba; adb shell ime enable $K >/dev/null; adb shell ime set $K >/dev/null; sleep 1; adb shell am start -W -n com.moonoslinux.prueba/.Juego --ez escribe true >/dev/null; done; sleep 2; texto "Got it"; sleep 1; foto teclado-claro-en-otra-app; m=${#MAL[@]}; claro 200 12 "x"
    [ ${#MAL[@]} -gt $m ] && unset 'MAL[-1]' || { [ "$API" -lt 31 ] && echo "Este Android no deja al teclado pintar arriba" || MAL+=("el teclado de prueba no pinta arriba: así no se prueba nada"); }          # aquí sí tiene que verse la franja (Android 11 no la pinta); que MoonOS no la muestre se revisa en todos
    adb shell am force-stop com.moonoslinux.prueba; adb shell ime enable $K >/dev/null; adb shell ime set $K >/dev/null          # al detener la app, Android vuelve al otro teclado
    t keyevent HOME; sleep 2; t swipe 540 1500 540 700 180; sleep 1.5; adb shell "input tap 540 185; for i in 1 2 3 4; do screencap /sdcard/k\$i.raw; done"; for i in 1 2 3 4; do adb pull /sdcard/k$i.raw "$T/k$i" >/dev/null 2>&1; python3 "$AQUI/comparar.py" --png "$T/k$i" "$S/teclado-claro-subiendo-$i.png"; done; sleep .5; foto teclado-claro
    for x in 5 60 290 740 1060; do claro $x 12 "la franja del teclado (x=$x)"; claro $x 80 "la franja del teclado (x=$x, abajo)"; done; barra "techo=1" "la tira que tapa al teclado"; t text zz; sleep 1; foto teclado-claro-escribiendo; t keyevent BACK; sleep .8; t keyevent BACK; sleep .8; t keyevent BACK; sleep 1.5; barra "techo=0" "sin teclado, la tira se quita"; adb shell ime set "$I" >/dev/null
fi
# pasado el año nuevo, la isla no se queda contando: muestra la fecha (y los primeros días de enero, saluda)
fecha() { adb shell settings put global auto_time 0; adb shell su 0 date "$1" >/dev/null 2>&1; adb shell su 0 am broadcast -a android.intent.action.TIME_SET >/dev/null 2>&1; t keyevent HOME; sleep 2; adb shell date; }
if adb shell su 0 id 2>/dev/null | grep -q "uid=0"; then
    x=540; [ $ISLA = 335 ] && x=380          # sin cuenta es más angosta
    fecha 031012002027.00; base; t tap $x 75; abre isla-en-marzo; vuelve isla-en-marzo; fecha 010212002027.00; sleep 3; foto dos-de-enero          # la primera vez del año, la app saluda sola con sus fuegos
    t keyevent BACK; sleep 1.5; base; t tap $x 75; abre isla-en-enero; vuelve isla-en-enero
fi
adb shell pkill -2 screenrecord; wait $V; sleep 1; adb pull /sdcard/v.mp4 "$S/recorrido.mp4" >/dev/null
adb shell dumpsys gfxinfo $P | grep -E "Total frames|Janky|percentile" | head -8 | tee "$S/fluidez.txt"; adb shell dumpsys meminfo $P | grep -E "TOTAL PSS|TOTAL:" | tee -a "$S/fluidez.txt"
adb shell am send-trim-memory $P RUNNING_CRITICAL >/dev/null 2>&1; adb logcat -d -b crash > "$S/caidas.txt"; adb logcat -d | grep -E "$P|AndroidRuntime" | tail -150 > "$S/registro.txt"; printf '%s\n' "${MAL[@]}" > "$S/fallas.txt"
if grep -q "$P" "$S/caidas.txt"; then echo "La app se cayó:"; head -40 "$S/caidas.txt"; exit 1; fi
adb shell pidof $P >/dev/null || { echo "La app no sigue viva"; exit 1; }
[ ${#MAL[@]} = 0 ] || { echo "Algo no respondió:"; printf ' - %s\n' "${MAL[@]}"; exit 1; }; echo "Sin caídas, y todo se abre y se cierra"
