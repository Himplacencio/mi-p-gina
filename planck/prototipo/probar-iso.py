#!/usr/bin/env python3
"""Arranca la ISO sin tocarla, instala PlanckOS con teclado y mouse como una persona, y revisa el sistema instalado.   probar-iso.py <uefi|bios> <iso> <carpeta>
La máquina virtual le pasa a systemd una unidad de más (credenciales por SMBIOS) que deja una consola en el puerto serie: así se puede mirar adentro sin cambiar la ISO."""
import base64, json, os, re, shutil, socket, subprocess, sys, time
from PIL import Image
modo, iso, d = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]); os.makedirs(d, exist_ok=True)
NOMBRE, CLAVE = "luna", "planck123"; mal = []
ojo = """[Unit]
Description=Consola de la prueba
[Service]
Environment=SYSTEMD_PAGER=cat PAGER=cat SYSTEMD_COLORS=0 LANG=C.UTF-8 TERM=dumb
ExecStart=/bin/bash -c 'stty -echo; echo OJO-LISTO; cat | bash'
StandardInput=tty-force
StandardOutput=tty
StandardError=tty
TTYPath=/dev/ttyS0
Restart=always
"""
cred = lambda n, t: f"value=io.systemd.credential.binary:{n}={base64.b64encode(t.encode()).decode()}"
SMBIOS = "type=11," + cred("systemd.extra-unit.planck-ojo.service", ojo) + "," + cred("systemd.unit-dropin.multi-user.target", "[Unit]\nWants=planck-ojo.service\n")

class VM:
    def __init__(self, con_iso):
        self.n = 0; self.buf = b""; s = [f"{d}/q", f"{d}/s"]
        for x in s: os.path.exists(x) and os.remove(x)
        o = ["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "2", "-m", "2048", "-smbios", SMBIOS, "-device", "virtio-vga,xres=1600,yres=900", "-display", "none", "-nic", "user,model=e1000e",
             "-device", "qemu-xhci", "-device", "usb-tablet", "-device", "intel-hda", "-audiodev", "none,id=a", "-device", "hda-duplex,audiodev=a", "-chardev", f"socket,id=s,path={s[1]},server=on,wait=off,logfile={d}/serie-{'usb' if con_iso else 'disco'}.txt",
             "-serial", "chardev:s", "-qmp", f"unix:{s[0]},server,nowait", "-drive", f"file={d}/disco.qcow2,if=none,id=d", "-device", ("nvme,serial=1,drive=d" if modo == "uefi" else "ide-hd,drive=d") + ",bootindex=2"]
        if modo == "uefi":       # con Secure Boot encendido y las llaves de fábrica
            o += ["-machine", "q35,smm=on", "-global", "driver=cfi.pflash01,property=secure,value=on", "-drive", "if=pflash,format=raw,unit=0,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.ms.fd", "-drive", f"if=pflash,format=raw,unit=1,file={d}/vars.fd"]
        else: o += ["-machine", "q35"]
        if con_iso: o += ["-drive", f"file={iso},format=raw,if=none,id=u,readonly=on", "-device", "usb-storage,drive=u,removable=on,bootindex=1"]
        self.p = subprocess.Popen(o); time.sleep(3)
        self.q = socket.socket(socket.AF_UNIX); self.q.connect(s[0]); self.f = self.q.makefile("rw"); self.f.readline(); self.orden("qmp_capabilities")
        self.s = socket.socket(socket.AF_UNIX); self.s.connect(s[1]); self.s.settimeout(.5)
    def orden(self, x, **a):
        self.f.write(json.dumps({"execute": x, "arguments": a}) + "\n"); self.f.flush()
        while True:
            r = json.loads(self.f.readline())
            if "return" in r: return
            if "error" in r: raise SystemExit(f"QEMU: {r}")
    def foto(self, n):
        self.orden("screendump", filename=f"{d}/x.ppm"); time.sleep(.4); i = Image.open(f"{d}/x.ppm"); self.tam = i.size; i.save(f"{d}/{n}.png"); os.remove(f"{d}/x.ppm"); print("foto", n, i.size, flush=True)
    def clic(self, x, y, veces=1):
        e = lambda *v: self.orden("input-send-event", events=list(v))
        e({"type": "abs", "data": {"axis": "x", "value": x * 32767 // 1600}}, {"type": "abs", "data": {"axis": "y", "value": y * 32767 // 900}}); time.sleep(.4)
        for a in (True, False) * veces: e({"type": "btn", "data": {"button": "left", "down": a}}); time.sleep(.08)
    def tecla(self, *k, pausa=.12): self.orden("send-key", keys=[{"type": "qcode", "data": x} for x in k]); time.sleep(pausa)
    def escribe(self, t):
        for l in t: self.tecla("spc" if l == " " else l)
    def espera(self, patron, tope):
        fin = time.time() + tope
        while time.time() < fin:
            m = re.search(patron, self.buf)
            if m: self.buf = self.buf[m.end():]; return m
            try: self.buf += self.s.recv(65536)
            except socket.timeout: pass
    def hace(self, orden, tope=60):
        self.n += 1; self.buf = b""; self.s.sendall(f"{{ {orden} ; }} 2>&1 </dev/null; echo FIN{self.n}=$?=\n".encode()); m = None; fin = time.time() + tope; todo = b""
        while time.time() < fin and not m:
            try: self.buf += self.s.recv(65536)
            except socket.timeout: pass
            m = re.search(rb"FIN%d=(\d+)=" % self.n, self.buf)
        return (int(m[1]), self.buf[:m.start()].decode(errors="replace").replace("\r", "").strip()) if m else (None, self.buf.decode(errors="replace"))
    def hasta(self, orden, tope, cada=3):
        fin = time.time() + tope
        while time.time() < fin:
            if self.hace(orden)[0] == 0: return True
            time.sleep(cada)
        return False
    def apaga(self):
        self.s.sendall(b"systemctl poweroff\n")
        try: self.p.wait(60)
        except subprocess.TimeoutExpired: revisa("se apaga solo", False); self.p.terminate(); self.p.wait()

def revisa(que, bien, dato=""):
    print("PRUEBA", que, "bien" if bien else "MAL", str(dato)[:900].replace("\n", " | "), flush=True); bien or mal.append(que); return bien
def salir():
    print("RESULTADO:", "todo bien" if not mal else "MAL: " + ", ".join(mal), flush=True); sys.exit(1 if mal else 0)

subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", f"{d}/disco.qcow2", "24G"], check=True)
if modo == "uefi": shutil.copy("/usr/share/OVMF/OVMF_VARS_4M.ms.fd", f"{d}/vars.fd")
# ---- 1. desde el USB
v = VM(True); t0 = time.time(); time.sleep(4 if modo == "bios" else 7); v.foto("01-menu-usb"); time.sleep(9); v.foto("02-encendiendo")
if not revisa("el USB arranca", v.espera(rb"OJO-LISTO", 240)): v.foto("mal-no-arranco"); v.p.terminate(); salir()
revisa("escritorio del USB", v.hasta("pgrep -u planck -x xfce4-panel && pgrep -f planck-centro", 90), f"{time.time() - t0:.0f} s"); time.sleep(10); v.foto("03-escritorio-usb")
print(v.hace("free -m; df -h / /run/live/medium; systemctl --failed --no-legend; cat /proc/cmdline")[1])
if modo == "uefi": revisa("Secure Boot encendido", v.hace("od -An -tu1 /sys/firmware/efi/efivars/SecureBoot-*")[1].split()[-1:] == ["1"])
x = "runuser -u planck -- env DISPLAY=:0 XAUTHORITY=/home/planck/.Xauthority XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus LANG=es_CL.UTF-8 "
v.clic(1203, 307); revisa("se abre con el botón de la bienvenida", v.hasta("pgrep -x calamares", 60)); time.sleep(12); v.foto("04-instalador"); print(v.hace("tail -5 /tmp/planck-instalar.log")[1])
v.hace("sed -i '/^geoip/,$d' /etc/calamares/modules/locale.conf; pkill -x calamares; sleep 2"); time.sleep(3); v.clic(62, 235, 2); revisa("se abre con el ícono del escritorio", v.hasta("pgrep -x calamares", 60)) or (v.foto("mal-icono"), v.hace(f"({x} setsid planck-instalar >/dev/null 2>&1 &)"), v.hasta("pgrep -x calamares", 60)); time.sleep(12)
for n in ("05-ubicacion", "06-teclado", "07-disco", "08-persona"): v.tecla("alt", "s", pausa=6); n[:2] == "07" and (v.clic(474, 222), time.sleep(4)); v.foto(n)      # en el disco se elige «Borrar» con el mouse
v.escribe(NOMBRE); [v.tecla("tab", pausa=.4) for _ in range(3)]; v.escribe(CLAVE); v.tecla("tab", pausa=.4); v.escribe(CLAVE); time.sleep(2); v.foto("09-persona-lista")
v.tecla("alt", "s", pausa=6); v.foto("10-resumen"); v.tecla("alt", "i", pausa=4); v.foto("11-confirmar"); v.tecla("alt", "i", pausa=3)
t0 = time.time()
if not revisa("empieza a instalar", v.hasta("findmnt -rn -o TARGET | grep -q calamares-root", 150)): v.foto("mal-no-empezo"); print(v.hace("tail -60 /tmp/planck-instalar.log")[1]); v.apaga(); salir()
time.sleep(40); v.foto("12-instalando")
fin = v.hasta("! findmnt -rn -o TARGET | grep -q calamares-root", 1200, 5); time.sleep(6); v.foto("13-final"); registro = v.hace("cat /root/.cache/calamares/session.log /tmp/planck-instalar.log")[1]; open(f"{d}/calamares.txt", "w").write(registro)
revisa("termina de instalar", fin and "Installation failed" not in registro and "MAL:" not in registro, f"{time.time() - t0:.0f} s"); print(v.hace("lsblk -f; grep -aE 'ERROR|MAL' /tmp/planck-instalar.log | tail -20")[1]); v.apaga()
if "termina de instalar" in mal: salir()
# ---- 2. el sistema instalado
v = VM(False); t0 = time.time(); time.sleep(4 if modo == "bios" else 3); v.foto("20-menu-disco"); time.sleep(7); v.foto("21-encendiendo")
if not revisa("el disco arranca", v.espera(rb"OJO-LISTO", 200)): v.foto("mal-disco"); v.p.terminate(); salir()
v.hasta("pgrep -f lightdm-gtk-greeter", 60); time.sleep(6); v.foto("22-entrada"); v.escribe(CLAVE); v.tecla("ret")
revisa("entra con su clave", v.hasta(f"pgrep -u {NOMBRE} -x xfce4-panel", 60), f"{time.time() - t0:.0f} s"); time.sleep(14); v.foto("23-primer-inicio")
revisa("la bienvenida se abre sola", v.hace("pgrep -f planck-centro")[0] == 0); 
v.clic(427, 277); time.sleep(3); v.clic(593, 299); time.sleep(6); v.foto("23b-pide-la-clave"); v.escribe(CLAVE); v.tecla("ret")      # el botón «Actualizar ahora», como una persona
revisa("el botón de actualizar trabaja", v.hasta("pgrep -u 0 -f /usr/local/bin/planck-actualizar", 15, 1)); v.hasta("! pgrep -f /usr/local/bin/planck-actualizar", 300); time.sleep(8); v.foto("23c-actualizado")
v.hace("pkill -f planck-centro"); time.sleep(75); v.foto("24-escritorio")
u = re.search(r"Mem:\s+(\d+)\s+(\d+)", v.hace("LC_ALL=C free -m")[1]); revisa("memoria en reposo (2 GB)", u and int(u[2]) < 500, u and u[2] + " MB")
r = v.hace("systemctl --failed --no-legend --plain"); revisa("sin servicios caídos", not r[1], r[1])
r = v.hace("dpkg -l calamares live-boot 2>/dev/null | grep ^ii; ls -d /etc/calamares /usr/lib/planck/* /etc/sudoers.d/planck-vivo /usr/local/bin/planck-instalar 2>/dev/null; getent passwd planck"); revisa("no quedó nada del USB", not r[1], r[1])
revisa("puede administrar", v.hace(f"id -nG {NOMBRE} | grep -qw sudo")[0] == 0 and v.hace(f"echo {CLAVE} | runuser -u {NOMBRE} -- sudo -S -k true")[0] == 0); r = v.hace("cat /etc/default/locale /etc/default/keyboard | grep -E '^(LANG|XKBLAYOUT)='"); revisa("en español", "LANG=es_" in r[1] and "latam" in r[1], r[1])
r = v.hace("cat /etc/hostname; cat /etc/fstab; ls /etc/kernel/postinst.d; grep -m3 ^menuentry /boot/grub/grub.cfg; df -h /; systemd-analyze"); print(r[1])
if modo == "uefi": revisa("arranque firmado", v.hace("od -An -tu1 /sys/firmware/efi/efivars/SecureBoot-*")[1].split()[-1:] == ["1"] and v.hace("ls /boot/efi/EFI/debian/shimx64.efi /boot/efi/EFI/BOOT/BOOTX64.EFI && dpkg -s grub-efi-amd64")[0] == 0, v.hace("efibootmgr; find /boot/efi -type f")[1])
r = v.hace("/usr/local/bin/planck-actualizar", 500); revisa("actualizar", r[0] == 0, r[1][-300:]); v.hace("apt-get check && update-grub", 120)
r = v.hace("grep -hoE \"^[[:space:]]*(menuentry|submenu) '[^']*'\" /boot/grub/grub.cfg"); revisa("menú de arranque en español", "Más opciones de PlanckOS" in r[1] and ", con Linux" in r[1] and "Advanced" not in r[1] and "with Linux" not in r[1] and "Settings" not in r[1], r[1])
# el aviso de actualizaciones: revisar de verdad, y después ver el aviso con un número inventado
suya = f"runuser -u {NOMBRE} -- env XDG_RUNTIME_DIR=/run/user/$(id -u {NOMBRE}) systemctl --user "
r = v.hace(f"systemctl is-active planck-revisar.timer; {suya} is-active planck-avisar.timer; {suya} show -P Result planck-avisar.service"); revisa("relojes del aviso", r[1].split() == ["active", "active", "success"], r[1])
r = v.hace("rm -f /var/lib/planck/novedades; systemctl start planck-revisar.service; cat /var/lib/planck/novedades", 120); revisa("revisa si hay actualizaciones", r[1].isdigit(), r[1])
v.hace(f"echo 3 > /var/lib/planck/novedades; rm -f /home/{NOMBRE}/.config/planck/avisado; {suya} start --no-block planck-avisar.service"); time.sleep(12); v.foto("24b-aviso")
revisa("avisa", v.hace("pgrep -x notify-send")[0] == 0); revisa("el aviso se va solo", v.hasta("! pgrep -x notify-send && ! pgrep -f planck-avisar", 60)); v.hace(f"{suya} start planck-avisar.service", 30); revisa("no avisa dos veces el mismo día", v.hace("pgrep -x notify-send")[0] != 0)
v.hace(f"rm -f /home/{NOMBRE}/.config/planck/avisado; {suya} start --no-block planck-avisar.service"); time.sleep(8); v.clic(1490, 105); revisa("el botón del aviso abre las actualizaciones", v.hasta("pgrep -f 'planck-centro actualizar'", 15) and v.hasta("! pgrep -f planck-avisar", 15)); time.sleep(4); v.foto("24c-aviso-abre"); v.hace("pkill -f planck-centro")
# lo propio de PlanckOS llega con el mismo botón: un repositorio de mentira con una versión más nueva, y un ajuste cambiado a mano que se tiene que respetar
r = v.hace("dpkg -s planck-base | grep ^Status; apt-cache policy planck-base | grep -c planck-repo"); revisa("planck-base viene puesto", "install ok installed" in r[1], r[1]); revisa("el repositorio de PlanckOS responde", v.hace("apt-get update 2>&1 | grep -iE '^(E|W|Err)'", 120)[1] == "")
v.hace("""cp /etc/apt/sources.list.d/planck.list /root/planck.list; rm -rf /root/p /srv/repo; mkdir -p /root/p /srv/repo; cd /root/p
for f in $(dpkg -L planck-base); do [ -d $f ] || { mkdir -p .$(dirname $f); cp -a $f .$f; }; done; mkdir -p DEBIAN; cp /var/lib/dpkg/info/planck-base.postinst DEBIAN/postinst; cp /var/lib/dpkg/info/planck-base.conffiles DEBIAN/conffiles
dpkg -s planck-base | sed '/^Status/d;/^Conffiles/,/^Description/{/^Description/!d};s/^Version:.*/Version: 9999.1/' > DEBIAN/control; echo nuevo > usr/share/planck/nuevo.txt; echo '# nuevo' >> etc/sysctl.d/90-planck.conf; echo '# nuevo' >> etc/xdg/picom.conf
dpkg-deb -Zgzip -b . /srv/repo/planck-base_9999.1_all.deb; cd /srv/repo; apt-ftparchive packages . > Packages; apt-ftparchive release . > /root/Release; mv /root/Release .; echo 'deb [trusted=yes] file:/srv/repo ./' > /etc/apt/sources.list.d/planck.list; echo '# mio' >> /etc/sysctl.d/90-planck.conf""", 120)
v.hace("cp /etc/apt/sources.list.d/planck.list /root/b.list; echo 'deb [trusted=yes] file:/srv/no-existe ./' > /etc/apt/sources.list.d/planck.list"); r = v.hace("PLANCK_ESPERA=1 /usr/local/bin/planck-actualizar", 400)
revisa("si el repositorio de PlanckOS no responde, lo de Debian llega igual", r[0] == 0 and "solo lo de Debian" in r[1], r[1][-300:]); v.hace("mv /root/b.list /etc/apt/sources.list.d/planck.list")
r = v.hace("/usr/local/bin/planck-actualizar", 400); x = v.hace("dpkg-query -W -f '${Version}' planck-base; echo; cat /usr/share/planck/nuevo.txt; tail -qn1 /etc/sysctl.d/90-planck.conf /etc/xdg/picom.conf; ls /usr/local/bin/planck-instalar /etc/calamares 2>/dev/null")[1].split("\n")
revisa("una versión nueva de PlanckOS llega al actualizar", r[0] == 0 and x == ["9999.1", "nuevo", "# mio", "# nuevo"], f"{x} {r[1][-300:]}"); v.hace("mv /root/planck.list /etc/apt/sources.list.d/; rm -rf /root/p /srv/repo; cd /", 30)
if modo == "uefi":       # el driver de NVIDIA con una tarjeta de mentira: se arma, se firma y se le da permiso en la pantalla azul. Sin la tarjeta no se puede ver andando
    v.hace("mkdir -p /tmp/pci/a; echo 0x10de > /tmp/pci/a/vendor; echo 0x030000 > /tmp/pci/a/class; echo 0x1f08 > /tmp/pci/a/device"); n = "PLANCK_PCI=/tmp/pci planck-nvidia "
    revisa("NVIDIA: sin tarjeta no se ofrece", v.hace("planck-nvidia estado")[1] == "nada"); revisa("NVIDIA: con tarjeta se ofrece", v.hace(n + "estado")[1] == "se-puede")
    sobra = v.hace("LC_ALL=C apt-get -s autoremove | grep ^Remv")[1]; antes = v.hace("dpkg-query -W -f '${Package}\\n' | sort > /root/antes; df -m --output=used / | tail -1")[1]; t0 = time.time(); r = v.hace(n + "poner", 1500); open(f"{d}/nvidia.txt", "w").write(r[1])
    revisa("NVIDIA: se instala", r[0] == 0, f"{time.time() - t0:.0f} s, {int(v.hace('df -m --output=used / | tail -1')[1]) - int(antes)} MB " + r[1][-400:]); llave = re.search(r"LLAVE (\d{8})", r[1]); revisa("NVIDIA: pide el permiso", llave and v.hace(n + "estado")[1] == "llave", v.hace(n + "estado; mokutil --list-new | grep -E 'Subject|Issuer'")[1])
    print(v.hace("dkms status; modinfo nvidia-current | grep -E '^(filename|version|signer)'")[1])
    if llave:
        v.s.sendall(b"systemctl reboot\n"); time.sleep(5)
        def azul(): v.foto("26-azul"); r, g, b = Image.open(f"{d}/26-azul.png").convert("RGB").getpixel((8, 8)); return b > 90 and r < 60 and g < 60
        tope = time.time() + 90
        while not azul() and time.time() < tope: time.sleep(.5)
        revisa("NVIDIA: sale la pantalla azul", time.time() < tope); v.tecla("down", pausa=2); v.foto("27-azul-menu")      # hay 10 segundos para tocar una tecla
        for i, k in enumerate(("down", "ret", "down", "ret", "down", "ret")): v.tecla(k, pausa=1.5); v.foto(f"27-azul-{i}-{k}")
        v.escribe(llave[1]); v.foto("28-azul-numero"); v.tecla("ret", pausa=2); v.foto("29-azul-reinicia"); v.tecla("ret")
        revisa("NVIDIA: enciende después del permiso", v.espera(rb"OJO-LISTO", 200)); r = v.hace("mokutil --test-key /var/lib/dkms/mok.pub; modprobe nvidia-current; dmesg | grep -iE 'nvidia|NVRM' | tail -5")
        revisa("NVIDIA: el arranque seguro acepta el driver", "already enrolled" in r[1] and "No such device" in r[1] and "rejected" not in r[1], r[1])
        v.hasta("pgrep -f lightdm-gtk-greeter", 60); time.sleep(4); v.foto("30-entrada-con-nvidia")
    r = v.hace("planck-nvidia quitar", 400); resto = v.hace("dpkg-query -W -f '${db:Status-Status} ${Package}\\n' | sed -n 's/^installed //p' | sort | diff /root/antes - ")[1]
    revisa("NVIDIA: se quita y todo queda como antes", r[0] == 0 and not [l for l in resto.split("\n") if l[:1] == ">" and "linux-image" not in l] and not [l for l in resto.split("\n") if l[:1] == "<" and l[2:] not in sobra], resto or "igual"); print("ya sobraba:", sobra)
v.s.sendall(b"systemctl reboot\n"); revisa("arranca después de actualizar", v.espera(rb"OJO-LISTO", 200)); v.hasta("pgrep -f lightdm-gtk-greeter", 60); time.sleep(4); v.foto("25-despues-de-actualizar"); v.apaga(); salir()
