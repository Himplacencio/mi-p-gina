#!/usr/bin/env bash
# Prueba Gravity sin Steam: instala el paquete en un contenedor «archlinux», abre una pantalla falsa
# (Xvfb) con video por software (lavapipe, Vulkan sin tarjeta) y ejecuta juego.exe con Gravity.
# Uso (como root): probar-gravity.sh <carpeta con gravity-*.pkg.tar.zst> <carpeta de resultados>
set -euo pipefail
PKG="${1:?}"; OUT="${2:?}"; mkdir -p "$OUT"
sed -i '/^#\[multilib\]/,/^#Include/ s/^#//' /etc/pacman.conf
pacman -Syu --noconfirm --needed mingw-w64-gcc xorg-server-xvfb python vulkan-swrast \
    lib32-glibc lib32-gcc-libs imagemagick xorg-xwd >/dev/null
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
