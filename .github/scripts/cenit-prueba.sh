#!/bin/bash
# Prueba de Cenit (el navegador de MoonOS): lo abre en una pantalla virtual como un usuario normal,
# saca capturas (inicio, pestaña nueva, una página y el tema oscuro) y revisa que todo cargó.
# Uso: cenit-prueba.sh <carpeta de resultados>   (corre como usuario normal, con Xvfb ya en $DISPLAY)
set -u
OUT="$1"; mkdir -p "$OUT"
R="$OUT/resumen.txt"; : > "$R"
ok() { echo "OK   $*" | tee -a "$R"; }
mal() { echo "MAL  $*" | tee -a "$R"; FALLO=1; }
FALLO=0
PERFIL="$HOME/.local/share/moonos/cenit"

ventana() {  # la ventana grande de la clase pedida (Firefox también tiene ventanas ocultas chicas)
    for i in $(seq 40); do
        for w in $(xdotool search --classname "^${1:-cenit}\$" 2>/dev/null); do
            a=$(xdotool getwindowgeometry "$w" 2>/dev/null | sed -n 's/.*Geometry: \([0-9]*\)x.*/\1/p')
            [ "${a:-0}" -gt 300 ] && { echo "$w"; return; }
        done; sleep 1
    done; }
titulo() { xdotool getwindowname "$1" 2>/dev/null; }
foto() { import -window root "$OUT/$1.png"; }
cerrar() { pkill -f "firefox.*moonos/cenit"; for i in $(seq 20); do pgrep -f "firefox.*moonos/cenit" >/dev/null || return; sleep 1; done; pkill -9 -f "firefox.*moonos/cenit"; }

cenit > "$OUT/cenit.log" 2>&1 &
W=$(ventana)
if [ -n "$W" ]; then ok "la ventana abrió (clase cenit)"; else
    mal "no apareció la ventana"; foto 0-sin-ventana
    { echo "--- ventanas:"; for w in $(xdotool search --name . 2>/dev/null); do echo "$w $(xprop -id "$w" WM_CLASS 2>/dev/null) $(xdotool getwindowgeometry "$w" | tr '\n' ' ') $(xdotool getwindowname "$w")"; done
      echo "--- procesos:"; ps aux | grep -i [f]irefox | cut -c1-200; } >> "$R"
    exit 1; fi
xdotool windowsize "$W" 1280 800 windowmove "$W" 0 0 2>/dev/null
sleep 12
T=$(titulo "$W"); echo "título: $T" >> "$R"
[[ $T == *"Inicio · Cenit"* ]] && ok "abre en la página de inicio de Cenit" || mal "no abrió la página de inicio ($T)"
foto 1-inicio

xdotool key --window "$W" ctrl+t; sleep 4
T=$(titulo "$W"); echo "título pestaña nueva: $T" >> "$R"
[[ $T == *"Inicio · Cenit"* ]] && ok "la pestaña nueva es la página de Cenit" || mal "la pestaña nueva no es la de Cenit ($T)"
foto 2-pestana-nueva

xdotool key --window "$W" ctrl+l; sleep 1; xdotool type --delay 40 "moonoslinux.com"; xdotool key Return; sleep 10
xdotool key --window "$W" Escape; sleep 1
T=$(titulo "$W"); echo "título página: $T" >> "$R"
[[ -n $T && $T != *"Inicio · Cenit"* ]] && ok "abre páginas de internet" || mal "no abrió moonoslinux.com ($T)"
foto 3-pagina
cerrar

# Extensiones y ajustes que quedaron en el perfil
if grep -q 'uBlock0@raymondhill.net' "$PERFIL/extensions.json" 2>/dev/null &&
   python3 -c "import json,sys; d=json.load(open(sys.argv[1])); a=[x for x in d['addons'] if x['id']=='uBlock0@raymondhill.net']; sys.exit(0 if a and a[0]['active'] else 1)" "$PERFIL/extensions.json"; then
    ok "uBlock Origin activo"
else mal "uBlock Origin no quedó activo"; fi
[ -L "$PERFIL/chrome" ] && ok "estilos de Cenit enlazados en el perfil" || mal "falta el enlace chrome del perfil"

# Tema oscuro (como si el escritorio estuviera en oscuro)
echo 'user_pref("ui.systemUsesDarkTheme", 1);' > "$PERFIL/user.js"
cenit > "$OUT/cenit-oscuro.log" 2>&1 &
W=$(ventana); sleep 12
[ -n "$W" ] && xdotool windowsize "$W" 1280 800 windowmove "$W" 0 0
sleep 2; foto 4-oscuro
cerrar; rm -f "$PERFIL/user.js"

# Antes y después: Firefox normal (perfil nuevo, sin Cenit) en su inicio y en moonoslinux.com.
# Además comprueba que los ajustes de Cenit no se meten en Firefox normal.
FN=/tmp/firefox-normal; mkdir -p "$FN"
printf 'user_pref("browser.aboutwelcome.enabled", false);\nuser_pref("startup.homepage_welcome_url", "");\nuser_pref("browser.startup.homepage_override.mstone", "ignore");\nuser_pref("trailhead.firstrun.didSeeAboutWelcome", true);\n' > "$FN/user.js"
firefox --profile "$FN" --name firefoxnormal --class FirefoxNormal about:home > "$OUT/firefox-normal.log" 2>&1 &
W=$(ventana firefoxnormal)
if [ -n "$W" ]; then
    xdotool windowsize "$W" 1280 800 windowmove "$W" 0 0; sleep 10
    T=$(titulo "$W"); echo "título Firefox normal: $T" >> "$R"
    [[ $T != *Cenit* ]] && ok "Firefox normal no cambia (no usa la página de Cenit)" || mal "Firefox normal quedó con lo de Cenit"
    foto antes-inicio
    xdotool key --window "$W" ctrl+l; sleep 1; xdotool type --delay 40 "moonoslinux.com"; xdotool key Return; sleep 10
    xdotool key --window "$W" Escape; sleep 1; foto antes-pagina
else mal "Firefox normal no abrió"; fi
pkill -f "firefox.*firefox-normal"; sleep 3
LETRA=$(fc-match -f '%{file}' 'Inter:bold')
par() {  # par <antes.png> <después.png> <salida.png>
    magick \( "$1" -resize 960x -gravity North -background '#14121F' -splice 0x70 -fill white -font "$LETRA" -pointsize 34 -annotate +0+16 'Antes · Firefox' \) \
           \( "$2" -resize 960x -gravity North -background '#14121F' -splice 0x70 -fill '#C9BCFF' -font "$LETRA" -pointsize 34 -annotate +0+16 'Después · Cenit' \) \
           -background '#14121F' -gravity Center +append -bordercolor '#14121F' -border 20 "$3" 2>>"$R" \
    || convert "$1" "$2" +append "$3"
}
[ -s "$OUT/antes-inicio.png" ] && par "$OUT/antes-inicio.png" "$OUT/1-inicio.png" "$OUT/antes-despues-inicio.png"
[ -s "$OUT/antes-pagina.png" ] && par "$OUT/antes-pagina.png" "$OUT/3-pagina.png" "$OUT/antes-despues-pagina.png"

[ $FALLO = 0 ] && echo "CENIT-OK" | tee -a "$R" || echo "CENIT-FALLA" | tee -a "$R"
exit $FALLO
