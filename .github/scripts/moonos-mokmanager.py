#!/usr/bin/env python3
"""Maneja la pantalla azul de shim (MokManager) como lo haría una persona, para inscribir la llave de MoonOS.

Antes, dentro de MoonOS, «moonos-secureboot mok» dejó pedida la inscripción con una contraseña. Al arrancar,
shim muestra «Press any key to perform MOK management» durante 10 segundos; después: «Enroll MOK» →
«Continue» → «Yes» → contraseña → «Reboot».
El texto de shim sale también por la consola serie (OVMF la usa como pantalla); con eso se sabe en qué paso
está. Cada paso deja una captura en <carpeta-capturas>.
Uso: moonos-mokmanager.py <socket-serie> <socket-monitor> <carpeta-capturas> <contraseña>
Imprime MOK-INSCRITA-OK o MOK-FALLO.
"""
import os
import re
import socket
import subprocess
import sys
import time

serie_p, mon_p, capturas, clave = sys.argv[1:5]
capturas = os.path.abspath(capturas)


def conectar(p):
    for _ in range(60):
        try:
            c = socket.socket(socket.AF_UNIX); c.connect(p); c.settimeout(0.2); return c
        except OSError:
            time.sleep(0.5)
    sys.exit("MOK-FALLO: sin conexión con " + p)


serie, mon = conectar(serie_p), conectar(mon_p)
buf = b""


def m(cmd):
    mon.sendall((cmd + "\n").encode()); time.sleep(0.05)
    try:
        mon.recv(65536)
    except socket.timeout:
        pass


def tecla(k, pausa=0.6):
    m(f"sendkey {k}"); time.sleep(pausa)


def leer(seg=0.3):
    global buf
    fin = time.time() + seg
    while time.time() < fin:
        try:
            d = serie.recv(65536)
            if d:
                buf += d
        except socket.timeout:
            pass


def texto():
    # sin los códigos de color y posición de la consola, para buscar frases
    return re.sub(rb"\x1b\[[0-9;?]*[A-Za-z]", b" ", buf).decode("latin-1")


def esperar(patron, seg):
    fin = time.time() + seg
    while time.time() < fin:
        leer(0.3)
        if re.search(patron, texto(), re.I):
            return True
    return False


def captura(nombre):
    ppm = os.path.join(capturas, nombre + ".ppm")
    m(f"screendump {ppm}"); time.sleep(1.2)
    subprocess.run(["python3", "-c", "import sys; from PIL import Image; Image.open(sys.argv[1]).save(sys.argv[1][:-4] + '.png')", ppm])
    os.path.exists(ppm) and os.remove(ppm)


def fallo(msg):
    captura("mok-fallo")
    print("  consola serie (final):", texto()[-600:].replace("\r", "").strip())
    print("MOK-FALLO:", msg)
    sys.exit(1)


# 1) «Press any key…»: 10 s para tocar una tecla. Se toca espacio seguido hasta que aparece el menú
#    (en el firmware y en el menú de MokManager el espacio no elige nada).
t0 = time.time()
vio_aviso = False
while time.time() - t0 < 90:
    leer(0.5)
    t = texto()
    if re.search(r"Press any key", t, re.I):
        vio_aviso = True
    # el menú (no confundir con el aviso, que también dice «perform MOK management»)
    if re.search(r"Enroll MOK|Continue boot", t, re.I):
        break
    if vio_aviso or time.time() - t0 > 3:
        tecla("spc", 0.2)
else:
    fallo("no apareció la pantalla azul de MokManager (¿shim no vio la inscripción pendiente?)")
print("  apareció MokManager" + (" (con el aviso «Press any key»)" if vio_aviso else ""))
time.sleep(1.5); leer()
captura("mok-1-menu")

# 2) Menú principal: «Continue boot» (arriba) → bajar a «Enroll MOK»
buf = b""
tecla("down"); tecla("ret", 1.5)
if not esperar(r"View key|Continue", 10):
    fallo("no se abrió «Enroll MOK»")
captura("mok-2-enroll")

# 3) «View key 0» / «Continue» → Continue
buf = b""
tecla("down"); tecla("ret", 1.5)
if not esperar(r"Enroll the key", 10):
    fallo("no apareció «Enroll the key(s)?»")
captura("mok-3-confirmar")

# 4) «No» / «Yes» → Yes
buf = b""
tecla("down"); tecla("ret", 1.5)
if not esperar(r"Password", 10):
    fallo("no pidió la contraseña")
captura("mok-4-clave")

# 5) La contraseña de un solo uso que se eligió con «moonos-secureboot mok»
buf = b""
for c in clave:
    tecla(c, 0.25)
tecla("ret", 2)
leer(3)
if re.search(r"Password limit|Invalid|Failed|incorrect", texto(), re.I):
    fallo("MokManager rechazó la contraseña o la inscripción")
if not esperar(r"Reboot", 15):
    fallo("después de la contraseña no apareció «Reboot»")
captura("mok-5-listo")

# 6) Reboot: desde aquí arranca MoonOS, ya con la llave inscrita
tecla("ret", 1)
print("MOK-INSCRITA-OK: la llave de MoonOS quedó inscrita en MokManager; reiniciando")
