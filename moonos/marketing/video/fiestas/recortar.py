"""Recorta las ventanas REALES de MoonOS de las capturas (esquinas redondeadas, fondo transparente).
Uso: python recortar.py <carpeta con m.png y c.png>     Deja todo en ventanas/."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
AQUI = Path(__file__).resolve().parent; M = AQUI.parents[2]; L = Path(sys.argv[1]); S = AQUI / 'ventanas'
def ventana(nombre, origen, caja=None, r=18, k=1.0):
    a = Image.open(origen).convert('RGBA')
    if caja: a = a.crop(caja)
    if k != 1: a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS)
    g = Image.new('L', (a.width * 4, a.height * 4)); ImageDraw.Draw(g).rounded_rectangle((0, 0, g.width - 1, g.height - 1), r * 4, fill=255)
    g = g.resize(a.size, Image.LANCZOS); a.putalpha(g); a.save(S / f'{nombre}.png', optimize=True); print(nombre, a.size)
ventana('musica', L / 'm.png', (66, 34, 496, 552), 14)
ventana('juegos', L / 'c.png', (84, 30, 460, 484), 14, 1.2)
ventana('luna', M / 'marketing/luna/burbuja.png', (3, 3, 757, 215), 26)
ventana('tienda', M / 'marketing/tienda.png', None, 14)
ventana('bienvenida', M / 'test-results/1-arranque.png', (141, 82, 1141, 727), 12)
ventana('archivos', M / 'test-results/8-app-abierta.png', (257, 126, 1023, 705), 12)
ventana('tuyo', M / 'marketing/bienvenida-hazlo-tuyo.png', (0, 0, 982, 660), 14)
# el escritorio: la captura real, sin el ícono «Instalar MoonOS» de la sesión de prueba
e = Image.open(M / 'test-results/5f-sin-estilo-noche.png').convert('RGB')
f = Image.open(M / 'profile/airootfs/usr/share/wallpapers/MoonOS-Seda/contents/images/2560x1440.jpg').convert('RGB').resize((1422, 800), Image.LANCZOS).crop((71, 0, 1351, 800))
e.paste(f.crop((0, 29, 130, 130)), (0, 29)); e.save(S / 'escritorio.png', optimize=True)
