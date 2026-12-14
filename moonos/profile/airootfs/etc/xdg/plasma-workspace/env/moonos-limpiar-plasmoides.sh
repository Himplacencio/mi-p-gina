# Se ejecuta al iniciar sesión, ANTES de que arranque el escritorio de Plasma.
# Si hay copias viejas de los widgets de MoonOS (dock, isla…) en la carpeta personal, Plasma
# las usa en vez de las del sistema y nunca se ven las mejoras que llegan al actualizar.
# Se borran solo los widgets de MoonOS que también vienen en el sistema (nada más del usuario).
# Además, si MoonOS se actualizó, se borra la copia «ya preparada» de los archivos QML.
_moonos_local="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/plasmoids"
for _moonos_w in /usr/share/plasma/plasmoids/org.moonos.*; do
    [ -d "$_moonos_w" ] || continue
    _moonos_n="$_moonos_local/$(basename "$_moonos_w")"
    [ -e "$_moonos_n" ] && rm -rf -- "$_moonos_n"
done
_moonos_ver="$(pacman -Q moonos-base 2>/dev/null)"
_moonos_marca="${XDG_CACHE_HOME:-$HOME/.cache}/moonos-version-qml"
if [ -n "$_moonos_ver" ] && [ "$(cat "$_moonos_marca" 2>/dev/null)" != "$_moonos_ver" ]; then
    rm -rf -- "${XDG_CACHE_HOME:-$HOME/.cache}"/plasmashell*/qmlcache
    mkdir -p "$(dirname "$_moonos_marca")" && printf '%s\n' "$_moonos_ver" > "$_moonos_marca"
fi
unset _moonos_local _moonos_w _moonos_n _moonos_ver _moonos_marca
