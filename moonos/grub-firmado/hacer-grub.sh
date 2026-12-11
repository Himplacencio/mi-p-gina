#!/bin/bash
# Arma el paquete «moonos-grub-firmado»: un GRUB para UEFI igual para todos los PCs, con todos los módulos
# adentro y firmado con la llave de Secure Boot de MoonOS (la misma que firma linux-moonos-eac).
# Así, con «moonos-secureboot eac», el PC solo necesita confiar en la llave de MoonOS: ninguna llave creada
# en el PC (Easy Anti-Cheat pide que todas las llaves sean de la distribución).
#
# GRUB lee primero el grub.cfg que está junto a él en la partición EFI (lo escribe moonos-secureboot): ese
# busca el disco de MoonOS y abre /boot/grub/grub.cfg. GRUB le pide a shim que verifique el kernel.
#
# Uso (dentro de un contenedor de Arch, como root): hacer-grub.sh <llave.key> <cert.crt> <carpeta-salida>
set -euo pipefail
LLAVE="$1"; CERT="$2"; SALIDA="$3"
pacman -Syu --noconfirm --needed grub sbsigntools base-devel >/dev/null

# Los mismos módulos que pone «moonos-secureboot preparar» (con Secure Boot no se cargan sueltos)
MODULOS="all_video boot btrfs cat chain configfile echo efifwsetup efinet ext2 fat font gettext gfxmenu gfxterm
gfxterm_background gzio halt help iso9660 jpeg keystatus loadenv loopback linux ls lsefi lsefimmap lsefisystab
memdisk minicmd normal ntfs part_msdos part_gpt password_pbkdf2 png probe reboot regexp search search_fs_uuid
search_fs_file search_label serial sleep smbios squash4 test tpm true video xfs cpuid play cryptodisk luks luks2
lvm mdraid09 mdraid1x raid5rec raid6rec zstd"

T="$(mktemp -d)"; chmod 755 "$T"
cat > "$T/interno.cfg" <<'CFG'
if [ -f ${cmdpath}/grub.cfg ]; then configfile ${cmdpath}/grub.cfg; fi
configfile ${prefix}/grub.cfg
CFG
V="$(pacman -Q grub | awk '{print $2}')"; V="${V#*:}"; V="${V%-*}"
sbat() {   # $1 = generación de GRUB (vacío = la del sbat.csv de Arch)
    if [[ -f /usr/share/grub/sbat.csv ]]; then cp /usr/share/grub/sbat.csv "$T/sbat.csv"
    else printf 'sbat,1,SBAT Version,sbat,1,https://github.com/rhboot/shim/blob/main/SBAT.md\ngrub,4,Free Software Foundation,grub,%s,https://www.gnu.org/software/grub/\n' "$V" > "$T/sbat.csv"; fi
    [[ -n "${1:-}" ]] && sed -i -E "s/^grub,[0-9]+,/grub,$1,/" "$T/sbat.csv"
    grep -q '^grub\.moonos,' "$T/sbat.csv" || printf 'grub.moonos,1,MoonOS,grub,%s,https://moonoslinux.com\n' "$V" >> "$T/sbat.csv"
}
armar() {
    # shellcheck disable=SC2086
    grub-mkimage -O x86_64-efi -o "$T/grubx64.efi" -p /EFI/MoonOS -c "$T/interno.cfg" --sbat "$T/sbat.csv" $MODULOS 2>&1
}
sbat
S="$(armar)"; echo "$S"
GEN="$(sed -nE 's/.*build-time Global SBAT level ([0-9]+).*/\1/p' <<<"$S" | head -1)"
if [[ -n "$GEN" ]]; then echo "SBAT de GRUB: generación $GEN"; sbat "$GEN"; armar; fi
echo "--- SBAT"; cat "$T/sbat.csv"

sbsign --key "$LLAVE" --cert "$CERT" --output "$T/grubx64.firmado.efi" "$T/grubx64.efi"
sbverify --cert "$CERT" "$T/grubx64.firmado.efi"

# Paquete de pacman (makepkg no corre como root)
id constructor >/dev/null 2>&1 || useradd -m constructor
mkdir -p "$T/pkg"; cp "$T/grubx64.firmado.efi" "$T/pkg/grubx64.efi"
cat > "$T/pkg/PKGBUILD" <<PKG
pkgname=moonos-grub-firmado
pkgver=${V//[^A-Za-z0-9.]/_}
pkgrel=1
pkgdesc="GRUB para Secure Boot firmado por MoonOS (para el kernel linux-moonos-eac)"
arch=(x86_64)
url="https://moonoslinux.com"
license=(GPL-3.0-or-later)
source=(grubx64.efi)
sha256sums=(SKIP)
options=(!strip !debug)
package() { install -Dm644 grubx64.efi "\$pkgdir/usr/share/moonos/secure-boot/grubx64.efi"; }
PKG
chown -R constructor "$T/pkg"
(cd "$T/pkg" && sudo -u constructor makepkg --noconfirm --nodeps >/dev/null)
mkdir -p "$SALIDA"; cp "$T"/pkg/moonos-grub-firmado-*.pkg.tar.zst "$SALIDA/"
ls -lh "$SALIDA"
echo "GRUB-FIRMADO-OK"
