#!/usr/bin/env bash
# =============================================================
#  Publica paquetes en el repositorio de MoonOS (GitHub Releases, versión «repo»).
#  Uso (en GitHub Actions): publicar-repo.sh <carpeta con los paquetes nuevos>
#  Junta los paquetes nuevos con los que ya estaban (de otros nombres), arma la base de
#  datos de pacman de nuevo y borra las versiones viejas. Necesita docker y gh.
# =============================================================
set -euo pipefail
NUEVOS="$(cd "${1:?falta la carpeta}" && pwd)"
R="${GITHUB_REPOSITORY:?falta GITHUB_REPOSITORY}"
W="$(mktemp -d)"
nombre() { basename "$1" | sed -E 's/-[^-]+-[^-]+-[^-]+\.pkg\.tar\.zst$//'; }  # moonos-base-1.2-1-any.pkg.tar.zst → moonos-base

if ! gh release view repo -R "$R" >/dev/null 2>&1; then
    gh release create repo -R "$R" --prerelease --latest=false --title "Repositorio de MoonOS" \
      --notes "Repositorio de paquetes de MoonOS para las actualizaciones automáticas. No es una descarga: para instalar MoonOS usa la última versión (ISO)."
fi
ls "$NUEVOS"/*.pkg.tar.zst >/dev/null
nuevos_nombres="$(for f in "$NUEVOS"/*.pkg.tar.zst; do nombre "$f"; done)"
existentes="$(gh release view repo -R "$R" --json assets --jq '.assets[].name' | grep '\.pkg\.tar\.zst$' || true)"
for a in $existentes; do
    grep -qx "$(nombre "$a")" <<<"$nuevos_nombres" || gh release download repo -R "$R" -p "$a" -D "$W"
done
cp "$NUEVOS"/*.pkg.tar.zst "$W/"
echo "Paquetes del repositorio:"; ls -1 "$W"

sudo docker run --rm -v "$W:/repo" archlinux:latest bash -c \
  'cd /repo && rm -f moonos.db* moonos.files* && repo-add -q moonos.db.tar.gz *.pkg.tar.zst'
sudo chown -R "$(id -u)" "$W"
cd "$W"
rm -f moonos.db moonos.files
cp moonos.db.tar.gz moonos.db; cp moonos.files.tar.gz moonos.files

# primero los paquetes, después la base de datos que los anuncia, al final se borra lo viejo
gh release upload repo -R "$R" --clobber "$NUEVOS"/*.pkg.tar.zst
gh release upload repo -R "$R" --clobber moonos.db moonos.db.tar.gz moonos.files moonos.files.tar.gz
for a in $existentes; do
    [[ -f "$W/$a" ]] || gh release delete-asset repo "$a" -R "$R" -y
done
gh release view repo -R "$R" --json assets --jq '.assets[] | "\(.name)  \(.size)"'
