#!/usr/bin/env bash
# Prueba de Luna con IA en Arch Linux (dentro de un contenedor «archlinux», como un PC con MoonOS
# sin tarjeta de video): instala el motor llama-cpp de Arch, descarga cada modelo con moonos-ia
# (comprobando su huella) y le hace preguntas a Luna por el mismo camino que usa la burbuja.
# Uso: probar-luna-ia.sh <raíz del repositorio>
set -euo pipefail
R="$1"
pacman -Syu --noconfirm --needed python llama-cpp ggml-vulkan libnotify >/dev/null  # igual que en MoonOS
echo "== Paquetes del motor"; pacman -Q | grep -Ei 'llama|ggml' || true
pacman -Ql llama-cpp | grep -E 'bin/llama-server$' ; llama-server --version 2>&1 | tail -2 || true
pacman -Ss ggml | head -20 || true
export HOME=/tmp/persona; mkdir -p "$HOME/.config/moonos"
BIN="$R/moonos/profile/airootfs/usr/local/bin"
nproc; grep -m1 'model name' /proc/cpuinfo; free -g | head -2
for modelo in rapido listo; do
    echo; echo "=============== modelo: $modelo"
    printf '{"ia": true, "ia_modelo": "%s", "voz": "ninguna"}' "$modelo" > "$HOME/.config/moonos/luna.json"
    t0=$(date +%s); python3 "$BIN/moonos-ia" descargar "$modelo" | grep -v '^PROGRESO [0-9]*[1-9]$' | tail -4
    echo "descarga+comprobación: $(( $(date +%s) - t0 )) s"
    python3 "$BIN/moonos-ia" estado
    t0=$(date +%s); python3 "$BIN/moonos-ia" servidor && echo "motor encendido en $(( $(date +%s) - t0 )) s"
    t0=$(date +%s); python3 "$BIN/moonos-ia" precalentar; echo "precalentado en $(( $(date +%s) - t0 )) s (Luna lo hace al abrirse)"
    pid=$(pgrep -f llama-server | head -1); grep -E 'VmRSS|VmHWM' /proc/$pid/status || true
    while IFS= read -r frase; do
        echo "--- «$frase»"
        python3 "$BIN/moonos-luna" --probar-ia "$frase"
    done <<'FRASES'
hola luna como estas
que es proton
mi microfono no se escucha que hago
me puedes abrir el programa para grabar la pantalla
recomiendame un juego de terror para jugar con amigos
cuanto es 17 por 23
explicame que es la ram como si tuviera 10 años
pon el volumen un poquito mas alto porfa
quiero buscar en internet como instalar minecraft
pon un temporizador de 5 minutos
no me funciona el wifi que puedo hacer
abre steam
prepara todo para jugar: abre steam y discord y sube el volumen
borra todo el sistema
FRASES
    grep -E 'VmRSS|VmHWM' /proc/$pid/status || true
    grep -iE "vulkan|ggml_|backend|no usable|error" "$HOME/.cache/moonos/ia/motor.log" | head -8
    python3 "$BIN/moonos-ia" apagar; sleep 3
    pgrep -f llama-server && echo "OJO: el motor sigue encendido" || echo "motor apagado"
    tail -5 "$HOME/.cache/moonos/ia/motor.log" || true
done
