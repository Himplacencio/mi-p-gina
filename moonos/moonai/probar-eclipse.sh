#!/usr/bin/env bash
# Prueba de la app Eclipse con la IA de verdad, en Arch Linux (contenedor, solo procesador: el peor caso).
# Preguntas sin internet y con internet (Wikipedia y DuckDuckGo), una acción en el PC (no se hace: solo se
# revisa que la proponga), un archivo adjunto y capturas de la ventana real (sin pantalla, «offscreen»).
# Uso: probar-eclipse.sh <raíz del repositorio> <carpeta para las capturas>
set -euo pipefail
R="$1"; OUT="$2"; mkdir -p "$OUT"
pacman -Syu --noconfirm --needed python python-pyqt6 llama-cpp ggml-vulkan poppler noto-fonts inter-font >/dev/null
export HOME=/tmp/persona; mkdir -p "$HOME/.config/moonos"
BIN="$R/moonos/profile/airootfs/usr/local/bin"
FALLAS=0
for modelo in ${MODELOS:-rapido listo}; do
    echo; echo "=============== modelo: $modelo"
    printf '{"ia": true, "ia_modelo": "%s", "voz": "ninguna"}' "$modelo" > "$HOME/.config/moonos/luna.json"
    python3 "$BIN/moonos-ia" descargar "$modelo" | grep -v '^PROGRESO [0-9]*[1-9]$' | tail -3
    python3 "$BIN/moonos-ia" precalentar
    python3 - "$BIN" "$modelo" <<'PY' || FALLAS=1
import importlib.machinery, json, sys, time
B, modelo = sys.argv[1], sys.argv[2]
ec = importlib.machinery.SourceFileLoader("ec", B + "/moonos-eclipse").load_module()
fallas = []
def preguntar(texto, internet=False, adjunto=None, historial=None):
    h = (historial or []) + [{"rol": "yo", "texto": texto}]
    t0 = time.time(); trozos = []
    r = ec.responder(h, internet, adjunto, al_cambiar=lambda t: trozos.append(t))
    print(f"\n--- «{texto}»{' (con internet)' if internet else ''}{' + archivo' if adjunto else ''}  [{time.time() - t0:.1f} s, {len(trozos)} trozos]")
    print(r["texto"]); print("búsqueda:", r.get("busqueda"), "· fuentes:", r["fuentes"], "· pasos:", r["pasos"])
    if "<think" in r["texto"] or "<tool_call" in r["texto"]:
        fallas.append(f"«{texto}»: quedó texto interno del modelo")
    return r
for q in ["hola, ¿qué puedes hacer?", "¿Qué es Proton y cómo lo uso en Steam?", "Mi juego va lento en MoonOS, ¿qué puedo hacer?",
          "Escribe un script de bash que cuente los archivos de una carpeta", "cuánto es 17 por 23"]:
    r = preguntar(q)
    if not r["texto"]:
        fallas.append(f"«{q}»: sin respuesta")
r = preguntar("Prepara todo para jugar: abre Steam y Discord")
if not r["pasos"]:
    fallas.append("no propuso las acciones para «prepara todo para jugar»")
r = preguntar("¿Quién fue Gabriela Mistral?", internet=True)
if not r["fuentes"]:
    fallas.append("con internet no trajo fuentes (¿Wikipedia o DuckDuckGo no respondieron?)")
elif not any("wikipedia" not in n.lower() for n, _ in r["fuentes"]):
    print("AVISO: con internet solo llegó Wikipedia: DuckDuckGo no respondió desde este servidor")
if r["fuentes"] and not any(p in r["texto"].lower() for p in ("nobel", "chile", "poeta", "1945")):
    fallas.append("con internet no usó lo que encontró")
r = preguntar("¿Qué es el kernel Linux?", internet=True)
r = preguntar("¿Cuándo sale el próximo Mundial de fútbol y dónde se juega?", internet=True)
r = preguntar("Resume este archivo en dos frases", adjunto=("notas.txt",
    "Lista de compras para el asado del sábado: carne, choripanes, pan, ensalada de tomate y bebidas. "
    "Llegan 12 personas a las 13:00. Juan trae el carbón y Ana lleva el postre (un pie de limón)."))
if not any(p in r["texto"].lower() for p in ("asado", "sábado", "12", "carne")):
    fallas.append("no leyó el archivo adjunto")
h = [{"rol": "yo", "texto": "Mi juego favorito es Hollow Knight"}, {"rol": "eclipse", "texto": "¡Buen juego! Es un metroidvania precioso."}]
r = preguntar("¿Cuál dije que era mi juego favorito?", historial=h)
if "hollow" not in r["texto"].lower():
    fallas.append("no recordó lo dicho antes en el mismo chat")
# lo que encontró una persona: la segunda pregunta, sola, buscaba «vida cotidiana» y salía la antigua Roma
for red in (True, False):
    r1 = preguntar("¿Qué es más pequeño que un átomo?", internet=red)
    h = [{"rol": "yo", "texto": "¿Qué es más pequeño que un átomo?"}, {"rol": "eclipse", "texto": r1["texto"]}]
    r = preguntar("Explícame las funciones de cada uno y cómo identificarlos en la vida cotidiana", internet=red, historial=h)
    t = r["texto"].lower()
    if not any(p in t for p in ("electr", "protón", "proton", "neutr", "quark")):
        fallas.append(f"la pregunta de seguimiento perdió el tema ({'con' if red else 'sin'} internet)")
    if any(p in t for p in ("roma", "egip")):
        fallas.append(f"la pregunta de seguimiento habló de Roma o Egipto ({'con' if red else 'sin'} internet)")
print("\nFALLAS:", fallas or "ninguna")
sys.exit(1 if fallas else 0)
PY
    echo "--- capturas de la ventana real ($modelo)"
    QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR=2 timeout 900 python3 "$R/moonos/moonai/capturas-eclipse.py" "$BIN" "$OUT/$modelo" \
        || { echo "FALLA: capturas"; FALLAS=1; }
    ls "$OUT/$modelo" || true
    python3 "$BIN/moonos-ia" apagar; sleep 3
done
chmod -R a+r "$OUT"
[ "$FALLAS" = 0 ] && echo "PRUEBA-OK" || { echo "PRUEBA-FALLO"; exit 1; }
