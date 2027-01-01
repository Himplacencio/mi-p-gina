#!/bin/bash
# Pone «Oficina» en la carpeta de la persona para probarla antes de publicarla. Sin contraseña.   probar.sh [quitar]
set -e
d="$HOME/.local/share/moonos-oficina-prueba"; b="$HOME/.local/bin"; a="$HOME/.local/share/applications"; i="$HOME/.local/share/icons/hicolor/scalable/apps"
if [ "$1" = quitar ]; then
  [ ! -x "$b/moonos-oficina" ] || "$b/moonos-oficina" quitar || true
  rm -rf "$d" "$b/moonos-oficina" "$a/moonos-oficina.desktop" "$i"/moonos-{oficina,word,excel,powerpoint}.svg; echo "Listo: se quitó Oficina."; exit 0
fi
o="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$d" "$b" "$a" "$i"; cp -r "$o"/{oem,iconos,moonos-oficina} "$d/"; cp "$o"/iconos/*.svg "$i/"; chmod +x "$d/moonos-oficina"
printf '#!/bin/sh\nOFICINA_COSAS="%s" exec python3 "%s/moonos-oficina" "$@"\n' "$d" "$d" > "$b/moonos-oficina"; chmod +x "$b/moonos-oficina"
sed "s#^Exec=.*#Exec=$b/moonos-oficina#" "$o/moonos-oficina.desktop" > "$a/moonos-oficina.desktop"; command -v update-desktop-database >/dev/null && update-desktop-database "$a" 2>/dev/null || true
echo "Listo: busca «Oficina» en el menú."; (setsid "$b/moonos-oficina" >/dev/null 2>&1 &)
