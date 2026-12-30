#!/usr/bin/env python3
"""Enciende el disco de prueba con cierta memoria, guarda fotos y anota lo que midió.   medir.py <carpeta> <MB> <nombre>"""
import json, os, re, socket, subprocess, sys, time
from PIL import Image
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
def espera(texto, tope):
    fin = time.time() + tope
    while time.time() < fin:
        if texto in open(f"{d}/serie.txt", errors="replace").read(): return
        time.sleep(1)
    foto("se-quedo"); vm.kill(); raise SystemExit(f"{nombre} con {mb} MB: no llegó a «{texto}»")
espera("LISTO reposo", 330); foto("1-escritorio"); clic(20, 880); time.sleep(4); foto("2-menu"); tecla("esc"); time.sleep(1); clic(62, 880); time.sleep(8); foto("2b-archivos"); clic(20, 880); time.sleep(3); foto("2c-menu-encima"); tecla("esc"); time.sleep(1); tecla("alt", "f4")
espera("LISTO navegador", 150); foto("3-navegador"); espera("FIN", 40); vm.terminate()
t = open(f"{d}/serie.txt", errors="replace").read()
print(f"== {nombre} con {mb} MB"); print("\n".join(l[7:].strip() for l in t.splitlines() if l.startswith("PLANCK")))
