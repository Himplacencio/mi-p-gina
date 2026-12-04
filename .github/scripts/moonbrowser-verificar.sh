#!/bin/bash
# Corre moonbrowser-formatos.py con una pantalla virtual y una salida de audio virtual.
# Uso: moonbrowser-verificar.sh <carpeta moonos/browser de la rama a probar>
# Se puede correr como usuario normal (Ubuntu) o dentro del contenedor de Arch (ahí se usa el usuario «prueba»).
set -euo pipefail
NAV="$(realpath "$1")"
AQUI="$(dirname "$(realpath "$0")")"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/tmp/runtime-$(id -u)}"
mkdir -p "$XDG_RUNTIME_DIR"; chmod 700 "$XDG_RUNTIME_DIR"
pulseaudio --start --exit-idle-time=-1
sleep 1
pactl load-module module-null-sink sink_name=moonbrowser_test >/dev/null
pactl set-default-sink moonbrowser_test
echo "Qt: $(python3 -c 'from PyQt6.QtCore import QT_VERSION_STR; print(QT_VERSION_STR)')"
python3 -c 'from PyQt6.QtWebEngineCore import qWebEngineChromiumVersion as v; print("Chromium:", v())' 2>/dev/null || true
export QT_QPA_PLATFORM=xcb QTWEBENGINE_CHROMIUM_FLAGS="--disable-gpu ${EXTRA_FLAGS:-}" PYTHONPATH="$NAV"
falla=0
echo "=== Formatos y descargas en modo gaming"
xvfb-run -a -s "-screen 0 1280x900x24" python3 "$AQUI/moonbrowser-formatos.py" || falla=1
echo "=== Aislamiento de páginas"
xvfb-run -a -s "-screen 0 1280x900x24" python3 "$AQUI/moonbrowser-aislamiento.py" || falla=1
echo "=== Control: aislamiento con --site-per-process forzado (solo informativo)"
QTWEBENGINE_CHROMIUM_FLAGS="$QTWEBENGINE_CHROMIUM_FLAGS --site-per-process" xvfb-run -a -s "-screen 0 1280x900x24" \
    python3 "$AQUI/moonbrowser-aislamiento.py" | grep -E "iframe|procesos|RESULTADO" || true
exit $falla
