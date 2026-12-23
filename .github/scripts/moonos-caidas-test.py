#!/usr/bin/env python3
"""Cuenta las caídas del escritorio (plasmashell) de MoonOS en una máquina virtual.

Entra por la consola serie, espera a que MoonOS termine de configurar el escritorio y cuenta las caídas;
después abre y cierra ventanas varias veces y vuelve a contar.

Uso: moonos-caidas-test.py <socket-serie> <archivo-log>
Última línea: RESULTADO inicio=N ventanas=N  (sale con 1 si hubo caídas y con 2 si no se pudo medir)
"""
import re
import socket
import sys
import time

s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
s.settimeout(1)
log = open(sys.argv[2], "wb")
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
            d = s.recv(65536)
        except socket.timeout:
            continue
        buf += d
        log.write(d)
        log.flush()
    return None


def orden(texto, patron, segundos):
    global buf
    buf = b""
    s.sendall((texto + "\r").encode())
    return esperar(patron, segundos)


def no_medido(por):
    print("RESULTADO no se pudo medir:", por)
    sys.exit(2)


if not esperar(rb"login:", 300):
    no_medido("no llegó al inicio de sesión")
for _ in range(6):
    time.sleep(4)
    if orden("liveuser", rb"\$ ", 25):
        break
else:
    no_medido("no se pudo entrar")

CONTAR = "journalctl -b --no-pager -o cat | grep -cE '\\(plasmashell\\) of user .* dumped core'"
orden("export TERM=dumb PAGER=cat; stty cols 400", rb"\$ ", 10)
if not orden("for i in $(seq 90); do [ -e ~/.config/moonos-user-setup-done ] && break; sleep 1; done; sleep 12; "
             "ls ~/.config/moonos-user-setup-done && echo LISTO$((1+1))", rb"LISTO2", 130):
    no_medido("el escritorio no terminó de configurarse")
# (\D al final: la consola llega letra por letra y si no se leía «1» en vez de «12»)
m = orden(f"echo INICIO$((0)):$({CONTAR})", rb"INICIO0:(\d+)\D", 30)
if not m:
    no_medido("sin respuesta")
inicio = int(m.group(1))
if not orden("systemctl --user is-active plasma-plasmashell.service", rb"(?<!in)active\r", 15):
    print("Aviso: plasmashell no está activo al terminar de configurar")

# abrir y cerrar ventanas (de a una y de a dos)
# (konsole se pasa solo a otra unidad de systemd: se cuentan y se cierran sus procesos, no las unidades)
if not orden("V=0; for i in $(seq 12); do for a in a b; do systemd-run --user -q --collect konsole --separate; done; "
             "sleep 2.5; A=$(pgrep -xc konsole); pkill -n -x konsole; sleep 0.4; pkill -x konsole; sleep 1; "
             "[ $A = 2 ] && [ $(pgrep -xc konsole) = 0 ] && V=$((V+1)); done; echo VENTANAS$((1+1))",
             rb"VENTANAS2", 150):
    no_medido("no terminó de abrir y cerrar ventanas")
m = orden("echo ABIERTAS$((0)):$V", rb"ABIERTAS0:(\d+)\D", 15)
abiertas = int(m.group(1)) if m else 0
m = orden(f"sleep 5; echo FINAL$((0)):$({CONTAR})", rb"FINAL0:(\d+)\D", 40)
if not m:
    no_medido("sin respuesta al final")
ventanas = int(m.group(1)) - inicio
orden("journalctl -b --no-pager -o cat | grep -E '^#[0-9]+ .*(taskmanager|plasmashell)|QML.*appnombre|appnombre.*(Error|error)|moonos.dock.*Error' "
      "| head -30; busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s "
      "'panels().forEach(function(p){print(p.location+\" \"+p.lengthMode+\" \"+p.height+\";\")})'; echo DATOS$((1+1))", rb"DATOS2", 30)
print(f"RESULTADO inicio={inicio} ventanas={ventanas} (se abrieron y cerraron {abiertas} de 12 pares)")
sys.exit(1 if inicio + ventanas else 0 if abiertas >= 10 else 2)
