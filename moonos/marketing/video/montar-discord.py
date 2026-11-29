"""Video vertical «MoonOS ya tiene servidor de Discord», con la voz voz-discord.mp3.

Escenas de discord.html: título, el servidor (canales), qué puedes hacer y «únete».
Uso: python3 montar-discord.py [salida.mp4]
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'moonos-discord-tiktok.mp4')
FPS = 30
ESCENAS = [('titulo', 4.1), ('servidor', 4.9), ('hacer', 7.4), ('unete', 3.1)]   # calzan con voz-discord.mp3
TMP = tempfile.mkdtemp(prefix='discord-')

jobs, k = [], 0
for escena, dur in ESCENAS:
    for i in range(round(dur * FPS)):
        jobs.append({'escena': escena, 't': i / FPS, 'out': f'{TMP}/f_{k:05d}.png'}); k += 1
json.dump(jobs, open(f'{TMP}/jobs.json', 'w'))
node = """const { chromium } = require('playwright'); const jobs = require(process.argv[1]);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + process.argv[2]); await p.evaluate(() => window.listo); await p.waitForTimeout(400);
  for (const j of jobs) { await p.evaluate(([e, t]) => window.render(e, t), [j.escena, j.t]); await p.screenshot({ path: j.out }); }
  await b.close(); })();"""
subprocess.run(['node', '-e', node, f'{TMP}/jobs.json', os.path.join(HERE, 'discord.html')], check=True)
total = sum(d for _, d in ESCENAS)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{TMP}/f_%05d.png',
                '-i', os.path.join(HERE, 'voz-discord.mp3'), '-t', str(total),
                '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
                '-movflags', '+faststart', OUT], check=True)
print(f'Video: {OUT} ({total:.1f} s)')
