#!/usr/bin/env python3
"""Prueba automática de la INSTALACIÓN de MoonOS (por la consola serie de QEMU).

  fase «instalar»: entra al modo Live como liveuser, copia moonos-instalar.sh y lo ejecuta
  fase «arrancar»: el PC arranca desde el disco instalado; inicia sesión como «prueba» y revisa

Uso: moonos-instalar-test.py <fase> <socket-serie> <archivo-log> [modo uefi|bios]
Escribe RESULTADO: … y termina con código 0 si todo salió bien.
"""
import base64
import os
import socket
import sys
import time

fase, sock_path, log_path = sys.argv[1], sys.argv[2], sys.argv[3]
modo = sys.argv[4] if len(sys.argv) > 4 else "uefi"
kernel = sys.argv[5] if len(sys.argv) > 5 else "linux-zen"
if kernel not in ("linux-zen", "linux-lts"):
    sys.exit("Kernel de prueba inválido")
log = open(log_path, "ab")
buf = b""


def connect():
    for _ in range(90):
        try:
            c = socket.socket(socket.AF_UNIX)
            c.connect(sock_path)
            c.settimeout(1)
            return c
        except OSError:
            time.sleep(1)
    sys.exit("No se pudo conectar a la consola serie")


s = connect()


def pump():
    global buf
    try:
        data = s.recv(65536)
    except socket.timeout:
        return
    if data:
        buf += data
        log.write(data); log.flush()


def wait_for(patterns, timeout):
    global buf
    end = time.time() + timeout
    while time.time() < end:
        pump()
        for p in patterns:
            i = buf.find(p)
            if i >= 0:
                buf = buf[i + len(p):]
                return p
    return None


def send(text):
    s.sendall(text.encode())


def login(usuario, clave):
    for intento in range(8):
        time.sleep(4)
        send(usuario + "\r")
        r = wait_for([b"$ ", b"Password:", b"Contrase", b"incorrect", b"login:"], 40)
        if r in (b"Password:", b"Contrase"):
            send(clave + "\r")
            r = wait_for([b"$ ", b"incorrect", b"login:"], 40)
        if r == b"$ ":
            return True
        print(f"  intento de login {intento + 1}: {r}")
    return False


def correr(cmd, marca, timeout):
    """Ejecuta un comando y espera la marca de fin (la marca real sale solo al terminar)."""
    send(f"({cmd}) && echo __{marca}_$((40+2))_OK__ || echo __{marca}_$((40+2))_FAIL__\r")
    ok = f"__{marca}_42_OK__".encode()
    fail = f"__{marca}_42_FAIL__".encode()
    return wait_for([ok, fail], timeout) == ok


if fase == "instalar":
    print("Esperando el modo Live…")
    if not wait_for([b"login:"], 480):
        print("RESULTADO: el modo Live no llegó al login"); sys.exit(1)
    if not login("liveuser", ""):
        print("RESULTADO: no se pudo entrar al modo Live"); sys.exit(1)
    send("export TERM=dumb PAGER=cat SYSTEMD_PAGER=cat\r")
    time.sleep(1)
    guion = base64.b64encode(open(os.path.join(os.path.dirname(__file__), "moonos-instalar.sh"), "rb").read()).decode()
    send("base64 -d > /tmp/instalar.sh <<'FIN'\r")
    for i in range(0, len(guion), 76):
        send(guion[i:i + 76] + "\r")
        time.sleep(0.02)
    send("FIN\r")
    time.sleep(2)
    print(f"Instalando MoonOS ({modo})… (puede tardar 20-40 minutos)")
    send(f"sudo bash /tmp/instalar.sh {modo} {kernel} 2>&1 | tee /tmp/instalar.log | grep -E '^(---|INSTALACION|menuentry|\\s+linux|\\s+initrd|aviso|==>)|rror|ERROR'; echo __FIN_$((40+2))__\r")
    r = wait_for([b"INSTALACION-OK", b"INSTALACION-FALLO", b"__FIN_42__"], 3000)
    if r != b"INSTALACION-OK":
        wait_for([b"__FIN_42__"], 30)
        correr("sudo tail -60 /tmp/instalar.log", "COLA", 60)
        print("RESULTADO: la instalación falló"); sys.exit(1)
    wait_for([b"__FIN_42__"], 60)
    print("RESULTADO: instalación terminada; apagando")
    send("sudo poweroff\r")
    time.sleep(20)
    sys.exit(0)

# fase «arrancar»: arranque desde el disco instalado
print("Esperando el arranque del sistema instalado…")
r = wait_for([b"login:", b"you need to load the kernel", b"error: file", b"error: no such", b"error: unknown filesystem",
              b"Kernel panic", b"emergency mode", b"grub rescue", b"Failed to mount"], 420)
if r != b"login:":
    end = time.time() + 20
    while time.time() < end:
        pump()
    print(f"RESULTADO: el sistema instalado NO arrancó ({r.decode(errors='replace') if r else 'sin respuesta'})")
    sys.exit(1)
print("Llegó al login del sistema instalado")
if not login("prueba", "prueba"):
    print("RESULTADO: arrancó, pero no se pudo iniciar sesión"); sys.exit(1)
send("export TERM=dumb PAGER=cat SYSTEMD_PAGER=cat\r")
time.sleep(25)  # que termine de arrancar el escritorio
# Do not accept a serial login alone as a successful installed system.
if not correr("test -b /dev/vda2 && findmnt -n -o SOURCE / | grep -q '^/dev/vda2' && ! grep -q archisobasedir /proc/cmdline && test -s /boot/vmlinuz-linux-zen && test -s /boot/initramfs-linux-zen.img && test -s /boot/initramfs-linux-zen-fallback.img", "ROOT", 90):
    print("RESULTADO: no se verificó el sistema instalado o faltan archivos de arranque"); sys.exit(1)
if not correr(f'test "$(cat /usr/lib/modules/$(uname -r)/pkgbase)" = {kernel} && test -s /boot/vmlinuz-linux-lts && test -s /boot/initramfs-linux-lts.img && test -s /boot/initramfs-linux-lts-fallback.img', "KERNEL", 90):
    print(f"RESULTADO: no arrancó el kernel esperado ({kernel}) o faltan archivos LTS"); sys.exit(1)
print(f"Kernel instalado verificado: {kernel}")
if not correr("systemctl is-active --quiet sddm && pgrep -x sddm >/dev/null", "SDDM", 90):
    print("RESULTADO: el sistema arrancó, pero no se verificó SDDM"); sys.exit(1)
for i, c in enumerate([
    "echo '--- Sistema instalado'; uname -r; cat /etc/os-release | head -3; findmnt / /home /boot/efi",
    "echo '--- Estado'; systemctl is-system-running; systemctl --failed --no-legend --plain",
    "echo '--- Pantalla de inicio'; systemctl is-active sddm; pgrep -a sddm | head -2",
    "echo '--- Paquetes'; pacman -Q linux-zen moonos-base nvidia-open-dkms calamares cups hplip 2>&1; pacman -Qq | grep -ci cachyos; systemctl is-enabled cups.socket avahi-daemon.service; grep ^hosts: /etc/nsswitch.conf",
    "echo '--- Arranque'; ls /boot; sudo efibootmgr 2>/dev/null | head -5",
    "echo '--- Errores'; sudo journalctl -b -p err --no-pager | tail -20",
]):
    correr(c, f"C{i}", 90)
print("RESULTADO: el sistema instalado arranca bien")
sys.exit(0)
