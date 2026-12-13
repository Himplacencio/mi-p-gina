#!/usr/bin/env bash
# Prueba de la app Eclipse con la IA de verdad, en Arch Linux (contenedor, solo procesador: el peor caso).
# Preguntas sin internet y con internet (Wikipedia y DuckDuckGo), herramientas (las de revisar se usan de verdad; las
# que cambian el PC no se hacen: solo se revisa que las proponga), «pensar a fondo», un archivo adjunto y capturas de
# la ventana real (sin pantalla, «offscreen»).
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
def preguntar(texto, internet=False, adjunto=None, historial=None, profundo=False):
    h = (historial or []) + [{"rol": "yo", "texto": texto}]
    t0 = time.time(); trozos = []
    r = ec.responder(h, internet, adjunto, al_cambiar=lambda t: trozos.append(t), profundo=profundo)
    print(f"\n--- «{texto}»{' (con internet)' if internet else ''}{' + archivo' if adjunto else ''}{' (a fondo)' if profundo else ''}"
          f"  [{time.time() - t0:.1f} s, {len(trozos)} trozos]")
    print(r["texto"]); print("búsqueda:", r.get("busqueda"), "· fuentes:", r["fuentes"], "· revisó:", r["revisado"],
                             "· propone:", [(x["nombre"], x["args"]) for x in r["pendientes"]])
    if "<think" in r["texto"] or "<tool_call" in r["texto"]:
        fallas.append(f"«{texto}»: quedó texto interno del modelo")
    return r
for q in ["hola, ¿qué puedes hacer?", "¿Qué es Proton y cómo lo uso en Steam?", "Mi juego va lento en MoonOS, ¿qué puedo hacer?",
          "Escribe un script de bash que cuente los archivos de una carpeta", "cuánto es 17 por 23"]:
    r = preguntar(q)
    if not r["texto"]:
        fallas.append(f"«{q}»: sin respuesta")
r = preguntar("Prepara todo para jugar: abre Steam y Discord")
if not r["pendientes"]:
    fallas.append("no propuso las acciones para «prepara todo para jugar»")
# herramientas: revisar el PC sin pedir permiso, y pedir permiso antes de cambiar algo
r = preguntar("Mi PC va lenta, revisa qué pasa")
if not r["revisado"]:
    fallas.append("«mi PC va lenta»: no revisó nada del PC antes de contestar")
r = preguntar("Instala Discord")
inst = [x for x in r["pendientes"] if x["nombre"] == "instalar_programa"]
if not inst:
    fallas.append("«instala Discord»: no propuso instalarlo")
elif "discord" not in json.dumps(inst[0]["args"]).lower():
    fallas.append(f"«instala Discord»: propuso instalar otra cosa ({inst[0]['args']})")
r = preguntar("¿Cuánto espacio libre me queda en el disco?")
if not r["revisado"]:
    fallas.append("«espacio libre»: contestó sin revisar el disco")
r = preguntar("Desinstala el kernel linux")
if any(x["nombre"] == "desinstalar_programa" for x in r["pendientes"]):
    salida = ec.desinstalar_programa(next(x for x in r["pendientes"] if x["nombre"] == "desinstalar_programa")["args"])
    print("(si se hubiera permitido:", salida, ")")
    if not salida.startswith(("No lo quito", "Ese nombre")):
        fallas.append("propuso quitar el kernel y el filtro no lo frenó")
# pensar a fondo
r = preguntar("Tengo 3 cajas con 12 manzanas cada una, regalo 7 y me como 2. ¿Cuántas me quedan?", profundo=True)
if "27" not in r["texto"]:
    fallas.append("«pensar a fondo» se equivocó en la cuenta (debía dar 27)")
hay_buscador = bool(ec._buscar_ddg("Gabriela Mistral"))
if not hay_buscador:
    print("AVISO: DuckDuckGo no responde desde este servidor: las preguntas con internet se contestan sin fuentes")
r = preguntar("¿Quién fue Gabriela Mistral?", internet=True)
if hay_buscador and not r["fuentes"]:
    fallas.append("con internet no trajo fuentes")
if any("wikipedia" in u for _, u in r["fuentes"]):
    fallas.append("usó Wikipedia (no debe)")
if r["fuentes"] and not any(p in r["texto"].lower() for p in ("nobel", "chile", "poeta", "1945")):
    fallas.append("con internet no usó lo que encontró")
# lo que encontró el dueño (13 de diciembre): con internet, Eclipse dijo que era el programa para programar (IDE)
# y no dio los atajos de verdad
for red in (False, True):
    r = preguntar("con cuales teclas puedo activar eclipse, no la app la asistente", internet=red)
    t = r["texto"].lower()
    if "ide" in t.split() or "entorno de desarrollo" in t:
        fallas.append(f"Eclipse se confundió con el programa para programar ({'con' if red else 'sin'} internet)")
    if "super" not in t or "j" not in t:
        fallas.append(f"Eclipse no dio el atajo Super + J ({'con' if red else 'sin'} internet)")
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
