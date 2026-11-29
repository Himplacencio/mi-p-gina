"""Video vertical «Me pidieron muchas cosas en los comentarios… y las hice todas».

Fuentes:
  arranque-real/novedades.mp4   grabación real (modo «novedades»): Luna conversa, Turbo, color teñido
  comentarios.html              tarjetas animadas: comentarios, unir la ISO y el cierre
  ../moonos-dominio-tiktok.mp4  el pedazo del navegador escribiendo moonoslinux.com
Voz: voz-comentarios.mp3.  Uso: python3 montar-comentarios.py [salida.mp4]
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
MK = os.path.join(HERE, '..')
REC = os.path.join(MK, 'arranque-real', 'novedades.mp4')
DOMINIO = os.path.join(MK, 'moonos-dominio-tiktok.mp4')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MK, 'moonos-comentarios-tiktok.mp4')
VOZ = os.path.join(HERE, 'voz-comentarios.mp3')
W, H, FPS = 1080, 1920, 30
TMP = tempfile.mkdtemp(prefix='comentarios-')

BURBUJA = (520, 360, 880, 330)     # la burbuja de Luna en la grabación (1920x1080)
TURBO = (540, 150, 840, 740)       # la ventana de Turbo MoonOS
EXPLORADOR = (560, 380, 840, 660)  # el explorador de archivos (con Luna encima)
# (inicio, fin, fuente, desde, hasta, zona, zoom inicial, zoom final)
#   fuente: «tarjeta:escena» (comentarios.html), «vertical» (pedazo del video del dominio) o la grabación
SHOTS = [
    (0.00, 4.68, 'tarjeta:intro', 0, 4.68, None, 1, 1),
    (4.68, 7.69, REC, 9.6, 13.4, BURBUJA, 1.00, 1.06),          # «hola luna»
    (7.69, 11.20, REC, 18.0, 25.0, BURBUJA, 1.00, 1.06),        # un chiste
    (11.20, 14.75, REC, 29.5, 34.5, BURBUJA, 1.00, 1.06),       # 25 por 4
    (14.75, 17.85, REC, 42.0, 47.0, BURBUJA, 1.00, 1.06),       # temporizador
    (17.85, 25.75, REC, 52.5, 63.5, TURBO, 1.00, 1.06),         # Turbo MoonOS: pasa por los 3 niveles
    (25.75, 28.85, REC, 87.0, 94.5, EXPLORADOR, 1.00, 1.04),    # «cambia el color a rosa»: el explorador se tiñe
    (28.85, 31.95, REC, 99.5, 107.0, EXPLORADOR, 1.00, 1.04),   # «… a menta»
    (31.95, 36.45, 'tarjeta:unir', 0, 4.5, None, 1, 1),
    (36.45, 41.60, 'vertical', 0.0, 4.45, None, 1, 1),          # navegador escribiendo moonoslinux.com
    (41.60, 46.68, 'tarjeta:cierre', 0, 5.1, None, 1, 1),
]
CAPTIONS = [
    (0.00, 4.68, 'me pidieron muchas cosas…<br>y las hice todas ✅'),
    (4.68, 7.69, '«luna solo ejecuta<br>comandos» 🤨'),
    (7.69, 11.20, 'ahora conversa<br>y cuenta chistes 💬'),
    (11.20, 14.75, 'hace cálculos 🧮'),
    (14.75, 17.85, 'temporizadores… y una<br>voz nueva más natural 🎙️'),
    (17.85, 25.75, 'turbo moonos:<br>3 niveles para jugar 🚀'),
    (25.75, 31.95, 'el color tiñe<br>todo el sistema 🎨'),
    (31.95, 36.45, 'unir la iso:<br>doble clic 🖱️'),
    (41.60, 45.20, 'sigan comentando 💬'),
    (45.20, 46.68, '¿qué le agregarían? 👇'),
]
NOTA = 'grabado en una máquina virtual · MoonOS beta · se le escribe a Luna porque la VM no tiene micrófono'
END = SHOTS[-1][1]
TOP, CY, FW, FHMAX = 230, 1060, 1040, 1300


def run(*a):
    subprocess.run(a, check=True)


html = '''<html><head><meta charset="utf-8"><style>
html,body{margin:0;background:transparent}
div{width:1000px;padding:10px 40px;font-family:"Noto Sans","DejaVu Sans",sans-serif;font-weight:800;font-size:60px;line-height:1.2;
 color:#fff;text-align:center;-webkit-text-stroke:10px #000;paint-order:stroke fill;letter-spacing:-.5px}
div.nota{font-size:24px;font-weight:700;-webkit-text-stroke:6px #000;color:#e6e1ff}
</style></head><body><div id="t" class="CLS">TEXT</div></body></html>'''
jobs = [{'html': html.replace('TEXT', t).replace('CLS', ''), 'out': f'{TMP}/cap{i}.png'} for i, (_, _, t) in enumerate(CAPTIONS)]
jobs.append({'html': html.replace('TEXT', NOTA).replace('CLS', 'nota'), 'out': f'{TMP}/nota.png'})
tarjetas = {}
for i, (a, z, src, d0, d1, *_r) in enumerate(SHOTS):
    if src.startswith('tarjeta:'):
        n = round((z - a) * FPS)
        carpeta = f'{TMP}/tarjeta{i}'; os.makedirs(carpeta)
        tarjetas[i] = carpeta
        for k in range(n):
            jobs.append({'tarjeta': src.split(':')[1], 't': d0 + k / FPS, 'out': f'{carpeta}/t_{k:04d}.png'})
json.dump(jobs, open(f'{TMP}/jobs.json', 'w'))
node = """const { chromium } = require('playwright'); const jobs = require(process.argv[1]);
(async () => { const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 400 } });
  for (const j of jobs.filter(j => !j.tarjeta)) { await p.setContent(j.html); await p.locator('#t').screenshot({ path: j.out, omitBackground: true }); }
  const q = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await q.goto('file://' + process.argv[2]); await q.evaluate(() => window.listo); await q.waitForTimeout(400);
  for (const j of jobs.filter(j => j.tarjeta)) { await q.evaluate(([a, t]) => window.render(a, t, ''), [j.tarjeta, j.t]); await q.screenshot({ path: j.out }); }
  await b.close(); })();"""
run('node', '-e', node, f'{TMP}/jobs.json', os.path.join(HERE, 'comentarios.html'))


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
    largo = max(d, d1 - d0)
    if src == 'vertical':
        run('ffmpeg', '-v', 'error', '-y', '-ss', f'{d0:.3f}', '-t', f'{largo + 0.3:.3f}', '-i', DOMINIO,
            '-vf', f'setpts=PTS*{d / largo:.4f},fps={FPS},scale={W}:{H},format=yuv420p', '-frames:v', str(n),
            '-an', '-c:v', 'libx264', '-crf', '17', out)
        parts.append(out); continue
    x, y, cw, ch = zona
    fh = min(FHMAX, round(FW * ch / cw / 2) * 2)
    fw = FW if fh < FHMAX else round(FHMAX * cw / ch / 2) * 2
    fc = (f'[0:v]setpts=PTS*{d / largo:.4f},fps={FPS},split[s1][s2];'
          f'[s1]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:3,eq=brightness=-0.32:saturation=1.2[bg];'
          f'[s2]crop={cw}:{ch}:{x}:{y},scale={fw * 2}:{fh * 2}:flags=lanczos,'
          f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={fw}x{fh}:fps={FPS},format=rgba[fg0];"
          f'[1:v]format=gray[m];[fg0][m]alphamerge[fg];'
          f'[bg][fg]overlay=({W}-{fw})/2:{CY}-{fh}/2,trim=end_frame={n},setpts=PTS-STARTPTS,format=yuv420p[v]')
    run('ffmpeg', '-v', 'error', '-y', '-ss', f'{d0:.3f}', '-t', f'{largo + 0.3:.3f}', '-i', src, '-loop', '1', '-i', mask(fw, fh),
        '-filter_complex', fc, '-map', '[v]', '-frames:v', str(n), '-c:v', 'libx264', '-crf', '17', '-preset', 'medium',
        '-r', str(FPS), out)
    parts.append(out)

open(f'{TMP}/lista.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/lista.txt', '-c', 'copy', f'{TMP}/base.mp4')

inputs, fc, last, k = ['-i', f'{TMP}/base.mp4'], [], '0:v', 1
for i, (a, z, _) in enumerate(CAPTIONS):
    inputs += ['-i', f'{TMP}/cap{i}.png']
    fc.append(f"[{last}][{k}:v]overlay=(W-w)/2:{TOP}:enable='between(t,{a},{z - 0.001})'[c{i}]")
    last, k = f'c{i}', k + 1
inputs += ['-i', f'{TMP}/nota.png']
fc.append(f"[{last}][{k}:v]overlay=(W-w)/2:1770:enable='between(t,4.68,31.95)'[out]")
k += 1
run('ffmpeg', '-v', 'error', '-y', *inputs, '-i', VOZ, '-filter_complex', ';'.join(fc),
    '-map', '[out]', '-map', f'{k}:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', str(END), '-movflags', '+faststart', OUT)
print(f'Video: {OUT} ({END:.1f} s)')
