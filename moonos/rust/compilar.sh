#!/usr/bin/env bash
# Compila los programas de MoonOS hechos en Rust y los deja en airootfs, para la ISO y el paquete moonos-base.
# Lo corre GitHub Actions antes de armar la ISO (moonos-iso.yml) y el paquete (moonos-repo.yml). Los programas
# compilados no se suben al repositorio (están en .gitignore).
# Uso: compilar.sh   (necesita cargo)
set -euo pipefail
cd "$(dirname "$0")"
cargo build --release --locked
BIN=../profile/airootfs/usr/local/bin
for p in moonos-tiempo-vigilar; do
    install -m 755 "target/release/$p" "$BIN/$p"
    echo "Compilado: $p ($(du -h "$BIN/$p" | cut -f1))"
done
