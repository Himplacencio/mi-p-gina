#!/usr/bin/env python3
"""Video «comparación» al ritmo del sonido chariots: Windows / Linux / MoonOS y tomas reales.
Uso: montar-comparacion.py <carpeta-trabajo> <salida.mp4>  (desde la raíz del repositorio)"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
tmp, salida = sys.argv[1], sys.argv[2]
os.makedirs(tmp, exist_ok=True)
REAL = "moonos/marketing/arranque-real/"
VOZ = "moonos/marketing/video/voz-nuevo.mp3"
F = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
def fuente(peso, t): return ImageFont.truetype(F % peso, t)

def tarjeta(nombre, fondo, titulo, sub, mono=None, color_t=(255, 255, 255)):
    im = Image.new("RGB", (W, H), fondo); d = ImageDraw.Draw(im)
    d.text((W / 2, 700), titulo, font=fuente("Black", 150), fill=color_t, anchor="mm")
    if mono:
        caja = (90, 860, W - 90, 1240); d.rounded_rectangle(caja, 28, fill=(15, 15, 18))
        for i, l in enumerate(mono):
            d.text((130, 910 + i * 70), l, font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 40),
                   fill=(255, 110, 110) if "error" in l else (210, 210, 210))
    d.text((W / 2, 1380), sub, font=fuente("SemiBold", 56), fill=(235, 235, 240), anchor="mm")
    im.save(f"{tmp}/{nombre}.png")

tarjeta("win", (0, 84, 166), "Windows", "«No apagues tu PC»",
        ["Actualizando...  27 %", "Reiniciando (2 de 3)", "Esto puede tardar", "un poco más..."])
tarjeta("linux", (30, 30, 30), "Linux", "Primero, la terminal",
        ["$ sudo pacman -S nvidia", "error: conflicto de", "  dependencias", "$ ¿y ahora qué?"])
im = Image.new("RGB", (W, H), (8, 6, 24)); d = ImageDraw.Draw(im)
logo = Image.open("moonos/profile/airootfs/usr/share/pixmaps/moonos.png").convert("RGBA").resize((360, 360))
im.paste(logo, ((W - 360) // 2, 520), logo)
d.text((W / 2, 1020), "MoonOS", font=fuente("Black", 150), fill=(255, 255, 255), anchor="mm")
d.text((W / 2, 1160), "Para jugar. Gratis.", font=fuente("SemiBold", 60), fill=(190, 170, 255), anchor="mm")
im.save(f"{tmp}/moon.png")
im = Image.new("RGB", (W, H), (8, 6, 24)); d = ImageDraw.Draw(im)
im.paste(logo, ((W - 360) // 2, 560), logo)
d.text((W / 2, 1050), "MoonOS", font=fuente("Black", 140), fill=(255, 255, 255), anchor="mm")
d.text((W / 2, 1190), "moonoslinux.com", font=fuente("SemiBold", 62), fill=(190, 170, 255), anchor="mm")
im.save(f"{tmp}/fin.png")

# (archivo, segundo de inicio, centro x 0-1, texto) — una toma por golpe del sonido
TOMAS = [("general-4k", 12.0, .40, "Launchpad"), ("general-4k", 49.0, .50, "Luna te ayuda"),
         ("general-4k", 72.0, .34, "Música con letra"), ("rediseno-4k", 19.0, .45, "Todo a un clic"),
         ("general-4k", 26.5, .55, "Tus archivos"), ("rediseno-4k", 2.5, .30, "Hazlo tuyo"),
         ("general-4k", 105.0, .50, "Bloqueo con estilo"), ("general-4k", 30.0, .50, "Todas tus ventanas")]
CORTES = [5.40, 6.66, 7.49, 8.70, 9.60, 11.06, 12.25, 13.06, 13.80]
partes = [("win", 0, 1.80), ("linux", 1.80, 3.60), ("moon", 3.60, 5.40)]
for i, (arch, ini, cx, txt) in enumerate(TOMAS):
    partes.append((f"toma{i}", CORTES[i], CORTES[i + 1]))
    dur = CORTES[i + 1] - CORTES[i]
    cw, ch = 1620, 2160; x = int(max(0, min(3840 - cw, cx * 3840 - cw / 2)))
    banda = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(banda)
    d.text((W / 2, 170), "MoonOS", font=fuente("Black", 70), fill=(190, 170, 255), anchor="mm")
    d.text((W / 2, 1750), txt, font=fuente("ExtraBold", 84), fill=(255, 255, 255), anchor="mm")
    banda.save(f"{tmp}/banda{i}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ini), "-t", f"{dur:.3f}", "-i", REAL + arch + ".mp4",
                    "-i", f"{tmp}/banda{i}.png", "-filter_complex",
                    f"[0:v]crop={cw}:{ch}:{x}:0,scale=1080:1440,zoompan=z='1+0.06*on/({dur}*30)':d=1:s=1080x1440:fps=30[v];"
                    f"color=c=0x080618:s={W}x{H}:r=30:d={dur}[bg];[bg][v]overlay=0:240[a];[a][1:v]overlay=0:0,format=yuv420p",
                    "-r", "30", "-t", f"{dur:.3f}", "-an", "-c:v", "libx264", "-crf", "17", f"{tmp}/toma{i}.mp4"], check=True)
partes.append(("fin", 13.80, 15.0))
lista = []
for nombre, a, b in partes:
    dur = b - a
    if not nombre.startswith("toma"):
        zoom = "1+0.05*on/(%f*30)" % dur
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{tmp}/{nombre}.png", "-vf",
                        f"scale=2160:3840,zoompan=z='{zoom}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps=30,format=yuv420p",
                        "-t", f"{dur:.3f}", "-r", "30", "-c:v", "libx264", "-crf", "17", f"{tmp}/{nombre}.mp4"], check=True)
    lista.append(f"file '{os.path.abspath(tmp)}/{nombre}.mp4'")
open(f"{tmp}/lista.txt", "w").write("\n".join(lista) + "\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/lista.txt", "-i", VOZ,
                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", salida], check=True)
print("listo", salida)
