"""Video vertical del estreno de Luna, la asistente de voz de MoonOS.

Estilo del video de presentación (el más visto): voz, textos tipo TikTok arriba y tomas
grandes, pero con imágenes REALES de Luna funcionando dentro de MoonOS:
  arranque-real/luna.mp4    grabación «luna» (Super + J y 8 pedidos), ver grabar-arranque.py
  luna/*.png                capturas de la app (ajustes, presentación)
  luna-tarjetas.html        tarjetas animadas: aparece Luna y el cierre
Voz: voz-luna.mp3 (ElevenLabs). Si existe arranque-real/luna-audio.wav (el sonido de la
VM con la voz de Luna), se mezcla bajito en las tomas donde Luna responde.

Uso: python3 montar-luna.py [salida.mp4]
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
MK = os.path.join(HERE, '..')
REAL = os.path.join(MK, 'arranque-real')
L = os.path.join(REAL, 'luna.mp4')
FOTOS = os.path.join(MK, 'luna')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MK, 'moonos-luna-tiktok.mp4')
VOZ = os.path.join(HERE, 'voz-luna.mp3')
W, H, FPS = 1080, 1920, 30
TMP = tempfile.mkdtemp(prefix='luna-')

BURBUJA = (540, 370, 880, 300)      # la burbuja de Luna en la grabación (1920x1080)
BURBUJA_OSD = (520, 380, 900, 560)  # la burbuja y el aviso de volumen debajo
TEXTO = (700, 395, 640, 250)        # zoom al texto de la burbuja (lo que pediste y lo que responde)
TERMINAL = (340, 220, 1260, 660)    # la ventana de la terminal
# Planos: (inicio, fin, fuente, desde, hasta, (x, y, w, h), zoom inicial, zoom final)
#   fuente: ruta de video/imagen o «tarjeta:revela» / «tarjeta:cierre»
#   desde/hasta: tramo de la fuente; si dura más que el plano se acelera para que calce
SHOTS = [
    (0.00, 4.13, L, 0.5, 1.9, (0, 0, 1920, 1080), 1.15, 1.30),               # el escritorio, antes de Luna
    (4.13, 10.68, 'tarjeta:revela', 0, 6.55, None, 1, 1),                     # aparece Luna
    (10.68, 16.00, L, 1.6, 5.4, BURBUJA, 1.00, 1.08),                          # Super + J y escribe
    (16.00, 20.15, L, 5.4, 11.5, (0, 0, 1920, 1080), 1.00, 1.10),              # «abre la tienda» → la Tienda
    (20.15, 23.90, L, 17.0, 23.0, BURBUJA_OSD, 1.00, 1.10),                    # sube el volumen
    (23.90, 27.10, L, 28.8, 34.5, TEXTO, 1.00, 1.10),                        # pausa la música
    (27.10, 32.75, L, 39.8, 50.5, TEXTO, 1.00, 1.08),                        # ¿cuánta RAM?
    (32.75, 36.70, L, 53.7, 58.4, TEXTO, 1.00, 1.06),                        # «muestra mi sistema»
    (36.70, 44.00, L, 60.0, 65.8, TERMINAL, 1.00, 1.10),                       # la terminal: el comando + fastfetch
    (44.00, 48.30, L, 68.5, 78.5, TEXTO, 1.00, 1.08),                        # apagar: pregunta antes
    (48.30, 52.00, L, 81.3, 90.2, TEXTO, 1.00, 1.10),                        # «borra todo» → no
    (52.00, 58.00, 'tarjeta:revela', 2.6, 8.6, None, 1, 1),                    # sin internet
    (58.00, 64.55, L, 93.0, 108.5, (0, 0, 1920, 1080), 1.00, 1.12),            # sus ajustes
    (64.55, 70.30, os.path.join(FOTOS, 'presentacion.png'), 0, 0, None, 1.00, 1.08),  # se presenta al instalar
    (70.30, 78.29, 'tarjeta:cierre', 0, 8.0, None, 1, 1),                      # cierre
]
CAPTIONS = [
    (0.00, 4.13, '¿se acuerdan del<br>«jarvis» de moonos? 👀'),
    (4.13, 10.68, 'les presento a luna 🌙'),
    (10.68, 16.00, 'super + j… y te escucha 🎙️'),
    (16.00, 20.15, '«abre la tienda» ✅'),
    (20.15, 23.90, '«sube el volumen» 🔊'),
    (23.90, 27.10, '«pausa la música» ⏸️'),
    (27.10, 32.75, 'te dice cuánta ram<br>usas y más 💻'),
    (32.75, 36.70, 'ejecuta comandos<br>de la terminal 🧑‍💻'),
    (36.70, 44.00, 'y te muestra el comando<br>para que aprendas 📚'),
    (44.00, 48.30, '¿apagar? primero pregunta ⚠️'),
    (48.30, 52.00, '«borra todo»… nop 😅'),
    (52.00, 58.00, 'sin internet: tu voz<br>no sale de tu pc 🔒'),
    (58.00, 64.55, 'eliges su voz y velocidad,<br>o le escribes ⌨️'),
    (64.55, 70.30, 'al instalar, se presenta<br>sola 👋'),
    (70.30, 74.15, 'casi ninguna distro trae<br>algo así 🔥'),
    (74.15, 78.29, '¿qué le pedirían a luna?<br>los leo 👇'),
]
NOTA = 'grabado en una máquina virtual · MoonOS beta · se le escribe porque la VM no tiene micrófono'
END = SHOTS[-1][1]
TOP, CY, FW, FHMAX = 230, 1060, 1040, 1300


def run(*a):
    subprocess.run(a, check=True)


html = '''<html><head><meta charset="utf-8"><style>
html,body{margin:0;background:transparent}
div{width:1000px;padding:10px 40px;font-family:"Noto Sans","DejaVu Sans",sans-serif;font-weight:800;font-size:60px;line-height:1.2;
 color:#fff;text-align:center;-webkit-text-stroke:10px #000;paint-order:stroke fill;letter-spacing:-.5px}
div.nota{font-size:26px;font-weight:700;-webkit-text-stroke:6px #000;color:#e6e1ff}
</style></head><body><div id="t" class="CLS">TEXT</div></body></html>'''
jobs = [{'html': html.replace('TEXT', t).replace('CLS', ''), 'out': f'{TMP}/cap{i}.png'} for i, (_, _, t) in enumerate(CAPTIONS)]
jobs.append({'html': html.replace('TEXT', NOTA).replace('CLS', 'nota'), 'out': f'{TMP}/nota.png'})
# tarjetas animadas (cuadro a cuadro)
tarjetas = {}
for i, (a, z, src, d0, d1, *_r) in enumerate(SHOTS):
    if src.startswith('tarjeta:'):
        tipo = src.split(':')[1]
        n = round((z - a) * FPS)
        carpeta = f'{TMP}/tarjeta{i}'; os.makedirs(carpeta)
        tarjetas[i] = carpeta
        for k in range(n):
            jobs.append({'tarjeta': tipo, 't': d0 + k / FPS, 'out': f'{carpeta}/t_{k:04d}.png'})
json.dump(jobs, open(f'{TMP}/jobs.json', 'w'))
node = """const { chromium } = require('playwright'); const jobs = require(process.argv[1]);
(async () => { const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 400 } });
  for (const j of jobs.filter(j => !j.tarjeta)) { await p.setContent(j.html); await p.locator('#t').screenshot({ path: j.out, omitBackground: true }); }
  const q = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await q.goto('file://' + process.argv[2]); await q.evaluate(() => window.listo);
  for (const j of jobs.filter(j => j.tarjeta)) { await q.evaluate(([a, t]) => window.render(a, t), [j.tarjeta, j.t]); await q.screenshot({ path: j.out }); }
  await b.close(); })();"""
run('node', '-e', node, f'{TMP}/jobs.json', os.path.join(HERE, 'luna-tarjetas.html'))


def mask(w, h, r=34):
    path = f'{TMP}/mask-{w}x{h}.png'
    if not os.path.exists(path):
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
        m.save(path)
    return path


parts = []
for i, (a, z, src, d0, d1, zona, z0, z1) in enumerate(SHOTS):
    d = z - a
    n = max(1, round(d * FPS))
    out = f'{TMP}/p{i:02d}.mp4'
    if i in tarjetas:
        run('ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tarjetas[i]}/t_%04d.png', '-frames:v', str(n),
            '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out)
        parts.append(out); continue
    x, y, cw, ch = zona if zona else (0, 0, *Image.open(src).size)
    fh = min(FHMAX, round(FW * ch / cw / 2) * 2)
    fw = FW if fh < FHMAX else round(FHMAX * cw / ch / 2) * 2
    if src.endswith('.png'):
        inp, vel = ['-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', src], ''
    else:
        largo = max(d, d1 - d0)
        inp, vel = ['-ss', f'{d0:.3f}', '-t', f'{largo + 0.3:.3f}', '-i', src], f'setpts=PTS*{d / largo:.4f},'
    fc = (f'[0:v]{vel}fps={FPS},split[s1][s2];'
          f'[s1]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:3,eq=brightness=-0.32:saturation=1.2[bg];'
          f'[s2]crop={cw}:{ch}:{x}:{y},scale={fw * 2}:{fh * 2}:flags=lanczos,'
          f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={fw}x{fh}:fps={FPS},format=rgba[fg0];"
          f'[1:v]format=gray[m];[fg0][m]alphamerge[fg];'
          f'[bg][fg]overlay=({W}-{fw})/2:{CY}-{fh}/2,trim=end_frame={n},setpts=PTS-STARTPTS,format=yuv420p[v]')
    run('ffmpeg', '-v', 'error', '-y', *inp, '-loop', '1', '-i', mask(fw, fh), '-filter_complex', fc,
        '-map', '[v]', '-frames:v', str(n), '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-r', str(FPS), out)
    parts.append(out)

open(f'{TMP}/lista.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/lista.txt', '-c', 'copy', f'{TMP}/base.mp4')

inputs, fc, last, k = ['-i', f'{TMP}/base.mp4'], [], '0:v', 1
for i, (a, z, _) in enumerate(CAPTIONS):
    inputs += ['-i', f'{TMP}/cap{i}.png']
    fc.append(f"[{last}][{k}:v]overlay=(W-w)/2:{TOP}:enable='between(t,{a},{z - 0.001})'[c{i}]")
    last, k = f'c{i}', k + 1
inputs += ['-i', f'{TMP}/nota.png']
fc.append(f"[{last}][{k}:v]overlay=(W-w)/2:1770:enable='between(t,10.68,52.0)'[out]")
k += 1
run('ffmpeg', '-v', 'error', '-y', *inputs, '-i', VOZ, '-filter_complex', ';'.join(fc),
    '-map', '[out]', '-map', f'{k}:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', str(END), '-movflags', '+faststart', OUT)
print(f'Video: {OUT} ({END:.1f} s)')
