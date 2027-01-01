#!/bin/bash
# hacer-paquete.sh <raíz> <salida>: junta lo propio de PlanckOS en el paquete planck-base, lo instala en la raíz y le agrega el repositorio.
# Así un PC ya instalado recibe las mejoras con el mismo botón «Actualizar» de siempre. Corre dentro de construir.sh.
set -euo pipefail
raiz="$1"; salida="$2"; aqui="$(cd "$(dirname "$0")" && pwd)"; p="$(mktemp -d)"; chmod 755 "$p"; mkdir -p "$p/DEBIAN" "$salida"
version="$(date -u +%Y.%m.%d.%H%M)"
lista() {
    for o in comun xfce; do (cd "$aqui/$o" && find . \( -type f -o -type l \) | cut -c3-); done
    # lo que arma construir.sh
    (cd "$raiz" && find usr/share/planck usr/local/share/applications usr/share/locale/es@planck etc/skel/.config/dconf -type f)
    echo usr/local/bin/planck-sonido-inicio; echo usr/share/icons/hicolor/256x256/apps/planck.png
}
# lo del USB y del instalador se borra al instalar: no puede volver con una actualización
fuera='^(etc/calamares/|usr/lib/planck/|etc/systemd/system/planck-vivo|usr/local/bin/planck-(instalar|confiar)$|usr/share/applications/planck-instalar|etc/xdg/autostart/planck-confiar)'
while read -r f; do
    [ -e "$raiz/$f" ] || [ -L "$raiz/$f" ] || continue
    if chroot "$raiz" dpkg -S "/$f" >/dev/null 2>&1; then echo "es de otro paquete, no va en planck-base: /$f"; continue; fi
    mkdir -p "$p/$(dirname "$f")"; cp -a "$raiz/$f" "$p/$f"
done < <(lista | sort -u | grep -Ev "$fuera")
chown -R 0:0 "$p"; find "$p" -type d -exec chmod 755 {} +
# los ajustes de /etc que la persona cambió a mano se respetan
(cd "$p" && find etc -type f | sed 's#^#/#' | sort) > "$p/DEBIAN/conffiles"
cat > "$p/DEBIAN/control" <<FIN
Package: planck-base
Version: $version
Architecture: all
Maintainer: PlanckOS <noreply@moonoslinux.com>
Section: metapackages
Priority: optional
Homepage: https://moonoslinux.com/#planckos
Description: Lo propio de PlanckOS
 El Centro, el aspecto, los fondos y los ajustes de PlanckOS.
FIN
cat > "$p/DEBIAN/postinst" <<'FIN'
#!/bin/sh
set -e
[ ! -d /run/systemd/system ] || systemctl daemon-reload || true
[ ! -x /usr/bin/gtk-update-icon-cache ] || gtk-update-icon-cache -qf /usr/share/icons/hicolor || true
exit 0
FIN
chmod 755 "$p/DEBIAN/postinst"
deb="planck-base_${version}_all.deb"; dpkg-deb --root-owner-group -Zxz --build "$p" "$salida/$deb" >/dev/null
cp "$salida/$deb" "$raiz/tmp/"; chroot "$raiz" env DEBIAN_FRONTEND=noninteractive dpkg -i "/tmp/$deb"; rm "$raiz/tmp/$deb"
echo 'deb [trusted=yes] https://github.com/Himplacencio/mi-p-gina/releases/download/planck-repo ./' > "$raiz/etc/apt/sources.list.d/planck.list"
ls -lh "$salida/$deb"; rm -rf "${p:?}"
