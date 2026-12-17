#!/usr/bin/env bash
# =============================================================
#  Publica paquetes en el repositorio de MoonOS (GitHub Releases).
#  Uso (en GitHub Actions): publicar-repo.sh <carpeta con los paquetes nuevos> [canal]
#    canal «estable» (el de siempre): versión «repo», base de datos «moonos»
#    canal «beta»: versión «repo-beta», base de datos «moonos-beta» (lo usa moonos-canal)
#  Junta los paquetes nuevos con los que ya estaban (de otros nombres), arma la base de
#  datos de pacman de nuevo y borra las versiones viejas. Necesita docker y gh.
# =============================================================
set -euo pipefail
NUEVOS="$(cd "${1:?falta la carpeta}" && pwd)"
R="${GITHUB_REPOSITORY:?falta GITHUB_REPOSITORY}"
case "${2:-estable}" in
    estable) TAG=repo; DB=moonos
             TITULO="Repositorio de MoonOS (Estable)"
             NOTAS="Repositorio de paquetes de MoonOS para las actualizaciones automáticas (canal Estable). No es una descarga: para instalar MoonOS usa la última versión (ISO)." ;;
    beta)    TAG=repo-beta; DB=moonos-beta
             TITULO="Repositorio de MoonOS (Beta)"
             NOTAS="Repositorio de paquetes del canal Beta de MoonOS: lo más nuevo, cada día. No es una descarga. Para usarlo: app Actualizaciones → Canal → Beta." ;;
    *) echo "Canal desconocido: $2 (usa estable o beta)" >&2; exit 1 ;;
esac
echo "Publicando en el canal ${2:-estable} (versión «$TAG», base de datos «$DB»)"
W="$(mktemp -d)"
nombre() { basename "$1" | sed -E 's/-[^-]+-[^-]+-[^-]+\.pkg\.tar\.zst$//'; }  # moonos-base-1.2-1-any.pkg.tar.zst → moonos-base

if ! gh release view "$TAG" -R "$R" >/dev/null 2>&1; then
    gh release create "$TAG" -R "$R" --prerelease --latest=false --title "$TITULO" --notes "$NOTAS"
fi
ls "$NUEVOS"/*.pkg.tar.zst >/dev/null
nuevos_nombres="$(for f in "$NUEVOS"/*.pkg.tar.zst; do nombre "$f"; done)"
existentes="$(gh release view "$TAG" -R "$R" --json assets --jq '.assets[].name' | grep '\.pkg\.tar\.zst$' || true)"
for a in $existentes; do
    grep -qx "$(nombre "$a")" <<<"$nuevos_nombres" || gh release download "$TAG" -R "$R" -p "$a" -D "$W"
done
cp "$NUEVOS"/*.pkg.tar.zst "$W/"
echo "Paquetes del repositorio:"; ls -1 "$W"

sudo docker run --rm -v "$W:/repo" archlinux:latest bash -c \
  "cd /repo && rm -f $DB.db* $DB.files* && repo-add -q $DB.db.tar.gz *.pkg.tar.zst"
sudo chown -R "$(id -u)" "$W"
cd "$W"
rm -f "$DB.db" "$DB.files"
cp "$DB.db.tar.gz" "$DB.db"; cp "$DB.files.tar.gz" "$DB.files"

# primero los paquetes, después la base de datos que los anuncia, al final se borra lo viejo
gh release upload "$TAG" -R "$R" --clobber "$NUEVOS"/*.pkg.tar.zst
gh release upload "$TAG" -R "$R" --clobber "$DB.db" "$DB.db.tar.gz" "$DB.files" "$DB.files.tar.gz"
for a in $existentes; do
    [[ -f "$W/$a" ]] || gh release delete-asset "$TAG" "$a" -R "$R" -y
done
gh release view "$TAG" -R "$R" --json assets --jq '.assets[] | "\(.name)  \(.size)"'
