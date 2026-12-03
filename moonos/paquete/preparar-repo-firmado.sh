#!/usr/bin/env bash
# Build and sign a repository snapshot locally. Does not publish or import trust.
# Usage: GNUPGHOME=/secure/keyring bash preparar-repo-firmado.sh PACKAGE_DIR NEW_OUTPUT_DIR FINGERPRINT
set -euo pipefail
umask 077
src="$(realpath "${1:?Directorio de paquetes}")"
out="${2:?Directorio de salida nuevo}"
fingerprint="${3:?Huella completa de la clave de firma}"
fingerprint="${fingerprint^^}"
[[ "$fingerprint" =~ ^([0-9A-F]{40}|[0-9A-F]{64})$ ]] || { echo "Huella inválida" >&2; exit 1; }
[[ -d "$src" && ! -e "$out" ]] || { echo "La salida debe ser nueva y el origen debe existir" >&2; exit 1; }
for cmd in gpg repo-add sha256sum; do command -v "$cmd" >/dev/null || exit 1; done
gpg --batch --list-secret-keys "$fingerprint" >/dev/null
shopt -s nullglob
packages=("$src"/*.pkg.tar.zst)
(("${#packages[@]}" > 0)) || { echo "No hay paquetes" >&2; exit 1; }
parent="$(dirname "$out")"
[[ -d "$parent" ]] || exit 1
stage="$(mktemp -d "$parent/.moonos-sign.XXXXXXXX")"
trap 'rm -rf -- "$stage"' EXIT
for pkg in "${packages[@]}"; do
    [[ -f "$pkg" && ! -L "$pkg" ]] || exit 1
    cp -- "$pkg" "$stage/"
done
(
    cd "$stage"
    for pkg in *.pkg.tar.zst; do
        gpg --batch --local-user "$fingerprint" --detach-sign --output "$pkg.sig" "$pkg"
        gpg --batch --verify "$pkg.sig" "$pkg"
    done
    repo-add --sign --key "$fingerprint" moonos.db.tar.gz *.pkg.tar.zst
    gpg --batch --verify moonos.db.tar.gz.sig moonos.db.tar.gz
    gpg --batch --verify moonos.files.tar.gz.sig moonos.files.tar.gz
    # GitHub release assets require real files, not repo-add symlinks.
    for name in moonos.db moonos.files moonos.db.sig moonos.files.sig; do
        case "$name" in
            *.sig) target="${name%.sig}.tar.gz.sig";;
            *) target="$name.tar.gz";;
        esac
        rm -f -- "$name"
        cp -- "$target" "$name"
    done
    gpg --batch --armor --export "$fingerprint" > moonos-signing-key.asc
    test -s moonos-signing-key.asc
    sha256sum -- *.pkg.tar.zst *.pkg.tar.zst.sig moonos.db moonos.db.sig moonos.files moonos.files.sig moonos.db.tar.gz moonos.db.tar.gz.sig moonos.files.tar.gz moonos.files.tar.gz.sig moonos-signing-key.asc > SHA256SUMS
    gpg --batch --local-user "$fingerprint" --detach-sign --output SHA256SUMS.sig SHA256SUMS
)
mv -T -- "$stage" "$out"
trap - EXIT
echo "Snapshot firmado: $out. NO publicado; verificar confianza y pruebas de pacman antes de distribuir."
