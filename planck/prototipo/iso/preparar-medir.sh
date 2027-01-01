#!/bin/bash
# preparar-medir.sh <iso> <carpeta>: con el mismo sistema de la ISO arma un disco que se enciende solo y mide (corre con sudo)
set -euo pipefail
iso="$1"; c="$2"; aqui="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p "$c/m"; mount -o loop,ro "$iso" "$c/m"
unsquashfs -q -n -d "$c/raiz" "$c/m/live/filesystem.squashfs" >/dev/null; cp "$c"/m/live/{vmlinuz,initrd.img} "$c/"; umount "$c/m"; r="$c/raiz"
cp -r "$aqui/prueba/." "$r/"; chmod 755 "$r/usr/local/bin/planck-medir"
chroot "$r" useradd -m -s /bin/bash -G audio,video,netdev,plugdev prueba      # sin contraseña: solo entra sola
install -d "$r/home/prueba/.config/planck"; touch "$r/home/prueba/.config/planck/bienvenida"; chroot "$r" chown -R prueba: /home/prueba      # para medir sin la bienvenida abierta
mkdir -p "$r/etc/lightdm/lightdm.conf.d"; printf '[Seat:*]\nautologin-user=prueba\nautologin-user-timeout=0\nuser-session=xfce\nautologin-session=xfce\n' > "$r/etc/lightdm/lightdm.conf.d/50-prueba.conf"
echo '/dev/vda / ext4 defaults,noatime 0 1' > "$r/etc/fstab"; chroot "$r" systemctl enable planck-medir.service >/dev/null 2>&1
truncate -s 10G "$c/disco.img"; mke2fs -q -t ext4 -d "$r" "$c/disco.img"; rm -rf "${r:?}"; chmod a+r "$c"/*
