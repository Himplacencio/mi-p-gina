# Lo que comparten las pruebas: capturas, toques y comparaciones. Se usa con «.» desde probar.sh y probar-completa.sh (que ponen S, P, T y AQUI)
foto() { n=$((n + 1)); adb exec-out screencap -p > "$S/$(printf %02d $n)-$1.png"; }
t() { adb shell input "$@"; }
# espera a que la app que se abrió termine de acomodarse: algunas abren otra pantalla solas un rato después (Mensajes, la primera vez), y quedaba encima del inicio
asienta() { local a b k=0; for _ in $(seq 1 14); do b=$(adb shell dumpsys window | tr -d '\r' | grep mCurrentFocus | tail -1); [ "$a" = "$b" ] && [[ "$b" == *u0* ]] && k=$((k + 1)) || k=0; [ $k -ge 4 ] && return; a=$b; sleep .7; done; }
# así se ve el escritorio sin nada abierto; espera a que la pantalla quede quieta (dos capturas iguales), por si algo se sigue animando
base() { adb exec-out screencap > "$T/base"; for _ in $(seq 1 12); do sleep .8; [ "$(cambio)" -le 1 ] && return; mv "$T/ahora" "$T/base"; done; MAL+=("la pantalla no se queda quieta"); }
cambio() { adb exec-out screencap > "$T/ahora"; python3 "$AQUI/comparar.py" "$T/base" "$T/ahora"; }
abre() { local c; for _ in $(seq 1 14); do c=$(cambio); [ "$c" -ge 6 ] && { sleep 1.2; foto "$1"; return; }; sleep .4; done; foto "$1"; MAL+=("no se abrió: $1 (cambió $c %)"); }
vuelve() { local c; for _ in $(seq 1 14); do c=$(cambio); [ "$c" -le 3 ] && return; sleep .4; done; foto "sin-cerrar-$1"; MAL+=("no se cerró: $1 (queda $c %)"); }
# el menú que sale al dejar el dedo quieto en el inicio (si justo se estaba cerrando otra cosa, se intenta de nuevo)
menu() { for _ in 1 2 3; do t swipe 300 1000 300 1000 700; for _ in 1 2 3 4 5; do sleep .4; [ "$(cambio)" -ge 6 ] && { sleep .6; return; }; done; done; MAL+=("no se abre el menú del inicio"); }
estado() { adb shell dumpsys activity $P/.Inicio | grep -oE "MoonOS barra=[0-9]+ android=[01] levantado=[01] centro=[01] techo=[01]" | head -1; }
barra() { local e; for _ in $(seq 1 20); do e=$(estado); case "$e" in *"$1"*) return;; esac; sleep .4; done; MAL+=("barra de arriba, $2: «$e» en vez de «$1»"); }          # cuál de las dos barras se ve
claro() { local a b c; adb exec-out screencap > "$T/p"; read -r a b c < <(python3 "$AQUI/comparar.py" --punto $1 $2 "$T/p"); [ "${a:-0}" -gt 215 ] && [ "${b:-0}" -gt 215 ] && [ "${c:-0}" -gt 215 ] && MAL+=("$3 está en blanco ($a $b $c)"); return 0; }
texto() {          # toca lo que diga ese texto en una ventana de Android
    adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; local p; p=$(adb exec-out cat /sdcard/u.xml | python3 -c 'import re,sys
for n in re.findall(r"<node [^>]*>", sys.stdin.read()):
    a = dict(re.findall(r"([a-z-]+)=\"([^\"]*)\"", n))
    if a.get("text", "").lower() == sys.argv[1].lower():
        x, y, z, w = map(int, re.findall(r"\d+", a["bounds"])); print((x + z) // 2, (y + w) // 2); break' "$1"); [ -n "$p" ] && t tap $p; }
# dónde quedó una fila de los ajustes de MoonOS, por su nombre
fila() { adb shell dumpsys activity $P/.Inicio | tr -d '\r' | grep -oE "«$1»=[0-9]+,[0-9]+" | head -1 | cut -d= -f2 | tr , ' '; }
# abre los ajustes de MoonOS desde el inicio (dónde queda la fila del menú, según la pantalla); recién abierta, la app puede volver a mostrarse y cerrar el menú: entonces se repite y se avisa
a_ajustes() { local v; for v in 1 2 3; do t swipe 300 1000 300 1000 700; sleep 1.5; t tap 420 "${1:-1560}"; sleep 2; [ -n "$(fila "Copiar diagnóstico")" ] && return; echo "Los ajustes de MoonOS no se abrieron (vez $v)"; t keyevent BACK; sleep 1.5; done; MAL+=("los ajustes de MoonOS no se abren"); foto sin-ajustes; }
# si la app se cayó no tiene sentido seguir: cada comprobación esperaría en vano y la prueba parecería pegada
cayo() { adb logcat -d -b crash | grep -q "Process: $P" || return 1; adb logcat -d -b crash > "$S/caidas.txt"; adb logcat -d | tail -300 > "$S/registro.txt"; echo "la app se cayó" > "$S/fallas.txt"; echo "La app se cayó:"; head -40 "$S/caidas.txt"; exit 1; }
# cuántas veces se dibuja MoonOS en ese rato (segundos): con todo quieto tiene que ser casi nada
cuadros() { adb shell dumpsys gfxinfo $P reset >/dev/null 2>&1; sleep "$1"; adb shell dumpsys gfxinfo $P | tr -d '\r' | grep -m1 "Total frames rendered" | grep -oE "[0-9]+"; }
quieto() { local q; q=$(cuadros 8); echo "En reposo, $1: $q cuadros en 8 segundos"; [ "${q:-999}" -le 8 ] && return
    cuando; q=$(cuadros 8); echo "Otra vez, $1: $q cuadros en 8 segundos"; [ "${q:-999}" -le 8 ] || { cuando; MAL+=("$1 se dibuja sin parar ($q veces en 8 segundos)"); }; }          # si se dibuja sin parar, la segunda vez también
# en qué momento se hizo cada dibujo, para saber si fue una animación corta o algo que se repite
cuando() { adb shell dumpsys gfxinfo $P framestats | tr -d '\r' | python3 -c 'import sys
k = None; v = []
for l in sys.stdin:
    c = l.strip().split(",")
    if "IntendedVsync" in c: k = c.index("IntendedVsync")
    elif k is not None and len(c) > k and c[k].isdigit() and int(c[k]): v.append(int(c[k]) / 1e9)
v.sort(); print("Dibujos, en segundos desde el primero:", *["%.2f" % (x - v[0]) for x in v][-60:])'; }
