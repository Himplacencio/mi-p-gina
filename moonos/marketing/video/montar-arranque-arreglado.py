"""Monta el video vertical «se arregló el arranque» (TikTok, 1080×1920).

Voz: voz-arranque-arreglado.mp3 (Google AI Studio). Las escenas cambian en las pausas de la voz, que se
miden con ffmpeg silencedetect. Imágenes: capturas reales de las pruebas en máquina virtual
(moonos/test-results/calamares-*) y la captura de la falla antes del arreglo
(moonos/marketing/arranque-arreglado/falla-uefi.png).

Uso: python3 montar-arranque-arreglado.py [salida.mp4]
Requiere: ffmpeg y Playwright.
"""
import base64, os, re, subprocess, sys, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
MK = os.path.dirname(AQUI)
RES = os.path.join(MK, '..', 'test-results')
VOZ = os.path.join(AQUI, 'voz-arranque-arreglado.mp3')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MK, 'moonos-arranque-arreglado-tiktok.mp4')
TMP = tempfile.mkdtemp(prefix='arreglo-')
W, H, FPS, T = 1080, 1920, 30, 0.3   # T: duración del fundido entre escenas


def run(*a):
    subprocess.run(a, check=True)


def img(ruta):
    return 'data:image/png;base64,' + base64.b64encode(open(ruta, 'rb').read()).decode()


# 1) Pausas de la voz → cortes de escena
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', VOZ],
                           capture_output=True, text=True).stdout)
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', VOZ, '-af', 'silencedetect=n=-35dB:d=0.35', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
ini = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
fin = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
pausas = [(a + b) / 2 for a, b in zip(ini, fin)]
print('Pausas:', [round(p, 2) for p in pausas])
if len(pausas) != 9:
    sys.exit(f'Se esperaban 9 pausas (10 frases) y hay {len(pausas)}: revisar la voz')
# frases: 0 «Varios de ustedes…» 1 «…Loading Linux linux-zen» 2 «Ya encontramos la causa» 3 «al instalar, el kernel…»
#         4 «Lo corregimos…» 5 «en los dos casos…» 6 «La corrección ya viene…» 7 «Y si ya lo instalaste…»
#         8 «Gracias por avisarnos» 9 «Link en el perfil»
p = pausas
mitad5 = p[4] + (p[5] - p[4]) * 0.35
escenas = [  # (nombre, inicio, fin)
    ('falla', 0, p[1]),
    ('causa', p[1], p[3]),
    ('instalar', p[3], p[4]),
    ('cargando', p[4], mitad5),
    ('arranca', mitad5, p[5]),
    ('iso', p[5], p[6]),
    ('discord', p[6], p[7]),
    ('final', p[7], dur + 0.4),
]

# 2) Escenas en HTML → PNG
BASE = '''<html><head><meta charset="utf-8"><style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1920px;overflow:hidden;font-family:Inter,"Noto Sans",sans-serif;color:#eeeaff}
body{background:radial-gradient(120% 80% at 50% 0%,#2a1f66 0%,#160f3d 45%,#0c0a22 100%)}
.cap{position:absolute;left:40px;right:40px;text-align:center;font-weight:800;font-size:66px;line-height:1.18;color:#fff;
 -webkit-text-stroke:10px #000;paint-order:stroke fill;letter-spacing:-.5px}
.sub{font-size:40px;font-weight:700;-webkit-text-stroke:7px #000;color:#d9ccff;display:block;margin-top:14px}
.pantalla{position:absolute;left:40px;width:1000px;border-radius:22px;overflow:hidden;border:3px solid rgba(169,150,255,.55);
 box-shadow:0 30px 90px rgba(0,0,0,.6),0 0 60px rgba(169,150,255,.25)}
.pantalla img{display:block;width:100%}
.chip{display:inline-block;padding:18px 34px;margin:10px;border-radius:999px;font-size:46px;font-weight:800;
 background:rgba(30,200,120,.18);border:3px solid #3ddc84;color:#c9ffe0}
.tarjeta{position:absolute;left:70px;right:70px;top:560px;padding:60px 50px;border-radius:40px;text-align:center;
 background:rgba(255,255,255,.06);border:2px solid rgba(169,150,255,.4);box-shadow:0 30px 100px rgba(0,0,0,.5)}
.marca{position:absolute;top:70px;left:0;right:0;text-align:center;font-size:34px;font-weight:700;color:#a996ff;letter-spacing:2px}
.marca img{width:46px;vertical-align:-12px;margin-right:12px}
</style></head><body><div class="marca"><img src="LOGO">MoonOS</div>CUERPO</body></html>'''
LOGO = img(os.path.join(MK, '..', 'web', 'logo.png'))
U = os.path.join(RES, 'calamares-uefi')


def pantalla(ruta, top, extra='', recorte=None):
    """recorte=(x, y, ancho, alto) en píxeles de la captura (1280×800): se muestra solo esa parte, ampliada."""
    if not recorte:
        return f'<div class="pantalla" style="top:{top}px">{extra}<img src="{img(ruta)}"></div>'
    x, y, w, h = recorte
    k = 1000 / w
    return (f'<div class="pantalla" style="top:{top}px;height:{h * k:.0f}px;background:#000">{extra}'
            f'<img src="{img(ruta)}" style="position:absolute;width:{1280 * k:.0f}px;max-width:none;left:{-x * k:.0f}px;top:{-y * k:.0f}px"></div>')


def bloques(n, huecos):
    s = ''
    for i in range(n):
        h = i in huecos
        s += (f'<div style="width:62px;height:120px;border-radius:10px;margin:0 5px;display:inline-block;'
              f'{"border:4px dashed #ff6b6b;background:transparent" if h else "background:#a996ff"}"></div>')
    return s


CUERPO = {
    'falla': '<div class="cap" style="top:250px">¿Tu PC se quedaba trabada aquí después de instalar? 😩</div>'
             + pantalla(os.path.join(MK, 'arranque-arreglado', 'falla-uefi.png'), 640, recorte=(0, 0, 680, 125))
             + '<div style="position:absolute;top:960px;left:60px;right:60px;padding:34px 38px;border-radius:24px;background:#000;'
               'border:4px solid #ff4d4d;box-shadow:0 0 40px rgba(255,77,77,.5);font-family:\'DejaVu Sans Mono\',monospace;'
               'font-size:40px;line-height:1.4;color:#e8e8e8">Loading Linux linux-zen …<br>'
               '<span style="color:#ff8a8a">error: fin prematuro del fichero /@/boot/vmlinuz-linux-zen</span></div>'
             + '<div class="cap" style="top:1440px;font-size:54px">y no pasaba de ahí</div>',
    'causa': '<div class="cap" style="top:250px">Ya encontramos la causa 🔎</div>'
             '<div class="tarjeta" style="top:620px">'
             '<div style="font-size:44px;font-weight:700;margin-bottom:36px">Al instalar, el kernel se copiaba <b style="color:#ff8a8a">con huecos</b></div>'
             f'<div>{bloques(9, {2, 3, 6})}</div>'
             '<div style="font-size:90px;margin:26px 0">⬇️</div>'
             '<div style="font-size:44px;font-weight:700">y el gestor de arranque (GRUB)<br><b style="color:#ff8a8a">no podía leerlo completo</b></div></div>',
    'instalar': '<div class="cap" style="top:250px">Lo corregimos y lo probamos instalando de cero 🛠️</div>'
                + pantalla(os.path.join(U, '2-calamares-instalando.png'), 760)
                + '<div style="position:absolute;top:1430px;left:0;right:0;text-align:center"><span class="chip">UEFI</span><span class="chip">BIOS Legacy</span></div>',
    'cargando': '<div class="cap" style="top:250px">Primer arranque desde el disco…</div>'
                + pantalla(os.path.join(U, '5-disco-9s.png'), 700, recorte=(0, 0, 520, 90))
                + '<div style="position:absolute;top:1050px;left:0;right:0;text-align:center"><span class="chip">kernel cargado ✓</span></div>',
    'arranca': '<div class="cap" style="top:250px">…y MoonOS arranca sin problemas 🌙</div>'
               + pantalla(os.path.join(U, '5-disco-45s.png'), 760)
               + '<div style="position:absolute;top:1430px;left:0;right:0;text-align:center"><span class="chip">UEFI ✓</span><span class="chip">BIOS Legacy ✓</span></div>',
    'iso': '<div class="tarjeta" style="top:640px">'
           '<div style="font-size:120px">💿</div>'
           '<div style="font-size:72px;font-weight:800;margin:20px 0">Ya viene en la<br>ISO nueva</div>'
           '<div style="font-size:44px;color:#d9ccff;font-weight:600">moonoslinux.com</div></div>',
    'discord': '<div class="cap" style="top:250px">¿Ya lo instalaste y no arranca?</div>'
               '<div class="tarjeta" style="top:700px">'
               '<div style="font-size:62px;font-weight:800;margin-bottom:24px">No pierdes nada 💜</div>'
               '<div style="font-size:46px;font-weight:600;line-height:1.35">Guía de <b>5 minutos</b> para rescatarlo<br>en el Discord de MoonOS</div>'
               '<div style="margin-top:44px;display:inline-block;padding:22px 44px;border-radius:24px;background:#5865f2;'
               'font-size:46px;font-weight:800;color:#fff">discord.gg/aM3cs5Bpw</div></div>',
    'final': '<div style="position:absolute;top:640px;left:0;right:0;text-align:center">'
             f'<img src="{LOGO}" style="width:260px;filter:drop-shadow(0 0 50px rgba(169,150,255,.7))">'
             '<div style="font-size:78px;font-weight:800;margin-top:40px">Gracias por avisarnos</div>'
             '<div style="font-size:50px;font-weight:700;color:#a996ff;margin-top:24px">moonoslinux.com</div>'
             '<div style="font-size:42px;font-weight:600;color:#cfc8f2;margin-top:60px">link en el perfil 👆</div></div>',
}

from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    try:
        b = pw.chromium.launch()
    except Exception:
        b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    pg = b.new_page(viewport={'width': W, 'height': H})
    for nombre, _, _ in escenas:
        pg.set_content(BASE.replace('LOGO', LOGO).replace('CUERPO', CUERPO[nombre]))
        pg.wait_for_timeout(300)
        pg.screenshot(path=f'{TMP}/{nombre}.png')
    b.close()

# 3) Cada escena con un acercamiento lento; fundidos entre escenas, cortes en las pausas de la voz
args, filtros = ['ffmpeg', '-v', 'error', '-y'], []
for i, (nombre, a, z) in enumerate(escenas):
    largo = z - a + (T if i < len(escenas) - 1 else 0)
    args += ['-loop', '1', '-framerate', str(FPS), '-t', f'{largo:.3f}', '-i', f'{TMP}/{nombre}.png']
    n = int(largo * FPS) + 1
    filtros.append(f'[{i}:v]scale={W * 2}:{H * 2},zoompan=z=\'1+0.04*on/{n}\':d=1:'
                   f'x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':s={W}x{H}:fps={FPS},setsar=1,format=yuv420p[v{i}]')
previo = 'v0'
for i in range(1, len(escenas)):
    off = escenas[i - 1][2] - escenas[0][1]
    filtros.append(f'[{previo}][v{i}]xfade=transition=fade:duration={T}:offset={off:.3f}[x{i}]')
    previo = f'x{i}'
args += ['-i', VOZ, '-filter_complex', ';'.join(filtros), '-map', f'[{previo}]', '-map', f'{len(escenas)}:a',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '192k', '-af', 'apad', '-t', f'{dur + 0.4:.3f}', '-movflags', '+faststart', OUT]
run(*args)
print('Listo:', os.path.abspath(OUT))
