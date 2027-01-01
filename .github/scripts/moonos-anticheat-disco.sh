#!/bin/bash
# Abre desde afuera el disco donde se instaló MoonOS. Uso (como root):
#   moonos-anticheat-disco.sh preparar <disco.qcow2> <paquete>   deja el paquete y el servicio de la prueba
#   moonos-anticheat-disco.sh sacar    <disco.qcow2> <carpeta>   copia lo que anotó cada encendido
set -euo pipefail
modprobe nbd max_part=8 2>/dev/null || { apt-get install -y -qq "linux-modules-extra-$(uname -r)" >/dev/null 2>&1; modprobe nbd max_part=8; }
modprobe btrfs 2>/dev/null || true; qemu-nbd -c /dev/nbd0 "$2"; trap 'umount /mnt/ac 2>/dev/null || true; qemu-nbd -d /dev/nbd0 >/dev/null' EXIT
sleep 2; partprobe /dev/nbd0 2>/dev/null || true; udevadm settle; mkdir -p /mnt/ac
mount -o subvol=/@ "$(blkid -t TYPE=btrfs -o device /dev/nbd0p* | head -1)" /mnt/ac
if [ "$1" = preparar ]; then
    cp "$3" /mnt/ac/var/tmp/moonos-anticheat.pkg.tar.zst; install -m755 "$(dirname "$0")/moonos-anticheat-dentro.sh" /mnt/ac/usr/local/bin/prueba-ac
    printf '[Unit]\nDescription=Prueba de Easy Anti-Cheat\nAfter=graphical.target network-online.target\n[Service]\nType=oneshot\nTimeoutStartSec=1500\nExecStart=/usr/local/bin/prueba-ac\n[Install]\nWantedBy=graphical.target\n' > /mnt/ac/etc/systemd/system/prueba-ac.service
    mkdir -p /mnt/ac/etc/systemd/system/graphical.target.wants; ln -sf ../prueba-ac.service /mnt/ac/etc/systemd/system/graphical.target.wants/prueba-ac.service
else mkdir -p "$3"; cp /mnt/ac/var/lib/prueba-ac/*.txt "$3/" 2>/dev/null || echo "no hay nada anotado"; fi
