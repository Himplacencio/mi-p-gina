#!/usr/bin/env python3
"""Graba escenas sueltas de MoonOS o PlanckOS en una máquina virtual, a 30 cuadros por segundo.   grabar.py <moonos|planck> <iso> <carpeta> [k/n: solo una parte de las escenas]
La ventana de QEMU se abre en una pantalla virtual y ffmpeg la graba. Cada escena queda en <nombre>.mp4 y <nombre>.json (por dónde pasó el mouse, que se dibuja al montar).
«vel»: la escena se graba más lenta (animaciones y mouse) y se acelera al montar, porque la máquina virtual no tiene tarjeta de video. Las órdenes van por una consola de más, sin tocar la ISO."""
import base64, json, os, re, shlex, signal, socket, subprocess, sys, time, traceback
que, iso, d = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]); os.makedirs(d, exist_ok=True)
PK, PN = map(int, (sys.argv[4] if len(sys.argv) > 4 else "0/1").split("/")); W, H = 1920, 1080; D = os.environ["DISPLAY"]; MOON = que == "moonos"; U = "liveuser" if MOON else "planck"
OJO = "[Unit]\nDescription=Consola\n[Service]\nEnvironment=SYSTEMD_PAGER=cat PAGER=cat LANG=C.UTF-8 TERM=dumb\nExecStart=/bin/bash -c 'stty -echo; echo OJO-LISTO; cat | bash'\nStandardInput=tty-force\nStandardOutput=tty\nStandardError=tty\nTTYPath=/dev/ttyS0\nRestart=always\n"
cred = lambda n, t: f"value=io.systemd.credential.binary:{n}={base64.b64encode(t.encode()).decode()}"
SM = "type=11," + cred("systemd.extra-unit.ojo.service", OJO) + "," + cred("systemd.unit-dropin.multi-user.target", "[Unit]\nWants=ojo.service\n") + "," + cred("systemd.unit-dropin.graphical.target", "[Unit]\nWants=ojo.service\n")
o = ["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "4", "-m", "5120" if MOON else "2048", "-machine", "q35", "-smbios", SM, "-device", f"virtio-vga,xres={W},yres={H}", "-display", "gtk,zoom-to-fit=off,show-menubar=off,show-tabs=off",
     "-nic", "user,model=virtio-net-pci", "-device", "qemu-xhci", "-device", "usb-tablet", "-device", "usb-kbd", "-device", "intel-hda", "-audiodev", "none,id=a", "-device", "hda-duplex,audiodev=a",
     "-chardev", f"socket,id=s,path={d}/s,server=on,wait=off,logfile={d}/serie.txt", "-serial", "chardev:s", "-qmp", f"unix:{d}/q,server,nowait", *(["-drive", f"file={iso},format=raw,if=none,id=u,media=cdrom,readonly=on", "-device", "ide-cd,drive=u,bootindex=0"] if MOON else ["-drive", f"file={iso},format=raw,if=none,id=u,readonly=on", "-device", "usb-storage,drive=u,removable=on,bootindex=1"])]   # como disco: desde un USB, MoonOS se copia entero a la memoria y la barra mostraría de más
if MOON: o += ["-drive", "file=fat:/tmp/demo,format=raw,if=virtio,readonly=on"]
vm = subprocess.Popen(o)
for _ in range(120):      # la primera vez la ventana tarda en abrirse
    if os.path.exists(f"{d}/q") and os.path.exists(f"{d}/s"): break
    time.sleep(.5)
time.sleep(.5)
q = socket.socket(socket.AF_UNIX); q.connect(f"{d}/q"); f = q.makefile("rw"); f.readline()
ser = socket.socket(socket.AF_UNIX); ser.connect(f"{d}/s"); ser.settimeout(.3); buf = b""; N = 0
def orden(x, **a):
    f.write(json.dumps({"execute": x, "arguments": a}) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r: return
        if "error" in r: print("QEMU", r, flush=True); return
orden("qmp_capabilities")
rec = None; t0 = 0; log = []; vel = 1; px, py = 1900, 560
def pon(x, y):
    global px, py
    px, py = x, y; orden("input-send-event", events=[{"type": "abs", "data": {"axis": a, "value": int(v * 32767 / (m - 1))}} for a, v, m in (("x", x, W), ("y", y, H))])
    if rec: log.append([round(time.time() - t0, 3), round(x, 1), round(y, 1), 0])
def mueve(x, y, dur=.8):
    a, b, i, dur = px, py, time.time(), dur * vel
    while (k := (time.time() - i) / dur) < 1: e = k * k * (3 - 2 * k); pon(a + (x - a) * e, b + (y - b) * e); time.sleep(.012)
    pon(x, y)
def clic(x=None, y=None, dur=.7, veces=1):
    if x is not None: mueve(x, y, dur); time.sleep(.15 * vel)
    if rec: log.append([round(time.time() - t0, 3), px, py, 1])
    for a in (True, False) * veces: orden("input-send-event", events=[{"type": "btn", "data": {"button": "left", "down": a}}]); time.sleep(.07)
def rueda(n, cada=.12):
    for _ in range(abs(n)):
        for a in (True, False): orden("input-send-event", events=[{"type": "btn", "data": {"button": "wheel-down" if n > 0 else "wheel-up", "down": a}}])
        time.sleep(cada * vel)
def tecla(*k): orden("send-key", keys=[{"type": "qcode", "data": x} for x in k])
def escribe(t, cada=.11):
    for l in t: tecla({" ": "spc", "\n": "ret", ".": "dot", "-": "slash"}.get(l, l)); time.sleep(cada * vel)
def esp(s): time.sleep(s * vel)
def espera(patron, tope):
    global buf
    fin = time.time() + tope
    while time.time() < fin:
        if re.search(patron, buf): return True
        try: buf += ser.recv(65536)
        except socket.timeout: pass
def hace(x, tope=40):
    global N, buf
    N += 1; buf = b""; ser.sendall(f"{{ {x} ; }} 2>&1 </dev/null; echo FIN{N}=$?=\n".encode()); espera(rb"FIN%d=\d+=" % N, tope); m = re.search(rb"FIN%d=(\d+)=" % N, buf)
    r = buf[:m.start()].decode(errors="replace").replace("\r", "").strip() if m else "SIN RESPUESTA " + buf[-300:].decode(errors="replace"); return (int(m[1]) if m else None), r
def app(x, tope=20):      # como la persona, dentro de su sesión
    if MOON: return hace(f"runuser -u {U} -- env HOME=/home/{U} XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus systemd-run --user --collect -q bash -c {shlex.quote(x)}", tope)
    return hace(f"(runuser -u {U} -- env HOME=/home/{U} DISPLAY=:0 XAUTHORITY=/home/{U}/.Xauthority XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus LANG=es_CL.UTF-8 XDG_CURRENT_DESKTOP=XFCE setsid bash -c {shlex.quote(x)} >/dev/null 2>&1 &)", tope)
def sesion(x, tope=30):   # igual, pero espera la respuesta
    return hace(f"runuser -u {U} -- env HOME=/home/{U} XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus WAYLAND_DISPLAY=wayland-0 DISPLAY=:0 bash -c {shlex.quote(x)}", tope)
def graba(n, v=1):
    global rec, t0, log, vel
    vel = v; log = []; animaciones(v)
    rec = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "x11grab", "-draw_mouse", "0", "-framerate", "30", "-video_size", f"{W}x{H}", "-i", f"{D}+0,0", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-pix_fmt", "yuv420p", f"{d}/{n}.mp4"], stdin=subprocess.PIPE)
    time.sleep(.6); t0 = time.time() - .35; rec.n = n; pon(px, py); print("escena", n, flush=True)
def corta():
    global rec, vel
    p, rec, = rec, None; p.stdin.write(b"q"); p.stdin.flush(); p.wait(20); json.dump({"vel": vel, "mouse": log}, open(f"{d}/{p.n}.json", "w")); vel = 1
_v = [1]
def tamano():      # QEMU le dice al sistema el tamaño de su ventana, que al principio es otro: se pone a mano y se comprueba
    for _ in range(12):
        subprocess.run("for w in $(xdotool search --class qemu); do xdotool windowmove $w 0 0 windowsize $w 1920 1080; done", shell=True); time.sleep(5)
        print((sesion("kscreen-doctor output.1.mode.1920x1080@60; kscreen-doctor -o | head -8") if MOON else sesion("export XAUTHORITY=/home/planck/.Xauthority; xrandr --output $(xrandr | awk '/ connected/{print $1; exit}') --mode 1920x1080; xrandr | head -3"))[1][:300], flush=True); time.sleep(5)
        orden("screendump", filename=f"{d}/x.ppm"); time.sleep(.6); s = open(f"{d}/x.ppm", "rb").read(20).split()[1:3]; print("pantalla", s, flush=True); os.remove(f"{d}/x.ppm")
        if s == [b"1920", b"1080"]: return
        time.sleep(4)
    vm.terminate(); sys.exit("la pantalla no quedó en 1920x1080")
def animaciones(v):
    if MOON and v != _v[0]:
        _v[0] = v; sesion(f"kwriteconfig6 --notify --file kdeglobals --group KDE --key AnimationDurationFactor {v}; busctl --user call org.kde.KWin /KWin org.kde.KWin reconfigure"); time.sleep(1.5)
def escena(fn):
    try: fn()
    except Exception: traceback.print_exc()
    finally:
        if rec: corta()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-1", "-i", f"{d}/{fn.__name__}.mp4", "-frames:v", "1", f"{d}/{fn.__name__}-fin.jpg"])

if MOON:
    def cierra(): sesion("pkill -f [m]oonos-bienvenida; pkill -f [m]oonos-tienda; pkill -f [m]oonos-volver; pkill -f [m]oonos-actualizar; pkill dolphin; pkill -f [m]oonos-acerca; pkill -9 konsole; pkill -f [m]oonos-musica; true"); time.sleep(1.5); pon(1900, 560)
    def arranque():
        graba("arranque"); fin = time.time() + 150
        while time.time() < fin and not espera(rb"OJO-LISTO", 2): pass
        while time.time() < fin and hace("pgrep -u liveuser -x plasmashell")[0] != 0: time.sleep(2)
        time.sleep(22)
    escena(arranque); tamano(); print(hace("mount -o ro /dev/vda1 /mnt; ls /mnt; cat /etc/os-release | head -3; free -m")[1]); time.sleep(25); sesion("bash /mnt/preparar.sh; bash /mnt/general.sh; python3 - <<'P'\nimport json,os\nf=os.path.expanduser('~/.config/moonos/luna.json');c=json.load(open(f));c['ia']=False;json.dump(c,open(f,'w'))\nP"); cierra()
    Y = 1050
    def escritorio(): graba("escritorio"); esp(6)
    def dock():
        graba("dock", 2.5); esp(.5); mueve(660, Y, 1.0); mueve(1240, Y, 2.2); mueve(700, Y, 1.8); mueve(975, Y, 1.0); esp(.6); mueve(1300, 640, .9); esp(.6)
    def isla():
        app("moonos-demo-musica --forzar"); time.sleep(8); print(sesion("busctl --user list --no-legend | grep -i mpris")[1]); graba("isla"); esp(1); mueve(960, 16, 1.1); esp(4.5); mueve(1130, 300, .8); esp(1.5); mueve(1500, 700, .9); esp(1.5)
    def fondos():
        graba("fondos", 2.5); esp(.4); tecla("meta_l", "f"); esp(1.6)
        for _ in range(5): tecla("right"); esp(.55)
        for _ in range(2): tecla("left"); esp(.55)
        tecla("ret"); esp(2.5)
    def hazlotuyo():
        sesion("moonos-fondos --poner /usr/share/wallpapers/MoonOS-Dunas"); app("moonos-bienvenida --siempre --pagina 1"); time.sleep(7); graba("hazlotuyo"); esp(1); mueve(960, 560, .8)
        for _ in range(4): rueda(3); esp(.7)
        esp(1); corta(); cierra()
    def noche():
        graba("noche"); esp(1); sesion("moonos-estilo-noche quitar"); esp(4); sesion("moonos-estilo-noche"); esp(4)
    def eclipse():
        graba("eclipse"); esp(.6); tecla("meta_l", "j"); esp(2.2); escribe("abre steam", .13); esp(.5); tecla("ret"); esp(9); corta(); steam()
    def steam(): time.sleep(130); graba("steam"); esp(6); corta(); sesion("pkill -9 steam; pkill -9 steamwebhelper; true"); cierra()
    def barra(): graba("barra"); esp(.6); tecla("meta_l", "g"); esp(3); mueve(600, 700, .9); mueve(900, 760, 1); esp(2); tecla("esc"); esp(1.2)
    ATAJO = """busctl --user call org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell evaluateScript s 'panels().forEach(function (p) { p.widgets("org.moonos.control").forEach(function (w) { w.globalShortcut = "Meta+Ctrl+M"; print("control en la barra") }) })'"""
    def control():
        print(sesion(ATAJO)[1]); time.sleep(3)
        tecla("meta_l", "ctrl", "m"); time.sleep(2.5); graba("control"); esp(1); clic(1450, 97, 1.0); esp(3.5); clic(1605, 97, .7); esp(3.5); tecla("esc"); esp(1)
    def volver(): app("MOONOS_DRY=1 moonos-volver"); time.sleep(5); graba("volver"); esp(1); mueve(960, 480, .9); mueve(960, 640, 1.2); esp(4); corta(); cierra()
    def actualizar(): app("MOONOS_DRY=1 moonos-actualizar"); time.sleep(6); graba("actualizar"); esp(6); corta(); cierra()
    def tienda(): app("moonos-tienda"); time.sleep(9); graba("tienda"); esp(1); mueve(960, 600, .8); [(rueda(3), esp(.8)) for _ in range(4)]; esp(1); corta(); cierra()
    def ventanas():
        app("dolphin"); time.sleep(4); app("moonos-acerca"); time.sleep(4); graba("ventanas", 2.5); esp(.6); tecla("meta_l", "w"); esp(2.2); tecla("esc"); esp(1); tecla("meta_l", "pgdn"); esp(1.6); corta(); cierra()
    def launchpad(): graba("launchpad", 2.5); esp(.4); tecla("meta_l", "a"); esp(1.6); mueve(500, 420, .5); mueve(1300, 420, 1.4); esp(.5); tecla("esc"); esp(1)
    def musica(): sesion("pkill -f [m]oonos-musica; true"); app("MOONOS_MUSICA_INICIO=1 moonos-musica"); time.sleep(6); tecla("spc"); time.sleep(1.5); tecla("meta_l", "pgup"); time.sleep(2); graba("musica"); esp(2.5); tecla("l"); esp(7); corta(); sesion("pkill -f [m]oonos-musica; true")
    def terminal():
        app("konsole"); time.sleep(4); tecla("meta_l", "pgup"); time.sleep(1); [(tecla("ctrl", "kp_add"), time.sleep(.3)) for _ in range(3)]; graba("terminal"); esp(.8); escribe("fastfetch\n", .1); esp(4); corta(); cierra()
    def pagina():
        app("moonos-cenit https://moonoslinux.com || cenit https://moonoslinux.com"); time.sleep(40); tecla("meta_l", "pgup"); time.sleep(2); graba("pagina"); esp(2); mueve(960, 600, .6); [(rueda(2, .08), esp(.35)) for _ in range(9)]; esp(1.5); corta(); print(sesion("ls /usr/local/bin | grep -i cenit")[1]); sesion("pkill firefox; pkill cenit; true"); time.sleep(2)
    def bloqueo(): graba("bloqueo"); esp(.5); tecla("meta_l", "l"); esp(6)
    # MoonOS en 2038: el reloj de la máquina virtual se adelanta de verdad y se graba el segundo en que se llena la caja de 32 bits (video/2038)
    RELOJ = """import time, datetime as d
M = "ene feb mar abr may jun jul ago sep oct nov dic".split(); Z = d.timezone(d.timedelta(hours=-3))
def f(n): x = d.datetime(1970, 1, 1, tzinfo=d.timezone.utc) + d.timedelta(seconds=n); x = x.astimezone(Z); return f"{x.day} {M[x.month-1]} {x.year}   {x:%H:%M:%S}"
v = 0
while True:
    n = int(time.time())
    if n != v:
        v = n; c = (n + 2**31) % 2**32 - 2**31; mal = c != n
        print(f"\\033[2J\\033[H\\n\\n   \\033[1;32mMoonOS, 64 bits\\033[0m\\n\\n   {n:>14,}   {f(n)}\\n\\n\\n   \\033[1;{31 if mal else 33}mUna caja de 32 bits\\033[0m\\n\\n   {c:>14,}   {f(c)}\\n\\n   {c & 0xffffffff:032b}", flush=True)
    time.sleep(.02)
"""
    def futuro(n): print(hace(f"systemctl stop systemd-timesyncd chronyd ntpd 2>/dev/null; timedatectl set-ntp false; timedatectl set-timezone America/Santiago; date -s @{n}; hwclock -w; date")[1], flush=True)
    def f2038():
        hace(f"cat > /tmp/reloj.py <<'P'\n{RELOJ}P\nchmod 644 /tmp/reloj.py"); futuro(2147483600); app("konsole -e python3 /tmp/reloj.py"); time.sleep(4); tecla("meta_l", "pgup"); time.sleep(1); [(tecla("ctrl", "kp_add"), time.sleep(.4)) for _ in range(9)]; hace("date -s @2147483624"); graba("f2038"); esp(50); corta()
        print("DESPUES", hace("date; date +%s; uname -m; pgrep -c -x plasmashell; pgrep -c -x kwin_wayland; systemctl --failed --no-legend --plain; coredumpctl list --no-pager 2>&1 | tail -5; journalctl -p 3 --since '2038-01-19 00:14:05' --no-pager | tail -25")[1], flush=True); cierra()
    def d2038():
        graba("d2038"); esp(1); mueve(1840, 14, 1); clic(); esp(4); tecla("esc"); esp(1); app("dolphin"); esp(4); app("moonos-tiempo"); esp(4); corta(); print("DESPUES2", hace("touch /tmp/hola; ls -l --full-time /tmp/hola; pgrep -c -x plasmashell; pgrep -a dolphin | head -2; coredumpctl list --no-pager 2>&1 | tail -3")[1], flush=True); cierra()
    def w2038():
        print("WEB", hace("curl -sS -m 20 -o /dev/null -w '%{http_code}\\n' https://moonoslinux.com; curl -sS -m 20 -o /dev/null -w '%{http_code}\\n' https://www.wikipedia.org; openssl s_client -connect moonoslinux.com:443 -servername moonoslinux.com </dev/null 2>/dev/null | openssl x509 -noout -dates; pacman -Sy 2>&1 | tail -4", 90)[1], flush=True)
        app("moonos-cenit https://www.wikipedia.org || cenit https://www.wikipedia.org"); time.sleep(40); tecla("meta_l", "pgup"); time.sleep(2); graba("w2038"); esp(7); corta(); cierra()
    for x in [globals()[n] for n in os.environ.get("ESCENAS", "escritorio,dock,isla,fondos,hazlotuyo,launchpad,barra,control,volver,ventanas,musica,pagina,eclipse").split(",")][PK::PN]: escena(x)      # ESCENAS=isla,control graba solo esas
else:
    def cierra(): hace("pkill -f [p]lanck-centro; pkill thunar; pkill Thunar; pkill firefox; pkill mousepad; pkill -f xfce4-terminal; true"); time.sleep(1.5); pon(1900, 560)
    def p_arranque():
        graba("p_arranque"); fin = time.time() + 150
        while time.time() < fin and not espera(rb"OJO-LISTO", 2): pass
        while time.time() < fin and hace("pgrep -u planck -x xfce4-panel")[0] != 0: time.sleep(2)
        time.sleep(14)
    escena(p_arranque); tamano(); time.sleep(5); cierra(); print(hace("free -m; ls /usr/local/bin")[1])
    def p_escritorio(): graba("p_escritorio"); esp(6)
    def p_menu(): graba("p_menu"); esp(.6); clic(24, 1055, 1.1); esp(1.6); mueve(140, 640, .7); mueve(140, 900, 1.1); esp(.8); mueve(470, 700, .6); esp(1.4); tecla("esc"); esp(.8)
    def p_centro():
        graba("p_centro"); esp(.4); app("planck-centro"); esp(4); corta()
    def p_paginas():
        for a in ("tienda", "actualizar", "fondos", "ajustes"):
            cierra(); app(f"planck-centro {a}"); time.sleep(5); graba("p_" + a); esp(4.5); corta()
        cierra()
    def p_ventanas():
        graba("p_ventanas"); esp(.4); app("thunar"); esp(3); app("mousepad"); esp(3.5); corta(); cierra()
    def p_firefox():
        app("firefox https://moonoslinux.com"); time.sleep(28); graba("p_firefox"); esp(2); mueve(960, 600, .6); [(rueda(2, .1), esp(.4)) for _ in range(5)]; esp(1); corta(); cierra()
    def p_memoria():
        time.sleep(10); app("xfce4-terminal --maximize --zoom=3"); time.sleep(4); graba("p_memoria"); esp(.8); escribe("free -h\n", .13); esp(4); corta(); cierra()
    for x in (p_escritorio, p_menu, p_centro, p_paginas, p_ventanas, p_firefox, p_memoria): escena(x)
vm.terminate()
