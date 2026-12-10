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
install -o constructor -m755 "$AQUI/11_moonos_eac" "$TRABAJO/llaves/11_moonos_eac"
chown -R constructor "$TRABAJO"
como() { sudo -u constructor --preserve-env=MOONOS_NVIDIA_SRC,MOONOS_EAC_LLAVE,MOONOS_EAC_CERT,MOONOS_EAC_GRUB "$@"; }

# --- 1) Fuente de los módulos NVIDIA open: la de nvidia-open-dkms de Arch (ya con sus parches),
#        de la misma versión que nvidia-utils. No se usa DKMS: solo se copia su código fuente.
NVVER="$(pacman -Si nvidia-utils | awk -F': *' '/^Version/{print $2; exit}')"
echo "nvidia-utils en Arch: $NVVER"
# Solo se descarga (pacman verifica la firma de Arch) y se extrae /usr/src: así no corren los
# ganchos de DKMS dentro del contenedor.
pacman -Sw --noconfirm nvidia-open-dkms >/dev/null
PKGNV="$(ls -t /var/cache/pacman/pkg/nvidia-open-dkms-*.pkg.tar.zst | head -1)"
echo "Fuente NVIDIA de Arch: ${PKGNV##*/}"
rm -rf "$TRABAJO/nvidia" "$TRABAJO/nvidia-pkg"; mkdir -p "$TRABAJO/nvidia-pkg"
bsdtar -xf "$PKGNV" -C "$TRABAJO/nvidia-pkg" usr/src
NVSRC_ARCH="$(find "$TRABAJO/nvidia-pkg/usr/src" -mindepth 1 -maxdepth 1 -type d -name 'nvidia*' | head -1)"
[[ -d $NVSRC_ARCH ]] || { echo "nvidia-open-dkms no trae /usr/src/nvidia-*"; exit 1; }
mv "$NVSRC_ARCH" "$TRABAJO/nvidia"; chown -R constructor "$TRABAJO/nvidia"
# Se usa la carpeta de arriba: su «make modules» primero arma la parte común (nv-kernel.o) y
# después kernel-open/. Los .ko quedan en kernel-open/.
MOONOS_NVIDIA_SRC="$TRABAJO/nvidia"
[[ -d $MOONOS_NVIDIA_SRC/kernel-open ]] || { echo "La fuente NVIDIA no trae kernel-open/"; ls "$MOONOS_NVIDIA_SRC"; exit 1; }
[[ -f $MOONOS_NVIDIA_SRC/Makefile ]] || { echo "No hay Makefile en la fuente NVIDIA"; ls "$TRABAJO/nvidia"; exit 1; }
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
sed -i -E '/^[[:space:]]*"\$pkgbase-docs"[[:space:]]*$/d' "$P"   # si pkgname=( ) ocupa varias líneas
if grep -q '"\$pkgbase-docs"' "$P"; then echo "No se pudo quitar el paquete -docs:"; grep -n -B3 -A3 'pkgbase-docs' "$P"; exit 1; fi
grep -n 'pkgbase=\|pkgname=\|_moonos_eac' "$P"

export MOONOS_EAC_LLAVE="$TRABAJO/llaves/db.key" MOONOS_EAC_CERT="$TRABAJO/llaves/db.crt" MOONOS_EAC_GRUB="$TRABAJO/llaves/11_moonos_eac"
como makepkg --syncdeps --noconfirm --skippgpcheck

# --- 3) Revisiones finales ---
for f in linux-moonos-eac-*.pkg.tar.zst; do
  if bsdtar -tf "$f" | grep -q 'signing_key.pem'; then echo "¡$f trae la llave privada de módulos!"; exit 1; fi
  cp "$f" "$SALIDA/"
done
P_KERNEL="$(ls linux-moonos-eac-[0-9]*.pkg.tar.zst | head -1)"
for x in etc/grub.d/11_moonos_eac usr/share/moonos/secure-boot/moonos-eac.crt; do
  bsdtar -tf "$P_KERNEL" | grep -qx "$x" || { echo "Al paquete $P_KERNEL le falta $x"; exit 1; }
done
if bsdtar -xOf "$P_KERNEL" usr/share/moonos/secure-boot/moonos-eac.crt | grep -q 'PRIVATE KEY'; then
  echo "¡El certificado del paquete trae una llave privada!"; exit 1
fi
ls -lh "$SALIDA"
echo "KERNEL-EAC-OK"
