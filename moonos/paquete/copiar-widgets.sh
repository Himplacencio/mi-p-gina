#!/usr/bin/env bash
# Copy optional native widgets from their canonical source; never activate them.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="${1:?Falta raíz de destino}"
[[ -d "$ROOT" && "$ROOT" != / ]] || exit 1
install_widget() {
    local src="$HERE/../experiments/$1" dst="$ROOT/usr/share/plasma/$2"
    [[ -s "$src/metadata.json" && -s "$src/contents/ui/main.qml" ]] || exit 1
    mkdir -p "$dst/contents/ui"
    install -m 644 "$src/metadata.json" "$dst/metadata.json"
    install -m 644 "$src/contents/ui/main.qml" "$dst/contents/ui/main.qml"
}
install_widget orbit plasmoids/org.moonos.orbit
install_widget moon-phase-wallpaper wallpapers/org.moonos.faselunar
