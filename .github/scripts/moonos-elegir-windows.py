#!/usr/bin/env python3
"""En el menú de GRUB del disco instalado elige la entrada de Windows y comprueba que arranque.

El «Windows» de la prueba (simulado) escribe WINDOWS-SIMULADO-ARRANCO por la consola serie.
Uso: moonos-elegir-windows.py <uefi|bios> <socket-serie> <socket-monitor> <carpeta-capturas>
Cuenta las entradas desde arriba: «MoonOS Linux», «Opciones avanzadas» y luego Windows (la 3.ª). Desde abajo
no sirve, porque el firmware UEFI agrega entradas propias al final («UEFI Misc Device», etc.).
"""
import os
import socket
import subprocess
import sys
import time

modo, serie_p, mon_p, capturas = sys.argv[1:5]
capturas = os.path.abspath(capturas)


def conectar(p):
    for _ in range(60):
        try:
            c = socket.socket(socket.AF_UNIX); c.connect(p); c.settimeout(0.3); return c
        except OSError:
            time.sleep(0.5)
    sys.exit("sin conexión con " + p)


serie, mon = conectar(serie_p), conectar(mon_p)
buf = b""


def m(cmd):
    mon.sendall((cmd + "\n").encode()); time.sleep(0.05)
    try:
        mon.recv(65536)
    except socket.timeout:
        pass


def leer(seg):
    global buf
    fin = time.time() + seg
    while time.time() < fin:
        try:
            d = serie.recv(65536)
            if d:
                buf += d
        except socket.timeout:
            pass
        if b"WINDOWS-SIMULADO-ARRANCO" in buf:
            return True
    return False


def captura(nombre):
    ppm = os.path.join(capturas, nombre + ".ppm")
    m(f"screendump {ppm}"); time.sleep(1.2)
    subprocess.run(["python3", "-c", "import sys; from PIL import Image; Image.open(sys.argv[1]).save(sys.argv[1][:-4] + '.png')", ppm])
    os.path.exists(ppm) and os.remove(ppm)


ordenes = [2, 3, 1]                   # cuántas veces bajar desde la primera entrada
for intento, bajar in enumerate(ordenes, 1):
    buf = b""
    t0 = time.time()
    while time.time() - t0 < 14:       # flecha arriba hasta la primera entrada (también detiene la cuenta regresiva de 5 s)
        m("sendkey up"); time.sleep(0.35)
    for _ in range(bajar):
        m("sendkey down"); time.sleep(0.4)
    captura(f"6-grub-menu-{intento}")
    m("sendkey ret")
    if leer(30):
        captura(f"6-windows-arranco-{intento}")
        print(f"WINDOWS-ARRANCO-OK: GRUB arrancó Windows (entrada n.º {bajar + 1} del menú)")
        sys.exit(0)
    captura(f"6-sin-windows-{intento}")
    print("  consola serie:", buf[-300:].decode("utf-8", "replace").replace("\r", "").strip()[-300:] or "(nada)")
    print(f"  intento {intento}: sin señal de Windows; se reinicia")
    m("system_reset"); time.sleep(1)
print("WINDOWS-ARRANCO-FALLO: no se pudo arrancar Windows desde el menú de GRUB")
sys.exit(1)
