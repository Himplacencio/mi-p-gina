#!/usr/bin/env python3
"""Dentro de la máquina virtual: pone el dock que se quiere probar y le agrega un aviso con lo que cree."""
import shutil
import sys

QML = "/usr/share/plasma/plasmoids/org.moonos.dock/contents/ui/main.qml"
if sys.argv[1] == "nuevo":
    shutil.copyfile("/run/p/main.qml", QML)
s = open(QML, encoding="utf-8").read()
marca = "    HoverHandler {\n        id: encima\n"
assert s.count(marca) == 1
aviso = ('    Timer { interval: 200; repeat: true; running: true; onTriggered: { var b = root.Window.window; '
         'console.warn("DOCKDBG barra=" + (b ? b.visible : "?") + " lupa=" + lupa.visible + " lista=" + root.lupaLista + '
         '" encima=" + encima.hovered + " enlupa=" + enLupa.hovered + " dentro=" + enLupa.dentro + " x=" + Math.round(root.mouseX) + '
         '" conlupa=" + root.conLupa + " t=" + Date.now()) } }\n')
open(QML, "w", encoding="utf-8").write(s.replace(marca, aviso + marca))
