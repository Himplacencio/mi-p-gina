#!/usr/bin/env bash
# =============================================================
#  Compila paquetes del AUR para el repositorio de MoonOS
#  (lo que MoonOS necesita y no está en los repositorios oficiales de Arch).
#  Se ejecuta como root dentro de un contenedor «archlinux» desechable:
#    - las dependencias las instala root con pacman (de los repositorios oficiales)
#    - makepkg compila con un usuario normal, sin sudo
#    - las firmas de las fuentes se comprueban (se importan las claves que pide el PKGBUILD)
#  Uso: compilar-aur.sh <carpeta de salida> paquete1 paquete2 ...
#       (en orden: si uno depende de otro del AUR, va primero)
# =============================================================
set -euo pipefail
OUT="${1:?falta la carpeta de salida}"; shift
pacman -Syu --noconfirm --needed base-devel git >/dev/null
id compila &>/dev/null || useradd -m compila
SALIDA=/home/compila/salida
runuser -u compila -- mkdir -p "$SALIDA"

for p in "$@"; do
    echo "==> $p"
    dir="/home/compila/$p"
    runuser -u compila -- git clone --depth 1 "https://aur.archlinux.org/$p.git" "$dir"
    info="$(cd "$dir" && runuser -u compila -- makepkg --printsrcinfo)"
    echo "$info" | grep -E '^\s*(pkgver|pkgrel) =' || true
    # dependencias (sin la versión): las que estén en los repositorios oficiales las instala root
    deps="$(echo "$info" | sed -nE 's/^\s*(depends|makedepends) = ([^<>=]+).*/\2/p' | sort -u)"
    oficiales=""; for d in $deps; do pacman -Si "$d" &>/dev/null && oficiales+=" $d"; done
    [[ -n "$oficiales" ]] && pacman -S --noconfirm --needed --asdeps $oficiales >/dev/null
    # claves para comprobar las firmas de las fuentes
    for k in $(echo "$info" | sed -nE 's/^\s*validpgpkeys = (.*)/\1/p'); do
        runuser -u compila -- gpg --batch --keyserver hkps://keyserver.ubuntu.com --recv-keys "$k" || true
    done
    (cd "$dir" && runuser -u compila -- env PKGDEST="$SALIDA" makepkg --noconfirm)
    # para que el siguiente paquete pueda usarlo como dependencia
    rm -f "$SALIDA"/*-debug-*.pkg.tar.zst
    # (la versión empieza con un número, o con «r» en los paquetes -git: r6.2cb7219)
    pacman -U --noconfirm --asdeps $(ls "$SALIDA"/"$p"-[0-9r]*.pkg.tar.zst) >/dev/null
done
mkdir -p "$OUT"
cp "$SALIDA"/*.pkg.tar.zst "$OUT/"
ls -lh "$OUT"
