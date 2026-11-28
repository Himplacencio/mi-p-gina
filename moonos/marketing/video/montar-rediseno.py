"""Video vertical «antes y después» del diseño de vidrio de MoonOS (estilo macOS).
Capturas reales de la máquina virtual de la prueba automática. Voz: voz-rediseno.mp3.
Uso: python3 montar-rediseno.py [salida.mp4]
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
MK = os.path.join(HERE, '..')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MK, 'moonos-rediseno-tiktok.mp4')
VOZ = os.path.join(HERE, 'voz-rediseno.mp3')
W, H, FPS = 1080, 1920, 30
TMP = tempfile.mkdtemp(prefix='rediseno-')
ANTES = os.path.join(MK, 'escritorio-moonos-dock-real.png')
AHORA = os.path.join(MK, 'escritorio-vidrio.png')
LUNA = os.path.join(MK, 'escritorio-vidrio-luna.png')
SEDA = os.path.join(MK, '..', 'profile', 'airootfs', 'usr', 'share', 'wallpapers', 'MoonOS-Seda', 'contents', 'images', '2560x1440.jpg')
HAZLO = os.path.join(MK, 'bienvenida-hazlo-tuyo.png')
REC = os.path.join(MK, 'arranque-real', 'diseno.mp4')   # grabación real (modo «diseno»)
SHOTS = [
    (0.00, 5.55, ANTES, 0, 0, None, 1.00, 1.10),
    (5.55, 7.83, ANTES, 0, 0, (0, 0, 1280, 800), 1.10, 1.20),
    (7.83, 11.90, ANTES, 0, 0, (0, 0, 760, 300), 1.00, 1.10),
    (11.90, 17.30, REC, 35.0, 40.4, (1380, 0, 540, 64), 1.00, 1.06),      # barra fina arriba
    (17.30, 21.95, REC, 32.5, 37.2, (560, 840, 800, 240), 1.00, 1.08),       # se cierra la Bienvenida: dock flotante
    (21.95, 25.20, REC, 66.0, 69.3, (0, 0, 1920, 1080), 1.00, 1.12),       # fondo Seda lunar
    (25.20, 28.90, REC, 53.0, 62.5, (520, 380, 880, 290), 1.00, 1.06),     # Luna: pregunta la hora y responde
    (28.90, 35.90, HAZLO, 0, 0, None, 1.00, 1.08),
    (35.90, 39.16, REC, 41.5, 48.0, (0, 0, 1280, 760), 1.00, 1.06),       # el menú
]
CAPTIONS = [
    (0.00, 5.55, 'me di cuenta de que mi<br>sistema se veía antiguo 😬'),
    (5.55, 7.83, 'así era antes 👇'),
    (7.83, 11.90, 'barras gruesas, hora<br>gigante, todo oscuro 🥱'),
    (11.90, 17.30, 'ahora: barra fina arriba,<br>estilo mac 🍎'),
    (17.30, 21.95, 'dock de vidrio<br>que flota 🫧'),
    (21.95, 25.20, 'fondo nuevo:<br>seda lunar 🌊'),
    (25.20, 28.90, 'luna también es<br>de vidrio 🌙'),
    (28.90, 35.90, '¿otro estilo? lo cambias<br>con un clic ✨'),
    (35.90, 39.16, '¿qué más le cambiarían?<br>los leo 👇'),
]
NOTA = 'capturas reales en una máquina virtual · MoonOS beta'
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
    if src.endswith(('.png', '.jpg')):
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
fc.append(f"[{last}][{k}:v]overlay=(W-w)/2:1770:enable='between(t,0,39.2)'[out]")
k += 1
run('ffmpeg', '-v', 'error', '-y', *inputs, '-i', VOZ, '-filter_complex', ';'.join(fc),
    '-map', '[out]', '-map', f'{k}:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', str(END), '-movflags', '+faststart', OUT)
print(f'Video: {OUT} ({END:.1f} s)')
