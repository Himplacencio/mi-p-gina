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

ventana() { for i in $(seq 40); do w=$(xdotool search --classname '^cenit$' 2>/dev/null | tail -1); [ -n "$w" ] && { echo "$w"; return; }; sleep 1; done; }
titulo() { xdotool getwindowname "$1" 2>/dev/null; }
foto() { import -window root "$OUT/$1.png"; }
cerrar() { pkill -f "firefox.*moonos/cenit"; for i in $(seq 20); do pgrep -f "firefox.*moonos/cenit" >/dev/null || return; sleep 1; done; pkill -9 -f "firefox.*moonos/cenit"; }

cenit > "$OUT/cenit.log" 2>&1 &
W=$(ventana)
[ -n "$W" ] && ok "la ventana abrió (clase cenit)" || { mal "no apareció la ventana"; cat "$OUT/cenit.log"; exit 1; }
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

# Firefox normal (otro perfil) no tiene que cambiar
timeout 40 firefox --headless --screenshot "$OUT/firefox-normal.png" about:blank >/dev/null 2>&1
[ -s "$OUT/firefox-normal.png" ] && ok "Firefox normal sigue abriendo" || mal "Firefox normal no abrió"

[ $FALLO = 0 ] && echo "CENIT-OK" | tee -a "$R" || echo "CENIT-FALLA" | tee -a "$R"
exit $FALLO
