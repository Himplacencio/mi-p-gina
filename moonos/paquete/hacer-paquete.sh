#!/usr/bin/env bash
# =============================================================
#  Arma el paquete «moonos-base»: todo lo propio de MoonOS
#  (Bienvenida, Luna, Tienda, Actualizaciones, diseño, temas…).
#  Con este paquete, MoonOS se actualiza solo desde su repositorio,
#  igual que los paquetes de Arch Linux.
#
#  Uso: hacer-paquete.sh <carpeta airootfs> <carpeta de salida> <versión>
#       versión: AAAA.MM.DD.HHMM (sin guiones)
#  Necesita Arch Linux con base-devel. Si se ejecuta como root, usa un
#  usuario temporal (makepkg no funciona como root).
# =============================================================
set -euo pipefail
SRC="$(cd "${1:?falta airootfs}" && pwd)"
OUT="$(mkdir -p "${2:?falta salida}" && cd "$2" && pwd)"
VER="${3:?falta versión}"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
RAIZ="$TMP/raiz"; mkdir -p "$RAIZ"

# Qué va en el paquete (rutas dentro de airootfs). Lo exclusivo del modo Live no va.
incluir=(
  usr/local/bin/moonos-actualizar usr/local/bin/moonos-canal usr/local/bin/moonos-bienvenida usr/local/bin/moonos-branding
  usr/local/bin/moonos-dock-nuevo usr/local/bin/moonos-estilo usr/local/bin/moonos-estilo-mac usr/local/bin/moonos-estilo-noche usr/local/bin/moonos-drivers usr/local/bin/moonos-firewall usr/local/bin/moonos-gamemode
  usr/local/bin/moonos-gamemode-config usr/local/bin/moonos-luna usr/local/bin/moonos-sonido-inicio usr/share/moonos/sonidos usr/local/bin/moonos-luna-rapida usr/local/bin/moonos-brillo usr/local/bin/moonos-novedades usr/local/bin/moonos-postinstall
  usr/local/bin/moonos-steam-gamemode usr/local/bin/moonos-tienda usr/local/bin/moonos-acerca usr/local/bin/moonos-tiempo usr/local/bin/moonos-eclipse usr/local/bin/moonos-clima usr/local/bin/moonos-musica
  usr/share/applications/moonos-acerca.desktop usr/share/applications/moonos-tiempo.desktop usr/share/applications/moonos-eclipse.desktop etc/xdg/autostart/moonos-tiempo.desktop usr/share/applications/moonos-clima.desktop usr/share/applications/moonos-musica.desktop
  usr/local/bin/moonos-casa-eclipse usr/share/applications/moonos-casa-eclipse.desktop usr/share/pixmaps/moonos-casa-eclipse.png
  usr/local/bin/moonos-vigia etc/xdg/autostart/moonos-mando.desktop
  usr/local/bin/cenit usr/share/applications/cenit.desktop usr/share/cenit usr/lib/firefox/cenit.cfg usr/lib/firefox/defaults/pref/cenit.js usr/share/icons/hicolor
  usr/local/bin/moonos-turbo usr/local/bin/moonos-user-setup
  usr/local/bin/moonos-ia usr/local/bin/gravity usr/share/applications/gravity.desktop usr/share/applications/gravity-disco-c.desktop
  usr/share/applications/gravity-configurar.desktop usr/share/desktop-directories/gravity.directory etc/xdg/menus/applications-merged/gravity.menu
  usr/local/bin/moonos-barra-juego usr/local/bin/moonos-cerrar-juego usr/share/moonos/barra-de-juego usr/share/applications/moonos-barra-juego.desktop
  usr/share/kglobalaccel/moonos-barra-juego.desktop usr/lib/systemd/user/barra-clips.service etc/xdg/autostart/moonos-barra-juego.desktop etc/xdg/plasma-workspace/env/moonos-atajos.sh
  usr/share/applications/moonos-actualizar.desktop usr/share/applications/moonos-bienvenida.desktop
  usr/share/applications/moonos-luna.desktop usr/share/applications/moonos-tienda.desktop
  usr/share/applications/moonos-novedades.desktop usr/share/applications/moonos-turbo.desktop usr/share/moonos/novedades.json usr/share/moonos/MangoHud.conf
  usr/share/color-schemes/MoonOS.colors usr/share/color-schemes/MoonOSNoche.colors usr/share/kglobalaccel/moonos-luna.desktop
  usr/share/icons/MoonOS-Sur usr/share/moonos/estilos usr/share/moonos/fastfetch-logo.txt usr/share/moonos/iconos usr/share/moonos/vidrio
  usr/share/pixmaps/moonos.png usr/share/pixmaps/moonos-luna.png usr/share/pixmaps/moonos-eclipse.png
  usr/share/plasma/look-and-feel/org.moonos.splash
  usr/share/plasma/plasmoids/org.moonos.calendario usr/share/plasma/plasmoids/org.moonos.luna
  usr/share/plasma/plasmoids/org.moonos.musica usr/share/plasma/plasmoids/org.moonos.reloj usr/share/plasma/plasmoids/org.moonos.dock usr/share/plasma/plasmoids/org.moonos.isla usr/share/plasma/plasmoids/org.moonos.appnombre usr/share/plasma/plasmoids/org.moonos.control
  usr/share/plasma/wallpapers/org.moonos.lunaanimada usr/share/plasma/wallpapers/org.moonos.video
  usr/share/sddm/themes/moonos usr/share/wallpapers/MoonOS usr/share/wallpapers/MoonOS-Seda usr/share/wallpapers/MoonOS-Marea usr/share/wallpapers/MoonOS-Capsulas
  etc/systemd/user/moonos-actualizar.service etc/systemd/user/moonos-actualizar.timer
  etc/systemd/system/moonosfondo.slice etc/systemd/system/moonos-drivers.service etc/systemd/system/moonos-firewall.service
  usr/local/bin/moonos-reparar-actualizacion etc/systemd/system/moonos-reparar-temprano.service etc/systemd/system/moonos-reparar-actualizacion.service
  etc/systemd/system/moonos-drivers-revisar.service
  usr/share/kwin/effects/moonos-menu usr/share/kwin/effects/moonos-burbuja
  usr/local/bin/moonos-estilo-fluido usr/local/bin/moonos-letra usr/local/bin/moonos-microfono usr/share/applications/moonos-microfono.desktop etc/xdg/autostart/moonos-microfono.desktop etc/pipewire/pipewire-pulse.conf.d/50-moonos-microfono.conf usr/local/bin/moonos-fondos usr/share/moonos/fondos usr/share/fonts/moonos
  usr/share/applications/moonos-fondos.desktop usr/share/kglobalaccel/moonos-fondos.desktop
  usr/local/bin/moonos-pantallas usr/share/moonos/pantallas usr/lib/systemd/user/plasma-kscreen-osd.service.d usr/local/bin/moonos-despierto
  usr/share/plasma/plasmoids/org.moonos.dia usr/share/plasma/wallpapers/org.moonos.bloqueo
  usr/share/wallpapers/MoonOS-Dunas usr/share/wallpapers/MoonOS-Cumbre usr/share/wallpapers/MoonOS-Panal usr/share/wallpapers/MoonOS-Bosque
  usr/share/wallpapers/MoonOS-Rojo usr/share/wallpapers/MoonOS-Aurora usr/share/wallpapers/MoonOS-Atardecer usr/share/wallpapers/MoonOS-Abismo
  usr/local/bin/moonos-copias usr/local/bin/moonos-volver etc/systemd/system/moonos-copias.service usr/share/applications/moonos-volver.desktop etc/xdg/autostart/moonos-volver.desktop
  etc/xdg/autostart/moonos-bienvenida.desktop etc/xdg/autostart/moonos-luna-presentacion.desktop etc/xdg/autostart/moonos-sonido-inicio.desktop
  etc/xdg/autostart/moonos-user-setup.desktop etc/xdg/autostart/moonos-novedades.desktop
  etc/xdg/fastfetch/config.jsonc etc/xdg/plasma-workspace/env/moonos-vm.sh etc/xdg/plasma-workspace/env/moonos-limpiar-plasmoides.sh
  etc/pacman.d/hooks/90-moonos-branding.hook etc/pacman.d/hooks/91-moonos-steam-gamemode.hook etc/pacman.d/hooks/92-moonos-cenit.hook
  etc/sddm.conf.d/10-moonos.conf etc/xdg/ksplashrc etc/xdg/kwinrc etc/xdg/kdeglobals etc/xdg/klaunchrc etc/xdg/kscreenlockerrc etc/xdg/baloofilerc
  etc/systemd/zram-generator.conf etc/sysctl.d/99-moonos.conf
)
for r in "${incluir[@]}"; do
    [[ -e "$SRC/$r" ]] || { echo "Paquete: falta $r$([[ $r == */moonos-vigia ]] && echo " (se compila con moonos/vigia/construir.sh)")" >&2; exit 1; }
    mkdir -p "$RAIZ/$(dirname "$r")"
    cp -a "$SRC/$r" "$RAIZ/$r"
done
chmod 755 "$RAIZ"/usr/local/bin/*
find "$RAIZ" -name __pycache__ -prune -exec rm -rf {} +

cat > "$TMP/moonos-base.install" <<'INST'
post_install() {
    systemctl --global enable moonos-actualizar.timer >/dev/null 2>&1 || true
    # repara sola una actualización que quedó a medias (se colgó el PC, se cortó la luz…)
    systemctl enable moonos-reparar-temprano.service moonos-reparar-actualizacion.service >/dev/null 2>&1 || true
    # si se cambió la tarjeta gráfica: quita el driver de NVIDIA que no se usa (o pide el que falta)
    systemctl enable moonos-drivers-revisar.service >/dev/null 2>&1 || true
    # «Volver atrás»: una copia del sistema antes de cada actualización, para arrancarla desde GRUB
    /usr/local/bin/moonos-copias preparar || true
    /usr/local/bin/moonos-steam-gamemode >/dev/null 2>&1 || true
    # impresoras: el servicio de impresión y la búsqueda de impresoras en la red
    systemctl enable --now cups.socket avahi-daemon.service >/dev/null 2>&1 || true
    grep -q mdns_minimal /etc/nsswitch.conf 2>/dev/null || \
        sed -i -E 's/^(hosts:.*)\bresolve\b/\1mdns_minimal [NOTFOUND=return] resolve/' /etc/nsswitch.conf
}
post_upgrade() { post_install; }
INST

cat > "$TMP/PKGBUILD" <<PKG
pkgname=moonos-base
pkgver=$VER
pkgrel=1
pkgdesc="Lo propio de MoonOS: Bienvenida, Luna, Tienda, Actualizaciones, diseño y temas"
arch=(x86_64)
url="https://moonoslinux.com/"
license=(GPL-3.0-or-later)
depends=(poppler unrar ffmpeg snapper snap-pac grub-btrfs inotify-tools python python-evdev python-dbus python-pyqt6 firefox firefox-i18n-es-mx firefox-ublock-origin qt6-multimedia qt6-multimedia-ffmpeg python-mutagen flatpak pacman-contrib fakeroot libnotify krename
         cups cups-filters print-manager system-config-printer hplip avahi nss-mdns plasma-systemmonitor
         llama-cpp ggml-vulkan gpu-screen-recorder layer-shell-qt)
install=moonos-base.install
options=(!strip !debug)
package() {
    cp -a "$RAIZ/." "\$pkgdir/"
    chown -R root:root "\$pkgdir"
}
PKG

cd "$TMP"
if [[ $EUID -eq 0 ]]; then
    id moonos-pkg &>/dev/null || useradd -m moonos-pkg
    chown -R moonos-pkg "$TMP"; chmod 755 "$TMP"
    runuser -u moonos-pkg -- env PKGDEST="$TMP/salida" makepkg --nodeps --noconfirm >/dev/null
else
    PKGDEST="$TMP/salida" makepkg --nodeps --noconfirm >/dev/null
fi
cp "$TMP"/salida/moonos-base-*.pkg.tar.* "$OUT/"
ls -lh "$OUT"/moonos-base-*.pkg.tar.*
