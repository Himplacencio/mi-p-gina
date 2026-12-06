"""Saca los cuadros de cada toma de las grabaciones en 4K (moonos/marketing/arranque-real/*.mp4) para
los videos que se dibujan en HTML: cada toma queda como carpeta <salida>/<id>/0001.jpg … recortada y a
la resolución pedida, más <salida>/tomas.json (y tomas.js, para cargarlo desde la página) con la cantidad
de cuadros. Si la carpeta ya tiene tomas, agrega o reemplaza solo las del archivo de entrada.

tomas.json de entrada: [{"id": "launchpad", "video": "general-4k.mp4", "desde": 24.0, "dur": 2.5,
                         "caja": [x, y, ancho, alto] (en 1920x1080), "ancho": 1600,
                         "tapar": [x, y, ancho, alto] (opcional: desenfoca esa zona, por ejemplo un nombre)}, …]
Uso: python3 preparar-tomas.py <tomas.json> <salida> [fps]
Requiere: ffmpeg.
"""
import json
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REAL = os.path.join(AQUI, '..', 'arranque-real')
entrada, salida = sys.argv[1], sys.argv[2]
FPS = int(sys.argv[3]) if len(sys.argv) > 3 else 30
os.makedirs(salida, exist_ok=True)
hechas = {}
indice = os.path.join(salida, 'tomas.json')
if os.path.exists(indice):
    hechas = json.load(open(indice))
for t in json.load(open(entrada)):
    video = os.path.join(REAL, t['video'])
    w4 = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width',
                             '-of', 'csv=p=0', video], capture_output=True, text=True).stdout.strip())
    s = w4 / 1920
    x, y, w, h = t.get('caja', [0, 0, 1920, 1080])
    cw, ch = int(w * s) // 2 * 2, int(h * s) // 2 * 2
    ancho = min(t.get('ancho', 1600), cw)
    alto = int(round(ancho * ch / cw / 2)) * 2
    d = os.path.join(salida, t['id'])
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    tapar = ''
    if t.get('tapar'):
        tx, ty, tw, th = (int(v * s) for v in t['tapar'])
        tapar = f'delogo=x={tx}:y={ty}:w={tw}:h={th},'
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{t['desde']:.3f}", '-i', video, '-t', f"{t['dur']:.3f}",
                    '-vf', f'fps={FPS},{tapar}crop={cw}:{ch}:{int(x * s)}:{int(y * s)},scale={ancho}:{alto}:flags=lanczos',
                    '-q:v', '3', os.path.join(d, '%04d.jpg')], check=True)
    n = len([f for f in os.listdir(d) if f.endswith('.jpg')])
    hechas[t['id']] = {'n': n, 'ancho': ancho, 'alto': alto}
    print(t['id'], n, 'cuadros', f'{ancho}x{alto}')
json.dump(hechas, open(indice, 'w'), indent=1)
with open(os.path.join(salida, 'tomas.js'), 'w') as js:
    js.write('window.TOMAS_ = ' + json.dumps(hechas) + ';\n')
