#!/bin/bash
# Prueba automática: instala MoonOS en /dev/vda desde el modo Live, con los mismos pasos que hace el
# instalador (Calamares) y en el mismo orden: particiones, btrfs con subvolúmenes, copia del sistema,
# kernel, usuario, moonos-postinstall, servicios, mkinitcpio y GRUB.
# Uso (como root, en el modo Live): moonos-instalar.sh uefi|bios
set -uxo pipefail
MODO="${1:?uefi o bios}"
KERNEL_TEST="${2:-linux-zen}"
[[ "$KERNEL_TEST" == linux-zen || "$KERNEL_TEST" == linux-lts ]] || exit 1
D=/dev/vda
fallo() { echo "INSTALACION-FALLO: $*"; exit 1; }

# Destructive CI fixture, never a general-purpose installer.
[[ "$MODO" == uefi || "$MODO" == bios ]] || fallo "modo inválido"
[[ $EUID == 0 ]] || fallo "se requiere root"
grep -qw moonos.ci_install=1 /proc/cmdline || fallo "falta autorización explícita de la VM de CI"
grep -qw archisobasedir=arch /proc/cmdline || fallo "no es una sesión Live de pruebas"
virt="$(systemd-detect-virt --vm)" || fallo "no es una máquina virtual"
[[ "$virt" == kvm || "$virt" == qemu ]] || fallo "VM no compatible"
[[ -b "$D" ]] || fallo "no existe disco de pruebas"
layout="$(lsblk -nr -o TYPE "$D")" || fallo "no se pudo inspeccionar disco"
[[ "$layout" == disk ]] || fallo "el disco de pruebas ya tiene particiones"
mounts="$(lsblk -nr -o MOUNTPOINTS "$D")" || fallo "no se pudo comprobar montajes"
[[ -z "${mounts//[[:space:]]/}" ]] || fallo "disco de pruebas montado"
if findmnt -rn -o TARGET | grep -E "^/mnt(/|$)" >/dev/null; then fallo "/mnt ya está en uso"; fi

# --- particiones (como «Borrar disco») ---
wipefs -af "$D" || fallo "wipefs"
if [[ "$MODO" == uefi ]]; then
    printf 'label: gpt\n,1024M,U\n,,L\n' | sfdisk "$D" || fallo "sfdisk"
    EFI=${D}1
else  # GPT con «BIOS boot partition» para GRUB
    printf 'label: gpt\n,1M,21686148-6449-6E6F-744E-656564454649\n,,L\n' | sfdisk "$D" || fallo "sfdisk"
fi
ROOT=${D}2
blockdev --rereadpt "$D" 2>/dev/null; udevadm settle; sleep 2
[[ "$MODO" == uefi ]] && { mkfs.fat -F32 -n EFI "$EFI" || fallo "mkfs.fat"; }
mkfs.btrfs -f -L MoonOS "$ROOT" || fallo "mkfs.btrfs"

# --- montaje (mount.conf: subvolúmenes @, @home, @cache, @log) ---
mount "$ROOT" /mnt || fallo "mount"
for s in @ @home @cache @log; do btrfs subvolume create "/mnt/$s" || fallo "subvolumen $s"; done
umount /mnt || fallo "desmontar raíz temporal"
mount -o subvol=/@,compress=zstd "$ROOT" /mnt || fallo "montar raíz"
mkdir -p /mnt/home /mnt/var/cache /mnt/var/log || fallo "crear directorios"
mount -o subvol=/@home,compress=zstd "$ROOT" /mnt/home || fallo "montar home"
mount -o subvol=/@cache,compress=zstd "$ROOT" /mnt/var/cache || fallo "montar cache"
mount -o subvol=/@log,compress=zstd "$ROOT" /mnt/var/log || fallo "montar log"
if [[ "$MODO" == uefi ]]; then
    mkdir -p /mnt/boot/efi || fallo "crear directorio EFI"
    mount "$EFI" /mnt/boot/efi || fallo "montar EFI"
fi

# --- unpackfs: el sistema y el kernel (también si se copió a la RAM) ---
SFS=/run/archiso/bootmnt/arch/x86_64/airootfs.sfs; [[ -f $SFS ]] || SFS=/run/archiso/copytoram/airootfs.sfs
KERNEL=/run/archiso/bootmnt/arch/boot/x86_64/vmlinuz-linux-zen
[[ -f $KERNEL ]] || KERNEL="$(ls /usr/lib/modules/"$(uname -r)"/vmlinuz)"
echo "--- copiando el sistema ($SFS)"
unsquashfs -f -q -d /mnt "$SFS" >/dev/null || fallo "unsquashfs"
cp "$KERNEL" /mnt/boot/vmlinuz-linux-zen || fallo "kernel"

# --- shellprocess@moonos_prep y montajes para el chroot ---
rm -f /mnt/etc/resolv.conf; cp -L /etc/resolv.conf /mnt/etc/resolv.conf
for f in proc sys dev run; do mount --rbind "/$f" "/mnt/$f" || fallo "montar $f"; done
[[ "$MODO" == uefi ]] && mount -t efivarfs efivarfs /mnt/sys/firmware/efi/efivars 2>/dev/null

# --- machineid, fstab, locale, usuario, displaymanager (sin autologin) ---
chroot /mnt systemd-machine-id-setup || fallo "machine-id"
U_ROOT=$(blkid -s UUID -o value "$ROOT") || fallo "UUID raíz"
[[ -n "$U_ROOT" ]] || fallo "UUID raíz vacío"
{
    echo "UUID=$U_ROOT /          btrfs subvol=/@,compress=zstd,noatime 0 0"
    echo "UUID=$U_ROOT /home      btrfs subvol=/@home,compress=zstd,noatime 0 0"
    echo "UUID=$U_ROOT /var/cache btrfs subvol=/@cache,compress=zstd,noatime 0 0"
    echo "UUID=$U_ROOT /var/log   btrfs subvol=/@log,compress=zstd,noatime 0 0"
    [[ "$MODO" == uefi ]] && echo "UUID=$(blkid -s UUID -o value "$EFI") /boot/efi vfat umask=0077 0 2"
} > /mnt/etc/fstab
echo moonos > /mnt/etc/hostname
chroot /mnt useradd -m -G wheel,audio,video,storage,input -s /bin/bash prueba || fallo "crear usuario"
echo "prueba:prueba" | chroot /mnt chpasswd || fallo "contraseña de prueba"
echo "%wheel ALL=(ALL:ALL) NOPASSWD: ALL" > /mnt/etc/sudoers.d/10-prueba

# --- shellprocess@moonos: el script de MoonOS después de instalar ---
echo "--- moonos-postinstall"
chroot /mnt /usr/local/bin/moonos-postinstall || fallo "moonos-postinstall"

# --- services-systemd ---
for s in NetworkManager.service bluetooth.service sddm.service power-profiles-daemon.service fstrim.timer moonos-drivers.service cups.socket avahi-daemon.service; do
    chroot /mnt systemctl enable "$s" || echo "aviso: no se pudo activar $s"
done

# --- initcpiocfg + initcpio ---
sed -i -E 's/^HOOKS=.*/HOOKS=(base udev autodetect microcode modconf kms keyboard keymap consolefont block filesystems fsck)/' /mnt/etc/mkinitcpio.conf
echo "--- mkinitcpio"
chroot /mnt mkinitcpio -P || fallo "mkinitcpio"
ls -l /mnt/boot

# --- grubcfg + bootloader (con salida por la consola serie para la prueba) ---
G=/mnt/etc/default/grub
sed -i -E 's/^#?GRUB_TIMEOUT=.*/GRUB_TIMEOUT=3/; s/^#?GRUB_DISABLE_SUBMENU=.*/GRUB_DISABLE_SUBMENU=true/' "$G"
sed -i -E 's/^#?GRUB_CMDLINE_LINUX_DEFAULT=.*/GRUB_CMDLINE_LINUX_DEFAULT="quiet nowatchdog console=tty0 console=ttyS0,115200"/' "$G"
sed -i -E 's/^#?GRUB_TERMINAL_OUTPUT=.*/GRUB_TERMINAL_OUTPUT="console serial"/' "$G"
grep -q '^GRUB_SERIAL_COMMAND=' "$G" || echo 'GRUB_SERIAL_COMMAND="serial --unit=0 --speed=115200"' >> "$G"
grep -q '^GRUB_DISTRIBUTOR=' "$G" && sed -i 's/^GRUB_DISTRIBUTOR=.*/GRUB_DISTRIBUTOR="MoonOS"/' "$G"
echo "--- grub ($MODO)"
if [[ "$MODO" == uefi ]]; then
    chroot /mnt grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=MoonOS --removable || fallo "grub-install"
else
    chroot /mnt grub-install --target=i386-pc "$D" || fallo "grub-install"
fi
chroot /mnt grub-mkconfig -o /boot/grub/grub.cfg || fallo "grub-mkconfig"
# Test-only selection: choose the normal GRUB entry for the exact installed kernel.
# Submenus are disabled in this disposable test VM, so use its zero-based index.
ENTRY="$(awk -v wanted="/vmlinuz-$KERNEL_TEST" '
    /^menuentry / { idx++; normal = ($0 !~ /fallback/); }
    normal && /^[[:space:]]*linux[[:space:]]/ {
        if ($2 ~ (wanted "$")) { print idx-1; exit }
    }
' /mnt/boot/grub/grub.cfg)"
[[ "$ENTRY" =~ ^[0-9]+$ ]] || fallo "no se encontró entrada GRUB para $KERNEL_TEST"
sed -i -E '/^[[:space:]]*GRUB_DEFAULT=/d' "$G"
printf 'GRUB_DEFAULT=%s\n' "$ENTRY" >> "$G"
chroot /mnt grub-mkconfig -o /boot/grub/grub.cfg || fallo "GRUB_DEFAULT"
echo "--- kernel elegido: $KERNEL_TEST, entrada $ENTRY"
echo "--- entradas de GRUB"
grep -E "^menuentry|linux\s|initrd\s" /mnt/boot/grub/grub.cfg | head -12

sync || fallo "sync"
umount -R /mnt || fallo "desmontar sistema instalado"
echo "INSTALACION-OK"
