#!/bin/bash
# Revisa, desde fuera de la máquina virtual, un disco donde se instaló MoonOS y que ya arrancó una vez:
#   - GRUB: entradas, kernel e initramfs que carga
#   - /boot: que el kernel sea el del paquete y que el kernel y los initramfs NO estén comprimidos
#   - el registro (journal) del primer arranque: kernel, escritorio (SDDM) y errores
# Uso (como root): moonos-revisar-disco.sh <disco.qcow2> <uefi|bios>
# Escribe «REVISION-OK» o «REVISION-FALLO: …» al final y termina con 0 o 1.
set -uo pipefail
DISCO="$1"; MODO="$2"
FALLOS=()
fallo() { echo "❌ $*"; FALLOS+=("$*"); }
ok() { echo "✅ $*"; }

modprobe nbd max_part=8 2>/dev/null || { apt-get install -y -qq "linux-modules-extra-$(uname -r)" >/dev/null 2>&1; modprobe nbd max_part=8; }
modprobe btrfs 2>/dev/null || true
qemu-nbd -r -c /dev/nbd0 "$DISCO" || { echo "REVISION-FALLO: no se pudo abrir el disco"; exit 1; }
trap 'umount -R /mnt/r 2>/dev/null; umount /mnt/l 2>/dev/null; qemu-nbd -d /dev/nbd0 >/dev/null 2>&1' EXIT
sleep 2; partprobe /dev/nbd0 2>/dev/null; udevadm settle
echo "--- Particiones"
lsblk -o NAME,SIZE,FSTYPE,LABEL,PARTTYPENAME /dev/nbd0
fdisk -l /dev/nbd0 | grep -E "Disklabel|^/dev"
RAIZ="$(blkid -t TYPE=btrfs -o device /dev/nbd0p* 2>/dev/null | head -1)"
[[ -n "$RAIZ" ]] || { echo "REVISION-FALLO: no hay partición btrfs"; exit 1; }
if [[ "$MODO" == uefi ]]; then
    blkid -t TYPE=vfat -o device /dev/nbd0p* >/dev/null 2>&1 && ok "partición EFI (FAT32)" || fallo "falta la partición EFI"
fi

mkdir -p /mnt/r /mnt/l
mount -o ro,subvol=/@ "$RAIZ" /mnt/r || { echo "REVISION-FALLO: no se pudo montar la raíz"; exit 1; }
mount -o ro,subvol=/@log "$RAIZ" /mnt/l 2>/dev/null || mount -o ro,bind /mnt/r/var/log /mnt/l

echo "--- GRUB (/boot/grub/grub.cfg)"
CFG=/mnt/r/boot/grub/grub.cfg
if [[ -s "$CFG" ]]; then
    grep -E "^menuentry|^\s+linux\s|^\s+initrd\s" "$CFG" | sed 's/--class [^ ]* //g' | head -12
    grep -qE "^\s+linux\s+/(@/)?boot/vmlinuz-linux-zen root=UUID=" "$CFG" && ok "GRUB carga /boot/vmlinuz-linux-zen con root=UUID" \
        || fallo "GRUB no carga vmlinuz-linux-zen con root=UUID"
    grep -qE "^\s+initrd\s+.*initramfs-linux-zen\.img" "$CFG" && ok "GRUB carga initramfs-linux-zen.img" || fallo "GRUB no carga initramfs-linux-zen.img"
else
    fallo "no existe /boot/grub/grub.cfg"
fi

echo "--- /boot"
ls -la /mnt/r/boot
KPAQ="$(for k in /mnt/r/usr/lib/modules/*/vmlinuz; do [[ "$(cat "$(dirname "$k")/pkgbase" 2>/dev/null)" == linux-zen ]] && echo "$k"; done | head -1)"
if [[ -n "$KPAQ" ]] && cmp -s "$KPAQ" /mnt/r/boot/vmlinuz-linux-zen; then
    ok "el kernel de /boot es idéntico al del paquete ($(basename "$(dirname "$KPAQ")"))"
else
    fallo "el kernel de /boot no coincide con el del paquete"
fi
for f in initramfs-linux-zen.img initramfs-linux-zen-fallback.img; do
    [[ -s /mnt/r/boot/$f ]] && ok "$f existe ($(du -h /mnt/r/boot/$f | cut -f1))" || fallo "falta $f"
done
echo "--- Huecos en /boot (GRUB en btrfs no lee bien los archivos con huecos)"
for f in vmlinuz-linux-zen initramfs-linux-zen.img initramfs-linux-zen-fallback.img; do
    [[ -f /mnt/r/boot/$f ]] || continue
    tam=$(stat -c %s "/mnt/r/boot/$f"); ocu=$(( $(stat -c %b "/mnt/r/boot/$f") * $(stat -c %B "/mnt/r/boot/$f") ))
    (( ocu >= tam )) && ok "$f no tiene huecos" || fallo "$f tiene huecos (ocupa $ocu de $tam bytes): GRUB puede fallar al leerlo"
done
echo "--- Compresión de btrfs en /boot (GRUB lee estos archivos)"
lsattr -d /mnt/r/boot 2>/dev/null
for f in vmlinuz-linux-zen initramfs-linux-zen.img initramfs-linux-zen-fallback.img; do
    [[ -f /mnt/r/boot/$f ]] || continue
    n="$(filefrag -v "/mnt/r/boot/$f" 2>/dev/null | grep -c encoded)"
    [[ "$n" == 0 ]] && ok "$f está guardado sin comprimir" || fallo "$f está comprimido por btrfs ($n tramos)"
done

echo "--- Volver atrás (copias del sistema antes de cada actualización)"
if grep -qE '^[^#]+\s/\.snapshots\s+btrfs\s.*subvol=/?@snapshots' /mnt/r/etc/fstab; then ok "/.snapshots está en fstab (@snapshots)"
else fallo "falta /.snapshots en fstab"; fi
grep -q '^TIMELINE_CREATE="no"' /mnt/r/etc/snapper/configs/root 2>/dev/null && ok "snapper configurado" || fallo "snapper sin configurar"
[[ -e /mnt/r/etc/systemd/system/multi-user.target.wants/grub-btrfsd.service ]] && ok "grub-btrfsd activado" || fallo "grub-btrfsd no activado"
if lsinitcpio /mnt/r/boot/initramfs-linux-zen.img 2>/dev/null | grep -q 'hooks/grub-btrfs-overlayfs'; then ok "el initramfs trae el arreglo para arrancar copias"
elif ! command -v lsinitcpio >/dev/null; then echo "(sin lsinitcpio aquí: no se revisa el initramfs)"
else fallo "el initramfs no trae grub-btrfs-overlayfs"; fi

echo "--- Registro del primer arranque"
J="$(ls -d /mnt/l/journal/*/ 2>/dev/null | head -1)"
if [[ -z "$J" ]]; then
    fallo "no hay registro (journal): el sistema instalado no llegó a arrancar systemd"
else
    journalctl -D "$J" --list-boots --no-pager 2>/dev/null | tail -5
    K="$(journalctl -D "$J" -b 0 -k --no-pager -o cat 2>/dev/null)"
    T="$(journalctl -D "$J" -b 0 --no-pager -o cat 2>/dev/null)"
    grep -m1 "Linux version" <<<"$K"
    grep -m1 "Command line" <<<"$K"
    grep -q "Linux version .*zen" <<<"$K" && ok "arrancó el kernel linux-zen" || fallo "no arrancó el kernel linux-zen"
    grep -m1 "Command line" <<<"$K" | grep -q "archisobasedir" && fallo "arrancó la ISO, no el disco" || true
    # A veces al registro le falta una línea suelta (se vio en la prueba dual-bios: una vez faltó
    # «Started … SDDM» y otra «Reached target Graphical», con la pantalla de inicio en la captura).
    # Por eso cada cosa se confirma con más de una señal del registro.
    S="$(journalctl -D "$J" -b 0 --no-pager -o cat SYSLOG_IDENTIFIER=sddm SYSLOG_IDENTIFIER=sddm-helper SYSLOG_IDENTIFIER=sddm-greeter 2>/dev/null)"
    U="$(journalctl -D "$J" -b 0 --no-pager -o cat UNIT=graphical.target 2>/dev/null)"
    if grep -q "Reached target .*Graphical" <<<"$T" || grep -q "Reached target" <<<"$U"; then
        ok "llegó al modo gráfico (graphical.target)"
    elif grep -q "Startup finished in" <<<"$T"; then
        ok "llegó al modo gráfico (systemd terminó de arrancar: «Startup finished»)"
    else
        fallo "no llegó a graphical.target"
    fi
    if grep -qE "Started .*(Simple Desktop Display Manager|sddm)" <<<"$T"; then
        ok "arrancó la pantalla de inicio (SDDM)"
    elif grep -qiE "Greeter session started successfully|Display server started|Starting sddm-greeter|Adding new display" <<<"$S"; then
        ok "arrancó la pantalla de inicio (SDDM, según sus propios mensajes)"
    else
        fallo "no arrancó SDDM"
    fi
    echo "--- Revisión del registro (por si le faltan líneas)"
    journalctl -D "$J" --verify 2>&1 | grep -viE "^PASS" | tail -5 || true
    grep -qiE "emergency mode|Kernel panic|Failed to mount /sysroot" <<<"$T" && fallo "hubo modo de emergencia o pánico del kernel" || true
    echo "--- Errores del primer arranque"
    journalctl -D "$J" -b 0 -p err --no-pager -o short-monotonic 2>/dev/null | tail -20
fi

echo
if (( ${#FALLOS[@]} )); then
    echo "REVISION-FALLO: ${FALLOS[*]}"; exit 1
fi
echo "REVISION-OK"
