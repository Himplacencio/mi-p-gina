#!/usr/bin/env python3
"""Enciende el disco de prueba con cierta memoria, guarda fotos y anota lo que midió.   medir.py <carpeta> <MB> <nombre>"""
import json, os, re, socket, subprocess, sys, time
from PIL import Image, ImageChops
c, mb, nombre = sys.argv[1], sys.argv[2], sys.argv[3]
d = f"{c}/{nombre}-{mb}"; os.makedirs(d, exist_ok=True)
vm = subprocess.Popen(["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-machine", "q35", "-smp", "2", "-m", mb, "-kernel", f"{c}/vmlinuz", "-initrd", f"{c}/initrd.img",
    "-append", "root=/dev/vda rw quiet console=tty0", "-drive", f"file={c}/disco.img,format=raw,if=virtio,snapshot=on", "-device", "virtio-vga,xres=1600,yres=900",
    "-display", "none", "-nic", "user,model=virtio-net-pci", "-device", "qemu-xhci", "-device", "usb-tablet", "-device", "intel-hda", "-audiodev", "none,id=a", "-device", "hda-duplex,audiodev=a",
    "-serial", f"file:{d}/serie.txt", "-qmp", f"unix:{d}/q,server,nowait"])
time.sleep(3); q = socket.socket(socket.AF_UNIX); q.connect(f"{d}/q"); f = q.makefile("rw")
def orden(x, **a):
    f.write(json.dumps({"execute": x, "arguments": a}) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r: return
        if "error" in r: raise SystemExit(f"QEMU: {r}")
f.readline(); orden("qmp_capabilities")
def foto(n):
    orden("screendump", filename=f"{d}/x.ppm"); time.sleep(.5); Image.open(f"{d}/x.ppm").save(f"{d}/{n}.png"); os.remove(f"{d}/x.ppm")
def clic(x, y):
    e = lambda *v: orden("input-send-event", events=list(v))
    e({"type": "abs", "data": {"axis": "x", "value": x * 32767 // 1600}}, {"type": "abs", "data": {"axis": "y", "value": y * 32767 // 900}}); time.sleep(.4)
    for a in (True, False): e({"type": "btn", "data": {"button": "left", "down": a}}); time.sleep(.1)
def tecla(*k): orden("send-key", keys=[{"type": "qcode", "data": x} for x in k])
def cambio(a, b, donde=(10, 380, 490, 840)):      # qué parte del lugar del menú es distinta entre dos fotos
    z = [Image.open(f"{d}/{n}.png").convert("L").crop(donde) for n in (a, b)]; h = ImageChops.difference(*z).histogram(); return sum(h[9:]) / sum(h)
fallas = 0; hechas = set(); ordenes = 0; menu = False; fin = time.time() + 1900; leido = lambda: open(f"{d}/serie.txt", errors="replace").read()
while time.time() < fin and vm.poll() is None:
    t = leido()
    for n in re.findall(r"PLANCK FOTO (\S+)\r?\n", t):
        if n not in hechas: hechas.add(n); time.sleep(.5); foto(n)
    pide = re.findall(r"PLANCK (CLIC|ESCRIBE) ([^\r\n]+)\r?\n", t)
    for que, dato in pide[ordenes:]:
        ordenes += 1; clic(*map(int, dato.split())) if que == "CLIC" else [tecla(l) for l in dato]
    if "PLANCK LISTO reposo" in t and not menu:
        menu = True; clic(20, 880); time.sleep(4); foto("2-menu"); tecla("esc"); time.sleep(1); clic(62, 880); time.sleep(8); foto("2b-archivos"); clic(20, 880); time.sleep(3); foto("2c-menu-encima"); tecla("esc"); time.sleep(1); tecla("alt", "f4")
        # la tecla Windows: sola abre y cierra el menú; con otra letra hace lo suyo y no lo abre
        time.sleep(4); foto("t0"); tecla("meta_l"); time.sleep(3); foto("2d-tecla-windows"); tecla("meta_l"); time.sleep(3); foto("t1"); tecla("meta_l", "e"); time.sleep(8); foto("2e-windows-e"); tecla("alt", "f4"); time.sleep(3); foto("t2")
        for que, n, bien, *donde in (("la tecla Windows abre el menú", "2d-tecla-windows", lambda x: x > .5), ("otra vez, lo cierra", "t1", lambda x: x < .1), ("Windows + E abre Archivos", "2e-windows-e", lambda x: x > .3, (560, 280, 1040, 620)), ("y no deja el menú abierto", "t2", lambda x: x < .1)):
            x = cambio("t0", n, *donde); print(f"{'bien' if bien(x) else 'MAL'}: {que} ({x:.2f})"); fallas += not bien(x)
    if re.search(r"PLANCK FIN\r?\n", t): break
    time.sleep(.5)
else: foto("se-quedo"); print("MAL: no llegó al final")
vm.terminate()
t = open(f"{d}/serie.txt", errors="replace").read()
print(f"== {nombre} con {mb} MB"); print("\n".join(l[7:].strip() for l in t.splitlines() if l.startswith("PLANCK")))
if fallas or "MAL" in t or "PLANCK FIN" not in t: sys.exit(1)
