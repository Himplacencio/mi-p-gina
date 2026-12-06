#!/usr/bin/env python3
"""Arma una carpeta con canciones de DEMOSTRACIÓN para grabar la app Música de MoonOS.

Todo es propio (sin derechos de autor): la música es un acorde sintetizado, las portadas son
degradados abstractos y las letras (.lrc, sincronizadas) están escritas para MoonOS.
También deja «preparar.sh», que la grabación corre dentro de la VM, y la ciudad para Clima.

Uso: demo-musica.py <carpeta>      Requiere: ffmpeg y Pillow.
"""
import json
import math
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

CANCIONES = [
    ("Luz de luna", "Nébula", ((40, 20, 110), (120, 90, 255), (255, 140, 220)), [
        "Mira hacia arriba", "la luna nos encontró", "Luz de luna", "Luz de luna",
        "brilla en la pantalla", "Luz de luna", "Luz de luna", "y no se apaga más"]),
    ("Órbita", "Los Satélites", ((10, 30, 70), (40, 140, 255), (150, 230, 255)), [
        "Damos vueltas", "alrededor de ti", "Órbita, órbita", "Órbita, órbita",
        "sin gravedad", "Órbita, órbita", "sin final"]),
    ("Polvo de estrellas", "Aurora", ((60, 10, 60), (230, 80, 160), (255, 200, 120)), [
        "Somos polvo", "polvo de estrellas", "brilla, brilla", "brilla, brilla", "esta noche es nuestra"]),
]


def portada(colores, semilla, ruta):
    random.seed(semilla)
    lado = 800
    img = Image.new("RGB", (lado, lado), colores[0])
    capa = Image.new("RGB", (lado, lado), colores[0])
    d = ImageDraw.Draw(capa)
    for i in range(7):
        c = colores[1 + i % 2]
        x, y, r = random.randint(0, lado), random.randint(0, lado), random.randint(160, 380)
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    capa = capa.filter(ImageFilter.GaussianBlur(90))
    img = Image.blend(img, capa, 0.9)
    d = ImageDraw.Draw(img)            # una luna creciente fina en el centro
    cx, cy, r = lado // 2, lado // 2, 150
    luna = Image.new("L", (lado, lado), 0)
    dl = ImageDraw.Draw(luna)
    dl.ellipse((cx - r, cy - r, cx + r, cy + r), fill=210)
    dl.ellipse((cx - r + 70, cy - r - 30, cx + r + 70, cy + r - 30), fill=0)
    img.paste(Image.new("RGB", (lado, lado), (255, 255, 255)), (0, 0), luna.filter(ImageFilter.GaussianBlur(2)))
    img.save(ruta, quality=92)


for n, (titulo, artista, colores, versos) in enumerate(CANCIONES, 1):
    archivo = titulo.replace("Ó", "O")   # nombres de archivo sin tildes (el disco FAT de QEMU)
    base = os.path.join(OUT, f"{n:02d} - {archivo}")
    tapa = f"/tmp/demo-portada-{n}.jpg"
    portada(colores, n, tapa)
    f = [220.0, 277.2, 329.6] if n % 2 else [196.0, 246.9, 293.7]
    sinte = "+".join(f"0.18*sin(2*PI*{x}*t)*(0.6+0.4*sin(2*PI*0.5*t))" for x in f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc={sinte}:s=44100:d=150",
                    "-i", tapa, "-map", "0:a", "-map", "1:v", "-c:a", "libmp3lame", "-b:a", "96k", "-c:v", "mjpeg",
                    "-disposition:v", "attached_pic", "-id3v2_version", "3",
                    "-metadata", f"title={titulo}", "-metadata", f"artist={artista}", "-metadata", "album=Demo de MoonOS",
                    base + ".mp3"], check=True)
    with open(base + ".lrc", "w", encoding="utf-8") as lrc:
        t = 1.0
        for _ in range(4):
            for v in versos:
                lrc.write(f"[{int(t // 60):02d}:{t % 60:05.2f}]{v}\n")
                t += 2.2

with open(os.path.join(OUT, "clima.json"), "w", encoding="utf-8") as c:
    json.dump({"nombre": "Buenos Aires", "pais": "Argentina", "lat": -34.61, "lon": -58.38}, c, ensure_ascii=False)
with open(os.path.join(OUT, "preparar.sh"), "w") as p:
    p.write("""#!/bin/bash
# Corre dentro de la VM (como liveuser): copia las canciones y deja la ciudad de Clima
M="$(xdg-user-dir MUSIC 2>/dev/null || echo "$HOME/Música")"; mkdir -p "$M" ~/.config/moonos
cp /mnt/*.mp3 /mnt/*.lrc "$M/"
cp /mnt/clima.json ~/.config/moonos/clima.json
""")
with open(os.path.join(OUT, "general.sh"), "w") as p:
    p.write("""#!/bin/bash
# Modo «general»: Luna ya presentada, con el aspecto de Eclipse y sin voz (para grabar)
python3 - <<'PY'
import json, os
f = os.path.expanduser("~/.config/moonos/luna.json"); os.makedirs(os.path.dirname(f), exist_ok=True)
try:
    c = json.load(open(f))
except (OSError, ValueError):
    c = {}
c.update(configurada=True, ia=True, voz="ninguna")
json.dump(c, open(f, "w"))
PY
""")
print("demo lista:", sorted(os.listdir(OUT)))
