#!/usr/bin/env python3
"""¿El dock se queda pegado? Mueve el mouse y abre ventanas con el teclado en una máquina virtual.

Uso: moonos-dock-test.py <carpeta-con-los-sockets> <viejo|nuevo>
«viejo» usa el dock que trae la ISO; «nuevo», el del repositorio (disco PRUEBA). A los dos se les agrega un
aviso que dice 5 veces por segundo qué cree el dock. Deja una captura de cada paso y termina con RESULTADO.
"""
import json
import os
import re
import socket
import subprocess
import sys
import time

DIR, VARIANTE = sys.argv[1:3]
ANCHO, ALTO = 1920, 1080


def conectar(nombre):
    c = socket.socket(socket.AF_UNIX); c.connect(os.path.join(DIR, nombre)); c.settimeout(1)
    return c


serie, qmp = conectar("serie.sock"), conectar("qmp.sock")
log = open(os.path.join(DIR, "serie.log"), "wb")
buf = b""


def esperar(patron, segundos):
    global buf
    fin = time.time() + segundos
    while time.time() < fin:
        m = re.search(patron, buf)
        if m:
            buf = buf[m.end():]
            return m
        try:
            d = serie.recv(65536)
        except socket.timeout:
            continue
        buf += d; log.write(d); log.flush()
    return None


def orden(texto, patron, segundos):
    global buf
    buf = b""
    serie.sendall((texto + "\r").encode())
    return esperar(patron, segundos)


def pedir(que, **args):
    qmp.sendall((json.dumps({"execute": que, "arguments": args}) + "\n").encode())
    try:
        return qmp.recv(65536)
    except socket.timeout:
        return b""


def mouse(x, y):
    pedir("input-send-event", events=[
        {"type": "abs", "data": {"axis": "x", "value": int(x * 32767 / (ANCHO - 1))}},
        {"type": "abs", "data": {"axis": "y", "value": int(y * 32767 / (ALTO - 1))}}])
    time.sleep(0.02)


def mover(x0, y0, x1, y1, paso=8):
    n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) / paso))
    for i in range(1, n + 1):
        mouse(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)


def tecla(combo):
    pedir("human-monitor-command", **{"command-line": "sendkey " + combo})


def no_medido(por):
    print("RESULTADO no se pudo medir:", por); sys.exit(2)


pasos = []


def medida(foto):
    """Cuánto cambian los colores donde va la papelera, que está en la barra y no en los íconos grandes: con la barra
    a la vista, bastante; si se escondió, casi nada (aunque los íconos grandes hayan quedado flotando)."""
    subprocess.run(["sudo", "chmod", "a+r", foto], check=False)
    d = open(foto, "rb").read()
    datos = d[-ANCHO * ALTO * 3:]
    y = ALTO - 38
    fila = [datos[(y * ANCHO + x) * 3 + 1] for x in range(1118, 1165)]
    return sum(abs(a - b) > 12 for a, b in zip(fila, fila[1:]))


def fila_visible(foto):
    return medida(foto) >= 3


def mirar(nombre, dock, lupa):
    """Captura y lo que cree el dock. «dock» y «lupa»: si deberían verse (None = da igual)."""
    foto = os.path.join(DIR, f"{len(pasos) + 1:02d}-{nombre}.ppm")
    pedir("screendump", filename=foto); time.sleep(0.4)
    m = orden("journalctl --user -b --no-pager -o cat | grep -o 'DOCKDBG.*' | tail -1 | tr -d '\"'; echo FIN$((1+1))", rb"(DOCKDBG [^\r\n]*)[\s\S]*FIN2", 20)
    dicho = m.group(1).decode() if m else "nada"
    v = dict(x.split("=") for x in dicho.split()[1:] if "=" in x)
    mal = []
    se_ve = fila_visible(foto)      # Plasma dice que la ventana de la barra se ve aunque esté escondida: se mira la foto
    if dock is not None and se_ve != dock: mal.append("barra")
    if lupa is not None and (v.get("lupa") == "true") != lupa: mal.append("lupa")
    pasos.append((nombre, mal))
    print(f"{'MAL ' + '+'.join(mal) if mal else 'bien'} | {nombre} | en la foto: {medida(foto)} | {dicho}", flush=True)


if not esperar(rb"login:", 300): no_medido("no llegó al inicio de sesión")
for _ in range(6):
    time.sleep(4)
    if orden("liveuser", rb"\$ ", 25): break
else: no_medido("no se pudo entrar")
qmp.recv(65536); pedir("qmp_capabilities")
orden("export TERM=dumb PAGER=cat; stty cols 400", rb"\$ ", 10)
if not orden("for i in $(seq 90); do [ -e ~/.config/moonos-user-setup-done ] && break; sleep 1; done; sleep 8; ls ~/.config/moonos-user-setup-done && echo LISTO$((1+1))", rb"LISTO2", 130):
    no_medido("el escritorio no terminó de configurarse")
if not orden(f"sudo mkdir -p /run/p; sudo mount -o ro /dev/disk/by-label/PRUEBA /run/p; sudo python3 /run/p/preparar.py {VARIANTE}; "
             "pkill -f moonos-bienvenida; systemctl --user restart plasma-plasmashell; sleep 14; pgrep -c plasmashell; echo CONF$((1+1))", rb"CONF2", 90):
    no_medido("no se pudo preparar el dock")
BORDE = ALTO - 1
FILA = ALTO - 38


def al_dock():
    """Empuja contra el borde de abajo (así KWin muestra la barra escondida) y sube a los íconos."""
    for k in range(30):
        mouse(958 + (k % 2) * 4, BORDE); time.sleep(0.04)
    time.sleep(0.9)
    mover(960, BORDE, 960, FILA, 3)


mouse(960, 400); time.sleep(2)
mirar("escritorio-vacio", True, False)
# 1) el mouse queda en el dock y una app se abre con el teclado
for vuelta in (1, 2):
    mover(960, 700, 900, FILA); time.sleep(1.5)
    mirar(f"mouse-en-el-dock-{vuelta}", True, True)
    tecla("ctrl-alt-t"); time.sleep(4)
    if vuelta == 1: tecla("meta_l-pgup")                  # después Konsole se acuerda y abre maximizada
    time.sleep(3)
    mirar(f"app-abierta-con-el-teclado-{vuelta}", True, True)
    if vuelta == 1: mouse(960, 400)                       # el mouse se va de un salto
    else: mover(900, FILA, 960, 400, 14)                  # y ahora de a poco
    time.sleep(3)
    mirar(f"mouse-lejos-{vuelta}", False, False)
    # 2) con la ventana grande: borde de abajo, íconos y subir a los íconos grandes
    al_dock(); time.sleep(0.6)
    mirar(f"desde-el-borde-{vuelta}", True, True)
    mover(960, FILA, 1100, FILA, 6); mover(1100, FILA, 1100, FILA - 14, 3); time.sleep(3)
    mirar(f"quieto-en-los-iconos-{vuelta}", True, True)
    mover(1100, FILA - 14, 960, 400, 14); time.sleep(3)
    mirar(f"mouse-lejos-otra-vez-{vuelta}", False, False)
    # 3) solo el borde, sin subir a los íconos
    for k in range(30):
        mouse(900 + (k % 2) * 4, BORDE); time.sleep(0.04)
    time.sleep(3)
    mirar(f"quieto-en-el-borde-{vuelta}", None, None)
    # 4) la app se cierra con el teclado mientras el mouse sigue ahí
    tecla("alt-f4"); time.sleep(3)
    mirar(f"app-cerrada-{vuelta}", True, None)
    mouse(960, 400); time.sleep(2.5)
    mirar(f"escritorio-otra-vez-{vuelta}", True, False)
# 5) el mouse pasa rápido por el dock justo cuando se usa el atajo: con el mouse ya lejos, no tiene que quedar nada
for n, espera in enumerate((0.0, 0.1, 0.25, 0.4, 0.8), 1):
    mover(700, 800, 900, FILA, 40); mover(900, FILA, 1000, FILA, 25)
    tecla("ctrl-alt-t"); time.sleep(espera)
    mover(1000, FILA, 1000, 400, 60); time.sleep(5)
    mirar(f"paso-rapido-{n}", False, False)
    al_dock(); time.sleep(0.6)
    mirar(f"paso-rapido-{n}-vuelve", True, True)
    mover(960, FILA, 960, 400, 14); time.sleep(2.5)
    mirar(f"paso-rapido-{n}-lejos", False, False)
    tecla("alt-f4"); time.sleep(2.5)
orden("journalctl --user -b --no-pager -o cat | grep -E 'org.moonos.dock|moonos-dock|dumped|SEGV' | grep -v DOCKDBG | sort | uniq -c | tail -15; coredumpctl --no-pager list 2>&1 | tail -4; echo DATOS$((1+1))", rb"DATOS2", 30)
malos = [f"{n} ({'+'.join(m)})" for n, m in pasos if m]
print(f"RESULTADO dock {VARIANTE}: {len(pasos) - len(malos)} de {len(pasos)} bien" + (" · mal: " + ", ".join(malos) if malos else ""))
sys.exit(1 if malos and VARIANTE == "nuevo" else 0)
