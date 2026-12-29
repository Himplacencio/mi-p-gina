#!/usr/bin/env python3
"""Prueba automática de la ISO de MoonOS en QEMU.

Se conecta a la consola serie de la máquina virtual, espera el arranque,
inicia sesión como "liveuser" (sin contraseña en el modo Live) y ejecuta
comprobaciones. Guarda todo lo que sale por la consola en un archivo.

Uso: moonos-vm-test.py <socket-serie> <archivo-log>
"""
import socket
import sys
import time

sock_path, log_path = sys.argv[1], sys.argv[2]
mon_path = sys.argv[3] if len(sys.argv) > 3 else None
log = open(log_path, "wb")
buf = b""


def connect():
    for _ in range(60):
        try:
            s = socket.socket(socket.AF_UNIX)
            s.connect(sock_path)
            s.settimeout(1)
            return s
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
        log.write(data)
        log.flush()


def wait_for(patterns, timeout):
    """Espera a que aparezca alguno de los textos. Devuelve el que apareció."""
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


print("Esperando el arranque (hasta 8 minutos)...")
if not wait_for([b"login:"], 480):
    print("RESULTADO: la VM no llegó a la pantalla de login por consola")
    sys.exit(0)
print("Login por consola disponible")

logged = False
for attempt in range(6):
    time.sleep(5)
    send("liveuser\r")
    r = wait_for([b"$ ", b"Password:", b"Login incorrect", b"login:"], 40)
    if r == b"Password:":
        send("\r")
        r = wait_for([b"$ ", b"Login incorrect", b"login:"], 30)
    if r == b"$ ":
        logged = True
        break
    print(f"Intento de login {attempt + 1} sin éxito ({r}), reintentando...")

if not logged:
    print("RESULTADO: no se pudo iniciar sesión como liveuser")
    sys.exit(0)

print("Sesión iniciada. Esperando 60 s a que el escritorio termine de cargar...")
end = time.time() + 60
while time.time() < end:
    pump()

checks = r"""
export TERM=dumb PAGER=cat SYSTEMD_PAGER=cat
echo ===MOONOS-TEST-START===
echo '--- Sistema'; grep -E '^(NAME|PRETTY_NAME)=' /etc/os-release; uname -r
echo '--- Estado de systemd'; systemctl is-system-running
echo '--- Servicios con error'; systemctl --failed --no-legend --plain || true
echo '--- Sesiones gráficas'; loginctl list-sessions --no-legend; for id in $(loginctl list-sessions --no-legend | awk '{print $1}'); do loginctl show-session "$id" -p Name -p Type -p State; done
echo '--- Procesos del escritorio'; pgrep -a sddm | head -3; pgrep -a kwin_wayland | head -2; pgrep -a plasmashell || echo 'plasmashell NO está corriendo'
echo '--- Tiempo de arranque'; systemd-analyze; systemd-analyze blame --no-pager | head -8; systemd-analyze critical-chain graphical.target --no-pager | head -14
echo '--- Tema de vidrio'; ls /usr/share/plasma/desktoptheme; kreadconfig6 --file plasmarc --group Theme --key name 2>/dev/null; find /home/liveuser/.local/share/plasma/desktoptheme -maxdepth 3 -name 'panel-background*'; ls /usr/share/plasma/desktoptheme/breeze-dark /usr/share/plasma/desktoptheme/default | head -30
echo '--- Diagnóstico pantalla negra'; sudo journalctl -b --no-pager -o short-monotonic | grep -iE 'sddm|kwin|plasma|portal|timed out|timeout|failed|kwallet|polkit' | head -60; systemctl --user --no-pager --failed; systemd-analyze --user blame --no-pager | head -12
echo '--- Bienvenida y fondo animado'; pgrep -af moonos-bienvenida || echo 'bienvenida NO está abierta'; ls /usr/share/plasma/wallpapers/ | grep -i moonos
echo '--- Paneles de Plasma'; export DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus; ls ~/.config/moonos-user-setup-done 2>&1; busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s 'print(JSON.stringify(panels().map(function(p){return {lugar:p.location,alto:p.height,flota:p.floating,widgets:p.widgets().map(function(w){return w.type})}})));print(JSON.stringify(desktops().map(function(d){return d.widgets().map(function(w){return w.type})})))' 2>&1 | head -c 1500; echo
sudo journalctl -b --no-pager -o cat | grep -iE 'moonos-user-setup|evaluateScript|plasmashell.*(error|warn).*(panel|script|qml)' | tail -15
pkill -f moonos-bienvenida; sleep 3
echo '--- Color teñido (Luna)'; kreadconfig6 --file kdeglobals --group Colors:Window --key BackgroundNormal; moonos-luna --color '#ff7ab6' 0.32; sleep 2; kreadconfig6 --file kdeglobals --group General --key ColorScheme; kreadconfig6 --file kdeglobals --group Colors:Window --key BackgroundNormal; kreadconfig6 --file kdeglobals --group General --key AccentColor; kreadconfig6 --file kdeglobals --group General --key TintFactor; QT_QPA_PLATFORM=offscreen plasma-apply-colorscheme MoonOS >/dev/null 2>&1; QT_QPA_PLATFORM=offscreen plasma-apply-colorscheme --accent-color '#a996ff' >/dev/null 2>&1
echo '--- Detalle de paneles'; busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s 'panels().forEach(function(p){var o={lugar:p.location,alto:p.height,hiding:p.hiding,largo:p.lengthMode,alin:p.alignment,flota:p.floating,opac:p.opacity,min:p.minimumLength,max:p.maximumLength,len:p.length,off:p.offset,pantalla:p.screen};p.widgets().forEach(function(w){if(w.type.indexOf("tasks")>0||w.type=="org.moonos.dock"){w.currentConfigGroup=["General"];o.launchers=String(w.readConfig("launchers","?"));o.geom=JSON.stringify(w.geometry);print("DOCK-ANCHO="+Math.round(p.length)+" ")}});print(JSON.stringify(o))})' 2>&1 | head -c 2500; echo
echo '--- Efecto del menú (moonos-menu)'; busctl --user call org.kde.KWin /Effects org.kde.kwin.Effects isEffectLoaded s moonos-menu 2>&1; busctl --user call org.kde.KWin /Effects org.kde.kwin.Effects isEffectSupported s moonos-menu 2>&1; busctl --user call org.kde.KWin /Effects org.kde.kwin.Effects isEffectSupported s fadingpopups 2>&1; ls /usr/share/kwin/effects/ 2>&1; busctl --user get-property org.kde.KWin /Effects org.kde.kwin.Effects loadedEffects 2>&1 | tr ' ' '\n' | grep -iE 'moonos|sliding|fadingpopups|blur' ; journalctl --user -b --no-pager -o cat 2>/dev/null | grep -iE 'moonos-menu|kwin.*(script|qjs|ReferenceError|TypeError)' | tail -10
echo '--- plasmashell en el journal'; journalctl --user -b --no-pager -o cat 2>/dev/null | grep -iE 'plasmashell|panel|tasks|launcher' | grep -viE 'kf.svg|icon' | tail -30
echo '--- Luna'; du -sh /usr/lib/moonos-luna /usr/share/moonos/luna 2>&1; ls /usr/share/moonos/luna/voces /usr/lib/moonos-luna 2>&1 | head; ls -la ~/.config/kglobalshortcutsrc ~/.config/konsolerc /etc/skel/.config; grep -B1 -A2 luna ~/.config/kglobalshortcutsrc; ls -la /usr/lib/moonos-luna/piper | head -8
moonos-luna --probar 'oye luna abre steam'; moonos-luna --probar 'pon el volumen al cincuenta'; moonos-luna --probar 'instala vlc'; moonos-luna --probar 'instala hola'; moonos-luna --probar 'desinstala hola'; moonos-luna --probar 'desinstala firefox'; moonos-luna --probar 'desinstala konsole'
echo '--- Barra de juego y MoonAI'; command -v llama-server gpu-screen-recorder moonos-ia moonos-barra-juego; pgrep -af barra.py || echo 'barra NO está en segundo plano'; moonos-ia estado | head -6; grep -A2 barra ~/.config/kglobalshortcutsrc
echo '--- Estilo macOS'; pacman -Q inter-font kdeplasma-addons; fc-list | grep -ci 'inter'; kreadconfig6 --file kdeglobals --group General --key font; kreadconfig6 --file kwinrc --group Plugins --key magiclampEnabled; kreadconfig6 --file krunnerrc --group General --key FreeFloating
moonos-luna --decir-archivo /tmp/luna.wav 'abre la tienda de apps' && moonos-luna --escuchar-archivo /tmp/luna.wav
echo '--- Sonido de encendido'; echo "puesto: $(moonos-sonido-inicio estado)"; [ -s ~/.cache/moonos/sonido-arranque ] && echo 'se llamó al iniciar sesión' || echo 'NO se llamó al iniciar sesión'; moonos-sonido-inicio probar && echo 'suena bien' || echo 'NO pudo sonar'; command -v moonos-hola && echo 'moonos-hola sigue ahí'
echo '--- Micrófono de Luna (tiene que entregar audio crudo, no un archivo .snd)'; grep -o '"pw-record".*"-"' /usr/local/bin/moonos-luna; timeout 3 pw-record -P '{ stream.capture.sink=true }' --raw --rate 16000 --channels 1 --format s16 - 2>&1 | head -c 4 | od -An -c; pw-record --version | tail -1
echo '--- Instalador (kernel para copytoram)'; ls -l /usr/lib/modules/*/vmlinuz
echo '--- Actualizaciones'; systemctl --user is-enabled moonos-actualizar.timer; systemctl --user list-timers --no-pager | grep -i moonos; command -v checkupdates notify-send
echo '--- Repositorio de MoonOS'; sudo pacman -Sy --noconfirm </dev/null >/dev/null 2>&1; pacman -Si moonos-base </dev/null 2>&1 | grep -E 'Repositorio|Repository|Versión|Version' ; ls /usr/share/moonos/paquete
echo '--- Firewall'; systemctl is-enabled ufw moonos-firewall; sudo ufw status verbose | head -14
echo '--- Pantalla de carga'; cat ~/.config/ksplashrc /etc/xdg/ksplashrc 2>&1; ls /usr/share/plasma/look-and-feel/; journalctl --user -b --no-pager -o cat 2>/dev/null | grep -i ksplash | tail -8
echo '--- fastfetch'; fastfetch --pipe true 2>&1 | head -30
echo '--- Memoria (MiB)'; free -m
echo '--- Kernel y tarjeta gráfica'; lspci -k | grep -A3 -Ei 'vga|3d' | head -8
echo '--- Modo juego'; head -20 /etc/gamemode.ini; ls -l /usr/local/share/applications/steam.desktop && grep '^Exec' /usr/local/share/applications/steam.desktop
echo '--- Instalador'; ls /etc/calamares /etc/calamares/modules | head -40; command -v calamares
echo '--- Paquetes clave'; pacman -Q linux-zen nvidia-open-dkms plasma-workspace steam gamemode calamares zram-generator ark unrar; pacman -Qq | grep -i cachyos || echo 'sin paquetes de CachyOS'; swapon --show; sysctl vm.max_map_count 2>&1
echo '--- Errores del arranque'; sudo journalctl -b -p err --no-pager | tail -40
echo ===MOONOS-TEST-$((1+1))-END===
"""
# Una línea a la vez: se espera a que termine antes de mandar la siguiente (si se mandan todas
# juntas, la consola solo guarda ~4 KB de lo que se escribe por adelantado y el resto se pierde).
# La marca «__L5_LISTA» aparece solo cuando el comando terminó: el eco de lo escrito dice «__L$((5))_LISTA».
for i, line in enumerate(checks.strip().splitlines()):
    send(f"{line}; echo __L$(({i}))_LISTA\r")
    if not wait_for([f"__L{i}_LISTA".encode()], 90):
        print(f"(la comprobación {i} tardó más de 90 s: {line[:60]})")
        completas = False
        break
else:
    completas = True

if completas:
    print("RESULTADO: comprobaciones completadas")
else:
    print("RESULTADO: las comprobaciones no terminaron a tiempo")
def shot(name):
    if not mon_path:
        return
    m = socket.socket(socket.AF_UNIX)
    m.connect(mon_path)
    time.sleep(0.5)
    m.sendall(f"screendump /tmp/vm/{name}.ppm\n".encode())
    time.sleep(2)
    m.close()


def run(cmd, wait=6):
    send(cmd + "\r")
    end = time.time() + wait
    while time.time() < end:
        pump()


end = time.time() + 3
while time.time() < end:
    pump()

# Pantalla de inicio de sesión: se quita el inicio automático del Live y se reinicia SDDM
def monitor(cmd):
    if not mon_path:
        return
    m = socket.socket(socket.AF_UNIX)
    m.connect(mon_path)
    time.sleep(0.5)
    m.sendall((cmd + "\n").encode())
    time.sleep(1)
    m.close()


if mon_path:
    shot("2-escritorio")
    # Barra de juego: Super + G de verdad
    run("busctl --user tree org.kde.kglobalaccel 2>&1 | grep -i barra; pgrep -af barra.py", 4)
    monitor("sendkey meta_l-g")
    time.sleep(6)
    shot("6-barra-de-juego")
    monitor("sendkey esc")
    time.sleep(2)
    # por qué la barra no oscurece el fondo en KDE: sus mensajes de error
    run("journalctl --user -b --no-pager -o cat | grep -iE 'barra|layer.?shell|qt.qpa' | tail -20", 5)
    # Estilo macOS: el buscador al centro con Meta + Espacio (como Spotlight), abrir Dolphin con él
    # (se ve el nombre de la app y su menú en la barra de arriba) y Mission Control (Meta + W)
    monitor("sendkey meta_l-spc")
    time.sleep(4)
    for k in "dolphin":
        monitor(f"sendkey {k}")
    time.sleep(3)
    shot("7-buscador")
    monitor("sendkey ret")
    time.sleep(8)
    shot("8-app-abierta")
    # ventana maximizada (Meta + Re Pág): debe usar toda la pantalla y el dock esconderse
    monitor("sendkey meta_l-pgup")
    time.sleep(4)
    shot("8b-maximizada")
    monitor("sendkey meta_l-w")
    time.sleep(4)
    shot("9-mission-control")
    monitor("sendkey esc")
    time.sleep(2)
    monitor("sendkey ctrl-q")
    time.sleep(2)
    # el Launchpad del dock (Meta + A) y la letra del estilo macOS
    monitor("sendkey meta_l-a")
    time.sleep(5)
    shot("10-launchpad")
    monitor("sendkey esc")
    time.sleep(2)
    run("kreadconfig6 --file kdeglobals --group General --key font; fc-list | grep -c Inter; kreadconfig6 --file kwinrc --group Plugins --key magiclampEnabled", 4)
    # Escribir a Luna con el atajo Super + J de verdad: la cajita arriba a la derecha y el brillo en los bordes;
    # el dock debe seguir a la vista (la ventana del brillo no cuenta como ventana normal)
    run("busctl --user tree org.kde.kglobalaccel 2>&1 | grep -i luna", 4)
    monitor("sendkey meta_l-j")
    time.sleep(1)
    shot("5b-escribir-a-luna-abre")
    time.sleep(3)
    for k in "hola":
        monitor(f"sendkey {k}")
    monitor("sendkey ret")
    time.sleep(4)
    shot("5c-escribir-a-luna")
    run("kreadconfig6 --file kwinrulesrc --group General --key rules; pgrep -af luna-rapida", 4)
    monitor("sendkey esc")
    time.sleep(2)
    # Centro de control (al lado de la hora): se abre el de la barra, con un atajo puesto solo para esta prueba
    run("moonos-brillo; busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s "
        "'panels().forEach(function (p) { p.widgets(\"org.moonos.control\").forEach(function (w) { w.globalShortcut = \"Meta+Ctrl+M\"; print(\"control en la barra\") }) })'", 5)
    monitor("sendkey meta_l-ctrl-m")
    time.sleep(6)
    shot("5d-centro-de-control")
    monitor("sendkey esc")
    time.sleep(2)
    # la isla se esconde y vuelve a su lugar (la casilla de Bienvenida usa este mismo guion)
    for v in ("false", "true"):
        run(f"busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s \"var MOSTRAR = {v}; $(cat /usr/share/moonos/estilos/isla.js)\"", 5)
        shot("5e-sin-isla" if v == "false" else "5f-con-isla")
    # la isla abierta (con el puntero se abre sola; aquí, con un atajo puesto solo para esta prueba)
    run("busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s "
        "'panels().forEach(function (p) { p.widgets(\"org.moonos.isla\").forEach(function (w) { w.globalShortcut = \"Meta+Ctrl+I\"; print(\"isla en la barra\") }) })'; "
        "notify-send -a MoonOS 'Aviso de prueba' 'Se ve en la isla'", 5)
    monitor("sendkey meta_l-ctrl-i")
    time.sleep(4)
    shot("5g-isla-abierta")
    monitor("sendkey meta_l-ctrl-i")
    time.sleep(2)
    shot("5h-isla-cerrada")
    # Meta + P: el menú de pantallas de MoonOS en vez del de KDE (aquí hay un solo monitor y lo dice)
    monitor("sendkey meta_l-p")
    time.sleep(6)
    shot("5i-menu-de-pantallas")
    monitor("sendkey esc")
    run("systemctl --user status plasma-kscreen-osd.service --no-pager | grep -E 'Active|moonos-pantallas|kscreen_osd'; WAYLAND_DISPLAY=wayland-0 moonos-pantallas estado; echo -n menu-de-KDE-en-la-bandeja:; "
        "grep -cE '^extraItems=.*org.kde.kscreen' ~/.config/plasma-org.kde.plasma.desktop-appletsrc", 5)
    # la casilla «Nunca suspender ni bloquear»
    run("moonos-despierto siempre; moonos-despierto; cat ~/.config/powerdevilrc; moonos-despierto normal; moonos-despierto", 5)
    # Estilo fluido (viene puesto en las instalaciones nuevas): efectos, Modo juego, carrusel de fondos y bloqueo
    run("cat ~/.config/moonos-estilo-fluido; busctl --user get-property org.kde.KWin /Effects org.kde.kwin.Effects loadedEffects | tr ' ' '\\n' | grep -E 'moonos|scale|sliding'; "
        "kreadconfig6 --file kscreenlockerrc --group Greeter --key WallpaperPlugin", 4)
    run("systemd-run --user --collect -p KillSignal=SIGINT --unit=moonos-modo-juego gamemoded -r; sleep 2; gamemoded -s; systemctl --user stop moonos-modo-juego; sleep 1; gamemoded -s; tr -d ' \\n' < ~/.config/moonos/fondos.json", 7)
    monitor("sendkey meta_l-f")
    time.sleep(8)
    shot("11-fondos")
    monitor("sendkey right")
    time.sleep(2)
    monitor("sendkey ret")
    time.sleep(5)
    shot("11b-fondo-cambiado")
    run("(timeout 14 systemd-run --user --collect /usr/lib/kscreenlocker_greet --testing >/dev/null 2>&1 &)", 9)
    shot("12-bloqueo")
    run("pkill -f 'kscreenlocker_greet --testing'; journalctl --user -b --no-pager -o cat | grep -iE 'org.moonos.(dia|bloqueo|control|isla)|moonos-(burbuja|menu)|moonos/fondos' | grep -iE 'error|undefined|cannot|unable|fail' | sort | uniq -c | tail -20", 6)
    # las ventanas se cierran para ver el escritorio: el día gigante tiene que leerse entero sobre el fondo
    run("pkill -f firefox; moonos-fondos --poner /usr/share/wallpapers/MoonOS-Dunas/", 7)
    shot("13-dia-gigante")
    # Estilo Noche: barra y dock casi negros, íconos del dock en gris, colores grises y fondo «Cápsulas»
    # (es el estilo de entrada: ya viene puesto; se prueba quitarlo y volver a ponerlo. Con el Estilo fluido no cambia el fondo)
    run("kreadconfig6 --file kdeglobals --group General --key ColorScheme; cat ~/.config/moonos-estilo-noche", 4)
    shot("5e-estilo-noche")
    run("moonos-estilo-noche quitar; kreadconfig6 --file kdeglobals --group General --key ColorScheme", 15)
    time.sleep(6)
    shot("5f-sin-estilo-noche")
    run("moonos-estilo-noche; kreadconfig6 --file kdeglobals --group General --key ColorScheme", 15)
    time.sleep(4)
    run("sudo rm -f /etc/sddm.conf.d/90-live-autologin.conf; sudo systemctl restart sddm", 25)
    shot("4-pantalla-de-inicio")
