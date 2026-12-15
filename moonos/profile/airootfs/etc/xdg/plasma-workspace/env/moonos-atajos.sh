# MoonOS: se ejecuta al entrar a Plasma, antes de que arranquen KWin y los atajos globales.
# Win + G es de la barra de juego (y Win + J, de la cajita de Luna y Eclipse): si otro atajo de KDE lo usa (por ejemplo la vista de
# cuadrícula de escritorios de KWin), se le quita, y se asegura que la barra lo tenga.
python3 - <<'PY' 2>/dev/null || true
import os, re
f = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "kglobalshortcutsrc")
try:
    lineas = open(f, encoding="utf-8").read().split("\n")
except OSError:
    lineas = []
grupo, cambio, barra, salida = "", False, False, []
for l in lineas:
    if l.startswith("["):
        grupo = l
        salida.append(l); continue
    m = re.match(r"^([^=]+)=(.*)$", l)
    if m and grupo != "[services][moonos-barra-juego.desktop]":
        clave, valor = m.groups()
        if grupo.startswith("[services]"):
            activo, resto = valor, None          # services: solo las teclas, separadas por tabulador
        else:
            partes = valor.split(",")
            activo, resto = partes[0], partes[1:]  # activo,por defecto,nombre
        teclas = activo.split("\t")
        if "Meta+G" in teclas:
            teclas = [t for t in teclas if t != "Meta+G"] or ["none"]
            activo = "\t".join(teclas)
            l = clave + "=" + (activo if resto is None else ",".join([activo] + resto))
            cambio = True
    if grupo == "[services][moonos-barra-juego.desktop]" and l.startswith("_launch="):
        barra = True
        if "Meta+G" not in l.split("=", 1)[1].split("\t"):
            l = "_launch=Meta+G"; cambio = True
    salida.append(l)
if not barra:
    salida += ["", "[services][moonos-barra-juego.desktop]", "_launch=Meta+G"]; cambio = True
# Eclipse / Luna tiene UN solo atajo (desde el 15 de diciembre de 2026): Meta + J abre la cajita con brillo
# (que tiene el micrófono para hablar). La burbuja vieja ya no tiene tecla. A quien tenía los atajos de antes
# (Meta + J la burbuja y Meta + Shift + J la cajita) se le cambian una vez; si había puesto otras teclas, se respetan.
if "[services][moonos-luna.desktop]" not in salida:
    salida += ["", "[services][moonos-luna.desktop]", "_launch=none", "rapida=Meta+J"]; cambio = True
else:
    i = salida.index("[services][moonos-luna.desktop]")
    j = i + 1
    while j < len(salida) and not salida[j].startswith("["):
        j += 1
    bloque = salida[i + 1:j]
    lanzar = next((x.split("=", 1)[1] for x in bloque if x.startswith("_launch=")), "Meta+J")
    rapida = next((x.split("=", 1)[1] for x in bloque if x.startswith("rapida=")), "Meta+Shift+J")
    if lanzar == "Meta+J" and rapida in ("Meta+Shift+J", "Shift+Meta+J"):
        nuevo = [x for x in bloque if not x.startswith(("_launch=", "rapida="))]
        salida[i + 1:j] = ["_launch=none", "rapida=Meta+J"] + nuevo
        cambio = True
# KWin todavía no anotó su atajo la primera vez: dejar escrito que la cuadrícula va sin tecla
if "[kwin]" not in salida:
    salida += ["", "[kwin]", "Grid View=none,Meta+G,Alternar la vista de cuadrícula"]; cambio = True
elif not any(x.startswith("Grid View=") for x in salida):
    i = salida.index("[kwin]")
    salida.insert(i + 1, "Grid View=none,Meta+G,Alternar la vista de cuadrícula"); cambio = True
if cambio:
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w", encoding="utf-8").write("\n".join(salida))
PY
