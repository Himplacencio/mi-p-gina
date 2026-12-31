#!/bin/bash
# Arma el paquete «moonos-anticheat»: el kernel de Bazzite (firmado por Universal Blue), su driver de NVIDIA, y el
# shim y el GRUB firmados que publica Fedora. No se compila, firma ni cambia nada: solo se comprueban las firmas y se
# acomodan los archivos. Uso (en Arch, como root): hacer-paquete.sh <carpeta de bajar.py> <carpeta de salida>
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; RPM="$(realpath "$1")"; SALIDA="$(realpath -m "$2")"; mkdir -p "$SALIDA"
# Llave «ublue kernel» de Universal Blue: está en la lista de llaves que Epic reconoce.
LLAVE=4E5C68474CB133FD8984D9599762CECE9100C3E6CD8A9709AEAABD85DD9E70D1
T="$(mktemp -d)"; chmod 755 "$T"; mkdir -p "$T/x" "$T/p"
for f in "$RPM"/*.rpm; do bsdtar -xf "$f" -C "$T/x"; done
KV="$(ls "$T/x/lib/modules")"; [[ $(wc -w <<<"$KV") == 1 ]] || { echo "Hay más de un kernel: $KV"; exit 1; }
M="$T/x/lib/modules/$KV"; DER="$(find "$T/x/etc/pki" -name akmods-ublue.der | head -1)"

echo "== Comprobar las firmas ($KV)"
openssl x509 -inform der -in "$DER" -out "$T/ublue.pem"
[[ "$(openssl x509 -in "$T/ublue.pem" -noout -fingerprint -sha256 | cut -d= -f2 | tr -d :)" == "$LLAVE" ]] || { echo "No es la llave de Universal Blue"; exit 1; }
sbverify --cert "$T/ublue.pem" "$M/vmlinuz"
firma() { case "$1" in *.xz) xz -dc "$1" > "$T/m.ko";; *) cp "$1" "$T/m.ko";; esac; modinfo -F signer "$T/m.ko"; }
for f in "$M"/extra/nvidia/*.ko*; do [[ "$(firma "$f")" == "ublue kernel" ]] || { echo "$f no está firmado por Universal Blue"; exit 1; }; done
xz -dc "$M/extra/nvidia/nvidia.ko.xz" > "$T/m.ko"; NV="$(modinfo -F version "$T/m.ko")"
SIN="$(find "$M/kernel" -name '*.ko' -exec sh -c 'tail -c 28 "$1" | grep -q "Module signature appended" || echo "$1"' _ {} \;)"
[[ -z "$SIN" ]] || { echo "Hay módulos sin firma: $SIN"; exit 1; }
SH="$(find "$T/x/usr/lib/efi" -name shimx64.efi | head -1)"; MM="$(find "$T/x/usr/lib/efi" -name mmx64.efi | head -1)"; GR="$(find "$T/x/usr/lib/efi" -name grubx64.efi | head -1)"
[[ "$(sbverify --list "$SH")" == *Microsoft* && "$(sbverify --list "$GR")" == *"Fedora Secure Boot CA"* ]] || { echo "shim o GRUB no traen la firma esperada"; exit 1; }
echo "✅ kernel y driver de NVIDIA $NV: Universal Blue · shim: Microsoft · GRUB: Fedora"

echo "== Paquete"
VER="$(sed 's/\.fc[0-9]*\..*//; s/-/./g' <<<"$KV")"
R="$T/p/raiz"; mkdir -p "$R/usr/lib/modules" "$R/usr/share/moonos/anticheat"
mv "$M" "$R/usr/lib/modules/$KV"; rm -rf "$R/usr/lib/modules/$KV"/{symvers.gz,System.map,weak-updates}
install -m644 "$SH" "$R/usr/share/moonos/anticheat/shimx64.efi"; install -m644 "$MM" "$R/usr/share/moonos/anticheat/mmx64.efi"; install -m644 "$GR" "$R/usr/share/moonos/anticheat/grubx64.efi"
install -m644 "$DER" "$R/usr/share/moonos/anticheat/universal-blue.der"
printf 'KV=%s\nNVIDIA=%s\n' "$KV" "$NV" > "$R/usr/share/moonos/anticheat/version"
install -Dm755 "$AQUI/moonos-anticheat" "$R/usr/bin/moonos-anticheat"
install -Dm755 "$AQUI/11_moonos_anticheat" "$R/etc/grub.d/11_moonos_anticheat"
install -Dm644 "$AQUI/moonos-anticheat.hook" "$R/usr/share/libalpm/hooks/95-moonos-anticheat.hook"
tar -C "$T/p/raiz" -cf "$T/p/raiz.tar" .
cat > "$T/p/PKGBUILD" <<PKG
pkgname=moonos-anticheat
pkgver=${VER}
pkgrel=1
pkgdesc="Arranque aparte para juegos con Easy Anti-Cheat, con el kernel firmado de Bazzite (Universal Blue)"
arch=(x86_64)
url="https://moonoslinux.com"
license=(GPL-2.0-only GPL-3.0-or-later MIT)
depends=(mokutil efibootmgr grub mkinitcpio kmod)
options=(!strip !debug)
source=(raiz.tar)
noextract=(raiz.tar)
sha256sums=(SKIP)
package() { bsdtar -xf raiz.tar -C "\$pkgdir"; chown -R root:root "\$pkgdir"; }
PKG
id constructor >/dev/null 2>&1 || useradd -m constructor
chown -R constructor "$T/p"; (cd "$T/p" && sudo -u constructor PKGEXT=.pkg.tar.zst makepkg --noconfirm --nodeps 2>&1 | tail -4)
cp "$T"/p/moonos-anticheat-*.pkg.tar.zst "$SALIDA/"; rm -rf "$T"; ls -lh "$SALIDA"; echo "PAQUETE-OK"
