#!/usr/bin/env bash
# =============================================================
#  Gravity: la capa de compatibilidad de MoonOS para jugar juegos de Windows en Steam.
#  Base: Proton-GE (GloriousEggroll/proton-ge-custom, el Proton de la comunidad, que trae más
#  arreglos y códecs que el de Steam). Este script toma la última versión publicada, comprueba su
#  sha512, la renombra «Gravity» y arma el paquete de pacman «gravity», que la deja en
#  /usr/share/steam/compatibilitytools.d/gravity (Steam la muestra en Propiedades → Compatibilidad).
#  Los arreglos propios de MoonOS se agregan en arreglos/ (por ahora vacío).
#  Licencias: las de Proton-GE (vienen dentro, en LICENSE*), sin cambios.
#  Se ejecuta como root dentro de un contenedor «archlinux».
#  Uso: hacer-gravity.sh <carpeta de salida> [etiqueta de GE, por ejemplo GE-Proton10-25]
# =============================================================
set -euo pipefail
OUT="${1:?falta la carpeta de salida}"; TAG="${2:-}"
pacman -Syu --noconfirm --needed base-devel jq curl >/dev/null
API=https://api.github.com/repos/GloriousEggroll/proton-ge-custom/releases
if [[ -n "$TAG" ]]; then info="$(curl -fsSL "$API/tags/$TAG")"; else info="$(curl -fsSL "$API/latest")"; fi
TAG="$(jq -r .tag_name <<<"$info")"
# la versión para PC (x86_64): el archivo se llama exactamente «<etiqueta>.tar.gz»; las de ARM llevan otro nombre
url_tar="$(jq -r --arg n "$TAG.tar.gz" '.assets[] | select(.name == $n) | .browser_download_url' <<<"$info")"
url_sum="$(jq -r --arg n "$TAG.sha512sum" '.assets[] | select(.name == $n) | .browser_download_url' <<<"$info")"
[[ -n "$url_tar" && -n "$url_sum" ]] || { echo "No encontré $TAG.tar.gz para PC en la versión publicada:" >&2; jq -r '.assets[].name' <<<"$info" >&2; exit 1; }
[[ "$TAG" =~ ^GE-Proton([0-9]+)-([0-9]+)$ ]] || { echo "Etiqueta inesperada: $TAG" >&2; exit 1; }
VER="${BASH_REMATCH[1]}.${BASH_REMATCH[2]}"
echo "Base: $TAG → Gravity $VER"

id compila &>/dev/null || useradd -m compila
W=/home/compila/gravity; rm -rf "$W"; runuser -u compila -- mkdir -p "$W"
cd "$W"
runuser -u compila -- curl -fsSL -o base.tar.gz "$url_tar"
runuser -u compila -- curl -fsSL -o base.sha512sum "$url_sum"
[[ "$(sha512sum base.tar.gz | cut -d' ' -f1)" == "$(cut -d' ' -f1 base.sha512sum)" ]] \
    || { echo "El sha512 de $TAG no coincide: no se arma el paquete" >&2; exit 1; }
SUMA="$(sha512sum base.tar.gz | cut -d' ' -f1)"

cat > PKGBUILD <<EOF
# Gravity: Proton de MoonOS (base $TAG)
pkgname=gravity
pkgver=$VER
pkgrel=1
pkgdesc="Gravity: capa de compatibilidad de MoonOS para juegos de Windows en Steam (base Proton-GE $TAG)"
arch=('x86_64')
url="https://moonoslinux.com"
license=('BSD-3-Clause' 'LGPL-2.1-or-later' 'custom')
depends=('steam')
options=('!strip' '!debug')
source=("base.tar.gz")
sha512sums=('$SUMA')
noextract=("base.tar.gz")

package() {
    local d="\$pkgdir/usr/share/steam/compatibilitytools.d/gravity"
    mkdir -p "\$d"
    tar -xzf "\$srcdir/base.tar.gz" -C "\$d" --strip-components=1
    # nombre que se ve en Steam
    cat > "\$d/compatibilitytool.vdf" <<'VDF'
"compatibilitytools"
{
  "compat_tools"
  {
    "Gravity"
    {
      "install_path" "."
      "display_name" "Gravity $VER (MoonOS)"
      "from_oslist"  "windows"
      "to_oslist"    "linux"
    }
  }
}
VDF
    echo "Gravity $VER — base $TAG (github.com/GloriousEggroll/proton-ge-custom)" > "\$d/GRAVITY"
    install -d "\$pkgdir/usr/share/licenses/gravity"
    for f in "\$d"/LICENSE*; do [[ -f "\$f" ]] && ln -s "/usr/share/steam/compatibilitytools.d/gravity/\$(basename "\$f")" "\$pkgdir/usr/share/licenses/gravity/"; done
}
EOF
chown compila PKGBUILD
runuser -u compila -- env PKGDEST="$W/salida" makepkg --noconfirm --nodeps
# comprobar que es para PC y no para ARM
readelf -h "$W/pkg/gravity/usr/share/steam/compatibilitytools.d/gravity/files/bin/wine" | grep -q 'X86-64' \
    || { echo "El wine de $TAG no es para PC (x86_64): no se publica" >&2; exit 1; }
mkdir -p "$OUT"; cp "$W"/salida/gravity-*.pkg.tar.zst "$OUT/"
ls -lh "$OUT"
