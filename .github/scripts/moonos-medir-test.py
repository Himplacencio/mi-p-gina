#!/usr/bin/env python3
"""Entra por la consola serie al MoonOS recién instalado, deja la sesión de Plasma abierta y corre moonos-medir-apps.py.
Uso: moonos-medir-test.py <socket-serie> <archivo-log> <modo: general | primerdia | reposo | steam>     (el guion y los resultados van por http://10.0.2.2:8000)"""
import re, socket, sys, time
s = socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]); s.settimeout(1); log = open(sys.argv[2], "wb"); buf = b""


def esperar(patron, seg, mostrar=False):
    global buf
    fin = time.time() + seg
    while time.time() < fin:
        m = re.search(patron, buf)
        if m:
            buf = buf[m.end():]; return m
        try:
            d = s.recv(65536)
        except socket.timeout:
            continue
        buf += d; log.write(d); log.flush()
        if mostrar:
            sys.stdout.write(d.decode(errors="replace").replace("\r", "")); sys.stdout.flush()


n = 0
def orden(t, seg=60, mostrar=False):
    """Cada orden lleva su número, para no confundir su final con el de una anterior."""
    global n
    n += 1; s.sendall(f"{t}; echo HECHO$((1000+{n}))\r".encode()); return esperar(b"HECHO%d" % (1000 + n), seg, mostrar)


def entrar():
    for _ in range(8):
        time.sleep(4); s.sendall(b"prueba\r")
        if esperar(rb"Password:|Contrase", 20):
            s.sendall(b"prueba\r")
            if esperar(rb"\$ ", 30):
                return True
    return False


if not esperar(rb"login:", 420) or not entrar():
    sys.exit("no se pudo entrar al sistema instalado")
orden("export TERM=dumb PAGER=cat SYSTEMD_PAGER=cat; stty cols 200")
orden("printf '[Autologin]\\nUser=prueba\\nSession=plasma\\n' | sudo tee /etc/sddm.conf.d/99-prueba.conf; sudo systemctl restart sddm", seg=60)
if not orden("for i in $(seq 120); do [ -e ~/.config/moonos-user-setup-done ] && break; sleep 1; done", 150):
    print("aviso: el escritorio no terminó de configurarse", flush=True)
orden("curl -sf http://10.0.2.2:8000/moonos-medir-apps.py -o /tmp/medir.py; systemd-analyze; systemctl --user show-environment | grep -E 'WAYLAND|DISPLAY'", seg=60, mostrar=True)
if sys.argv[3] in ("general", "primerdia"):
    orden("(flatpak remote-add --user --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo; timeout 400 flatpak install --user -y --noninteractive flathub com.spotify.Client) 2>&1 | tail -3", seg=430, mostrar=True)
time.sleep(20)
r = orden(f"systemd-run --user --collect -q --pipe --wait python3 -u /tmp/medir.py {sys.argv[3]} /tmp/medidas.json && echo TODO-BIEN$((1+1))", 2700, True)
orden("journalctl --user -b --no-pager | grep -iE 'timed out|timeout|failed' | tail -15 | cut -c1-190", 30, True)
sys.exit(0 if r and b"TODO-BIEN2" in open(sys.argv[2], "rb").read() else 1)
