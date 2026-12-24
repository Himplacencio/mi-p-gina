"""Alturas de los dibujos de las teclas (para el relieve): python relieves.py <texturas>"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
d = sys.argv[1]
for n in 'apps archivos cenit steam tienda eclipse luna terminal papelera'.split():
    c = Image.open(f'{d}/tecla-{n}.png').convert('RGB')
    if n in ('cenit', 'steam'): a = np.asarray(c.convert('L')).astype(float); a = np.clip((a - (150 if n == 'cenit' else 120)) / 60, 0, 1); a[:60] = a[-60:] = 0; a[:, :40] = a[:, -40:] = 0
    elif n == 'eclipse': a = np.zeros((768, 768))
    else: a = np.asarray(Image.open(f'{d}/relieve-{n}.png').convert('RGBA'))[..., 3] / 255.
    Image.fromarray((a * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(5)).save(f'{d}/alto-{n}.png')
# mancha de luz bajo el vidrio: rectángulo redondeado con borde suave
y, x = np.mgrid[-1:1:256j, -1:1:256j]; r = .45; q = np.hypot(np.maximum(np.abs(x) - (.86 - r), 0), np.maximum(np.abs(y) - (.86 - r), 0)) - r
Image.fromarray((np.clip(.5 - q / .10, 0, 1) * 255).astype('uint8')).save(f'{d}/junta.png')
Image.open(f'{d}/pantalla-clara.png').convert('RGB').resize((960, 540), Image.LANCZOS).save(f'{d}/clara-chica.png')
