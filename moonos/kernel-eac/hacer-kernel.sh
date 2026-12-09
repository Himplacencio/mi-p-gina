#!/bin/bash
# Compila «linux-moonos-eac»: el linux-zen de Arch con los ajustes que pide Easy Anti-Cheat Linux v2
# (lockdown «integrity», solo módulos firmados, sin kexec ni hibernación, BPF LSM, IOMMU) y con los
# módulos NVIDIA open ya compilados y firmados (DKMS no sirve: sus módulos no estarían firmados).
#
# Uso, como root dentro de un contenedor archlinux:
#   hacer-kernel.sh <carpeta-de-trabajo> <carpeta-de-salida>
# Variables: MOONOS_EAC_LLAVE y MOONOS_EAC_CERT = rutas de la llave y el certificado de Secure Boot
# de MoonOS (PEM) con los que se firma vmlinuz.
set -euo pipefail
TRABAJO="$1"; SALIDA="$2"
AQUI="$(cd "$(dirname "$0")" && pwd)"
: "${MOONOS_EAC_LLAVE:?falta MOONOS_EAC_LLAVE}" "${MOONOS_EAC_CERT:?falta MOONOS_EAC_CERT}"

pacman -Syu --noconfirm --needed base-devel git sbsigntools >/dev/null
id constructor >/dev/null 2>&1 || useradd -m constructor
echo 'constructor ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/constructor
sed -i "s/^#\?MAKEFLAGS=.*/MAKEFLAGS=\"-j$(nproc)\"/" /etc/makepkg.conf
mkdir -p "$TRABAJO" "$SALIDA"
install -d -o constructor -m700 "$TRABAJO/llaves"
install -o constructor -m600 "$MOONOS_EAC_LLAVE" "$TRABAJO/llaves/db.key"
install -o constructor -m644 "$MOONOS_EAC_CERT" "$TRABAJO/llaves/db.crt"
chown -R constructor "$TRABAJO"
como() { sudo -u constructor --preserve-env=MOONOS_NVIDIA_SRC,MOONOS_EAC_LLAVE,MOONOS_EAC_CERT "$@"; }

# --- 1) Fuente de los módulos NVIDIA open: la misma versión que nvidia-utils de Arch ---
NVVER="$(pacman -Si nvidia-utils | awk -F': *' '/^Version/{print $2; exit}')"
echo "nvidia-utils en Arch: $NVVER"
cd "$TRABAJO"
rm -rf nvidia-open
como git clone -q https://gitlab.archlinux.org/archlinux/packaging/packages/nvidia-open.git
cd nvidia-open
ETIQUETA="$(como git tag -l "${NVVER%-*}-*" | sort -V | tail -1)"
if [[ -n $ETIQUETA ]]; then
  como git checkout -q "$ETIQUETA"; echo "nvidia-open: etiqueta $ETIQUETA"
else
  echo "AVISO: no hay etiqueta de nvidia-open para ${NVVER%-*}; se usa la rama principal"
fi
como makepkg --nobuild --nodeps --skippgpcheck --noconfirm
echo "Contenido de src/:"; ls -la src/
buscar_nv() { find "$PWD/src" -maxdepth 3 -path '*/kernel-open/Makefile' | head -1; }
if [[ -z "$(buscar_nv)" ]]; then
  # Arch usa el instalador .run de NVIDIA y lo extrae recién en build(): se extrae aquí.
  RUN="$(find "$PWD/src" -maxdepth 1 -name 'NVIDIA-Linux-*.run' | head -1)"
  [[ -n $RUN ]] || { echo "No hay kernel-open ni instalador .run en src/"; exit 1; }
  echo "Extrayendo $RUN"
  como sh "$RUN" --extract-only --target "$PWD/src/nvidia-run" >/dev/null
  # Parches de Arch para el kernel (si los hay), en el mismo orden que el PKGBUILD.
  for parche in $(grep -oE '[A-Za-z0-9._+-]+\.patch' PKGBUILD | awk '!v[$0]++'); do
    [[ -f src/$parche ]] || continue
    echo "Parche de Arch: $parche"
    como patch -d "$PWD/src/nvidia-run" -Np1 -i "$PWD/src/$parche"
  done
fi
MOONOS_NVIDIA_SRC="$(dirname "$(buscar_nv)")"
MOONOS_NVIDIA_SRC="${MOONOS_NVIDIA_SRC%/kernel-open}"
[[ -f $MOONOS_NVIDIA_SRC/kernel-open/Makefile ]] || { echo "No se encontró kernel-open"; exit 1; }
export MOONOS_NVIDIA_SRC
echo "Fuente NVIDIA: $MOONOS_NVIDIA_SRC"

# --- 2) PKGBUILD de linux-zen con los cambios de MoonOS ---
cd "$TRABAJO"
rm -rf linux-zen
como git clone -q --depth 1 https://gitlab.archlinux.org/archlinux/packaging/packages/linux-zen.git
cd linux-zen
P=PKGBUILD
exige() { local n; n="$(grep -cE "$1" "$P" || true)"; [[ $n == "${2:-1}" ]] || { echo "PKGBUILD cambió: «$1» aparece $n veces"; exit 1; }; }
exige '^pkgbase=linux-zen$'
exige '^  make olddefconfig$'
exige '^  make all$'
exige '^pkgname=\('
exige '^_package\(\) \{'
sed -i 's/^pkgbase=linux-zen$/pkgbase=linux-moonos-eac/' "$P"
sed -i "s/^pkgdesc=.*/pkgdesc='Linux ZEN (MoonOS, para Easy Anti-Cheat)'/" "$P"
sed -i 's/^  make olddefconfig$/&\n  _moonos_eac_config/' "$P"
sed -i 's/^  make all$/&\n  _moonos_eac_build/' "$P"
# Sin el paquete de documentación (tarda y no hace falta).
sed -i '/make htmldocs/d' "$P"
sed -i -E '/^ *(graphviz|imagemagick|python-sphinx|texlive-latexextra)$/d' "$P"
sed -i -E 's/^pkgname=\((.*) "\$pkgbase-docs"\)/pkgname=(\1)/' "$P"
# El bloque de MoonOS va justo antes de «pkgname=(».
awk -v inc="$AQUI/moonos-eac.inc.sh" '/^pkgname=\(/{ while ((getline l < inc) > 0) print l } { print }' "$P" > "$P.nuevo"
mv "$P.nuevo" "$P"; chown constructor "$P"
if grep -q '"\$pkgbase-docs"' "$P"; then echo "No se pudo quitar el paquete -docs"; exit 1; fi
grep -n 'pkgbase=\|pkgname=\|_moonos_eac' "$P"

export MOONOS_EAC_LLAVE="$TRABAJO/llaves/db.key" MOONOS_EAC_CERT="$TRABAJO/llaves/db.crt"
como makepkg --syncdeps --noconfirm --skippgpcheck

# --- 3) Revisiones finales ---
for f in linux-moonos-eac-*.pkg.tar.zst; do
  if bsdtar -tf "$f" | grep -q 'signing_key.pem'; then echo "¡$f trae la llave privada de módulos!"; exit 1; fi
  cp "$f" "$SALIDA/"
done
ls -lh "$SALIDA"
echo "KERNEL-EAC-OK"
