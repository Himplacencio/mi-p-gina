#!/bin/bash
# Prueba Eclipse en un celular virtual: probar.sh app.apk carpeta [ia]   (con «ia» baja el modelo de 1 GB y conversa de verdad)
APK=$1; S=$2; IA=$3; mkdir -p "$S"; P=com.moonoslinux.eclipse; T=$(mktemp -d); MAL=(); n=0; AQUI=$(cd "$(dirname "$0")" && pwd)
adb() { timeout 90 adb "$@"; }
foto() { n=$((n + 1)); adb exec-out screencap -p > "$S/$(printf %02d $n)-$1.png"; }
ve() { adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; adb exec-out cat /sdcard/u.xml > "$T/u.xml"; }
# busca un texto (o descripción) en la pantalla: dice dónde tocar
en() { python3 - "$T/u.xml" "$1" <<'P'
import html, re, sys
for m in re.findall(r"<node [^>]*>", open(sys.argv[1], encoding="utf-8").read()):
    a = {k: html.unescape(v) for k, v in re.findall(r'([a-z-]+)="([^"]*)"', m)}
    if any(re.search(sys.argv[2], a.get(k, ""), re.I) for k in ("text", "content-desc", "hint")):
        x, y, z, w = map(int, re.findall(r"\d+", a["bounds"])); print((x + z) // 2, (y + w) // 2); sys.exit()
sys.exit(1)
P
}
toca() { local p; for _ in 1 2 3 4 5; do ve; p=$(en "$1") && { adb shell input tap $p; sleep 1; return 0; }; sleep 1; done; MAL+=("no está «$1»"); foto "falta"; return 1; }
sale() { local i; for i in $(seq 1 "${3:-8}"); do ve; en "$1" >/dev/null && { echo "bien: $2"; return 0; }; sleep 1; done; MAL+=("$2: no salió «$1»"); foto "mal"; return 1; }
dile() { adb shell am start -W -n $P/.Chat -a $P.PREGUNTAR --es android.intent.extra.TEXT "'$1'" >/dev/null; sleep 1; toca '^Enviar$'; }
encima() { adb shell dumpsys window | tr -d '\r' | grep -E "mCurrentFocus" | tail -1; }
adb uninstall $P >/dev/null 2>&1; adb install -r "$APK" || exit 1; adb logcat -c; adb logcat -b crash -c; adb shell am start -W -n $P/.Chat >/dev/null; sleep 3; foto inicio; sale 'Para conversar, elige una IA' "la bienvenida"
dile '¿cuánto es 12 x 3 - 7?'; sale 'Da 29' "una cuenta"; dile '¿Qué día es hoy?'; sale 'Hoy es ' "la fecha"; dile 'Cuéntame un chiste'; sale 'hace falta una IA' "sin IA lo explica"; foto ordenes
# si Android vuelve a crear la pantalla (aquí, al cambiar el tamaño de la letra), lo escrito y el chat siguen
adb shell am start -W -n $P/.Chat -a $P.PREGUNTAR --es android.intent.extra.TEXT "'texto a medias'" >/dev/null; sleep 1; adb shell settings put system font_scale 1.15; sleep 3; sale 'texto a medias' "lo escrito no se pierde"; sale 'Hoy es ' "el chat no se pierde"; adb shell settings put system font_scale 1.0; sleep 3
dile 'abre los ajustes'; sleep 2; encima | grep -q settings && echo "bien: abrió los ajustes" || MAL+=("no abrió la app: $(encima)"); adb shell input keyevent HOME; sleep 1
dile 'pon una alarma a las seis y media de la mañana'; sleep 2; foto alarma; adb shell am start -W -n $P/.Chat >/dev/null; sale '06:30' "la alarma"
dile 'abre la aplicación inexistente'; sale 'No encontré' "una app que no está"
# lo que llega de otra app queda escrito, pero no se manda solo
adb shell am start -W -n $P/.Chat -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT "'abre la calculadora'" >/dev/null; sleep 2; encima | grep -q "$P" && echo "bien: otra app no puede dar órdenes" || MAL+=("otra app pudo dar una orden")
# «Mi API», con un servicio de mentira dentro del mismo computador
python3 "$AQUI/prueba/servicio.py" "$S/servicio.txt" & SRV=$!; sleep 1; adb reverse tcp:8099 tcp:8099
cierra_teclado() { adb shell dumpsys input_method | grep -q "mInputShown=true" && { adb shell input keyevent 4; sleep 1.5; }; return 0; }
escribe() { toca "$1"; adb shell input text "$2"; sleep .5; cierra_teclado; }
adb shell am force-stop $P; adb shell am start -W -n $P/.Chat >/dev/null; sleep 2; toca '^Ajustes$'; toca '^Google Gemini$'; toca '^Conseguir mi llave$'; foto llave; sale 'Abrir la página' "cómo sacar la llave"; toca 'Ahora no'; toca '^Volver$'; toca '^Ajustes$'
escribe '^Tu llave$' llave-mala; escribe '^Dirección' "http://127.0.0.1:8099/v1"; toca '^Ver modelos$'; sale 'modelo-nuevo' "la lista de modelos"; en 'embedding' && MAL+=("la lista muestra modelos que no conversan"); toca 'modelo-nuevo'; foto ajustes-api; toca 'Guardar y usar'; dile 'Hola, ¿quién eres?'; sale 'La llave no funciona' "avisa si la llave está mala"
toca '^Ajustes$'; toca 'Borrar mi llave'; escribe '^Tu llave$' llave-de-prueba; toca 'Guardar y usar'; dile 'Hola, ¿quién eres?'; sale 'servicio de prueba con ñandú' "la respuesta de Mi API"; foto mi-api; cat "$S/servicio.txt"; grep -q '"llave": true.*modelo-nuevo.*¿quién eres' "$S/servicio.txt" || MAL+=("el servicio no recibió bien la pregunta")
kill $SRV; dile 'Otra pregunta para el servicio'; sale 'No hay conexión|Se cortó la conexión' "avisa si el servicio no está"
toca '^Tus chats$'; foto chats; sale 'cuánto es 12|quién eres' "los chats guardados"; toca '^Volver$'; toca '^Ajustes$'; toca 'Dejar de usar mi API'; sleep 1
if [ -n "$IA" ]; then
  toca '^Chat nuevo$'; toca 'IA en tu celular .1 GB.'; foto ofrece; toca 'También con datos'; sleep 6; foto bajando; sale 'Bajando la IA|Revisando' "empezó la descarga"
  for i in $(seq 1 100); do ve; en '^En tu celular · sin internet$' >/dev/null && break; [ $((i % 10)) = 0 ] && python3 -c "import re,sys;print(re.findall('Bajando[^\"]*|Revisando[^\"]*|Esperando[^\"]*',open(sys.argv[1]).read())[:1])" "$T/u.xml"; sleep 5; done; sale '^En tu celular · sin internet$' "la IA quedó lista"
  # la prueba revisa el motor, no cuánto sabe el modelo: con Australia contesta «Sídney» con cualquier ajuste
  mem() { adb shell grep -E "VmRSS" "/proc/$(adb shell pidof $P:motor | tr -d "\r")/status" 2>&1 | tr -d "\r"; adb shell dumpsys meminfo $P:motor | tr -d "\r" | grep -E "TOTAL" | head -1; }
  adb shell cmd connectivity airplane-mode enable 2>/dev/null; dile '¿Cuál es la capital de Perú?'; sleep 3; foto pensando; ok=; for i in $(seq 1 80); do adb logcat -d -s Eclipse:I | grep -qE "IA: |falla" && { ok=1; break; }; sleep 3; done; [ -n "$ok" ] || MAL+=("la IA no terminó de contestar"); sale 'Lima' "la IA contesta sin internet"; foto ia-responde; echo "memoria: $(mem)"
  dile 'Escribe un mensaje corto de cumpleaños para Ana'; for i in $(seq 1 80); do [ "$(adb logcat -d -s Eclipse:I | grep -cE 'IA: |falla')" -ge 2 ] && break; sleep 3; done; sale '(feliz|felices|felicidades).*' "segunda pregunta"; foto ia-responde-2; adb logcat -d -s Eclipse | grep -E "IA: |falla"
  adb shell pidof $P:motor >/dev/null || MAL+=("la IA no estaba encendida"); adb shell input keyevent HOME; sleep 36; adb shell pidof $P:motor >/dev/null && MAL+=("la IA sigue encendida fuera de la app") || echo "bien: fuera de la app la IA se apaga sola"; adb shell cmd connectivity airplane-mode disable 2>/dev/null
  adb shell am start -W -n $P/.Chat >/dev/null; sleep 1; toca '^Ajustes$'; foto ajustes; toca 'Borrar la IA'; toca '^Borrar$'; sale 'Bajar la IA' "borrar la IA"; [ -z "$(adb shell ls /sdcard/Android/data/$P/files/ia 2>/dev/null)" ] || MAL+=("el archivo de la IA sigue ahí")
fi
adb logcat -d -s Eclipse > "$S/eclipse.txt"; adb logcat -d -b crash > "$S/caidas.txt"
if grep -q "$P" "$S/caidas.txt"; then echo "La app se cayó:"; head -40 "$S/caidas.txt"; exit 1; fi
[ ${#MAL[@]} = 0 ] || { echo "Algo no respondió:"; printf ' - %s\n' "${MAL[@]}"; exit 1; }; echo "Eclipse funciona"
