#!/bin/bash
# Usa MoonOS Móvil en un celular virtual como lo haría una persona: probar.sh app.apk carpeta [botones|gestos] [partes]
# «gestos» es Android sin botones abajo; las partes son 1 (escritorio y gestos), 2 (navegador y archivos) y 3 (salir, volver, memoria y toques al azar)
TODO=("$@"); APK=$1; S=$2; PARTES=${4:-123}; mkdir -p "$S"; P=com.moonoslinux.movil; A=$P/com.moonoslinux.inicio.Inicio; T=$(mktemp -d); MAL=(); n=0; AQUI=$(cd "$(dirname "$0")" && pwd)
adb() { timeout 90 adb "$@"; }
foto() { n=$((n + 1)); adb exec-out screencap -p > "$S/$(printf %02d $n)-$1.png"; }
t() { adb shell input "$@"; }
estado() { adb shell dumpsys activity $A | tr -d '\r' | grep -m1 "MoonOS app="; }
# cuando se reinician los servicios de Google, Android cierra también a las apps que muestran páginas web (le pasa a cualquiera): no es una falla de MoonOS, así que se empieza de nuevo, una sola vez
de_google() { [ -z "$OTRA" ] && [ -z "$(adb shell pidof $P)" ] && adb logcat -d -b system,main 2>/dev/null | grep -E "Killing [0-9]+:$P/.*depends on provider com.google.android.gms/" | tail -1 | grep . || return 1; echo "== Se reiniciaron los servicios de Google y Android cerró MoonOS con ellos: se empieza de nuevo"; }
mal() { if de_google; then kill $(jobs -p) 2>/dev/null; rm -rf "$T"; rm -f "$S"/*.png; OTRA=1 exec bash "$0" "${TODO[@]}"; fi; echo "MAL: $1"; MAL+=("$1"); foto mal; [ ${#MAL[@]} -gt 1 ] || adb logcat -d | tail -300 > "$S/primera-falla.txt"; [ -n "$(adb shell pidof $P)" ] || { echo "(MoonOS ya no estaba abierto; Android dice por qué:)"; adb shell dumpsys activity exit-info $P 2>/dev/null | tr -d "\r" | grep -E "timestamp|reason|description|importance" | head -4; adb logcat -d -b system,main 2>/dev/null | grep -E "Killing|Force stopping|WebViewUpdate|lowmemorykiller" | tail -6; }; [ ${#MAL[@]} -lt 9 ] || { echo "Demasiadas cosas mal: no tiene sentido seguir"; cayo ""; exit 1; }; }
# espera "lo que debe decir el estado" "qué se está probando" [segundos]
espera() { local e i; for i in $(seq 1 $((${3:-9} * 2))); do e=$(estado); [[ " $e " == *" $1 "* ]] && { echo "bien: $2"; return 0; }; sleep .4; done; mal "$2: se esperaba «$1» y dice «${e:0:210}»"; return 1; }
dock() { t tap $(estado | grep -oE "\[$1\]=[0-9]+,[0-9]+" | head -1 | cut -d= -f2 | tr , ' '); }
todas() { dock MoonOS; espera cajon=1 "todas las apps"; sleep .9; dock "$1"; }
opcion() { local p; for _ in 1 2 3 4 5; do sleep .5; p=$(estado | grep -oE "«$1»=[0-9]+,[0-9]+" | cut -d= -f2 | tr , ' '); [ -n "$p" ] && { t tap $p; sleep .8; return 0; }; done; mal "el menú no tiene «$1»"; }
ve() { adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; adb exec-out cat /sdcard/u.xml > "$T/u.xml"; }
en() { python3 - "$T/u.xml" "$1" <<'Q'
import html, re, sys
for m in re.findall(r"<node [^>]*>", open(sys.argv[1], encoding="utf-8").read()):
    a = {k: html.unescape(v) for k, v in re.findall(r'([a-z-]+)="([^"]*)"', m)}
    if any(re.search(sys.argv[2], a.get(k, ""), re.I) for k in ("text", "content-desc", "hint")):
        x, y, z, w = map(int, re.findall(r"\d+", a["bounds"])); print((x + z) // 2, (y + w) // 2); sys.exit()
sys.exit(1)
Q
}
toca() { local p; for _ in 1 2 3 4 5 6; do ve; p=$(en "$1") && { t tap $p; sleep .8; return 0; }; sleep .8; done; mal "no está «$1»"; return 1; }
# un enlace de una página: a veces Android tarda en contar lo que hay en ella aunque ya se vea, y se pone al día al moverla un poco
enlace() { local p i; for i in 1 2 3 4 5 6 7 8; do ve; p=$(en "$1") && { t tap $p; sleep .8; return 0; }; if [ $((i % 3)) = 0 ]; then t swipe $((W / 2)) $((H * 3 / 5)) $((W / 2)) $((H / 2)) 200; sleep .5; t swipe $((W / 2)) $((H / 2)) $((W / 2)) $((H * 3 / 5)) 200; fi; sleep .8; done; mal "no está el enlace «$1»"; return 1; }
sale() { local i; for i in $(seq 1 "${3:-8}"); do ve; en "$1" >/dev/null && { echo "bien: $2"; return 0; }; [ $i = 5 ] && grep -q "android.webkit.WebView" "$T/u.xml" && { t swipe $((W / 2)) $((H * 3 / 5)) $((W / 2)) $((H / 2)) 200; sleep .5; t swipe $((W / 2)) $((H / 2)) $((W / 2)) $((H * 3 / 5)) 200; }; sleep .8; done; mal "$2: no salió «$1»"; return 1; }
aqui() { local v f; for v in 1 2 3; do f=$(adb shell dumpsys window | tr -d '\r' | grep mCurrentFocus | tail -1); grep -q "$P" <<< "$f" && { echo "bien: $1"; return; }; echo "(adelante está $f)"; sleep .7; done; mal "$1: MoonOS no está adelante"; }          # si de verdad se salió, no vuelve solo: mirar tres veces descarta el momento en que Android todavía no dice quién está adelante
# cuántas veces se dibuja en ese rato: con todo quieto tiene que ser casi nada
quieto() { local q l; for _ in 1 2 3; do q=$(estado | grep -o "lecturas=[0-9]*"); adb shell dumpsys gfxinfo $P reset >/dev/null 2>&1; sleep 6; l="antes $q, después $(estado | grep -o "lecturas=[0-9]*")"; q=$(adb shell dumpsys gfxinfo $P | tr -d '\r' | grep -m1 "Total frames rendered" | grep -oE "[0-9]+"); echo "en reposo, $1: $q dibujos en 6 segundos ($l)"; [ "${q:-99}" -le 7 ] && return; cuando; done; mal "$1 se dibuja sin parar ($q veces en 6 segundos)"; }
# en qué momento se hizo cada dibujo, para saber si fue algo corto o algo que se repite
cuando() { adb shell dumpsys gfxinfo $P framestats | tr -d '\r' | python3 -c 'import sys
k = None; v = []
for l in sys.stdin:
    c = l.strip().split(",")
    if "IntendedVsync" in c: k = c.index("IntendedVsync")
    elif k is not None and len(c) > k and c[k].isdigit() and int(c[k]): v.append(int(c[k]) / 1e9)
v.sort(); print("Dibujos, en segundos desde el primero:", *["%.2f" % (x - v[0]) for x in v][-40:])'; }
cayo() { adb logcat -d -b crash > "$S/caidas.txt"; grep -q "$P" "$S/caidas.txt" || return 0; echo "La app se cayó $1:"; head -40 "$S/caidas.txt"; adb logcat -d | tail -400 > "$S/registro.txt"; exit 1; }
# si Android dijo que MoonOS no responde, aunque después haya seguido: se guarda en qué estaba
pegada() { adb shell dumpsys dropbox --print data_app_anr 2>/dev/null | tr -d '\r' > "$T/anr"; grep -q "Process: $P" "$T/anr" || return 0; cp "$T/anr" "$S/pegada.txt"; echo "== MoonOS se quedó pegado"; grep -E "^(Subject|CPU usage|Load)|% [0-9]+/" "$S/pegada.txt" | head -16; awk '/^"main"/ {v = 1} v {print} v && /^$/ {exit}' "$S/pegada.txt" | head -45; mal "Android avisó que MoonOS no respondía"; }
desbloquea() { espera cerrojo=1 "está bloqueado" 12; t swipe $((W / 2)) $((H * 4 / 5)) $((W / 2)) $((H / 3)) 180; espera cerrojo=0 "se desbloquea"; sleep 1; }
abre() { adb shell am start -W -n $A >/dev/null; }
# el gesto de inicio, desde la línea de MoonOS; con espera al final, las apps abiertas
sube() { t swipe $((W / 2)) $Y $((W / 2)) $((H / 2)) 200; }

read -r W H < <(adb shell wm size | tr -d '\r' | grep -oE "[0-9]+x[0-9]+" | tail -1 | tr x ' '); D=$(adb shell wm density | tr -d '\r' | grep -oE "[0-9]+" | tail -1); Y=$((H - 27 * D / 160)); LADO=2
if [ "$3" = gestos ]; then adb shell cmd overlay enable-exclusive com.android.internal.systemui.navbar.gestural >/dev/null 2>&1; sleep 4; fi
adb shell settings put secure immersive_mode_confirmations confirmed; adb shell settings put system screen_off_timeout 1800000; adb uninstall $P >/dev/null 2>&1; adb install -r "$APK" || exit 1; adb logcat -c; adb logcat -b crash -c
python3 "$AQUI/prueba/sitio.py" "$S/sitio.txt" & SRV=$!; trap 'kill $SRV' EXIT; adb reverse tcp:8098 tcp:8098
abre; foto arranque; espera arranque=0 "el arranque termina" 20; sleep 1; foto bloqueo; quieto "bloqueado"; t keyevent BACK; sleep 1; espera cerrojo=1 "atrás no se salta el bloqueo"; aqui "atrás no saca de MoonOS"; desbloquea; espera cuadro=1 "la primera vez explica los gestos"; sleep .8; foto guia; toca '^Entendido$'; espera cuadro=0 "y se cierra"; sleep .8; foto inicio; quieto "el inicio"

if [[ $PARTES == *1* ]]; then          # abrir, volver y cambiar de app con los gestos
dock Archivos; espera app=archivos "abre Archivos desde el dock"; sleep 1; foto archivos; quieto "Archivos"; sube; espera app=- "subir desde la línea va al inicio"; aqui "el gesto no saca de MoonOS"; sleep 1; foto vuelta
dock Notas; espera app=notas "abre Notas"; sleep .8; toca 'Nota nueva'; sleep 2; estado | grep -q "teclado=0 " && mal "no se abrió el teclado"; t text 'Hola%sMoonOS'; sleep 1; foto nota-teclado; t keyevent BACK; sleep 1; espera teclado=0 "atrás guarda el teclado"; t keyevent BACK; sale 'Hola MoonOS' "la nota se guardó"; foto notas
dock_no=$(estado | grep -oE "app=[a-z]+"); [ "$dock_no" = app=notas ] || mal "se salió de Notas"
t keyevent BACK; espera app=- "atrás va al inicio"; sleep 1; todas Calculadora; espera app=calculadora "abre Calculadora"; sleep .8; for k in '^7$' '^8$' '^Por$' '^1$' '^2$'; do toca "$k"; done; toca '^Igual$'; sale '^936$' "78 × 12 = 936"; foto calculadora
t swipe $((W / 4)) $Y $((W * 9 / 10)) $Y 130; espera app=notas "de lado en la línea cambia a la app anterior"; t swipe $LADO $((H / 2)) $((W / 2)) $((H / 2)) 150; sleep 1.5; e=$(estado); case "$e" in *"app=- "*) echo "bien: deslizar desde el lado vuelve";; *) [ "$3" = gestos ] && mal "el lado no vuelve: ${e:0:120}" || mal "el lado no vuelve: ${e:0:120}";; esac
aqui "el gesto del lado no saca de MoonOS"
# seguido y desde el borde mismo, donde Android quiere mostrar sus botones: no tiene que sacar de MoonOS
B=$((H - 3 * D / 160)); dock Notas; espera app=notas "Notas de nuevo"; sleep .8; t swipe $((W / 2)) $B $((W / 2)) $((H / 2)) 180; foto borde-1; foto borde-2; sleep .6; foto borde; espera app=- "subir desde el borde mismo va al inicio"; t swipe $((W / 2)) $B $((W / 2)) $((H / 3)) 180; sleep .9; espera cajon=1 "otra vez, y abre todas las apps" 3; t swipe $((W / 2)) $B $((W / 2)) $((H / 3)) 180; sleep .9; espera cajon=0 "y otra vez, y las cierra" 3; aqui "tres gestos seguidos desde el borde no sacan de MoonOS"
t swipe $((W / 2)) $Y $((W / 2)) $((H * 2 / 5)) 200 & sleep .1; wait $!; sleep 1.2; e=$(estado); case "$e" in *cajon=1*) echo "bien: en el inicio, subir muestra todas las apps";; *) mal "subir en el inicio no abre las apps: ${e:0:160}";; esac; foto todas; t keyevent BACK; espera cajon=0 "atrás las cierra"; sleep .8
# el centro de control y la barra de Android, que nunca se tienen que ver juntas
t tap $((W * 9 / 10)) $((14 * D / 160)); espera centro=1 "centro de control"; sleep .8; foto centro; t keyevent BACK; espera centro=0 "atrás lo cierra"; sleep .6
t swipe $((W / 3)) 1 $((W / 3)) $((H / 5)) 220; sleep .3; espera barra=0 "la barra de MoonOS deja su lugar a la de Android" 3; foto barra-de-android; adb shell cmd statusbar collapse; espera barra=100 "y después vuelve" 12; aqui "al cerrar las notificaciones sigue en MoonOS"
if [ "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" -ge 30 ]; then adb shell cmd statusbar expand-notifications; espera barra=0 "con el panel de Android abierto no se ve también nuestra barra" 6; foto panel-de-android; adb shell cmd statusbar collapse; espera barra=100 "y al cerrarlo vuelve" 12; aqui "con el panel de Android sigue en MoonOS"; fi          # antes de Android 11 no hay cómo saberlo
# las apps del celular van aparte y se abren en Android; las páginas de la Tienda, adentro
estado | grep -qE "\[(Clock|Reloj)\]" && mal "las apps del celular salen mezcladas con las de MoonOS"; todas Celular; espera app=celular "abre Celular"; sleep 2.5; foto celular; toca '^(Clock|Reloj)$'; espera cuadro=1 "la primera vez explica que sale de MoonOS"; sleep .6; foto sale-de-moonos; toca '^Abrir$'; sleep 3; adb shell dumpsys window | grep mCurrentFocus | tail -1 | grep -q "$P" && mal "no se abrió la app del celular"; foto app-del-celular; abre; for i in 1 2 3; do foto volviendo; done; sleep .5; espera app=celular "al volver sigue en Celular"; sube; espera app=- "y al inicio"; sleep 1
dock Tienda; espera app=tienda "abre la Tienda"; sleep 1; foto tienda; toca '^Agregar TikTok$'; ve; en '^Abrir TikTok$' >/dev/null && echo "bien: agrega una página con un toque" || mal "la Tienda no agregó la página"; sleep 3; foto tienda-agregada; sube; espera app=- "de la Tienda al inicio"; sleep .8; estado | grep -q '\[TikTok\]' && echo "bien: la página queda en el dock" || mal "la página no quedó en el dock"
cayo "con los gestos"
# las páginas de verdad: solo se fotografían (dependen de internet y de cada sitio), para revisarlas a ojo antes de ofrecerlas en la Tienda
if [ "$API$3" = 34gestos ]; then dock Navegador; sleep 2; for u in $(grep -oE '"https://[^"]+"' "$AQUI/src/com/moonoslinux/inicio/Tienda.java" | tr -d '"' | grep / | grep -v apple-touch | sort -u); do [ "$u" = https:// ] && continue; toca '^Dirección$|Busca en internet'; t text "$u"; t keyevent ENTER; sleep 9; foto "sitio-$(echo "$u" | sed -E 's#https://##; s#[^a-z0-9.]+#-#g')"; adb get-state >/dev/null 2>&1 || { echo "El celular virtual se apagó con $u:"; tail -25 /tmp/emu.log; exit 1; }; done; sube; cayo "con las páginas de verdad"; fi
fi

if [[ $PARTES == *2* ]]; then          # el navegador
dock Navegador; espera app=navegador "abre Navegador"; sleep .8; foto navegador; toca '^Dirección$|Busca en internet'; t text 'http://127.0.0.1:8098/'; t keyevent ENTER; sale 'Hola desde el sitio' "abre una página" 14; foto pagina; toca 'Ir a la dos'; sale 'Esta es la dos' "sigue un enlace"; t keyevent BACK; sale 'Hola desde el sitio' "atrás vuelve a la página anterior"
toca '^Pantalla completa$'; espera video=1 "pantalla completa"; sleep .6; foto completa; t keyevent BACK; espera video=0 "atrás sale de la pantalla completa"; sleep .6; toca '^Llamar$'; espera cuadro=1 "pregunta antes de abrir otra app"; foto pregunta; t keyevent BACK; espera cuadro=0 "y se puede decir que no"; sleep .6
toca '^Bajar archivo$'; espera cuadro=1 "pregunta antes de descargar"; toca '^Descargar$'; for _ in $(seq 1 20); do [ -n "$(adb shell ls /sdcard/Android/data/$P/files/Descargas 2>/dev/null | grep regalo)" ] && break; sleep 1; done
t swipe $((W / 2)) $((H * 3 / 4)) $((W / 2)) $((H / 3)) 200; sleep 1; aqui "deslizar una página no hace nada raro"; espera app=navegador "sigue en el navegador"; toca '^Dirección$'; t text 'http://127.0.0.1:8098/no-existe:0'; sleep .5; t keyevent BACK; sleep 1; toca '^Opciones$'; opcion Portada; sale 'Las búsquedas van a DuckDuckGo' "vuelve a la portada"

# una página puesta como app: su ventana, su ícono y el aviso cuando se va a otro sitio
toca '^Dirección$|Busca en internet'; t text 'http://127.0.0.1:8098/'; t keyevent ENTER; sale 'Hola desde el sitio' "la página otra vez" 14; toca '^Opciones$'; opcion 'Poner como app'; espera cuadro=1 "pide el nombre"; sleep 1; t text 'Prueba'; toca '^Agregar$'; espera cuadro=0 "la agrega"; sleep 1; echo "antes de subir: $(estado | grep -oE "teclado=[0-9]+|tapado=[0-9]+|veces=[0-9]+" | tr "\n" " ")"; sube; espera app=- "vuelve al inicio"; sleep 1.5; foto pagina-en-el-dock; dock Prueba; espera app=web-1 "la página abre como app"; sale 'Hola desde el sitio' "con su página" 14; ve; en '^Dirección$' >/dev/null && mal "sale la barra de dirección en su propio sitio"; foto pagina-como-app; enlace 'Otro sitio'; sale '^Volver a ' "si se va a otro sitio, avisa dónde está"; foto otro-sitio; toca '^Volver a '; sale 'Hola desde el sitio' "y vuelve a la suya" 14; sube; espera app=- "la página vuelve al inicio"; sleep 1; grep -q icono.png "$S/sitio.txt" && echo "bien: usa el ícono de la página" || mal "no pidió el ícono de la página"
adb shell am force-stop $P; abre; espera arranque=0 "arranca de nuevo" 20; desbloquea; estado | grep -q '\[Prueba\]' && echo "bien: la página sigue en el dock al volver a abrir" || mal "la página no quedó guardada"; foto pagina-guardada; dock Prueba; espera app=web-1 "y abre" 14; sube; espera app=- "de vuelta en el inicio"; sleep 1; cayo "con las páginas como apps"
dock Navegador; espera app=navegador "Navegador otra vez"; sleep .8; kill $SRV; toca '^Dirección$|Busca en internet'; t text 'http://127.0.0.1:8098/dos'; t keyevent ENTER; sale 'No se pudo abrir la página' "avisa si la página no contesta" 14; foto sin-pagina; sube; espera app=- "vuelve al inicio desde una página"; sleep 1; quieto "el inicio, con el navegador abierto atrás"; cayo "en el navegador"

# los archivos
dock Archivos; espera app=archivos "Archivos otra vez"; sleep .8; toca '^Descargas$'; sale 'regalo.txt' "la descarga está en Archivos"; toca '^regalo.txt$'; sale 'hola desde la descarga' "lee un archivo de texto"; foto texto; t keyevent BACK; sleep .8; toca 'Opciones de regalo.txt'; foto menu; opcion 'Cambiar el nombre'; espera cuadro=1 "cambiar el nombre"; sleep 1; foto nombre; t text 'otro'; toca '^Cambiar$'; sale '^otro.txt$' "cambió el nombre"
toca 'Opciones de otro.txt'; opcion Mover; t keyevent BACK; sleep 1; toca '^Documentos$'; toca '^Mover aquí$'; sale '^otro.txt$' "movió el archivo"; toca 'Opciones de otro.txt'; opcion Borrar; toca '^Borrar$'; sale 'Esta carpeta está vacía' "borró el archivo"; toca '^Agregar$'; opcion 'Carpeta nueva'; sleep 1; t text 'Tareas'; toca '^Crear$'; sale '^Tareas$' "creó una carpeta"; foto carpeta
toca '^Agregar$'; opcion 'Traer del celular'; sleep 2.5; foto selector; adb shell dumpsys window | grep mCurrentFocus | tail -1 | grep -q "$P" && mal "no se abrió el selector de Android"; t keyevent BACK; sleep 1.5; adb shell dumpsys window | grep mCurrentFocus | tail -1 | grep -q "$P" || t keyevent BACK; sleep 1; espera app=archivos "vuelve de Android a donde estaba"; sube; espera app=- "y al inicio"; sleep 1
fi

if [[ $PARTES == *3* ]]; then          # las abiertas
dock Notas; espera app=notas "abre Notas"; sleep .8; toca 'Nota nueva'; sleep 2; t text 'Hola%sMoonOS'; sleep 1; t keyevent BACK; sleep 1; sube; espera app=- "vuelve al inicio con una nota abierta"; sleep 1; todas Calculadora; espera app=calculadora "abre Calculadora"; sleep 1
t swipe $((W / 2)) $Y $((W / 2)) $((H * 11 / 20)) 1200 ; sleep 1.2; estado | grep -q "tareas=1" || { adb shell "input motionevent DOWN $((W / 2)) $Y; for y in 95 90 85 80 75 70 65; do input motionevent MOVE $((W / 2)) \$(($H * y / 100)); done; sleep 0.4; input motionevent UP $((W / 2)) $((H * 65 / 100))" 2>/dev/null; sleep 1.2; }
if estado | grep -q "tareas=1"; then echo "bien: subir y esperar muestra las apps abiertas"; foto abiertas; quieto "las abiertas"; toca_todas=1; t keyevent BACK; sleep 1; else [ "$API" -ge 30 ] 2>/dev/null && mal "no se ven las apps abiertas"; [[ "$(estado)" == *"app=- "* ]] || sube; sleep 1; fi
# salir, volver, apagar la pantalla y quedarse sin memoria
dock Notas; espera app=notas "Notas otra vez"; sleep 1; t keyevent HOME; sleep 2; abre; sleep 1.5; espera app=notas "al volver sigue donde estaba"; estado | grep -q "cerrojo=0" || mal "se bloqueó solo por salir un momento"
t keyevent HOME; sleep 3; adb shell am kill $P; sleep 1; [ -z "$(adb shell pidof $P)" ] && echo "(Android cerró la app)"; abre; sleep 3; espera app=notas "si Android la cierra por memoria, vuelve a la misma app"; sale 'Hola MoonOS' "con sus notas"; foto sin-memoria
t keyevent SLEEP; sleep 2; t keyevent WAKEUP; sleep 1; adb shell wm dismiss-keyguard; sleep 1.5; desbloquea; espera app=notas "después del bloqueo sigue la app"; sube; espera app=- "y al inicio"; sleep 1; t swipe $((W / 3)) $((H / 2)) $((W / 3)) $((H / 2)) 800; espera menu=1 "menú del escritorio"; foto menu-escritorio; opcion 'Salir a Android'; sleep 1.5; adb shell dumpsys window | grep mCurrentFocus | tail -1 | grep -q "$P" && mal "no salió a Android" || echo "bien: sale a Android"; cayo "al salir y volver"

# el tamaño de la letra y una pantalla corta
abre; sleep 1; adb shell settings put system font_scale 1.3; adb shell wm size 1080x1920; sleep 4; abre; sleep 2; estado | grep -q cerrojo=1 && desbloquea; W0=$W; H0=$H; W=1080; H=1920; Y=$((H - 27 * D / 160)); foto corta-inicio; dock Ajustes; espera app=ajustes "abre Ajustes en una pantalla corta"; sleep 1; foto corta-ajustes; sube; sleep 1.2; todas Calculadora; sleep 1.5; foto corta-calculadora; sube; sleep 1; adb shell settings put system font_scale 1.0; adb shell wm size reset; sleep 4; W=$W0; H=$H0; Y=$((H - 27 * D / 160)); cayo "al cambiar la pantalla"
# una página muy pesada (la demo del escritorio) no puede dejar pegado a MoonOS: se la toca, se vuelve y se va al inicio
if [ "$API" -ge 30 ]; then dock Navegador; espera app=navegador "abre Navegador"; sleep 1; toca '^Dirección$|Busca en internet'; t text 'https://moonoslinux.com/moonos/demo/'; t keyevent ENTER; sleep 12; foto demo; for k in 3 5 7 4 6; do t tap $((W * k / 10)) $((H * k / 10)); sleep .4; done; t swipe $LADO $((H / 2)) $((W / 2)) $((H / 2)) 150; sleep 1; foto demo-vuelta; sube; espera app=- "con una página muy pesada también se vuelve al inicio"; pegada; fi
# miles de toques al azar, sin salir de MoonOS
azar() { abre; sleep 1; adb shell monkey -p $P --pct-syskeys 0 --pct-appswitch 0 --pct-majornav 0 --pct-nav 0 --throttle 25 -s 11 3500 > "$S/monkey.txt" 2>&1; tail -3 "$S/monkey.txt"; }
azar; if grep -qE "CRASH|NOT RESPONDING" "$S/monkey.txt" && ! grep -E "CRASH|NOT RESPONDING" "$S/monkey.txt" | grep -q "$P"; then echo "(se quedó pegado Android y no MoonOS: $(grep -m1 -E 'CRASH|NOT RESPONDING' "$S/monkey.txt"); se repite entera)"; sleep 12; azar; fi
 grep -qE "CRASH|NOT RESPONDING" "$S/monkey.txt" && mal "falló con los toques al azar: $(grep -m2 -E 'CRASH|NOT RESPONDING|Long Msg' "$S/monkey.txt")"; sleep 2; cayo "con los toques al azar"; foto despues; abre; sleep 2; for _ in 1 2 3 4 5 6 7 8; do t keyevent BACK; sleep .7; done; estado | grep -q cerrojo=1 && desbloquea; [[ "$(estado)" == *"app=- "* ]] || sube; espera app=- "después de miles de toques se vuelve al inicio"; aqui "y sigue en MoonOS"; foto final
fi
adb shell dumpsys meminfo $P | tr -d '\r' | grep -E "TOTAL" | head -1; ls "$S" | wc -l; cayo ""; pegada
[ ${#MAL[@]} = 0 ] || { echo "Algo no respondió:"; printf ' - %s\n' "${MAL[@]}"; exit 1; }; echo "MoonOS Móvil funciona"
