#!/usr/bin/env bash
# =============================================================
#  Construye la ISO de MoonOS.
#  Requisitos: Arch Linux (o el contenedor Docker archlinux) y root.
#  Uso:  sudo ./build.sh
#  Variables opcionales: WORK=/ruta/trabajo  OUT=/ruta/salida
# =============================================================
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="${WORK:-/tmp/moonos-work}"
OUT="${OUT:-$HERE/out}"
PROFILE="$WORK/profile"
RELENG=/usr/share/archiso/configs/releng

msg() { printf '\n\033[1;35m==> %s\033[0m\n' "$*"; }
die() { printf '\033[1;31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }

[[ $EUID -eq 0 ]] || die "Ejecuta este script como root."
[[ -f /etc/arch-release ]] || die "Necesitas Arch Linux (o el contenedor Docker 'archlinux')."

msg "Configurando espejos e instalando archiso"
if ! grep -q '^Server' /etc/pacman.d/mirrorlist; then
    echo 'Server = https://geo.mirror.pkgbuild.com/$repo/os/$arch' > /etc/pacman.d/mirrorlist
fi
pacman-key --init
pacman-key --populate archlinux
pacman -Sy --noconfirm archlinux-keyring
pacman -Su --noconfirm --needed archiso

msg "Preparando el perfil (base: releng de archiso + MoonOS)"
rm -rf "$WORK"
mkdir -p "$PROFILE" "$OUT"

# Menús de arranque oficiales de archiso
for d in efiboot syslinux grub; do
    if [[ -d "$RELENG/$d" ]]; then cp -a "$RELENG/$d" "$PROFILE/"; fi
done
echo "Contenido de releng:"; find "$RELENG" -maxdepth 3 | sed "s|$RELENG|  releng|" | sort

# Archivos propios de MoonOS encima
cp -a "$HERE/profile/." "$PROFILE/"

# Luna, el asistente de voz: reconocimiento de voz, modelo en español, Piper y voces
msg "Descargando lo que necesita Luna (asistente de voz)"
pacman -S --noconfirm --needed unzip curl >/dev/null
bash "$HERE/luna-recursos.sh" "$PROFILE/airootfs"
bash "$HERE/tienda-logos.sh" "$PROFILE/airootfs"

# Paquete moonos-base: al instalar, MoonOS lo registra en pacman para que lo propio de
# MoonOS (Bienvenida, Luna, Tienda…) se actualice desde el repositorio de MoonOS
msg "Armando el paquete moonos-base"
pacman -S --noconfirm --needed base-devel >/dev/null
bash "$HERE/paquete/hacer-paquete.sh" "$HERE/profile/airootfs" "$PROFILE/airootfs/usr/share/moonos/paquete" \
    "${MOONOS_PKGVER:-$(TZ=UTC date +%Y.%m.%d.%H%M)}"

# Usar los mismos modos de arranque que el releng de esta versión de archiso
# (la lista puede ocupar varias líneas, así que se lee cargando el archivo)
releng_bootmodes="bootmodes=($(bash -c 'declare -A file_permissions; source "$1" >/dev/null; printf "%q " "${bootmodes[@]}"' _ "$RELENG/profiledef.sh"))"
[[ "$releng_bootmodes" != "bootmodes=()" ]] || die "No pude leer los modos de arranque de releng."
sed -i "s|^bootmodes=.*|${releng_bootmodes}|" "$PROFILE/profiledef.sh"
bash -n "$PROFILE/profiledef.sh" || die "profiledef.sh quedó con errores."

# Prueba «liviana» (solo a mano, para medir): sin drivers de NVIDIA ni Steam/Lutris en la ISO
if [[ "${MOONOS_LIVIANA:-0}" == 1 ]]; then
    echo "==> Versión liviana de prueba: sin NVIDIA, Steam ni Lutris"
    sed -i -E '/^(nvidia-open-dkms|nvidia-utils|lib32-nvidia-utils|nvidia-settings|steam|lutris)$/d' "$PROFILE/packages.x86_64"
fi
echo "Modos de arranque: $releng_bootmodes"

# Menús de arranque: kernel zen y nombre MoonOS
bootdirs=()
for d in efiboot syslinux grub; do if [[ -d "$PROFILE/$d" ]]; then bootdirs+=("$PROFILE/$d"); fi; done
find "${bootdirs[@]}" -type f \( -name '*.cfg' -o -name '*.conf' \) | while read -r f; do
    sed -i -e 's#/vmlinuz-linux\b#/vmlinuz-linux-zen#g' \
           -e 's#/initramfs-linux\.img#/initramfs-linux-zen.img#g' \
           -e 's#Arch Linux install medium#MoonOS Live#g' \
           -e 's#Arch Linux#MoonOS#g' "$f"
    # El sistema en vivo guarda lo que escribe en la RAM, con 256 MB por defecto: con Plasma, los cachés y
    # las apps eso se llena y el escritorio se cae (fondo negro, sin barra ni dock). Hasta la mitad de la RAM.
    grep -q 'cow_spacesize=' "$f" || sed -i -E 's#(archisobasedir=)#cow_spacesize=50% \1#g' "$f"
done
if grep -rl 'archisobasedir=' "${bootdirs[@]}" | xargs -r grep -L 'cow_spacesize=' | grep .; then
    die "Hay menús de arranque sin cow_spacesize (ver arriba)."
fi
grep -rh 'cow_spacesize=' "${bootdirs[@]}" | head -3
if grep -rnE 'vmlinuz-linux([^-]|$)|initramfs-linux\.img' "${bootdirs[@]}"; then
    die "Quedaron referencias al kernel 'linux' sin cambiar (ver arriba)."
fi

msg "Construyendo la ISO (esto tarda bastante)"
mkarchiso -v -w "$WORK/build" -o "$OUT" "$PROFILE"

cd "$OUT"
for iso in *.iso; do sha256sum "$iso" > "$iso.sha256"; done
msg "¡Listo! ISO en: $OUT"
ls -lh "$OUT"
