#!/usr/bin/env python3
"""¿La pantalla se bloquea mientras se usa un mando? Se mide en una máquina virtual, con el bloqueo a 1 minuto.

Uso: moonos-mando-test.py <socket-serie> <archivo-log> <nada|botones|palancas> <libre|usado> <propio|kde>
«propio» enciende además el vigilante de MoonOS (moonos-vigia mando). Última línea: RESULTADO <caso> bloqueada=<sí|no>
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

que, quien, vigilante = sys.argv[3:6]
orden("export TERM=dumb PAGER=cat; stty cols 400", rb"\$ ", 10)
if not orden("for i in $(seq 90); do [ -e ~/.config/moonos-user-setup-done ] && break; sleep 1; done; sleep 10; "
             "ls ~/.config/moonos-user-setup-done && echo LISTO$((1+1))", rb"LISTO2", 130):
    no_medido("el escritorio no terminó de configurarse")
orden("sudo mkdir -p /run/p; sudo mount -o ro /dev/disk/by-label/PRUEBA /run/p; ls /run/p; "
      "busctl --user get-property org.kde.KWin /Plugins org.kde.KWin.Plugins LoadedPlugins; for p in Autolock:true LockOnResume:false Timeout:1 LockGrace:0; do kwriteconfig6 --file kscreenlockerrc --group Daemon --key ${p%:*} ${p#*:}; done; "
      "busctl --user call org.freedesktop.ScreenSaver /ScreenSaver org.kde.screensaver configure; pacman -Q kwin; echo CONF$((1+1))", rb"CONF2", 40)
if vigilante == "propio":
    orden("systemd-run --user -q --unit=prueba-mando /run/p/moonos-vigia mando; sleep 2; systemctl --user is-active prueba-mando; echo VIG$((1+1))", rb"VIG2", 20)
ACTIVA = "busctl --user call org.freedesktop.ScreenSaver /ScreenSaver org.freedesktop.ScreenSaver GetActive"
orden(f"(sudo python3 /run/p/moonos-mando-dentro.py {que} {quien} 130 > /tmp/mando.txt 2>&1 &) ; sleep 5; id -un; "
      "getfacl -c $(awk '/^MANDO/{print $2}' /tmp/mando.txt) 2>/dev/null; echo USO$((1+1))", rb"USO2", 30)
m = orden(f"sleep 115; echo PANTALLA$((0)):$({ACTIVA})", rb"PANTALLA0:b (true|false)", 150)
if not m:
    no_medido("no contestó si la pantalla está bloqueada")
bloqueada = m.group(1) == b"true"
orden("cat /tmp/mando.txt; busctl --user call org.kde.Solid.PowerManagement.PolicyAgent /org/kde/Solid/PowerManagement/PolicyAgent "
      "org.kde.Solid.PowerManagement.PolicyAgent ListInhibitions; journalctl --user -b --no-pager -o cat | grep -iE 'controller|moonos-vigia|prueba-mando' | tail -20; P=$(pgrep -f p/moonos-vigia | head -1); [ -n \"$P\" ] && ps -o rss=,cputimes=,etimes= -p $P; echo DATOS$((1+1))", rb"DATOS2", 30)
vuelve = ""
if vigilante == "propio" and not bloqueada:      # al dejar de jugar, la pantalla tiene que volver a bloquearse sola
    m = orden(f"sleep 165; echo DESPUES$((0)):$({ACTIVA})", rb"DESPUES0:b (true|false)", 200)
    vuelve = " después=" + ("bloqueada" if m and m.group(1) == b"true" else "NO se bloqueó")
print(f"RESULTADO {que}, {quien}, {vigilante}: bloqueada={'sí' if bloqueada else 'no'}{vuelve}")
if vigilante == "propio":
    sys.exit(1 if bloqueada != (que == "nada") or "NO" in vuelve else 0)
