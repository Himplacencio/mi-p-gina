#!/usr/bin/env bash
# Compila moonos-vigia (Rust) y lo deja listo para la ISO y el paquete: construir.sh <carpeta airootfs>
# Es un ejecutable estático (musl): no depende de la versión de glibc de donde se compile. No se guarda en el repositorio.
set -euo pipefail
A="$(cd "${1:?falta la carpeta airootfs}" && pwd)"; cd "$(dirname "$0")"; T=x86_64-unknown-linux-musl
if command -v rustup >/dev/null; then rustup target add "$T" >/dev/null; fi
cargo build --locked --release --target "$T"
install -Dm755 "${CARGO_TARGET_DIR:-target}/$T/release/moonos-vigia" "$A/usr/local/bin/moonos-vigia"
ls -l "$A/usr/local/bin/moonos-vigia"
