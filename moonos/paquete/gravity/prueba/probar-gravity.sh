#!/usr/bin/env bash
# Prueba Gravity sin Steam: instala el paquete en un contenedor «archlinux», abre una pantalla falsa
# (Xvfb) con video por software (lavapipe, Vulkan sin tarjeta) y ejecuta juego.exe con Gravity.
# Uso (como root): probar-gravity.sh <carpeta con gravity-*.pkg.tar.zst> <carpeta de resultados>
set -euo pipefail
PKG="${1:?}"; OUT="${2:?}"; mkdir -p "$OUT"
sed -i '/^#\[multilib\]/,/^#Include/ s/^#//' /etc/pacman.conf
# si la imagen de Arch cambió y la sección no quedó activa, se agrega (ahí están los paquetes de 32 bits)
grep -q '^\[multilib\]' /etc/pacman.conf || printf '\n[multilib]\nInclude = /etc/pacman.d/mirrorlist\n' >> /etc/pacman.conf
pacman -Syu --noconfirm --needed mingw-w64-gcc xorg-server-xvfb python vulkan-swrast \
    lib32-glibc lib32-gcc-libs freetype2 imagemagick xorg-xwd >/dev/null
# FreeType de 32 bits (los programas de 32 bits lo necesitan para mostrar texto); aparte, para ver el motivo si falla
# lo de 32 bits que en MoonOS trae Steam (sin esto, un programa de 32 bits no puede abrir ventanas)
pacman -S --noconfirm --needed lib32-libx11 lib32-libxext lib32-libxrandr lib32-libxi lib32-libxcursor lib32-libxcomposite \
    lib32-libxinerama lib32-libxrender lib32-fontconfig lib32-mesa lib32-vulkan-icd-loader >/dev/null
pacman -S --noconfirm --needed lib32-freetype2 >/dev/null || { pacman -Sy >/dev/null; pacman -S --noconfirm --needed lib32-freetype2 >/dev/null; } \
    || { echo "No se pudo instalar lib32-freetype2:"; pacman -Ss freetype; exit 1; }
pacman -U --noconfirm --nodeps --nodeps "$PKG"/gravity-*.pkg.tar.zst >/dev/null
G=/usr/share/steam/compatibilitytools.d/gravity
grep -q '"display_name" "Gravity' "$G/compatibilitytool.vdf"
echo "----- diagnóstico -----"
pacman -S --noconfirm --needed file >/dev/null
ls -la "$G" "$G/files/bin" | head -40
file -L "$G"/files/bin/* | head; head -c 200 "$G/files/bin/wine" | od -c | head -5
cat "$G/version" 2>/dev/null; cat "$G/GRAVITY"
cp "$(dirname "$0")/juego.c" /tmp/juego.c
mkdir -p /tmp/juego
x86_64-w64-mingw32-gcc -O2 -o /tmp/juego/juego.exe /tmp/juego.c -ld3d11 -ldxgi -luuid
Xvfb :9 -screen 0 1280x720x24 & export DISPLAY=:9; sleep 2
mkdir -p /tmp/pfx /tmp/steam
export STEAM_COMPAT_DATA_PATH=/tmp/pfx STEAM_COMPAT_CLIENT_INSTALL_PATH=/tmp/steam SteamAppId=0 SteamGameId=0 \
       PROTON_LOG=1 PROTON_LOG_DIR="$OUT" WINEDEBUG=-all
cd /tmp/juego
( for i in $(seq -w 1 90); do sleep 4; xwd -root -silent 2>/dev/null | magick xwd:- "$OUT/pantalla-$i.png" 2>/dev/null; done ) &
timeout 600 python3 "$G/proton" waitforexitandrun /tmp/juego/juego.exe || echo "salida: $?"
cp -f resultado.txt "$OUT/" 2>/dev/null || true
[[ -f cuadro.bmp ]] && magick cuadro.bmp "$OUT/cuadro.png"
echo "----- resultado -----"; cat "$OUT/resultado.txt" 2>/dev/null || echo "(no hay resultado.txt)"
grep -q '^OK' "$OUT/resultado.txt"

# ---------- el lanzador «gravity» (doble clic en un .exe, fuera de Steam) ----------
L="${GRAVITY_LANZADOR:-}"
if [[ -z "$L" ]]; then echo "(sin lanzador: no se prueba el doble clic)"; exit 0; fi
pacman -S --noconfirm --needed python-pyqt6 >/dev/null
export GRAVITY_SI=1; unset STEAM_COMPAT_DATA_PATH SteamAppId SteamGameId PROTON_LOG PROTON_LOG_DIR
lanzar() {   # lanzar <nombre> <archivo> [argumentos]: guarda el registro y lo muestra si falla
    local n="$1"; shift
    local rc=0; timeout 600 python3 "$L" "$@" || rc=$?
    cp -f "$HOME/.local/share/gravity/ultimo-registro.txt" "$OUT/registro-$n.txt" 2>/dev/null || true
    echo "lanzador $n: salida $rc"; return 0
}
echo "----- lanzador: juego de 64 bits con Direct3D 11 -----"
rm -f /tmp/juego/resultado.txt; lanzar juego64 /tmp/juego/juego.exe
cat /tmp/juego/resultado.txt 2>/dev/null; grep -q '^OK' /tmp/juego/resultado.txt || { cat "$OUT/registro-juego64.txt"; exit 1; }

echo "----- lanzador: programa de 32 bits -----"
mkdir -p "/tmp/programa con espacios"; P="/tmp/programa con espacios"
i686-w64-mingw32-gcc -O2 -o "$P/programa32.exe" "$(dirname "$0")/programa32.c"
lanzar exe32 "$P/programa32.exe" hola
cat "$P/resultado32.txt" 2>/dev/null; tr -d '\r' < "$P/resultado32.txt" | grep -qx 'OK32 hola' || { cat "$OUT/registro-exe32.txt"; exit 1; }

echo "----- lanzador: archivo .bat -----"
printf '@echo off\r\nprograma32.exe bat\r\n' > "$P/prueba.bat"; rm -f "$P/resultado32.txt"
lanzar bat "$P/prueba.bat"
cat "$P/resultado32.txt" 2>/dev/null; tr -d '\r' < "$P/resultado32.txt" | grep -qx 'OK32 bat' || { cat "$OUT/registro-bat.txt"; exit 1; }

echo "----- lanzador: acceso directo en el menú -----"
M="$HOME/.local/share/gravity/prefijo/pfx/drive_c/ProgramData/Microsoft/Windows/Start Menu/Programs"
mkdir -p "$M"; printf 'L\0\0\0C:\\Program Files\\Prueba\\prueba.exe\0' > "$M/Prueba Gravity.lnk"
python3 "$L" --menu
grep -l '^Name=Prueba Gravity$' "$HOME"/.local/share/applications/gravity/*.desktop
echo "OK: el lanzador abre .exe de 64 y 32 bits y .bat, y pone los accesos directos en el menú" | tee "$OUT/lanzador.txt"
