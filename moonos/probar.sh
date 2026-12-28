#!/bin/bash
# Prueba en tu PC lo nuevo de MoonOS antes de que salga en la Beta: la isla, el dock, los estilos de «Hazlo tuyo», el ajuste del
# micrófono y el menú de pantallas (Meta + P). No pide contraseña y no toca el sistema: todo va a tu carpeta personal, que Plasma mira primero. Cuando la versión
# publicada llegue a tu PC, esta copia se borra sola (lo hace moonos-user-setup).
#   bash probar.sh          los pone
#   bash probar.sh quitar   vuelve a lo que tenías
set -euo pipefail
origen="${MOONOS_ORIGEN:-https://raw.githubusercontent.com/Himplacencio/mi-p-gina/claude/nifty-hypatia-39fwu3/moonos/profile/airootfs}"
datos="${XDG_DATA_HOME:-$HOME/.local/share}"
prueba="$datos/moonos/prueba"
partes=(plasma/plasmoids/org.moonos.isla plasma/plasmoids/org.moonos.dock kwin/effects/moonos-menu)
archivos=(
    plasma/plasmoids/org.moonos.isla/{metadata.json,contents/config/main.xml}
    plasma/plasmoids/org.moonos.isla/contents/ui/{main,Isla,Panel,Grande,Icono,Musica,Avisos,Datos,Bateria,Volumen,Ejecutar,PantallaCompleta}.qml
    plasma/plasmoids/org.moonos.dock/{metadata.json,contents/config/main.xml,contents/ui/main.qml}
    kwin/effects/moonos-menu/{metadata.json,contents/code/main.js}
)

# «Hazlo tuyo» y el micrófono: programas aparte, que se abren desde el menú con «(prueba)» en el nombre
programas=(moonos-estilo moonos-estilo-mac moonos-estilo-noche moonos-estilo-fluido moonos-microfono moonos-bienvenida moonos-pantallas moonos-despierto)
estilos=(comun.sh dock.js clasico.js widgets.js sin-widgets.js isla.js sin-pantallas-kde.js)
pantallas=(Pantallas.qml Dibujo.qml luna.svg)
icono=icons/hicolor/scalable/apps/moonos-launchpad.svg
luna=icons/hicolor/scalable/apps/moonos-barra-symbolic.svg
menu=systemd/user/plasma-kscreen-osd.service.d/60-moonos-prueba.conf     # Meta + P abre el menú de prueba
sonido=pipewire/pipewire-pulse.conf.d/50-moonos-microfono.conf      # que Discord y los navegadores no suban solos el micrófono
ajustes="${XDG_CONFIG_HOME:-$HOME/.config}"

quitar() {
    local p
    if [[ -d "$prueba" ]]; then
        # el ícono de «todas las apps» vuelve al de antes si el nuevo todavía no viene con el sistema
        [[ -e "/usr/share/$icono" ]] || busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s \
            "panels().forEach(function (p) { p.widgets('org.kde.plasma.kickerdash').forEach(function (w) { w.currentConfigGroup = ['General'];
             if (w.readConfig('icon', '') == 'moonos-launchpad') w.writeConfig('icon', 'view-app-grid'); }); });" >/dev/null 2>&1 || true
        rm -rf "${prueba:?}"
        rm -f "$datos/applications/moonos-prueba-hazlo.desktop" "$datos/applications/moonos-prueba-mic.desktop" "$datos/$icono" "$datos/$luna" "$ajustes/$sonido" "$ajustes/$menu"
        rmdir "$ajustes/$(dirname "$menu")" 2>/dev/null || true
        systemctl --user daemon-reload 2>/dev/null || true; systemctl --user stop plasma-kscreen-osd.service 2>/dev/null || true
    fi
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
bajar() { curl -fsSL --retry 3 --create-dirs -o "$aparte/$2" "$origen/$1" || { echo "No se pudo bajar $1. No cambié nada."; exit 1; }; }
echo "Bajando…"
for a in "${archivos[@]}"; do
    bajar "usr/share/$a" "$a"
done
for a in "${programas[@]}"; do bajar "usr/local/bin/$a" "prueba/bin/$a"; done
for a in "${estilos[@]}"; do bajar "usr/share/moonos/estilos/$a" "prueba/estilos/$a"; done
for a in "${pantallas[@]}"; do bajar "usr/share/moonos/pantallas/$a" "prueba/pantallas/$a"; done
bajar "usr/share/$icono" "$icono"; bajar "usr/share/$luna" "$luna"; bajar "etc/$sonido" "$sonido"
for p in "${partes[@]}"; do
    if [[ -e "$datos/$p" && ! -e "$datos/$p/.prueba" ]]; then echo "Ya tienes tu propia versión en $datos/$p. No cambié nada."; exit 1; fi
done
quitar
for p in "${partes[@]}"; do
    mkdir -p "$datos/$(dirname "$p")"; cp -r "$aparte/$p" "$datos/$p"; touch "$datos/$p/.prueba"
done
# los programas de prueba se llaman entre ellos, no a los del sistema
sed -i -E "s#/usr/local/bin/(moonos-(estilo|microfono|bienvenida|pantallas|despierto))#$prueba/bin/\\1#g; s#/usr/share/moonos/(estilos|pantallas)#$prueba/\\1#g" \
    "$aparte"/prueba/bin/* "$aparte"/prueba/estilos/*
mkdir -p "$(dirname "$prueba")" "$datos/$(dirname "$icono")" "$datos/applications" "$ajustes/$(dirname "$sonido")" "$ajustes/$(dirname "$menu")"
cp -r "$aparte/prueba" "$prueba"; chmod 755 "$prueba"/bin/*
cp "$aparte/$icono" "$datos/$icono"; cp "$aparte/$luna" "$datos/$luna"; cp "$aparte/$sonido" "$ajustes/$sonido"
printf '[Service]\nExecStart=\nExecStart="%s" --servicio\nTimeoutStartSec=40\n' "$prueba/bin/moonos-pantallas" > "$ajustes/$menu"
systemctl --user daemon-reload 2>/dev/null || true; systemctl --user stop plasma-kscreen-osd.service 2>/dev/null || true
lanzador() { printf '[Desktop Entry]\nType=Application\nName=%s\nExec=%s\nIcon=%s\n' "$2" "$3" "$4" > "$datos/applications/$1.desktop"; }
lanzador moonos-prueba-hazlo "Hazlo tuyo (prueba)" "$prueba/bin/moonos-bienvenida --siempre --pagina 1" moonos
lanzador moonos-prueba-mic "Ajustar el micrófono (prueba)" "$prueba/bin/moonos-microfono" audio-input-microphone
recargar
for _ in $(seq 20); do busctl --user list 2>/dev/null | grep -q '^org.kde.plasmashell ' && break; sleep 1; done
sleep 2
setsid -f "$prueba/bin/moonos-bienvenida" --siempre --pagina 1 >/dev/null 2>&1 || true
setsid -f "$prueba/bin/moonos-microfono" >/dev/null 2>&1 || true
echo "Listo. Se abrieron «Ajustar el micrófono» y «Hazlo tuyo» (también quedan en el menú, con «prueba» en el nombre)."
echo "Con Meta + P se abre el menú de pantallas, y en «Hazlo tuyo» → «Energía y bloqueo» está la casilla para que el PC no se duerma."
echo "Pasa el puntero por la isla de arriba y prueba el dock. Para volver a lo de antes, corre lo mismo con «quitar»."
