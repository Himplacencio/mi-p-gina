#!/bin/bash
# Arma un disco de prueba de PlanckOS (nombre interno) con Debian 13 y uno de los dos escritorios candidatos.
# Corre dentro de un contenedor debian:trixie con permisos.   bash construir.sh lxqt|xfce <carpeta de salida>
set -euo pipefail
cual="$1"; salida="$2"; aqui="$(cd "$(dirname "$0")" && pwd)"; raiz=/raiz
apt-get update -qq; apt-get install -y -qq --no-install-recommends mmdebstrap e2fsprogs ca-certificates >/dev/null

# lo mismo en los dos: así la diferencia de memoria es solo del escritorio
paquetes=(linux-image-amd64 initramfs-tools systemd-sysv systemd-zram-generator dbus-user-session libpam-systemd polkitd udisks2 network-manager
          sudo locales procps python3-minimal xserver-xorg-core xserver-xorg-input-libinput x11-xserver-utils lightdm lightdm-gtk-greeter
          pipewire pipewire-pulse wireplumber xdg-user-dirs xdg-utils fonts-inter fonts-noto-color-emoji papirus-icon-theme breeze-cursor-theme
          firefox-esr firefox-esr-l10n-es-cl librsvg2-common python3-gi gir1.2-gdkpixbuf-2.0)
case "$cual" in
    lxqt) sesion=lxqt; paquetes+=(lxqt-core lxqt-themes openbox qterminal nm-tray pavucontrol-qt featherpad lximage-qt gvfs qt6-svg-plugins) ;;
    xfce) sesion=xfce; paquetes+=(xfce4-session xfce4-panel xfwm4 xfce4-settings xfdesktop4 thunar xfce4-whiskermenu-plugin xfce4-pulseaudio-plugin
          xfce4-power-manager xfce4-notifyd network-manager-gnome lxpolkit pavucontrol xfce4-terminal mousepad ristretto arc-theme gvfs) ;;
    *) echo "Falta decir lxqt o xfce"; exit 1 ;;
esac
mmdebstrap --quiet --variant=minbase --aptopt='Apt::Install-Recommends "false"' --include="$(IFS=,; echo "${paquetes[*]}")" trixie "$raiz" http://deb.debian.org/debian

cp -r "$aqui/comun/." "$raiz/"; cp -r "$aqui/$cual/." "$raiz/"
echo planck > "$raiz/etc/hostname"; printf '127.0.0.1 localhost planck\n' > "$raiz/etc/hosts"
echo '/dev/vda / ext4 defaults,noatime 0 1' > "$raiz/etc/fstab"
sed -i 's/^# *\(es_CL.UTF-8\)/\1/' "$raiz/etc/locale.gen"; echo 'LANG=es_CL.UTF-8' > "$raiz/etc/default/locale"
chroot "$raiz" locale-gen >/dev/null
chroot "$raiz" useradd -m -s /bin/bash -G audio,video,netdev,plugdev prueba      # sin contraseña: solo entra sola
mkdir -p "$raiz/etc/lightdm/lightdm.conf.d"
printf '[Seat:*]\nautologin-user=prueba\nautologin-user-timeout=0\nuser-session=%s\nautologin-session=%s\n' "$sesion" "$sesion" > "$raiz/etc/lightdm/lightdm.conf.d/50-planck.conf"
chmod 755 "$raiz"/usr/local/bin/*; chroot "$raiz" systemctl enable planck-medir.service >/dev/null 2>&1

mkdir -p "$salida"; cp "$raiz"/boot/vmlinuz-* "$salida/vmlinuz"; cp "$raiz"/boot/initrd.img-* "$salida/initrd.img"
{ echo "paquetes: $(chroot "$raiz" dpkg-query -f '.\n' -W | wc -l)"
  echo "disco: $(du -sxm --exclude="$raiz/var/cache/apt" --exclude="$raiz/var/lib/apt/lists" "$raiz" | cut -f1) MB"; } | tee "$salida/tamano.txt"
rm -rf "$raiz"/var/cache/apt/*.bin "$raiz"/var/lib/apt/lists/*
truncate -s 8G "$salida/disco.img"; mke2fs -q -t ext4 -d "$raiz" "$salida/disco.img"; chmod a+r "$salida"/*
