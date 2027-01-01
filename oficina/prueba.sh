#!/bin/bash
# prueba.sh <carpeta>: con Windows ya preparado, abre Word y después un archivo en Excel, mira que convivan en la misma conexión y que al cerrarlos todo termine solo.
d="$1"; o="$(dirname "$0")/moonos-oficina"; export DISPLAY=:7 LANG=C.UTF-8 OFICINA_APAGA=-1; mkdir -p "$d" "$HOME/Documentos"; Xvnc :7 -geometry 1600x900 -depth 24 -SecurityTypes None >/dev/null 2>&1 &      # Xvfb dice que mide 1280x1024 aunque no sea cierto, y Windows le hace caso
 sleep 2; openbox >/dev/null 2>&1 & xsetroot -solid '#1d3050'; mal=0
revisa() { if [ "$2" = 0 ]; then echo "bien: $1"; else echo "MAL: $1"; mal=1; fi; }
foto() { import -window root "$d/$1.png"; xwininfo -root -tree | grep -E '"moonos-' | grep -v " 1x1" > "$d/$1.txt"; }
hay() { xwininfo -root -tree | grep "moonos-oficina" | grep -q "$1"; }
espera() { for i in $(seq "$2"); do hay "$1" && { echo "   ($i s)"; return 0; }; sleep 1; done; return 1; }
printf 'producto,precio\npan,10\nqueso,25\n' > "$HOME/Documentos/compras de la casa.csv"
python3 "$o" abrir word > "$d/word.log" 2>&1 & p=$!; espera "Microsoft Word" 120; revisa "abre Word" $?; sleep 12; foto 1-word
python3 "$o" abrir excel "$HOME/Documentos/compras de la casa.csv" > "$d/excel.log" 2>&1; revisa "el segundo pedido entra por la misma conexión" $?
espera "compras de la casa" 90; revisa "Excel abre el archivo de la carpeta personal" $?; hay "Microsoft Word"; revisa "Word sigue abierto" $?; [ "$(pgrep -c xfreerdp)" = 1 ]; revisa "hay una sola conexión" $?; sleep 10; foto 2-word-y-excel
python3 "$o" abrir powerpoint > "$d/powerpoint.log" 2>&1; espera "Microsoft PowerPoint" 90; revisa "abre PowerPoint" $?; sleep 10; foto 3-los-tres
for w in $(xprop -root _NET_CLIENT_LIST | grep -oE "0x[0-9a-f]+"); do xprop -id $w WM_NAME _KDE_NET_WM_DESKTOP_FILE 2>/dev/null | tr '\n' ' '; echo; done | tee "$d/nombres.txt"; for a in word excel powerpoint; do grep -q "moonos-$a" "$d/nombres.txt"; revisa "el escritorio reconoce $a" $?; done
xwininfo -root -tree | grep "moonos-oficina" | awk '{print $(NF-1)}' | grep -oE "^[0-9]+x[0-9]+" | awk -Fx '$1>1610||$2>910{m=1} END{exit m}'; revisa "ninguna ventana es más grande que la pantalla" $?
ps aux | grep xfreerdp | grep -v grep | grep -q "/p:"; [ $? != 0 ]; revisa "la clave no se ve en la lista de procesos" $?
for i in $(seq 12); do w=$(xprop -root _NET_ACTIVE_WINDOW | grep -oE "0x[0-9a-f]+"); xdotool key --clearmodifiers alt+F4; sleep 5; kill -0 $p 2>/dev/null || break; done; foto 4-cerrando; for i in $(seq 90); do kill -0 $p 2>/dev/null || break; sleep 1; done; ! kill -0 $p 2>/dev/null; revisa "al cerrar las ventanas termina solo ($i s)" $?
tail -5 "$d/word.log"; exit $mal
