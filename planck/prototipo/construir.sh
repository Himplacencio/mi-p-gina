#!/bin/bash
# Arma la ISO de PlanckOS (nombre interno) con Debian 13. El escritorio es XFCE.
# Corre dentro de un contenedor debian:trixie con permisos.   bash construir.sh <carpeta de salida>
set -euo pipefail
salida="$1"; aqui="$(cd "$(dirname "$0")" && pwd)"; raiz=/raiz; luna="$aqui/../../moonos/profile/airootfs/usr"      # de acá salen las cosas de MoonOS
apt-get update -qq; apt-get install -y -qq --no-install-recommends mmdebstrap e2fsprogs ca-certificates python3 >/dev/null

paquetes=(linux-image-amd64 initramfs-tools systemd-sysv systemd-zram-generator dbus-user-session libpam-systemd polkitd udisks2 network-manager
          sudo locales procps python3-minimal xserver-xorg-core xserver-xorg-input-libinput x11-xserver-utils lightdm lightdm-gtk-greeter
          pipewire pipewire-pulse wireplumber libspa-0.2-bluetooth xdg-user-dirs xdg-utils fonts-inter fonts-noto-color-emoji papirus-icon-theme breeze-cursor-theme
          firefox-esr firefox-esr-l10n-es-cl librsvg2-common python3-gi gir1.2-gdkpixbuf-2.0 gir1.2-gtk-3.0 flatpak xfconf xdg-desktop-portal-gtk libglib2.0-bin libnotify-bin
          grub2-common grub-pc-bin grub-efi-amd64-bin grub-efi-amd64-signed shim-signed efibootmgr os-prober plymouth
          systemd-timesyncd keyboard-configuration console-setup dosfstools ntfs-3g exfatprogs ca-certificates curl apt-utils wpasupplicant wireless-regdb
          libgl1-mesa-dri mesa-vulkan-drivers mesa-va-drivers intel-media-va-driver i965-va-driver gstreamer1.0-libav gstreamer1.0-plugins-good
          firmware-linux-free firmware-misc-nonfree firmware-iwlwifi firmware-realtek firmware-atheros firmware-mediatek firmware-brcm80211 firmware-libertas
          firmware-amd-graphics firmware-intel-graphics firmware-nvidia-graphics firmware-intel-sound firmware-sof-signed intel-microcode amd64-microcode
          bluez blueman cups cups-filters system-config-printer ipp-usb avahi-daemon libnss-mdns
          fonts-liberation fonts-dejavu-core firefox-esr-l10n-es-mx firefox-esr-l10n-es-ar firefox-esr-l10n-es-es pkexec libnotify-bin gettext-base dconf-cli ucf e2fsprogs qt6-translations-l10n gtk-update-icon-cache)
# lo que solo sirve para el USB y el instalador: planck-terminar lo saca al instalar
vivo=(live-boot live-boot-initramfs-tools squashfs-tools rsync calamares)
paquetes+=(xfce4-session xfce4-panel xfwm4 picom xfce4-settings xfdesktop4 thunar xfce4-whiskermenu-plugin xfce4-pulseaudio-plugin
    xfce4-power-manager xfce4-notifyd network-manager-gnome lxpolkit pavucontrol xfce4-terminal mousepad ristretto arc-theme gvfs gvfs-backends
    thunar-volman thunar-archive-plugin engrampa galculator celluloid gnome-disk-utility xfce4-taskmanager xfce4-screenshooter tumbler "${vivo[@]}")
for s in "" -updates; do echo "deb http://deb.debian.org/debian trixie$s main contrib non-free-firmware"; done > /tmp/fuentes.list
echo "deb http://security.debian.org/debian-security trixie-security main contrib non-free-firmware" >> /tmp/fuentes.list
mmdebstrap --quiet --variant=minbase --aptopt='Apt::Install-Recommends "false"' --include="$(IFS=,; echo "${paquetes[*]}")" trixie "$raiz" /tmp/fuentes.list

cp -r "$aqui/comun/." "$raiz/"; cp -r "$aqui/xfce/." "$raiz/"
rm "$raiz/etc/xdg/autostart/picom.desktop"      # lo enciende planck-ventanas.desktop, que respeta el ajuste del Centro
# lo que viene de MoonOS: nada de esto queda encendido
d="$raiz/usr/share/planck"; mkdir -p "$d/fondos" "$d/sonidos"
for f in "$luna"/share/wallpapers/MoonOS-*/contents/images/*.jpg; do n="${f%/contents/*}"; cp "$f" "$d/fondos/${n##*/MoonOS-}.jpg"; done
cp "$luna/share/moonos/sonidos/encendido.ogg" "$d/sonidos/"
sed 's/MOONOS/PLANCK/g; s/MoonOS/PlanckOS/g; s/moonos/planck/g' "$luna/local/bin/moonos-sonido-inicio" > "$raiz/usr/local/bin/planck-sonido-inicio"
python3 - "$luna/local/bin/moonos-tienda" "$d/catalogo.json" <<'PY'
# el mismo catálogo de la Tienda de MoonOS, sin emojis y sin lo que ya viene puesto
import ast, json, re, sys
c = next(ast.literal_eval(n.value) for n in ast.parse(open(sys.argv[1]).read()).body if isinstance(n, ast.Assign) and n.targets[0].id == "CATALOGO")
fuera = {"org.mozilla.firefox", "com.gitlab.davem.ClamTk"}      # ClamTk ya no está en Flathub
limpia = lambda t: re.sub(r" (Ya viene|Se ve en la barra) .*$", "", t)
r = {re.sub(r"^\W+", "", g): [(n, i, limpia(d)) for n, i, _, _, _, d in a if i not in fuera] for g, a in c.items()}
assert sum(map(len, r.values())) > 20 and "MoonOS" not in json.dumps(r), r
json.dump(r, open(sys.argv[2], "w"), ensure_ascii=False)
PY
mkdir -p "$raiz/usr/share/icons/hicolor/256x256/apps"; cp "$d/planck.png" "$raiz/usr/share/icons/hicolor/256x256/apps/planck.png"; chroot "$raiz" gtk-update-icon-cache -qf /usr/share/icons/hicolor
# «Abrir un archivo» sale de fábrica más alta que la pantalla de un notebook, con los botones tapados. GTK solo mira el valor de cada persona, no el del sistema
mkdir -p "$raiz/tmp/dc" "$raiz/etc/skel/.config/dconf"; printf '[org/gtk/settings/file-chooser]\nwindow-size=(900, 540)\nwindow-position=(230, 90)\n' > "$raiz/tmp/dc/1"; chroot "$raiz" dconf compile /etc/skel/.config/dconf/user /tmp/dc; rm -r "$raiz/tmp/dc"
# nombres simples en el menú, sin tocar los archivos de cada programa
mkdir -p "$raiz/usr/local/share/applications"
nombre() {
    local o="$raiz/usr/share/applications/$1.desktop"; [ -f "$o" ] || { echo "MAL: no existe $1.desktop"; exit 1; }
    sed -E "/^(Name|GenericName|Comment)(\\[[^]]*\\])?=/d; 0,/^\\[Desktop Entry\\]/s//[Desktop Entry]\nName=$2\nComment=$3/" "$o" > "$raiz/usr/local/share/applications/$1.desktop"; }
nombre firefox-esr "Firefox" "Navega por internet"; nombre thunar "Archivos" "Tus carpetas y documentos"; nombre org.xfce.mousepad "Bloc de notas" "Escribe textos simples"
nombre org.xfce.ristretto "Fotos" "Mira tus imágenes"; nombre xfce-settings-manager "Configuración" "Todos los ajustes del sistema"; nombre xfce4-terminal "Terminal" "Escribe órdenes"
nombre galculator "Calculadora" "Haz cuentas"; nombre io.github.celluloid_player.Celluloid "Videos y música" "Reproduce tus archivos"; nombre xfce4-taskmanager "Administrador de tareas" "Mira qué programas están abiertos"
# la tecla Windows abre el menú, y las combinaciones que la gente ya conoce. Van en lo de fábrica de Xfce: quien cambie las suyas no las pierde
python3 - "$raiz/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml" <<'PY'
import sys, xml.etree.ElementTree as E
f = sys.argv[1]; a = E.parse(f); g = {n: a.find(f"property[@name='{n}']/property[@name='default']") for n in ("commands", "xfwm4")}
def pon(grupo, tecla, valor):
    for v in g[grupo].findall("property"):
        if v.get("name") == tecla: g[grupo].remove(v)
    E.SubElement(g[grupo], "property", name=tecla, type="string", value=valor)
for t in ("Super_L", "Super_R"): pon("commands", t, "xfce4-popup-whiskermenu")
for t, v in {"<Super>i": "xfce4-settings-manager", "<Super>l": "xflock4", "<Shift><Super>s": "xfce4-screenshooter -r"}.items(): pon("commands", t, v)
for t, v in {"<Super>d": "show_desktop_key", "<Super>Left": "tile_left_key", "<Super>Right": "tile_right_key", "<Super>Up": "maximize_window_key", "<Super>Down": "hide_window_key"}.items(): pon("xfwm4", t, v)
a.write(f, encoding="UTF-8", xml_declaration=True)
PY
# la bandeja y el volumen van dentro de la barra: aparte gastan unos 30 MB y no toman bien el vidrio
for p in systray pulseaudio; do
        f=/usr/share/xfce4/panel/plugins/$p.desktop; [ -f "$raiz$f" ] || { echo "MAL: falta $f"; exit 1; }
        chroot "$raiz" dpkg-divert --quiet --local --rename --divert "$f.original" --add "$f"
        sed '/^X-XFCE-Internal/d' "$raiz$f.original" > "$raiz$f"; echo 'X-XFCE-Internal=TRUE' >> "$raiz$f"
done
echo planck > "$raiz/etc/hostname"; printf '127.0.0.1 localhost\n127.0.1.1 planck\n' > "$raiz/etc/hosts"; rm -f "$raiz"/etc/resolv.conf "$raiz"/etc/apt/apt.conf.d/99mmdebstrap
sed -i -E 's/^# *(es_(CL|MX|AR|ES)\.UTF-8)/\1/' "$raiz/etc/locale.gen"; echo 'LANG=es_CL.UTF-8' > "$raiz/etc/default/locale"; chroot "$raiz" locale-gen >/dev/null
printf 'XKBMODEL="pc105"\nXKBLAYOUT="latam"\nXKBVARIANT=""\nXKBOPTIONS=""\nBACKSPACE="guess"\n' > "$raiz/etc/default/keyboard"
chroot "$raiz" dpkg-divert --quiet --local --rename --divert /etc/os-release.debian --add /etc/os-release
sed -E 's/^PRETTY_NAME=.*/PRETTY_NAME="PlanckOS (Beta)"/; s/^NAME=.*/NAME="PlanckOS"/; s/^ID=.*/ID=planckos\nID_LIKE=debian/; s#^HOME_URL=.*#HOME_URL="https://moonoslinux.com/"#; /^(SUPPORT|BUG_REPORT)_URL=/d' "$raiz/usr/lib/os-release" > "$raiz/etc/os-release"
chmod 755 "$raiz"/usr/local/bin/*; [ ! -d "$raiz/usr/lib/planck" ] || chmod 755 "$raiz"/usr/lib/planck/*
# el menú de arranque: al español de GRUB le faltan estas líneas, así que van en un catálogo aparte (planck.cfg lo pone primero)
python3 - "$raiz/usr/share/locale/es@planck/LC_MESSAGES" <<'PY'
import os, struct, sys
t = sorted({"": "Content-Type: text/plain; charset=UTF-8\n", "Advanced options for %s": "Más opciones de %s", "%s, with Linux %s": "%s, con Linux %s", "%s, with Linux %s (%s)": "%s, con Linux %s (%s)", "recovery mode": "modo de reparación",
            "Loading Linux %s ...": "Abriendo PlanckOS (Linux %s)...", "Loading initial ramdisk ...": "Un momento..."}.items())
o = [[x.encode() for x in p] for p in t]; n = len(o); lugar = 28 + 16 * n; tablas = [b"", b""]; datos = b""
for k in (0, 1):
    for p in o: tablas[k] += struct.pack("<II", len(p[k]), lugar + len(datos)); datos += p[k] + b"\0"
os.makedirs(sys.argv[1]); open(sys.argv[1] + "/grub.mo", "wb").write(struct.pack("<7I", 0x950412de, 0, n, 28, 28 + 8 * n, 0, 0) + tablas[0] + tablas[1] + datos)
PY
sed -i 's/^LABEL="UEFI Firmware Settings"$/LABEL="Ajustes de la placa (BIOS)"/' "$raiz/etc/grub.d/30_uefi-firmware"; grep -q 'LABEL="Ajustes' "$raiz/etc/grub.d/30_uefi-firmware" || { echo "MAL: cambió 30_uefi-firmware"; exit 1; }
# lo que se enciende solo cuando hace falta: impresoras y búsqueda en la red
chroot "$raiz" systemctl disable cups.service cups.path avahi-daemon.service apt-daily.timer apt-daily-upgrade.timer >/dev/null 2>&1 || true
chroot "$raiz" systemctl enable cups.socket avahi-daemon.socket planck-memoria.service planck-vivo.service planck-revisar.timer NetworkManager.service systemd-timesyncd.service >/dev/null 2>&1
chroot "$raiz" systemctl --global enable planck-avisar.timer >/dev/null 2>&1      # el aviso de actualizaciones: un reloj, sin programa encendido
# el paquete que mantiene al día el arranque UEFI: se pone al instalar, solo en equipos UEFI
cp /etc/resolv.conf "$raiz/etc/resolv.conf"; chroot "$raiz" bash -c 'cd /usr/lib/planck && apt-get update -qq && apt-get download -qq grub-efi-amd64'; rm -f "$raiz/etc/resolv.conf"; ls "$raiz"/usr/lib/planck/grub-efi-amd64_*.deb
bash "$aqui/hacer-paquete.sh" "$raiz" "$salida"      # lo propio de PlanckOS, como paquete que se actualiza
sed -i 's/^Exec=.*/&\nNoDisplay=true/' "$raiz/usr/share/applications/calamares.desktop"; chroot "$raiz" update-initramfs -u -k all >/dev/null
rm -rf "$raiz"/etc/machine-id "$raiz"/var/lib/dbus/machine-id "$raiz"/etc/ssh/ssh_host_* "$raiz"/var/log/*.log "$raiz"/var/log/apt/* ; : > "$raiz/etc/machine-id"
grep -q '^prueba:' "$raiz/etc/passwd" && { echo "MAL: quedó algo de las pruebas"; exit 1; }

mkdir -p "$salida"
{ echo "paquetes: $(chroot "$raiz" dpkg-query -f '.\n' -W | wc -l)"
  echo "disco: $(du -sxm --exclude="$raiz/var/cache/apt" --exclude="$raiz/var/lib/apt/lists" "$raiz" | cut -f1) MB"; } | tee "$salida/tamano.txt"
bash "$aqui/iso/hacer-iso.sh" "$raiz" "$salida/PlanckOS-beta-$(date -u +%Y.%m.%d).iso"; chmod a+r "$salida"/*
