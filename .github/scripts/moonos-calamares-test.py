#!/usr/bin/env python3
"""Prueba del INSTALADOR GRÁFICO (Calamares) de MoonOS, como lo usa una persona.

La máquina virtual arranca la ISO por su propio menú (syslinux en BIOS, systemd-boot en UEFI). En el
menú se agregan dos opciones al arranque: «moonos.demo=instalador» (Calamares trae «Borrar disco»
elegido, así no hace falta el mouse) y la consola serie, solo para poder vigilar la prueba. Luego:
  1. revisa que la sesión en vivo llegue al escritorio (Plasma y SDDM);
  2. abre el instalador con el teclado (Konsole → moonos-install) y avanza página por página;
  3. espera a que Calamares monte el disco, copie el sistema y lo desmonte;
  4. apaga la máquina.
El arranque desde el disco y la revisión del sistema instalado los hace el flujo de trabajo.

Uso: moonos-calamares-test.py <uefi|bios> <socket-serie> <socket-monitor> <carpeta-capturas> <log>
Termina con código 0 si la instalación terminó.
"""
import os
import re
import socket
import subprocess
import sys
import time

modo, serie_path, monitor_path, capturas, log_path = sys.argv[1:6]
capturas = os.path.abspath(capturas)   # QEMU corre en segundo plano desde «/»: la ruta tiene que ser completa
# «dual»: el disco ya tiene Windows (simulado) y se instala MoonOS «junto a» él (necesita QMP_SOCK para el mouse)
dual = len(sys.argv) > 6 and sys.argv[6] == "dual"
os.makedirs(capturas, exist_ok=True)
log = open(log_path, "ab")
buf = b""


def conectar(path):
    for _ in range(120):
        try:
            c = socket.socket(socket.AF_UNIX)
            c.connect(path)
            c.settimeout(1)
            return c
        except OSError:
            time.sleep(0.5)
    sys.exit(f"No se pudo conectar a {path}")


serie = conectar(serie_path)
mon = conectar(monitor_path)


def monitor(cmd):
    mon.sendall((cmd + "\n").encode())
    time.sleep(0.05)
    try:
        mon.recv(65536)
    except socket.timeout:
        pass


def tecla(k, pausa=0.12):
    monitor(f"sendkey {k}")
    time.sleep(pausa)


def captura(nombre):
    ppm = os.path.join(capturas, nombre + ".ppm")
    monitor(f"screendump {ppm}")
    time.sleep(1.5)
    try:
        subprocess.run(["python3", "-c", "import sys; from PIL import Image; Image.open(sys.argv[1]).save(sys.argv[1][:-4] + '.png')", ppm], check=True)
        os.remove(ppm)
    except Exception as e:  # noqa: BLE001
        print(f"  (no se pudo guardar la captura {nombre}: {e})")


def bombear():
    global buf
    try:
        data = serie.recv(65536)
    except socket.timeout:
        return
    if data:
        buf += data
        log.write(data); log.flush()


def esperar(patrones, timeout):
    global buf
    fin = time.time() + timeout
    while time.time() < fin:
        bombear()
        for p in patrones:
            i = buf.find(p)
            if i >= 0:
                buf = buf[i + len(p):]
                return p
    return None


def enviar(texto):
    serie.sendall(texto.encode())


def qmp_click(x, y, ancho=1920, alto=1080):
    """Clic con el mouse (usb-tablet, coordenadas absolutas) por QMP."""
    import json as _j
    q = socket.socket(socket.AF_UNIX); q.connect(os.environ["QMP_SOCK"]); q.settimeout(3)
    f = q.makefile("rwb")
    f.readline()
    def orden(o):
        f.write((_j.dumps(o) + "\n").encode()); f.flush(); return f.readline()
    orden({"execute": "qmp_capabilities"})
    ax, ay = int(x * 32767 / (ancho - 1)), int(y * 32767 / (alto - 1))
    mov = [{"type": "abs", "data": {"axis": "x", "value": ax}}, {"type": "abs", "data": {"axis": "y", "value": ay}}]
    orden({"execute": "input-send-event", "arguments": {"events": mov}}); time.sleep(0.4)
    for down in (True, False):
        orden({"execute": "input-send-event", "arguments": {"events": [{"type": "btn", "data": {"down": down, "button": "left"}}]}})
        time.sleep(0.15)
    q.close()


def buscar_barra(png):
    """Busca la barra de particiones de Calamares («Actual») y devuelve el centro del tramo más ancho
    (la partición de Windows). Las barras son franjas de color de 12 a 100 px de alto."""
    from PIL import Image
    import colorsys
    im = Image.open(png).convert("RGB"); W, H = im.size; px = im.load()
    tramos = []
    for y in range(0, H, 2):
        x = 0
        while x < W:
            r, g, b = px[x, y]
            h, s_, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if s_ < 0.3 or v < 0.25:
                x += 1; continue
            x0 = x
            while x < W and sum(abs(a - c) for a, c in zip(px[x, y], (r, g, b))) < 40:
                x += 1
            if x - x0 >= 120:
                tramos.append((y, x0, x))
    grupos = []
    for y, x0, x1 in tramos:
        for gr in grupos:
            if abs(gr["x0"] - x0) <= 4 and abs(gr["x1"] - x1) <= 4 and y - gr["y1"] <= 4:
                gr["y1"] = y; break
        else:
            grupos.append({"x0": x0, "x1": x1, "y0": y, "y1": y})
    # solo la mitad de abajo: arriba están las opciones (Reemplazar, Borrar…), que no hay que tocar
    validos = [g for g in grupos if 12 <= g["y1"] - g["y0"] <= 100 and H * 0.5 < g["y0"] < H * 0.85]
    print("  franjas de color encontradas:", [(g["x0"], g["x1"], g["y0"], g["y1"]) for g in validos][:8])
    if not validos:
        return None
    # Calamares dibuja dos barras iguales, una encima de la otra («Actual» y «Después»): se elige
    # la de arriba de ese par. Así no se confunde con otras franjas de color de la pantalla.
    pares = [g for g in validos if g["y1"] - g["y0"] >= 20 and any(
        o is not g and abs(o["x0"] - g["x0"]) <= 4 and abs(o["x1"] - g["x1"]) <= 4 and o["y0"] > g["y1"]
        and abs((o["y1"] - o["y0"]) - (g["y1"] - g["y0"])) <= 4 for o in validos)]
    if pares:
        g = min(pares, key=lambda g: g["y0"])
    else:
        g = max(validos, key=lambda g: (g["x1"] - g["x0"], -g["y0"]))
    return (g["x0"] + g["x1"]) // 2, (g["y0"] + g["y1"]) // 2


def elegir_particion_a_achicar():
    captura("2-calamares-junto-a-windows")
    print("--- Calamares: opciones de instalación y particiones que se pueden achicar:\n" + (comando(
        "grep -aiE 'resiz|alongside|osprober|os-prober|can ?be|shrink|replace|choice|ntfs|findExternal|helper|kauth|polkit|external' /tmp/moonos-install.log | tail -80", 60) or "").strip())
    punto = buscar_barra(os.path.join(capturas, "2-calamares-junto-a-windows.png"))
    if not punto:
        print("RESULTADO: no se encontró la barra de particiones para elegir Windows"); sys.exit(1)
    print(f"  clic en la partición de Windows: {punto}")
    qmp_click(*punto)
    time.sleep(4)
    captura("2-calamares-junto-a-windows-elegida")


# Teclado: en el menú de arranque el teclado es de EE. UU.; en el escritorio, latinoamericano
EEUU = {" ": "spc", "=": "equal", ",": "comma", ".": "dot", "-": "minus", "_": "shift-minus", "/": "slash"}
LATAM = {" ": "spc", "-": "slash", ".": "dot", "\n": "ret"}


def escribir(texto, mapa, pausa=0.09):
    for ch in texto:
        k = mapa.get(ch, ch)
        if ch.isupper():
            k = "shift-" + ch.lower()
        tecla(k, pausa)


# ------------------------------------------------------------------ 1) menú de arranque de la ISO
# en «dual» no va moonos.demo=instalador: ese modo elige «Borrar disco» y aquí hay que conservar Windows
extra = (" " if dual else " moonos.demo=instalador ") + "console=tty0 console=ttyS0,115200"
arranco = False
for intento in range(3):
    print(f"Menú de arranque ({modo}), intento {intento + 1}")
    # esperar a que aparezca el menú (los dos escriben también por la consola serie)
    menu = esperar([b"Automatic boot in", b"Boot in", b"Press [Tab]", b"MoonOS Live"], 90 if modo == "bios" else 12)
    print(f"  menú visto por la serie: {menu}")
    time.sleep(2)
    captura(f"0-menu-arranque-{intento + 1}")
    if modo == "bios":          # syslinux: Tab abre la línea del kernel con el cursor al final
        enviar("\t"); time.sleep(1.0)
    else:                        # systemd-boot: «e» edita la entrada elegida; Fin lleva al final
        tecla("e", 1.0); tecla("end", 0.5)
    # el texto va por la consola serie: no depende de la distribución del teclado ni pierde teclas
    for ch in extra:
        enviar(ch); time.sleep(0.05)
    time.sleep(1.5)
    captura(f"0-menu-editado-{intento + 1}")
    enviar("\r")
    # «archiso» no sirve como señal: ya aparece en el propio menú (syslinux también escribe por la serie)
    if esperar([b"Linux version", b"login:", b"systemd["], 120):
        arranco = True
        break
    print("  la consola serie no muestra el arranque: se reinicia y se prueba de nuevo")
    monitor("system_reset")
if not arranco:
    captura("0-sin-arranque")
    print("RESULTADO: la ISO no arrancó con las opciones agregadas"); sys.exit(1)
print("La ISO arrancó por su menú")

# ------------------------------------------------------------------ 2) sesión en vivo
if not esperar([b"login:"], 420):
    captura("1-vivo-sin-login")
    print("RESULTADO: la sesión en vivo no llegó al login de la consola"); sys.exit(1)
time.sleep(5)
enviar("liveuser\r")
r = esperar([b"$ ", b"Password:", b"Contrase"], 40)
if r in (b"Password:", b"Contrase"):
    enviar("\r"); r = esperar([b"$ "], 40)
if r != b"$ ":
    print("RESULTADO: no se pudo entrar a la consola de la sesión en vivo"); sys.exit(1)
enviar("export TERM=dumb PAGER=cat SYSTEMD_PAGER=cat\r")
time.sleep(1)


def comando(cmd, timeout=60):
    """Corre un comando por la consola serie y devuelve su salida."""
    global buf
    marca = str(int(time.time() * 1000))[-7:]
    buf = b""
    enviar(f"{cmd}; echo __FIN{marca}_$((40+2))__\r")
    fin = time.time() + timeout
    while time.time() < fin:
        bombear()
        j = buf.find(f"__FIN{marca}_42__".encode())
        if j >= 0:
            salida = buf[:j].decode(errors="replace")
            buf = buf[j:]
            # la consola de MoonOS agrega marcas invisibles (OSC 3008 de systemd, colores): se quitan
            salida = re.sub(r"\x1b\][^\x07\x1b]*(\x07|\x1b\\)", "", salida)
            salida = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", salida).replace("\r", "")
            # quitar el eco del propio comando (primera línea)
            return salida.split("\n", 1)[1] if "\n" in salida else ""
    return None


def numero(salida):
    """Lee «N=<número>» de la salida de un comando (None si no está)."""
    m = re.findall(r"N=(\d+)", salida or "")
    return int(m[-1]) if m else None


vivo = None
for _ in range(30):            # hasta ~3 min para que Plasma termine de abrir
    vivo = comando("systemctl is-active sddm; pgrep -x plasmashell >/dev/null && echo PLASMA-SI || echo PLASMA-NO")
    if vivo and "PLASMA-SI" in vivo:
        break
    time.sleep(6)
print("--- Sesión en vivo:\n" + (vivo or "(sin respuesta)").strip())
time.sleep(25)                 # que se abra la Bienvenida
captura("1-vivo-escritorio")
if not vivo or "PLASMA-SI" not in vivo or "active" not in vivo:
    print("RESULTADO: la sesión en vivo no llegó al escritorio"); sys.exit(1)
print("VIVO-OK: la sesión en vivo llegó al escritorio")
print("--- Arranque en vivo:\n" + (comando("cat /proc/cmdline; uname -r; ls /sys/firmware/efi >/dev/null 2>&1 && echo FIRMWARE=UEFI || echo FIRMWARE=BIOS") or "").strip())

# ------------------------------------------------------------------ 3) Calamares con el teclado
if dual:
    print("--- Antes de instalar (lo que ve Calamares):\n" + (comando("sudo lsblk -o NAME,SIZE,FSTYPE,LABEL /dev/vda; sudo os-prober", 120) or "").strip())
    print("--- Herramientas para achicar particiones:\n" + (comando(
        "pacman -Q kpmcore ntfs-3g calamares 2>&1; for c in ntfsresize fatresize sfdisk; do printf '%s: ' $c; command -v $c || echo FALTA; done; "
        "sudo ntfsresize --info --force /dev/vda3 2>&1 | head -8; sudo ntfsresize --info --force /dev/vda2 2>&1 | head -8", 120) or "").strip())
    comando("sudo mkdir -p /etc/calamares && sudo cp -a /usr/share/moonos/calamares/. /etc/calamares/ && "
            "sudo sed -i -E 's/^initialPartitioningChoice:.*/initialPartitioningChoice: alongside/' /etc/calamares/modules/partition.conf")
# Como una persona: clic en «Instalar MoonOS» de la Bienvenida (si no se abre, doble clic en el ícono del escritorio)
def calamares_abierto():
    return (numero(comando("echo N=$(pgrep -xc calamares)")) or 0) > 0


for intento in range(5):                   # la Bienvenida puede tardar en aparecer: se reintenta
    qmp_click(824, 395)                    # botón «Instalar MoonOS»
    for _ in range(15):                    # hasta 60 s: Calamares puede tardar en arrancar
        time.sleep(4)
        if calamares_abierto():
            break
    if calamares_abierto():
        break
    captura(f"1-reintento-instalar-{intento + 1}")
    print(f"  intento {intento + 1}: el instalador todavía no se abrió")
print("Instalador abierto:", calamares_abierto())
time.sleep(20)


def enfocar_calamares():
    """Activa la ventana de Calamares con KWin y hace clic en su barra de título (según dónde esté de verdad):
    un clic en una posición fija podía caer en otra ventana (la Bienvenida) y dejarla encima del instalador."""
    salida = comando(
        "printf '%s\\n' 'for (const w of workspace.windowList()) if (String(w.resourceClass).indexOf(\"calamares\") >= 0) "
        "{ workspace.activeWindow = w; print(\"CALAGEO\", Math.round(w.frameGeometry.x), Math.round(w.frameGeometry.y), "
        "Math.round(w.frameGeometry.width)); }' > /tmp/cal.js; Q=$(command -v qdbus6 || command -v qdbus); "
        "$Q org.kde.KWin /Scripting org.kde.kwin.Scripting.unloadScript calamares >/dev/null 2>&1; "
        "$Q org.kde.KWin /Scripting org.kde.kwin.Scripting.loadScript /tmp/cal.js calamares >/dev/null; "
        "$Q org.kde.KWin /Scripting org.kde.kwin.Scripting.start >/dev/null; sleep 2; "
        "journalctl --user -b --no-pager -o cat | grep -a CALAGEO | tail -1", 60) or ""
    m = re.search(r"CALAGEO (-?\d+) (-?\d+) (\d+)", salida)
    if m:
        x, y, w = (int(v) for v in m.groups())
        print(f"Calamares en x={x} y={y} ancho={w}")
        qmp_click(x + w // 2, y + 12)
    else:
        print("No encontré la ventana de Calamares en KWin; clic en el centro de la pantalla")
        qmp_click(960, 540)


enfocar_calamares()                        # foco del teclado en Calamares
time.sleep(2)
captura("2-calamares-bienvenida")
for nombre in ("ubicacion", "teclado", "particiones"):
    tecla("alt-s", 7.0)
    captura(f"2-calamares-{nombre}")
if dual:
    elegir_particion_a_achicar()
tecla("alt-s", 7.0)                        # particiones → usuarios
captura("2-calamares-usuarios")
escribir("luna moon", LATAM)
time.sleep(1.0)
for _ in range(3):
    tecla("tab", 0.6)
escribir("moonos123", LATAM)
tecla("tab", 0.6)
escribir("moonos123", LATAM)
time.sleep(2.0)
captura("2-calamares-usuarios-listo")
tecla("alt-s", 7.0)                        # usuarios → «Tu estilo»
captura("2-calamares-estilo")
tecla("alt-s", 7.0)                        # «Tu estilo» (sin elegir: queda el de siempre) → resumen
captura("2-calamares-resumen")
tecla("alt-i", 4.0)                        # «Instalar»
tecla("alt-i", 3.0)                        # confirmar «Instalar ahora»
captura("2-calamares-instalando")

# ------------------------------------------------------------------ 4) esperar el fin de la instalación
print("Esperando que Calamares monte el disco de destino…")
empezo = False
for _ in range(40):                        # hasta ~5 min para empezar
    out = numero(comando("echo N=$(findmnt -rn -o TARGET | grep -c calamares-root)"))
    if out not in (None, 0):
        empezo = True
        break
    time.sleep(8)
if not empezo:
    captura("3-no-empezo")
    print((comando("tail -40 /tmp/moonos-install.log", 30) or "").strip())
    # por qué: en qué está el proceso de Calamares y su propio registro
    print("--- Diagnóstico de Calamares:\n" + (comando(
        "ps -eo pid,ppid,stat,wchan:28,etime,cmd | grep -iE 'calam|sudo|polkit|moonos-install' | grep -v grep; "
        "for P in $(pgrep -x calamares); do echo PID=$P; sudo cat /proc/$P/wchan; echo; sudo cat /proc/$P/stack 2>&1 | head -12; "
        "sudo ls -l /proc/$P/task | wc -l; sudo cat /proc/$P/environ | tr '\\0' '\\n' | grep -E 'WAYLAND|DISPLAY|XDG_RUNTIME|DBUS|QT_' ; done; "
        "sudo tail -40 /root/.cache/calamares/session.log ~/.cache/calamares/session.log 2>&1; pacman -Q calamares kpmcore qt6-base kcoreaddons 2>&1; ls -la /tmp/moonos-install.log; "
        "echo '--- espacio:'; df -h / /run/archiso/cowspace /tmp /run/user/1000 2>&1; sudo du -xsh /var/log /var/lib /var/cache /root /home /tmp 2>/dev/null; "
        "echo '--- ventanas (KWin):'; printf '%s\\n' 'for (const w of workspace.windowList()) print(\"VENTANA\", w.caption, \"|\", w.resourceClass, \"| min\", w.minimized, \"| oculta\", w.hidden, \"| geo\", w.frameGeometry.x, w.frameGeometry.y, w.frameGeometry.width, w.frameGeometry.height, \"| op\", w.opacity);' > /tmp/v.js; "
        "Q=$(command -v qdbus6 || command -v qdbus); echo qdbus=$Q; $Q org.kde.KWin /Scripting org.kde.kwin.Scripting.loadScript /tmp/v.js ventanas; $Q org.kde.KWin /Scripting org.kde.kwin.Scripting.start; sleep 2; "
        "journalctl --user -b --no-pager -o cat | grep -a VENTANA | tail -20; sudo journalctl -b --no-pager -o cat | grep -a VENTANA | tail -20; "
        "echo '--- cuándo:'; sudo journalctl -b --no-pager -o short-precise | grep -aiE 'segfault|no space|calamares -D6|plasmashell.*(abort|crash)' | tail -12; "
        "grep -aiE 'qpa|qt\\.|xcb|wayland|display' /tmp/moonos-install.log | head -20; "
        "sudo journalctl -b --no-pager -o cat | grep -iE 'calamares|coredump|segfault|kwin_wayland.*(error|warn)' | tail -20", 90) or "").strip())
    print("RESULTADO: Calamares no empezó a instalar"); sys.exit(1)
print("Calamares está instalando")
t0 = time.time()
termino = False
n = 0
while time.time() - t0 < 3600:
    time.sleep(20)
    n += 1
    if n % 9 == 0:
        captura(f"3-instalando-{n // 9:02d}")
    out = numero(comando("echo N=$(findmnt -rn -o TARGET | grep -c calamares-root)"))
    if out == 0:
        termino = True
        break
time.sleep(8)
captura("4-calamares-final")
cola = comando("grep -aiE 'job|error|fail|warning' /tmp/moonos-install.log | tail -60", 30) or ""
print("--- Registro de Calamares (resumen):\n" + cola.strip())
fallos = comando("grep -aciE 'installation failed|instalación falló|Boost.Python error|ERROR:' /tmp/moonos-install.log", 30) or "?"
print(f"--- Líneas de error en el registro: {fallos.strip()}")
print("--- Disco al terminar:\n" + (comando("sudo lsblk -f /dev/vda", 30) or "").strip())
# qué sistema de archivos eligió Calamares y por qué (con kpmcore 26.12 salió ext4 en vez de btrfs)
print("--- Calamares y los sistemas de archivos:\n" + (comando(
    "pacman -Q calamares kpmcore btrfs-progs 2>&1; command -v mkfs.btrfs btrfs; mkfs.btrfs --version 2>&1 | head -2; "
    "sudo grep -ahiE 'btrfs|ext4|defaultFileSystem|filesystem type|FileSystem::|not supported|unsupported|fsType' "
    "/root/.cache/calamares/session.log ~/.cache/calamares/session.log 2>/dev/null | head -60", 60) or "").strip())
if not termino:
    print("RESULTADO: la instalación no terminó en 60 minutos"); sys.exit(1)
print(f"INSTALACION-OK en {int(time.time() - t0)} s; apagando")
enviar("sudo poweroff\r")
time.sleep(15)
sys.exit(0)
