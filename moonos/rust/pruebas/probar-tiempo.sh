#!/usr/bin/env bash
# Prueba del contador de «Tiempo de uso» en Rust: abre un programa (sleep), deja contar al vigilante unos
# segundos y revisa que haya sumado el tiempo a esa app (y no a otra que no está abierta). También revisa que
# no arranquen dos a la vez y compara la memoria con el contador en Python.
# Uso: probar-tiempo.sh <binario moonos-tiempo-vigilar> [moonos-tiempo (Python) para comparar]
set -euo pipefail
BIN="$1"; PY="${2:-}"
D="$(mktemp -d)"; trap 'kill $(jobs -p) 2>/dev/null || true; rm -rf "$D"' EXIT
export MOONOS_TIEMPO_DIR="$D/datos" MOONOS_TIEMPO_CADA=1
mkdir -p "$MOONOS_TIEMPO_DIR"
# Un programa propio que solo espera (copiar «sleep» no sirve: en algunos sistemas es un binario «todo en uno»).
printf '#include <stdlib.h>\n#include <unistd.h>\nint main(int c,char**v){sleep(c>1?atoi(v[1]):60);return 0;}\n' > "$D/j.c"
cc -o "$D/juego-de-prueba" "$D/j.c"
cat > "$MOONOS_TIEMPO_DIR/apps.json" <<JSON
{"apps": [{"id": "archivo:$D/juego-de-prueba", "nombre": "Juego de prueba", "exes": ["$D/juego-de-prueba"], "steam": ""},
          {"id": "steam:999999", "nombre": "Juego cerrado", "steam": "999999"}], "pausado": false}
JSON
"$D/juego-de-prueba" 60 &
"$BIN" & V=$!
sleep 1
"$BIN"; echo "un segundo vigilante se cerró solo (código $?), bien"
sleep 4
echo "memoria del contador en Rust: $(awk '/VmRSS/{print $2" "$3}' /proc/$V/status)"
kill -TERM $V; wait $V || true
cat "$MOONOS_TIEMPO_DIR/uso.json"
python3 - "$MOONOS_TIEMPO_DIR/uso.json" "$D" <<'PY'
import json, sys, datetime
u = json.load(open(sys.argv[1])); hoy = datetime.date.today().isoformat()
juego = u.get("archivo:" + sys.argv[2] + "/juego-de-prueba", {}).get(hoy, 0)
assert 3 <= juego <= 7, f"el juego abierto debía sumar unos 5 s y sumó {juego}"
assert u.get("_alguna", {}).get(hoy, 0) == juego, "el total «_alguna» no coincide"
assert "steam:999999" not in u, "contó un juego que no estaba abierto"
print(f"OK: sumó {juego} s al juego abierto y nada al cerrado")
PY
if [ -n "$PY" ]; then
    rm -f "$MOONOS_TIEMPO_DIR/.vigilando"
    MOONOS_TIEMPO_NO_RUST=1 python3 "$PY" --vigilar & P=$!
    sleep 4
    echo "memoria del contador en Python: $(awk '/VmRSS/{print $2" "$3}' /proc/$P/status)"
    kill -TERM $P; wait $P || true
fi
