"""Video vertical «Cómo instalar MoonOS paso a paso».

Fuentes:
  tutorial.html                  tarjetas: título, USB, teclas del menú de arranque y cierre
  comentarios.html               tarjeta «unir» (la consola de Unir-MoonOS.bat)
  ../../../index.html            la página moonoslinux.com (sección Descargar, con release-latest.json)
  arranque-real/diseno.mp4       modo Live real (escritorio y Bienvenida)
  arranque-real/instalador.mp4   el instalador real, paso a paso (máquina virtual)
  ../../test-results/instalacion-uefi/4-final.png   el sistema ya instalado, en la pantalla de inicio
Voz: voz-tutorial.mp3.  Uso: python3 montar-tutorial.py [salida.mp4]
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
MK = os.path.join(HERE, '..')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LIVE = os.path.join(MK, 'arranque-real', 'diseno.mp4')
INST = os.path.join(MK, 'arranque-real', 'instalador.mp4')
LOGIN = os.path.join(ROOT, 'moonos', 'test-results', 'instalacion-uefi', '4-final.png')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MK, 'moonos-tutorial-tiktok.mp4')
VOZ = os.path.join(HERE, 'voz-tutorial.mp3')
W, H, FPS = 1080, 1920, 30
TMP = tempfile.mkdtemp(prefix='tutorial-')

PANTALLA = (0, 0, 1920, 1080)
BIENVENIDA = (470, 205, 660, 420)       # la Bienvenida con el botón «Instalar MoonOS»
VENTANA = (440, 175, 1040, 690)         # la ventana del instalador
DIAPOSITIVA = (686, 321, 740, 372)      # la presentación mientras copia
# (inicio, fin, fuente, desde, hasta, zona, zoom inicial, zoom final)
SHOTS = [
    (0.00, 3.10, 'tarjeta:tutorial:titulo', 0, 3.10, None, 1, 1),
    (3.10, 10.70, 'web', 0, 7.60, None, 1, 1),
    (10.70, 17.27, 'tarjeta:comentarios:unir', 0, 6.57, None, 1, 1),
    (17.27, 27.80, 'tarjeta:tutorial:usb', 0, 10.53, None, 1, 1),
    (27.80, 39.92, 'tarjeta:tutorial:teclas', 0, 12.12, None, 1, 1),
    (39.92, 44.53, LIVE, 0.0, 4.6, PANTALLA, 1.00, 1.05),         # arranca en modo Live
    (44.53, 47.90, LIVE, 8.0, 11.4, BIENVENIDA, 1.00, 1.12),      # «Instalar MoonOS»
    (47.90, 51.10, INST, 20.0, 37.0, VENTANA, 1.00, 1.03),        # idioma, zona y teclado
    (51.10, 55.00, INST, 39.0, 46.0, VENTANA, 1.00, 1.04),        # el disco
    (55.00, 58.20, INST, 74.0, 120.0, DIAPOSITIVA, 1.00, 1.04),   # copia los archivos (acelerado)
    (58.20, 62.00, INST, 47.0, 61.5, VENTANA, 1.00, 1.03),        # nombre y contraseña
    (62.00, 65.20, 'imagen', 0, 3.2, None, 1.00, 1.06),           # el sistema instalado
    (65.20, 68.00, LIVE, 36.0, 38.8, PANTALLA, 1.00, 1.04),       # el escritorio
    (68.00, 71.60, 'tarjeta:tutorial:cierre', 0, 3.6, None, 1, 1),
]
CAPTIONS = [
    (3.10, 10.70, '1. descarga la iso en<br>moonoslinux.com'),
    (10.70, 17.27, '2. une las partes:<br>doble clic en el .bat'),
    (39.92, 44.53, 'arranca en modo live'),
    (44.53, 47.90, 'aprieta<br>«instalar moonos»'),
    (47.90, 51.10, 'idioma, zona<br>y teclado'),
    (51.10, 55.00, 'elige el disco ⚠️<br>se borra todo'),
    (55.00, 58.20, 'copia los archivos…'),
    (58.20, 62.00, 'tu nombre<br>y contraseña'),
    (62.00, 68.00, 'reinicia… ¡y listo! 🎮'),
]
NOTA = 'grabado en una máquina virtual · la copia de archivos está acelerada'
NOTA_DESDE, NOTA_HASTA = 39.92, 68.0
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
carpetas = {}
for i, (a, z, src, d0, d1, *_r) in enumerate(SHOTS):
    if src.startswith('tarjeta:') or src == 'web':
        n = round((z - a) * FPS)
        carpeta = f'{TMP}/frames{i}'; os.makedirs(carpeta)
        carpetas[i] = carpeta
        _, pagina, escena = src.split(':') if src != 'web' else ('', 'web', '')
        for k in range(n):
            jobs.append({'pagina': pagina, 'escena': escena, 't': d0 + k / FPS, 'out': f'{carpeta}/t_{k:04d}.png'})
json.dump(jobs, open(f'{TMP}/jobs.json', 'w'))
node = r"""const { chromium } = require('playwright'); const jobs = require(process.argv[1]);
const [tutorial, comentarios, web, release] = process.argv.slice(2);
(async () => { const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 400 } });
  for (const j of jobs.filter(j => !j.pagina)) { await p.setContent(j.html); await p.locator('#t').screenshot({ path: j.out, omitBackground: true }); }
  for (const [nombre, archivo] of [['tutorial', tutorial], ['comentarios', comentarios]]) {
    const q = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    await q.goto('file://' + archivo); await q.evaluate(() => window.listo); await q.waitForTimeout(400);
    for (const j of jobs.filter(j => j.pagina === nombre)) { await q.evaluate(([a, t]) => window.render(a, t, ''), [j.escena, j.t]); await q.screenshot({ path: j.out }); }
    await q.close();
  }
  // la página web en un celular: arriba, baja hasta «Descargar» y marca el botón
  const ctx = await b.newContext({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  const w = await ctx.newPage();
  await w.route('https://api.github.com/**', r => r.request().url().includes('/releases/latest')
    ? r.fulfill({ contentType: 'application/json', body: require('fs').readFileSync(release, 'utf8') })
    : r.fulfill({ contentType: 'application/json', body: '[]' }));
  await w.goto('file://' + web); await w.waitForTimeout(2500);
  await w.addStyleTag({ content: 'html{scroll-behavior:auto!important} .marca-tuto{outline:5px solid #fff;outline-offset:4px;box-shadow:0 0 0 14px rgba(201,184,255,.45)!important}' });
  const destino = await w.evaluate(() => document.getElementById('descargar').getBoundingClientRect().top + scrollY - 20);
  const ease = u => u < 0 ? 0 : u > 1 ? 1 : u * u * (3 - 2 * u);
  for (const j of jobs.filter(j => j.pagina === 'web')) {
    await w.evaluate(([y, marca]) => { scrollTo(0, y); const bt = document.querySelector('#dl-buttons a');
      if (bt) bt.classList.toggle('marca-tuto', marca); }, [destino * ease((j.t - 1.2) / 2.2), j.t > 4.2 && Math.floor(j.t * 3) % 2 === 0]);
    await w.screenshot({ path: j.out });
  }
  await b.close(); })();"""
run('node', '-e', node, f'{TMP}/jobs.json', os.path.join(HERE, 'tutorial.html'), os.path.join(HERE, 'comentarios.html'),
    os.path.join(ROOT, 'index.html'), os.path.join(HERE, 'release-latest.json'))


def mask(w, h, r=34):
    path = f'{TMP}/mask-{w}x{h}.png'
    if not os.path.exists(path):
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
        m.save(path)
    return path


def encuadre(cw, ch):
    fh = min(FHMAX, round(FW * ch / cw / 2) * 2)
    fw = FW if fh < FHMAX else round(FHMAX * cw / ch / 2) * 2
    return fw, fh


parts = []
for i, (a, z, src, d0, d1, zona, z0, z1) in enumerate(SHOTS):
    d = z - a
    n = max(1, round(d * FPS))
    out = f'{TMP}/p{i:02d}.mp4'
    if i in carpetas:
        crudo = out if src != 'web' else f'{TMP}/web.mp4'
        run('ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{carpetas[i]}/t_%04d.png', '-frames:v', str(n),
            '-vf', f'scale={W}:{H},format=yuv420p', '-c:v', 'libx264', '-crf', '17', crudo)
        if src != 'web':
            parts.append(out); continue
        src, zona = crudo, (0, 0, W, H)   # la página va en un marco, como un celular, para que el texto no la tape
    if src == 'imagen':
        im = Image.open(LOGIN); cw, ch = im.size
        fw, fh = encuadre(cw, ch)
        fc = (f'[0:v]fps={FPS},split[s1][s2];'
              f'[s1]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:3,eq=brightness=-0.32[bg];'
              f'[s2]scale={fw * 2}:{fh * 2}:flags=lanczos,'
              f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={fw}x{fh}:fps={FPS},format=rgba[fg0];"
              f'[1:v]format=gray[m];[fg0][m]alphamerge[fg];'
              f'[bg][fg]overlay=({W}-{fw})/2:{CY}-{fh}/2,trim=end_frame={n},setpts=PTS-STARTPTS,format=yuv420p[v]')
        run('ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', f'{d + 0.5:.3f}', '-i', LOGIN, '-loop', '1', '-i', mask(fw, fh),
            '-filter_complex', fc, '-map', '[v]', '-frames:v', str(n), '-c:v', 'libx264', '-crf', '17', '-r', str(FPS), out)
        parts.append(out); continue
    largo = max(d, d1 - d0)
    x, y, cw, ch = zona
    fw, fh = encuadre(cw, ch)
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
fc.append(f"[{last}][{k}:v]overlay=(W-w)/2:1770:enable='between(t,{NOTA_DESDE},{NOTA_HASTA})'[out]")
k += 1
run('ffmpeg', '-v', 'error', '-y', *inputs, '-i', VOZ, '-filter_complex', ';'.join(fc),
    '-map', '[out]', '-map', f'{k}:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', str(END), '-movflags', '+faststart', OUT)
print(f'Video: {OUT} ({END:.1f} s)')
