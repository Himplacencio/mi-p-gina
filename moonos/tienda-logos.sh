#!/usr/bin/env bash
# =============================================================
#  Descarga los logos reales de las apps de la Tienda MoonOS
#  (los de Flathub) para no usar emojis. Si alguno no se puede
#  bajar, la Tienda muestra la inicial de la app.
#  Uso: tienda-logos.sh <carpeta airootfs>
# =============================================================
set -uo pipefail
ROOT="${1:?falta la carpeta airootfs}"
DST="$ROOT/usr/share/moonos/tienda-logos"
mkdir -p "$DST"
ids=$(grep -oE '\("[^"]+", "[a-zA-Z0-9]+\.[a-zA-Z0-9._-]+"' "$ROOT/usr/local/bin/moonos-tienda" | sed -E 's/.*, "//; s/"$//' | sort -u)
ok=0; no=0
for id in $ids; do
    if curl -fsSL --retry 2 -o "$DST/$id.png" "https://dl.flathub.org/repo/appstream/x86_64/icons/128x128/$id.png"; then
        ok=$((ok + 1))
    else
        rm -f "$DST/$id.png"; no=$((no + 1)); echo "Tienda: sin logo para $id"
    fi
done
echo "Tienda: $ok logos listos, $no sin logo"
exit 0
