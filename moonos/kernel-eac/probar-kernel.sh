#!/bin/bash
# Arma las imágenes de prueba del kernel EAC (UKI firmadas) para arrancarlas en QEMU con Secure Boot.
# Uso, como root dentro de un contenedor archlinux:
#   probar-kernel.sh <carpeta-con-los-paquetes> <carpeta-de-salida> <llave.key> <cert.crt>
set -euo pipefail
PAQ="$1"; SALIDA="$2"; LLAVE="$3"; CERT="$4"
AQUI="$(cd "$(dirname "$0")" && pwd)"
pacman -Syu --noconfirm --needed base-devel mkinitcpio systemd-ukify sbsigntools >/dev/null
pacman -U --noconfirm "$PAQ"/linux-moonos-eac-*.pkg.tar.zst >/dev/null
KVER="$(ls /usr/lib/modules | grep -- '-moonos-eac' | head -1)"
echo "kernel: $KVER"
depmod "$KVER"
echo "nvidia en: $(modinfo -k "$KVER" -n nvidia)"
modinfo -k "$KVER" -F signer nvidia | sed 's/^/firmante nvidia: /'
sbverify --cert "$CERT" "/usr/lib/modules/$KVER/vmlinuz"

# Módulo sin firmar.
mkdir -p /tmp/hola && cp "$AQUI/prueba/hola.c" /tmp/hola/
echo 'obj-m := hola.o' > /tmp/hola/Makefile
make -s -C "/usr/lib/modules/$KVER/build" M=/tmp/hola modules
[[ -z "$(modinfo -F signer /tmp/hola/hola.ko)" ]] && echo "hola.ko: sin firma (como debe ser)"

install -Dm644 "$AQUI/prueba/hook-install" /etc/initcpio/install/moonosprueba
install -Dm644 "$AQUI/prueba/hook-run" /etc/initcpio/hooks/moonosprueba
printf 'MODULES=()\nBINARIES=()\nFILES=()\nHOOKS=(base moonosprueba)\nCOMPRESSION="zstd"\n' > /tmp/prueba.conf
mkinitcpio -k "$KVER" -c /tmp/prueba.conf -g /tmp/prueba.img

mkdir -p "$SALIDA"
uki() {  # uki <nombre> <cmdline>
  ukify build --linux "/usr/lib/modules/$KVER/vmlinuz" --initrd /tmp/prueba.img --cmdline "$2" \
    --secureboot-private-key "$LLAVE" --secureboot-certificate "$CERT" --output "$SALIDA/$1.efi"
}
# La línea de comandos que propone CachyOS para EAC (EAC la mide).
uki eac "console=ttyS0 lockdown=integrity lsm=landlock,lockdown,yama,integrity,bpf iommu.passthrough=0 intel_iommu=on module.sig_enforce=1"
# Alguien intenta debilitarlo desde la línea de comandos: el kernel debe seguir igual de cerrado.
uki debil "console=ttyS0 lockdown=none module.sig_enforce=0 iommu.passthrough=1 intel_iommu=off lsm=yama"
cp "$CERT" "$SALIDA/moonos-db.crt"
ls -lh "$SALIDA"
echo "PRUEBA-ARMADA-OK"
