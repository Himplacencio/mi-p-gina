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
    if [[ "$p" == calamares ]]; then
        # El PKGBUILD del AUR deja afuera «packagechooser» (en la lista _skip_modules=( … ) o en
        # SKIP_MODULES="…"): MoonOS lo usa para la página «Tu estilo» del instalador (sin él, Calamares no
        # arranca). Se compila igual y con «.2» en pkgrel, para que reemplace al paquete anterior del
        # repositorio de MoonOS (2.1 salió sin el módulo). Después de compilar se comprueba que esté.
        perl -0pi -e 's/(_skip_modules=\()([^)]*)/my ($i, $l) = ($1, $2); $l =~ s#\bpackagechooserq?\b##g; "$i$l"/ge;
                      s/(SKIP_MODULES=["\x27])([^"\x27]*)/my ($i, $l) = ($1, $2); $l =~ s#\bpackagechooserq?\b##g; "$i$l"/ge' "$dir/PKGBUILD"
        # «.3»: arreglo para kpmcore 26.12 (calamares-kpmcore.pl). Sin él, Calamares no reconocía «btrfs»
        # en partition.conf e instalaba en ext4. Se aplica en prepare(), después del prepare() del AUR.
        sed -i -E 's/^pkgrel=([0-9]+)$/pkgrel=\1.3/' "$dir/PKGBUILD"
        install -o compila -m 644 "$(dirname "$(readlink -f "$0")")/calamares-kpmcore.pl" "$dir/moonos-kpmcore.pl"
        sed -i -E 's/^prepare\(\)/_prepare_aur()/' "$dir/PKGBUILD"
        cat >> "$dir/PKGBUILD" <<'FIN'

prepare() {
    if declare -F _prepare_aur >/dev/null; then _prepare_aur; fi
    cd "$srcdir"
    grep -rlE '(typeForName|nameForType)\(' --include=*.cpp --include=*.h . | xargs -r perl -pi "$startdir/moonos-kpmcore.pl"
    if grep -rnE '(typeForName|nameForType)\([^;]*("C"|fsLanguage)' --include=*.cpp --include=*.h .; then
        echo "Quedaron nombres de sistemas de archivos sin arreglar para kpmcore 26.12" >&2; return 1
    fi
    grep -q 'typeForUntranslatedName' -r --include=PartUtils.cpp . || { echo "No se aplicó el arreglo de kpmcore" >&2; return 1; }
}
FIN
        sed -n '/_skip_modules=(/,/)/p; /SKIP_MODULES/p; /^pkgrel/p' "$dir/PKGBUILD"
    fi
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
    if [[ "$p" == calamares ]] && ! bsdtar -tf "$(ls "$SALIDA"/calamares-[0-9]*.pkg.tar.zst | tail -1)" | grep -q 'usr/lib/calamares/modules/packagechooser/'; then
        echo "El paquete de Calamares salió sin packagechooser: no se publica" >&2; exit 1
    fi
    # (la versión empieza con un número, o con «r» en los paquetes -git: r6.2cb7219)
    pacman -U --noconfirm --asdeps $(ls "$SALIDA"/"$p"-[0-9r]*.pkg.tar.zst) >/dev/null
done
mkdir -p "$OUT"
cp "$SALIDA"/*.pkg.tar.zst "$OUT/"
ls -lh "$OUT"
