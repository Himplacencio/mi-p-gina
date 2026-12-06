# Vistas previas de los dos estilos para la página «Tu estilo» del instalador.
#  - MoonOS (tipo Mac): captura real del escritorio en la máquina virtual de prueba.
#  - Clásico (tipo Windows): se arma con el mismo fondo y los mismos íconos, con una barra abajo de todo el ancho
#    (así se ve clasico.js).
# Uso: python3 hacer-vistas-estilo.py captura-escritorio.png carpeta-salida
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cap = Image.open(sys.argv[1]).convert("RGB"); out = sys.argv[2]
W, H = cap.size
cap.resize((800, 500), Image.LANCZOS).save(f"{out}/mac.png")

fondo = cap.crop((0, 30, W, H - 90)).resize((W, H), Image.LANCZOS)        # fondo sin barras
iconos = cap.crop((478, 732, 790, 782))                                     # los íconos de las apps del dock
c = fondo.copy(); d = ImageDraw.Draw(c, "RGBA")
barra = cap.getpixel((475, 790))   # el mismo vidrio lila del dock, para que los íconos no se vean recortados
d.rectangle((0, H - 46, W, H), fill=barra + (255,)); d.line((0, H - 46, W, H - 46), fill=(220, 210, 255, 150))
luna = cap.crop((4, 4, 26, 26)).resize((30, 30), Image.LANCZOS); c.paste(luna, (10, H - 38))
ic = iconos.resize((int(iconos.width * 0.78), int(iconos.height * 0.78)), Image.LANCZOS)
c.paste(ic, (56, H - 43))
bandeja = cap.crop((W - 300, 0, W, 28)).convert("RGBA")
# la bandeja de arriba tiene fondo propio: se le quita dejando solo lo claro (íconos y hora)
m = bandeja.convert("L").point(lambda v: 255 if v > 150 else 0).filter(ImageFilter.GaussianBlur(0.6))
c.paste(bandeja, (W - 300, H - 37), m)
c.resize((800, 500), Image.LANCZOS).save(f"{out}/clasico.png")
print("ok")
