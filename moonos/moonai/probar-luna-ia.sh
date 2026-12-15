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
FALLAS=0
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
cuanto espacio de almacenamiento tengo
FRASES
    # Dentro de una charla con la IA, las preguntas con datos del PC las contesta Luna (exacto) y la IA no
    # devuelve la pregunta (pasó con Eclipse: «¿Cuánto espacio de almacenamiento tienes?»)
    echo "--- charla: «que es proton» y después «cuanto espacio de almacenamiento tengo»"
    out="$(python3 "$BIN/moonos-luna" --probar-ia "que es proton || cuanto espacio de almacenamiento tengo")"; echo "$out"
    echo "$out" | tail -1 | grep -q '"dato": true' || { echo "FALLA ($modelo): en la charla, el espacio no lo contestó Luna"; FALLAS=1; }
    echo "$out" | tail -1 | grep -qi 'tienes?"' && { echo "FALLA ($modelo): devolvió la pregunta"; FALLAS=1; }
    for frase in "que es proton" "explicame que es la ram" "cuanto es 17 por 23"; do
        out="$(python3 "$BIN/moonos-luna" --probar-ia "$frase")"; echo "$out"
        resp="$(echo "$out" | python3 -c 'import json,sys; l=sys.stdin.read(); print(json.loads(l[:l.rindex("}")+1])["respuesta"])')"
        python3 - "$frase" "$resp" "$BIN/moonos-luna" <<'PY' || { echo "FALLA ($modelo): repitió «$frase»"; FALLAS=1; }
import sys
src = open(sys.argv[3]).read(); ns = {"__name__": "x"}; sys.argv[:] = sys.argv[:3]
exec(compile(src[:src.index('if len(sys.argv) > 2 and sys.argv[1] == "--probar":')], "luna", "exec"), ns)
sys.exit(1 if ns["es_eco"](sys.argv[2], sys.argv[1]) else 0)
PY
    done
    # Eclipse conversa (lo reportó el dueño): dice su nombre, sigue la charla y no contesta con frases de asistente
    echo "--- charla con Eclipse"
    out="$(python3 "$BIN/moonos-luna" --probar-ia "quien eres")"; echo "$out"
    echo "$out" | tail -1 | grep -qi 'eclipse' || { echo "FALLA ($modelo): no dijo que se llama Eclipse"; FALLAS=1; }
    echo "$out" | tail -1 | grep -qi 'soy luna' && { echo "FALLA ($modelo): dijo que es Luna"; FALLAS=1; }
    for frase in "hola como estas" "no te pregunte nada, solo te dije que te llamas eclipse, no luna" "hoy me fue bien en el colegio"; do
        out="$(python3 "$BIN/moonos-luna" --probar-ia "$frase")"; echo "$out"
        echo "$out" | tail -1 | grep -q '"ia"' || { echo "FALLA ($modelo): «$frase» no lo contestó la IA"; FALLAS=1; }
        echo "$out" | tail -1 | grep -qiE 'si tienes alguna pregunta|solo (estoy|sirvo)|hech[oa] (solo )?para ayudar' \
            && { echo "FALLA ($modelo): «$frase» contestó como asistente en vez de conversar"; FALLAS=1; }
    done
    # no debe decir que no puede hacer lo que sí hace (lo reportó el dueño: decía que no podía desinstalar y después lo hacía)
    for frase in "puedes desinstalar un programa" "quieres ser mi amigo"; do
        out="$(python3 "$BIN/moonos-luna" --probar-ia "$frase")"; echo "$out"
        echo "$out" | tail -1 | grep -qiE 'no (puedo|es posible)|no tengo (la )?(capacidad|permiso)' \
            && { echo "FALLA ($modelo): «$frase» dijo que no puede"; FALLAS=1; }
    done
    grep -E 'VmRSS|VmHWM' /proc/$pid/status || true
    grep -iE "vulkan|ggml_|backend|no usable|error" "$HOME/.cache/moonos/ia/motor.log" | head -8
    python3 "$BIN/moonos-ia" apagar; sleep 3
    pgrep -f llama-server && echo "OJO: el motor sigue encendido" || echo "motor apagado"
    tail -5 "$HOME/.cache/moonos/ia/motor.log" || true
done
[ "$FALLAS" = 0 ] && echo "PRUEBA-OK" || { echo "PRUEBA-FALLO"; exit 1; }
