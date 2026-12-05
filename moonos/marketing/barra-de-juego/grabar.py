"""Graba la barra de juego (repositorio barra-de-juego) en una pantalla virtual, con datos de ejemplo.
Antes: Xvfb :77 -screen 0 1920x1080x24 y la barra en segundo plano:
  DISPLAY=:77 BARRA_PRUEBA=1 BARRA_FONDO=juego.png python3 barra.py --fondo
Uso: python3 grabar.py salida.mp4   (imprime los segundos de cada parte, que usa montar.py)"""
import subprocess, time, math, os, sys
env = dict(os.environ, DISPLAY=":77")
B = ["python3", os.environ.get("BARRA", "barra.py")]   # BARRA=ruta/a/barra.py
def xd(*a): subprocess.run(["xdotool", *map(str, a)], env=env)
pos = [1900, 1060]
def mover(x, y, dur=0.6):
    x0, y0 = pos; n = max(2, int(dur * 60))
    for i in range(1, n + 1):
        t = i / n; e = 1 - (1 - t) ** 3
        xd("mousemove", int(x0 + (x - x0) * e), int(y0 + (y - y0) * e)); time.sleep(dur / n)
    pos[:] = [x, y]
def clic(): xd("click", 1)
xd("mousemove", *pos)
rec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "x11grab", "-framerate", "30", "-draw_mouse", "1",
                        "-video_size", "1920x1080", "-i", ":77", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
                        "-pix_fmt", "yuv420p", sys.argv[1]], env=env, stdin=subprocess.PIPE)
marcas = {}
t0 = time.time(); m = lambda k: marcas.__setitem__(k, round(time.time() - t0, 2))
time.sleep(2.0); m("abrir"); subprocess.run(B, env=env); time.sleep(2.5)
m("pestanas"); mover(868, 57, 0.8); time.sleep(0.4); clic(); time.sleep(1.2); clic(); time.sleep(1.3)
m("clip"); mover(786, 300, 0.8); time.sleep(0.3); clic(); time.sleep(2.2)
m("captura"); mover(959, 300, 0.5); time.sleep(0.3); clic(); time.sleep(1.8)
m("audio"); mover(1552, 367, 0.8); time.sleep(0.3); xd("mousedown", 1)
mover(1700, 367, 1.0); time.sleep(0.2); xd("mouseup", 1); time.sleep(0.8)
m("mic"); mover(1347, 57, 0.7); time.sleep(0.3); clic(); time.sleep(1.2); clic(); time.sleep(1.2)
m("cerrar"); mover(1900, 1060, 0.4); subprocess.run(B, env=env); time.sleep(2.0)
m("fin"); rec.communicate(b"q"); print(marcas)
