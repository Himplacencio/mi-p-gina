#!/usr/bin/env python3
"""Mide cuánto tarda cada app en mostrar su ventana en MoonOS (corre DENTRO de MoonOS, en la sesión de Plasma).

KWin avisa por D-Bus cada vez que aparece una ventana. Por cada apertura se anota: segundos hasta la ventana, MB leídos
del disco, y qué parte del tiempo estuvo ocupado el procesador o esperando el disco. Si no es ninguna de las dos cosas,
la app está esperando otra cosa (un servicio que no contesta, por ejemplo).
«frío» = con la memoria de archivos vacía, como la primera vez después de encender. «tibio» = las veces siguientes.

Modos: general (tal cual y quitando cosas de a una) o primerdia (mientras MoonOS actualiza y arma los drivers).
Uso: moonos-medir-apps.py <modo> <salida.json>      (usa sudo sin clave para vaciar la memoria de archivos)
"""
import json, os, shutil, signal, statistics, subprocess, sys, threading, time
from PyQt6.QtCore import QCoreApplication, QObject, pyqtClassInfo, pyqtSlot
from PyQt6.QtDBus import QDBusConnection

MODO, SALIDA = sys.argv[1], sys.argv[2]
APPS = [("Firefox", ["firefox"], "firefox"), ("Cenit", ["cenit"], "cenit"), ("Archivos", ["dolphin", "--new-window"], "dolphin"),
        ("Konsole", ["konsole"], "konsole"), ("Tienda", ["/usr/local/bin/moonos-tienda"], ""),
        ("Spotify", ["flatpak", "run", "com.spotify.Client"], "spotify")]
ventanas, hay = [], threading.Condition()


@pyqtClassInfo("D-Bus Interface", "org.moonos.medir")
class Oido(QObject):
    @pyqtSlot(str, str)
    def ventana(self, clase, titulo):
        with hay:
            ventanas.append((time.monotonic(), clase.lower(), titulo)); hay.notify_all()


def sh(c, espera=60):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=espera)
    return (r.stdout + r.stderr).strip()


def contadores():
    cpu = list(map(int, open("/proc/stat").readline().split()[1:9]))
    leido = sum(int(l.split()[5]) for l in open("/proc/diskstats") if l.split()[2] == "vda") * 512
    io = int(open("/proc/pressure/io").readline().rsplit("=", 1)[1])          # «some»: alguien esperando el disco (µs)
    return sum(cpu), cpu[3] + cpu[4], leido, io, time.monotonic()


def abrir(orden, clase, frio):
    if frio:
        sh("sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches"); time.sleep(1.5)
    with hay:
        ventanas.clear()
    a = contadores()
    p = subprocess.Popen(orden, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    t = None
    with hay:
        while time.monotonic() - a[4] < 60:
            t = next((v[0] for v in ventanas if clase in v[1] and "plasmashell" not in v[1]), None)
            if t:
                break
            hay.wait(0.25)
    b = contadores()
    time.sleep(2.5)
    if "flatpak" in orden[0]:
        sh("flatpak kill " + orden[-1])
    for s in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(p.pid, s)
        except ProcessLookupError:
            break
        time.sleep(1.5)
    p.wait()
    if not t:
        return None
    dt = b[4] - a[4]
    return {"s": round(t - a[4], 2), "MB": round((b[2] - a[2]) / 1e6), "cpu": round(100 * (1 - (b[1] - a[1]) / max(1, b[0] - a[0]))),
            "disco": round((b[3] - a[3]) / 1e4 / dt)}


def ronda(nombre, apps, todo, n=3):
    todo[nombre] = {}
    print(f"\n=== {nombre}\n{'app':<10}{'frío':>8}{'MB':>6}{'CPU %':>7}{'disco %':>9}{'tibio':>9}{'CPU %':>7}", flush=True)
    for app, orden, clase in apps:
        if not shutil.which(orden[0]) or (orden[0] == "flatpak" and "Spotify" not in sh("flatpak list --app")):
            print(f"{app:<10} no está"); continue
        f = [x for x in (abrir(orden, clase, True) for _ in range(n)) if x]
        t = [x for x in (abrir(orden, clase, False) for _ in range(n)) if x]
        todo[nombre][app] = {"frio": f, "tibio": t}
        m = lambda l, k: statistics.median(x[k] for x in l) if l else -1
        print(f"{app:<10}{m(f, 's'):>7.2f}s{m(f, 'MB'):>6.0f}{m(f, 'cpu'):>7.0f}{m(f, 'disco'):>9.0f}{m(t, 's'):>8.2f}s{m(t, 'cpu'):>7.0f}"
              + ("" if len(f) == n and len(t) == n else f"   (ventanas: {len(f)}+{len(t)} de {2 * n})"), flush=True)


def primer_dia(todo):
    """La misma carga que moonos-drivers.service en un PC con NVIDIA recién instalado, sin parar mientras se mide."""
    pq = "linux-zen linux-zen-headers nvidia-open-dkms nvidia-utils lib32-nvidia-utils"
    print(sh(f"sudo -n pacman -Sy --noconfirm --needed {pq} 2>&1 | tail -4", 900), flush=True)
    print(sh("printf '[Slice]\\nCPUWeight=10\\nIOWeight=10\\n' | sudo -n tee /etc/systemd/system/moonosfondo.slice; sudo -n systemctl daemon-reload"))
    como = {"Primer día, como estaba": "", "Primer día, con la preparación en segundo plano": "--slice=moonosfondo.slice -p Nice=15 -p IOSchedulingClass=idle"}
    junto = {k: {} for k in como}
    for vuelta in (1, 2, 3):                      # intercaladas: la carga no es pareja y así les toca parecido a las dos
        for nombre, op in (list(como.items()) if vuelta % 2 else list(como.items())[::-1]):
            sh(f"sudo -n systemd-run --collect --unit=carga {op} bash -c 'while :; do pacman -S --noconfirm linux-zen nvidia-open-dkms; done'")
            time.sleep(12); parte = {}; ronda(f"{nombre} (vuelta {vuelta})", [a for a in APPS if a[0] in ("Firefox", "Archivos", "Spotify")], parte, 3)
            print("carga:", sh("systemctl show carga -p CPUUsageNSec -p Slice | tr '\\n' ' '; cat /proc/loadavg"), flush=True)
            sh("sudo -n systemctl stop carga; sudo -n rm -f /var/lib/pacman/db.lck"); time.sleep(5)
            for app, d in next(iter(parte.values())).items():
                for k in d:
                    junto[nombre].setdefault(app, {}).setdefault(k, []).extend(x["s"] for x in d[k])
    print("\n=== RESUMEN del primer día (mediana de 9)")
    for nombre, d in junto.items():
        for app, x in d.items():
            print(f"{nombre:<50}{app:<10} frío {statistics.median(x['frio']):.2f}s   tibio {statistics.median(x['tibio']):.2f}s", flush=True)
    todo["primer día"] = junto


def medir():
    todo = {}
    try:
        # que la pantalla no se apague a mitad de la medición (apagada, KWin no dibuja y todo sale más rápido)
        print(sh("systemctl --user stop plasma-powerdevil; cat /sys/block/vda/queue/scheduler"))
        efectos = "busctl --user get-property org.kde.KWin /Effects org.kde.kwin.Effects activeEffects"
        kwin = lambda: sh("top -b -n 2 -d 4 -p $(pgrep -x kwin_wayland) | tail -1 | awk '{print $9}'")
        for k in range(8):                        # ¿KWin dibuja sin parar con el PC en reposo? ¿Qué efecto lo hace?
            print(f"reposo {k}: KWin {kwin()} %  {sh(efectos)}", flush=True)
        for que, orden in (("sin Bienvenida", "pkill -f moonos-bienvenida"), ("sin Luna", "pkill -f moonos-luna"),
                           ("sin desenfoque", "busctl --user call org.kde.KWin /Effects org.kde.kwin.Effects unloadEffect s blur"),
                           ("sin plasmashell", "systemctl --user stop plasma-plasmashell")):
            sh(orden); time.sleep(2); print(f"{que}: KWin {kwin()} %", flush=True)
        sh("systemctl --user start plasma-plasmashell; busctl --user call org.kde.KWin /Effects org.kde.kwin.Effects loadEffect s blur"); time.sleep(10)
        print("CPU en reposo (15 s), lo que más usa:")
        print(sh("top -b -n 2 -d 15 -w 160 | awk '/^top/{n++} n==2' | sed -n '3,4p;7,17p'"), flush=True)
        for a, o, c in APPS:                      # la primera vez cada app arma su perfil: no se cuenta
            if shutil.which(o[0]):
                r = abrir(o, c, False); print(f"primera vez {a}: {r}", flush=True)
        print("ventanas vistas:", sorted({v[1] for v in ventanas}))
        ronda("MoonOS tal cual", APPS, todo)
        if MODO == "primerdia":
            primer_dia(todo); raise SystemExit
        print(sh("pkill -f moonos-tiempo; pkill -f barra-de-juego; pkill -f moonos-barra-juego; pkill -f moonos-luna; pkill -f moonos-volver; sleep 2; ps aux --sort=-%mem | head -8 | cut -c1-120"))
        ronda("Sin los programas de MoonOS en segundo plano", APPS[:3], todo)
        print(sh("busctl --user call org.kde.KWin /Effects org.kde.kwin.Effects unloadEffect s blur"))
        ronda("Además sin el desenfoque de las ventanas", APPS[:3], todo)
        # el mismo Firefox sin comprimir en el disco: cuánto cuesta la compresión de btrfs
        d = os.path.expanduser("~/ff"); sh(f"mkdir -p {d}; chattr +m {d}; cp -r --reflink=never /usr/lib/firefox/. {d}/; sync", 180)
        ronda("Firefox sin comprimir en el disco", [("Firefox", [d + "/firefox"], "firefox")], todo)
        # Firefox pelado: perfil nuevo, sin uBlock ni la configuración de Cenit
        sh(f"rm -rf {d}/distribution {d}/browser/extensions/* {d}/cenit.cfg {d}/defaults/pref/cenit.js; mkdir -p /tmp/pf")
        abrir([d + "/firefox", "--profile", "/tmp/pf"], "firefox", False)
        ronda("Firefox pelado (sin uBlock ni Cenit)", [("Firefox", [d + "/firefox", "--profile", "/tmp/pf"], "firefox")], todo)
    except SystemExit:
        pass
    except Exception as e:
        print("FALLA:", repr(e), flush=True); os._exit(1)
    json.dump(todo, open(SALIDA, "w"), ensure_ascii=False, indent=1)
    print("MEDIDAS-LISTAS", flush=True)
    os._exit(0)


app = QCoreApplication([])
bus, oido = QDBusConnection.sessionBus(), Oido()
print("servicio:", bus.registerService("org.moonos.medir"), bus.registerObject("/m", oido, QDBusConnection.RegisterOption.ExportAllSlots))
open("/tmp/medir.js", "w").write('workspace.windowAdded.connect(function (w) { callDBus("org.moonos.medir", "/m", "org.moonos.medir", "ventana", '
                                 'String(w.resourceClass), String(w.caption)); });')
print(sh("busctl --user call org.kde.KWin /Scripting org.kde.kwin.Scripting loadScript ss /tmp/medir.js medir; "
         "busctl --user call org.kde.KWin /Scripting org.kde.kwin.Scripting start"), flush=True)
threading.Thread(target=medir, daemon=True).start()
sys.exit(app.exec())
