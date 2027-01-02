#!/usr/bin/env python3
"""El experimento del video: destruye un MoonOS recién instalado en una máquina virtual (nunca en un PC de verdad) y mira si revive.
destruir.py <carpeta con disco.qcow2, vmlinuz e initrd.img> <iso> <etiqueta de la iso> <fotos>
  Ronda 1: se cae el escritorio.  Ronda 2: sin /usr/lib; se vuelve desde el menú de encendido.  Ronda 3: todo borrado; se rescata desde un USB."""
import json, os, re, socket, subprocess, sys, threading, time
from PIL import Image
c, iso, etiqueta, d = sys.argv[1:5]; os.makedirs(d, exist_ok=True); t00 = time.time()
def dice(*a): print(f"[{time.time() - t00:5.0f}]", *a, flush=True)
class VM:
    def __init__(self, vivo=False):
        for x in ("s", "q"): os.path.exists(f"{c}/{x}") and os.remove(f"{c}/{x}")
        o = ["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "4", "-m", "5120", "-device", "virtio-vga,xres=1600,yres=900", "-display", "none", "-nic", "user,model=virtio-net-pci", "-device", "qemu-xhci", "-device", "usb-tablet", "-device", "usb-kbd", "-drive", f"file={c}/disco.qcow2,if=virtio,format=qcow2",
             "-chardev", f"socket,id=s,path={c}/s,server=on,wait=off", "-serial", "chardev:s", "-qmp", f"unix:{c}/q,server,nowait"]
        if vivo: o += ["-kernel", f"{c}/vmlinuz", "-initrd", f"{c}/initrd.img", "-append", f"archisobasedir=arch archisolabel={etiqueta} cow_spacesize=50% console=tty0 console=ttyS0,115200", "-drive", f"file={iso},media=cdrom,readonly=on"]
        self.p = subprocess.Popen(o); time.sleep(2); self.q = socket.socket(socket.AF_UNIX); self.q.connect(f"{c}/q"); self.f = self.q.makefile("rw"); self.f.readline(); self.l = threading.Lock(); self.orden("qmp_capabilities"); self.s = socket.socket(socket.AF_UNIX); self.s.connect(f"{c}/s"); self.s.settimeout(.3); self.b = b""; self.n = 0; self.log = open(f"{d}/serie.txt", "ab")
    def orden(self, x, **a):
        with self.l:
            self.f.write(json.dumps({"execute": x, "arguments": a}) + "\n"); self.f.flush()
            while True:
                r = json.loads(self.f.readline())
                if "return" in r or "error" in r: return r
    def foto(self, n):
        self.orden("screendump", filename=f"{c}/{n}.ppm"); time.sleep(.25)
        try: Image.open(f"{c}/{n}.ppm").save(f"{d}/{n}.png"); os.remove(f"{c}/{n}.ppm")
        except OSError as e: dice("foto", n, e)
    def tecla(self, *k): self.orden("send-key", keys=[{"type": "qcode", "data": x} for x in k]); time.sleep(.35)
    def lee(self):
        try: x = self.s.recv(65536); self.b += x; self.log.write(x); self.log.flush()
        except socket.timeout: pass
    def espera(self, patron, tope):
        fin = time.time() + tope
        while time.time() < fin:
            m = re.search(patron, self.b)
            if m: self.b = self.b[m.end():]; return m[0].decode(errors="replace")
            self.lee()
    def manda(self, t): self.s.sendall(t.encode())
    def entra(self, u="prueba", k="prueba", tope=300):
        if not self.espera(rb"login:", tope): return False
        for _ in range(6):
            time.sleep(3); self.manda(u + "\r"); r = self.espera(rb"assword:|Contrase|\$ |incorrect", 40)
            if r and ("assword" in r or "Contrase" in r): self.manda(k + "\r"); r = self.espera(rb"\$ |incorrect|login:", 40)
            if r == "$ ":
                self.manda(f"sudo -i\r"); r = self.espera(rb"assword|Contrase|prueba:|# ", 15)
                if r != "# ": self.manda(k + "\r"); self.espera(rb"# ", 15)
                self.manda("export TERM=dumb PAGER=cat SYSTEMD_PAGER=cat LANG=C.UTF-8 PS1='# '; stty -echo cols 300\r"); time.sleep(2); self.lee(); self.b = b""; return True
        return False
    def hace(self, x, tope=60):
        self.n += 1; self.b = b""; self.manda(f"{{ {x} ; }} 2>&1; echo FIN{self.n}=$?=\r"); m = None; fin = time.time() + tope
        while time.time() < fin and not m: self.lee(); m = re.search(rb"FIN%d=(\d+)=" % self.n, self.b)
        x = (self.b[:m.start()] if m else self.b[-1500:]).decode(errors="replace").replace("\r", "")
        return (int(m[1]) if m else None), re.sub(r"\x1b\][^\x1b\x07]*(\x1b\\|\x07)|\x1b\[[0-9;?]*[a-zA-Z]", "", x).strip().removeprefix("# ").strip()
    def reinicia(self): self.orden("system_reset"); self.b = b""
    def apaga(self): self.p.terminate(); self.p.wait(); time.sleep(1)
U = "runuser -u prueba -- env XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus "
VE = "pgrep -x plasmashell >/dev/null && pgrep -x kwin_wayland >/dev/null"
def escritorio(v, tope=150):
    fin = time.time() + tope
    while time.time() < fin:
        if v.hace(VE)[0] == 0: time.sleep(18); return True
        time.sleep(3)
def serie_foto(v, n, cada, cuantas):
    for i in range(cuantas): v.foto(f"{n}-{i:02d}"); time.sleep(cada)

v = VM(); dice("entra:", v.entra(tope=420)); time.sleep(20)
dice(v.hace("mkdir -p /etc/sddm.conf.d; printf '[Autologin]\\nUser=prueba\\nSession=plasma\\n' > /etc/sddm.conf.d/zz.conf; moonos-copias estado; echo 'mis fotos de las vacaciones' > /home/prueba/fotos.txt; sync")[1])
dice("copia:", v.hace("snapper -c root create -c number -p -d 'Antes de destruir'; grub-mkconfig -o /boot/grub/grub.cfg 2>&1 | tail -4; snapper -c root list | tail -6", 240)[1])
menu = v.hace("grep -nE '^(menuentry|submenu)' /boot/grub/grub.cfg | cut -c1-120; echo ===; grep -cE '^ *(menuentry|submenu)' /boot/grub/grub-btrfs.cfg; grep -E '(menuentry|submenu)' /boot/grub/grub-btrfs.cfg | head -8 | cut -c1-150; grep -E 'TIMEOUT' /etc/default/grub")[1]; dice("MENU\n" + menu)
tops = [l for l in menu.split("===")[0].splitlines() if re.match(r"\d+:(menuentry|submenu) ", l)]; assert len(tops) > 2 and any("volver" in l for l in tops), tops; donde = next((i for i, l in enumerate(tops) if "volver" in l), 2); dice("el submenú está en el lugar", donde)
v.hace("sync"); v.reinicia(); dice("entra:", v.entra()); dice("escritorio:", escritorio(v)); v.foto("0-sano")
# ---- ronda 1
dice("RONDA 1"); a = v.hace("pgrep -x plasmashell")[1]; v.hace("pkill -9 plasmashell"); serie_foto(v, "1-barra", .5, 16); dice("plasmashell antes/después:", a, "/", v.hace("pgrep -x plasmashell")[1]); time.sleep(6); v.foto("1-barra-fin")
# ---- ronda 2
dice("RONDA 2"); dice(v.hace("ls /usr/lib | wc -l; du -sh /usr/lib 2>/dev/null")[1]); v.manda("rm -rf /usr/lib; echo BORRADO\r"); t = time.time(); h = threading.Thread(target=serie_foto, args=(v, "2-borrando", 2, 20)); h.start(); dice(v.espera(rb"BORRADO", 90), f"{time.time() - t:.0f} s"); h.join(); v.manda("ls\r"); time.sleep(2); v.lee(); dice("después de borrar, «ls» dice:", v.b[-200:])
v.reinicia(); time.sleep(4); [v.foto(f"2-menu-{i}") or time.sleep(1) for i in range(3)]; dice("enciende normal:", v.espera(rb"login:|[Kk]ernel panic|not syncing|emergency|rescue|rror.{0,80}", 90)); time.sleep(5); v.foto("2-no-enciende")
v.reinicia(); ok = False
for i in range(12): time.sleep(.8); v.tecla("up") if i < 4 else None      # cualquier tecla detiene la cuenta del menú
v.foto("2-grub"); [v.tecla("up") for _ in range(8)]; [v.tecla("down") for _ in range(donde)]; v.foto("2-grub-volver"); v.tecla("ret"); time.sleep(1.5); v.tecla("down"); v.foto("2-grub-copias"); v.tecla("ret"); time.sleep(1.5); v.tecla("down"); v.tecla("down"); v.foto("2-grub-copia"); v.tecla("ret"); time.sleep(3); v.foto("2-grub-elegida")
ok = v.entra(tope=240); dice("RONDA 2: enciende desde la copia:", ok); v.foto("2-desde-copia")
if ok:
    dice(v.hace("cat /proc/cmdline | tr ' ' '\\n' | grep subvol; ls /usr/lib | wc -l")[1]); escritorio(v, 120); v.foto("2-copia-escritorio"); n = v.hace("grep -oE '@snapshots/[0-9]+' /proc/cmdline | grep -oE '[0-9]+' | head -1")[1].strip()
    t = time.time(); dice("restaurar", n, v.hace(f"moonos-copias restaurar {n}", 120), f"{time.time() - t:.1f} s"); v.hace("sync"); v.reinicia(); ok = v.entra(); dice("RONDA 2: enciende normal después de volver:", ok); escritorio(v); v.foto("2-revivio"); dice(v.hace("findmnt -n -o SOURCE /; cat /home/prueba/fotos.txt; systemctl is-system-running; snapper -c root list | tail -5")[1])
# ---- ronda 3
if not ok: dice("sin sistema vivo no hay ronda 3"); v.apaga(); sys.exit(1)
dice("RONDA 3", v.hace("id -u; findmnt -n -o SOURCE / /home; rm -rf / ; echo; ls / | wc -l")); v.foto("3-antes"); v.manda("rm -rf --no-preserve-root / 2>/dev/null; echo TODO-BORRADO\r"); t = time.time(); h = threading.Thread(target=serie_foto, args=(v, "3-borrando", 3, 40)); h.start(); dice(v.espera(rb"TODO-BORRADO", 200), f"{time.time() - t:.0f} s"); h.join(); v.manda("echo *\r"); time.sleep(2); v.lee(); dice("queda:", v.b[-300:])
v.reinicia(); time.sleep(12); v.foto("3-no-enciende"); dice("enciende:", v.espera(rb"login:|rror.{0,80}|grub.{0,40}|rescue", 20)); v.apaga()
v = VM(vivo=True); dice("USB:", v.entra("liveuser", "", 420)); dice(v.hace("mkdir -p /r; mount -o subvolid=5 /dev/vda2 /r; ls /r; echo; ls /r/@ | head; echo; ls /r/@snapshots; echo CASA; ls -la /r/@home /r/@home/prueba 2>&1 | head -12; for s in /r/@snapshots/*/snapshot; do echo $s $(ls $s/usr/lib 2>/dev/null | wc -l) $(ls $s/boot 2>/dev/null | wc -l); done")[1])
r = v.hace("N=$(ls -d /r/@snapshots/*/snapshot | while read s; do [ -s $s/boot/vmlinuz-linux-zen ] && echo $s; done | sort -t/ -k4 -n | tail -1); echo elegida $N; mv /r/@ /r/@muerto && btrfs subvolume snapshot $N /r/@ && ls /r/@/boot && sync && umount /r", 60); dice("RESCATE", r); v.foto("3-usb"); v.apaga()
v = VM(); ok = v.entra(); dice("RONDA 3: revive con el rescate:", ok)
if ok: escritorio(v, 120); dice(v.hace("ls -la /home; ls /home/prueba; cat /home/prueba/fotos.txt; systemctl is-system-running")[1])
time.sleep(10); v.foto("3-final"); v.apaga(); dice("FIN")
