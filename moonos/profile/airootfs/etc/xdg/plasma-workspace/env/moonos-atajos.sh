# MoonOS: se ejecuta al entrar a Plasma, antes de que arranquen KWin y los atajos globales.
# Win + G es de la barra de juego (y Win + Shift + J, de «Escribir a Luna»): si otro atajo de KDE lo usa (por ejemplo la vista de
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
# Escribir a Luna (la cajita con brillo): Meta + Shift + J, si la persona no le puso otra tecla
if "[services][moonos-luna.desktop]" not in salida:
    salida += ["", "[services][moonos-luna.desktop]", "_launch=Meta+J", "rapida=Meta+Shift+J"]; cambio = True
else:
    i = salida.index("[services][moonos-luna.desktop]")
    j = i + 1
    while j < len(salida) and not salida[j].startswith("["):
        j += 1
    if not any(x.startswith("rapida=") for x in salida[i + 1:j]):
        salida.insert(i + 1, "rapida=Meta+Shift+J"); cambio = True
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
