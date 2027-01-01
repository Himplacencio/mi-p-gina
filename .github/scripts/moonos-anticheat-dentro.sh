#!/bin/bash
# Prueba de «Easy Anti-Cheat», desde dentro de MoonOS. Corre en cada encendido, hace el paso que toca y apaga.
#   1 (Secure Boot apagado): instala el paquete y corre «moonos-anticheat poner»
#   2 (Secure Boot encendido): tiene que haber arrancado el kernel de Bazzite y cumplir todo
#   3 (Secure Boot apagado): tiene que arrancar el MoonOS de siempre; después corre «quitar» y saca el paquete
#   4: tiene que quedar todo como al principio
R=/var/lib/prueba-ac; mkdir -p $R; P=$(( $(ls $R/*.txt 2>/dev/null | wc -l) + 1 ))
exec > $R/$P.txt 2>&1
# La red se mira con una página: en las máquinas de GitHub, «ping» no sale nunca.
comun() {
    echo "kernel: $(uname -r)"; echo "cmdline: $(cat /proc/cmdline)"; echo "secureboot: $(mokutil --sb-state 2>&1 | head -1)"
    for i in $(seq 40); do systemctl is-active -q sddm && break; sleep 2; done
    echo "sddm: $(systemctl is-active sddm)"; echo "fallidos: $(systemctl list-units --failed --plain --no-legend | awk '{print $1}' | tr '\n' ' ')"
    echo "modulos: $(lsmod | tail -n +2 | wc -l)"; echo "red: $(curl -sS -m 20 -o /dev/null https://archlinux.org 2>&1 && echo si || echo no)"; echo "raiz: $(findmnt -no FSTYPE,OPTIONS / | cut -c1-90)"
}
huellas() { (cd /boot && sha256sum vmlinuz-linux-zen efi/EFI/MoonOS/grubx64.efi efi/EFI/BOOT/BOOTX64.EFI) | sed "s/^/$1: /"; }
comun
case $P in
1)
    echo "== esperar a las actualizaciones del primer día"
    for i in $(seq 140); do { systemctl is-active moonos-drivers | grep -q activating || [ -e /var/lib/pacman/db.lck ] || pgrep -x pacman >/dev/null; } || break; sleep 5; done
    echo "esperó $((i*5)) s"
    # recién instalado no trae la lista de paquetes: se actualiza igual que lo haría la persona
    for i in 1 2 3; do pacman -Syu --noconfirm > /tmp/act.log 2>&1 && break; sleep 20; done; echo "actualizar: $? ($i)"; tail -3 /tmp/act.log
    pacman -Q linux-zen grub mkinitcpio mokutil nvidia-utils 2>&1; echo "nvidia-en-arch: $(pacman -Si nvidia-utils | sed -n 's/^Version *: *//p')"
    huellas antes; echo "grub-antes: $(grep -c ^menuentry /boot/grub/grub.cfg)"; df -h / | tail -1
    pacman -U --noconfirm /var/tmp/moonos-anticheat.pkg.tar.zst; echo "paquete: $?"
    printf 'moonos12\nmoonos12\n' | moonos-anticheat poner; echo "poner: $?"
    tail -5 /tmp/moonos-anticheat.log; ls -la /boot/moonos-anticheat /boot/efi/EFI/MoonOS-EAC; cat /boot/efi/EFI/MoonOS-EAC/grub.cfg
    echo "pedidas: $(mokutil --list-new | grep -c 'Subject:')"; efibootmgr; huellas despues
    grep ^menuentry /boot/grub/grub.cfg | cut -c1-110; grep -A9 "Easy Anti-Cheat" /boot/grub/grub.cfg; df -h / | tail -1 ;;
2)
    sleep 15; moonos-anticheat estado; echo "estado: $?"
    echo "nvidia-modulo: $(modinfo -F version nvidia) $(modinfo -F signer nvidia) · $(modprobe nvidia 2>&1)"
    echo "sin-firma: $(cp "$(modinfo -n xpad)" /tmp/x.ko; strip -g /tmp/x.ko 2>/dev/null || truncate -s -40 /tmp/x.ko; insmod /tmp/x.ko 2>&1)"
    echo "zram: $(swapon --noheadings | tr '\n' ' ')"; echo "sonido: $(modinfo -F filename snd-hda-intel)"; dmesg | grep -iE "secure boot|locked down|DMAR|iommu" | head -12 ;;
3)
    huellas vuelta; efibootmgr; moonos-anticheat estado | head -3
    moonos-anticheat quitar; echo "quitar: $?"; pacman -R --noconfirm moonos-anticheat; echo "sacar: $?"; ls /usr/lib/modules /boot /boot/efi/EFI; efibootmgr; huellas quitado; echo "grub-despues: $(grep -c ^menuentry /boot/grub/grub.cfg)" ;;
4) efibootmgr; echo "restos: $(ls -d /boot/moonos-anticheat /boot/efi/EFI/MoonOS-EAC /usr/share/moonos/anticheat /usr/lib/modules/*ogc* 2>/dev/null | tr '\n' ' ')" ;;
esac
echo "fin: $P"; sync; sleep 25; systemctl poweroff
