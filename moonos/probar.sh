#!/bin/bash
# Prueba en tu PC la isla y el dock nuevos antes de que salgan en la Beta. No pide contraseña y no toca el sistema: van a tu
# carpeta personal, que Plasma mira primero. Cuando la versión publicada llegue a tu PC, esta copia se borra sola
# (lo hace moonos-user-setup).
#   bash probar.sh          los pone
#   bash probar.sh quitar   vuelve a lo que tenías
set -euo pipefail
origen="${MOONOS_ORIGEN:-https://raw.githubusercontent.com/Himplacencio/mi-p-gina/claude/nifty-hypatia-39fwu3/moonos/profile/airootfs/usr/share}"
datos="${XDG_DATA_HOME:-$HOME/.local/share}"
partes=(plasma/plasmoids/org.moonos.isla plasma/plasmoids/org.moonos.dock kwin/effects/moonos-menu)
archivos=(
    plasma/plasmoids/org.moonos.isla/{metadata.json,contents/config/main.xml}
    plasma/plasmoids/org.moonos.isla/contents/ui/{main,Isla,Panel,Grande,Icono,Musica,Avisos,Datos,Bateria,Volumen,Ejecutar,PantallaCompleta}.qml
    plasma/plasmoids/org.moonos.dock/{metadata.json,contents/config/main.xml,contents/ui/main.qml}
    kwin/effects/moonos-menu/{metadata.json,contents/code/main.js}
)

quitar() {
    local p
    for p in "${partes[@]}"; do
        if [[ -e "$datos/$p/.prueba" ]]; then rm -rf "${datos:?}/${p:?}"; fi
    done
}
recargar() {
    local kwin=(busctl --user call org.kde.KWin /Effects org.kde.kwin.Effects)
    if "${kwin[@]}" isEffectLoaded s moonos-menu 2>/dev/null | grep -q true; then
        "${kwin[@]}" unloadEffect s moonos-menu >/dev/null; sleep 1
        "${kwin[@]}" loadEffect s moonos-menu >/dev/null || true
    fi
    systemctl --user restart plasma-plasmashell
}

if [[ "${1:-}" == quitar ]]; then
    quitar; recargar; echo "Listo: volviste a la isla y el dock de tu versión de MoonOS."; exit 0
fi

# primero se baja todo aparte: si se corta internet, no queda nada a medias
aparte="$(mktemp -d)"; trap 'rm -rf "${aparte:?}"' EXIT
for a in "${archivos[@]}"; do
    curl -fsSL --retry 3 --create-dirs -o "$aparte/$a" "$origen/$a" || { echo "No se pudo bajar $a. No cambié nada."; exit 1; }
done
for p in "${partes[@]}"; do
    if [[ -e "$datos/$p" && ! -e "$datos/$p/.prueba" ]]; then echo "Ya tienes tu propia versión en $datos/$p. No cambié nada."; exit 1; fi
done
quitar
for p in "${partes[@]}"; do
    mkdir -p "$datos/$(dirname "$p")"; cp -r "$aparte/$p" "$datos/$p"; touch "$datos/$p/.prueba"
done
recargar
echo "Listo. Pasa el puntero por la isla de arriba y prueba el dock. Para volver a lo de antes, corre lo mismo con «quitar»."
