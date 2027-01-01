#!/usr/bin/env python3
"""Baja lo necesario para la opción «Easy Anti-Cheat», sin modificar nada:
  - el kernel de Bazzite y su driver de NVIDIA, de las imágenes públicas de Universal Blue (ghcr.io);
  - shim y GRUB firmados, de Fedora.
Cada cosa va anotada con su huella: si cambia, se detiene. Uso: python3 -I bajar.py <carpeta>
Para pasar a una versión nueva: cambiar las huellas de abajo y volver a correr la prueba (moonos-anticheat.yml).
"""
import hashlib, io, json, os, re, sys, tarfile, urllib.request as u

IMAGENES = [  # etiqueta ogc-45-x86_64 del 29 de diciembre de 2026
    ("ublue-os/akmods", "sha256:3cb939a2ce068db1f11536c1d8d396770e1d87d50d95c6673e9a963ba39956a7",
     r"/kernel-(core|modules)-\d[^/]*\.rpm$|/ublue-os-akmods-addons-[^/]*\.rpm$"),
    ("ublue-os/akmods-nvidia-open", "sha256:aded244f4fe5b132718d85bec91cd22c6b2cdfbdd8e5f0a59d6694b6bb9a2481",
     r"/kmod-nvidia-\d[^/]*\.rpm$"),
]
FEDORA = "https://dl.fedoraproject.org/pub/fedora/linux/"
PAQUETES = [
    ("updates/45/Everything/x86_64/Packages/g/grub2-efi-x64-2.12-84.fc45.x86_64.rpm",
     "d2c96cf86d39ed0c8eb041bea2bd7c0373a1bc420784486120c94127c1c65a87"),
    ("releases/45/Everything/x86_64/os/Packages/s/shim-x64-16.1-7.x86_64.rpm",
     "04b7132d6316bff71427120b6aba85eb4490b2621ccb2f2559bd321ccb25f028"),
]


class Huella(io.RawIOBase):
    """Lee la descarga y va sacando la huella de todo lo que pasa."""
    def __init__(self, f): self.f, self.h = f, hashlib.sha256()
    def readable(self): return True
    def read(self, n=-1):
        d = self.f.read(n); self.h.update(d); return d


def imagen(repo, huella, patron, destino):
    tok = json.load(u.urlopen(f"https://ghcr.io/token?scope=repository:{repo}:pull"))["token"]
    def pedir(p):
        return u.urlopen(u.Request(f"https://ghcr.io/v2/{repo}/{p}", headers={
            "Authorization": "Bearer " + tok, "Accept": "application/vnd.oci.image.manifest.v1+json"}))
    m = pedir("manifests/" + huella).read()
    if "sha256:" + hashlib.sha256(m).hexdigest() != huella: sys.exit(f"{repo}: la lista no coincide con su huella")
    for capa in json.loads(m)["layers"]:
        f = Huella(pedir("blobs/" + capa["digest"])); sacados = []
        with tarfile.open(fileobj=f, mode="r|*") as t:
            for x in t:
                if x.isfile() and re.search(patron, "/" + x.name):
                    s = os.path.join(destino, os.path.basename(x.name)); sacados.append(s)
                    with open(s, "wb") as o: o.write(t.extractfile(x).read())
        while f.read(1 << 20): pass
        if "sha256:" + f.h.hexdigest() != capa["digest"]:
            for s in sacados: os.remove(s)
            sys.exit(f"{repo}: una parte no coincide con su huella")
        for s in sacados: print("✅", os.path.basename(s))


destino = sys.argv[1]; os.makedirs(destino, exist_ok=True)
for i in IMAGENES: imagen(*i, destino)
for ruta, h in PAQUETES:
    d = u.urlopen(FEDORA + ruta).read()
    if hashlib.sha256(d).hexdigest() != h: sys.exit(ruta + ": no coincide con su huella")
    open(os.path.join(destino, os.path.basename(ruta)), "wb").write(d); print("✅", os.path.basename(ruta))
