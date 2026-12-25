# Pone en el video el audio de otro video que tenga el mismo ritmo (lo pidió el dueño para este). El audio no va en el repositorio.
#   python mismo-audio.py video.mp4 referencia.mp4 salida.mp4 [--tempo 124.58] [--desfase .104] [--hasta 65] [--vuelta 32] [--fin 72]
# La canción se estira para que sus golpes caigan en los nuestros (menos de 0,5 %, no se nota). Desde el golpe «hasta» sigue con ella misma, «vuelta»
# golpes antes: ahí la referencia trae pegado el sonido del logo de TikTok. En el golpe «fin» cierra con un golpe y su eco.
import sys, os, subprocess, tempfile, argparse
import numpy as np
from scipy.signal import resample, butter, sosfilt, fftconvolve
from ritmo import T, DUR
R = 48000
a = argparse.ArgumentParser(); [a.add_argument(x) for x in ('video', 'ref', 'sal')]; [a.add_argument('--' + n, type=float, default=v) for n, v in (('tempo', 124.58), ('desfase', .104), ('hasta', 65), ('vuelta', 32), ('fin', 72), ('pico', -1.6))]; o = a.parse_args()
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', o.ref, '-vn', '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
P = 60 / o.tempo; k = T / P; x = x[round(o.desfase * R):]; x = resample(x[:len(x) // 2 * 2], round(len(x) // 2 * 2 * k))          # desde aquí, el golpe n está en n * T
N = round(DUR * R) + 1; s = np.zeros((N, 2)); g = lambda n: round(n * T * R); c = round(.012 * R); w = .5 - .5 * np.cos(np.pi * np.arange(c) / c)
# empalme: se busca, muy cerca de donde toca, el punto en que las dos ondas calzan mejor
h, v = g(o.hasta) - round(.02 * R), g(o.vuelta); m = x.mean(1); q = m[h - R // 2:h]; d = max(range(-400, 401), key=lambda e: float(np.dot(q, m[h - R // 2 - v + e:h - v + e]))); print('empalme: %d muestras de ajuste, parecido %.2f' % (d, np.corrcoef(q, m[h - R // 2 - v + d:h - v + d])[0, 1]))
s[:h] = x[:h]; f = g(o.fin) + round(.16 * R); s[h:f] = x[h - v + d:f - v + d]; s[h:h + c] = x[h:h + c] * (1 - w)[:, None] + x[h - v + d:h - v + d + c] * w[:, None]
# el cierre: el último golpe se apaga solo y queda su eco
z = round(.22 * R); y = x[f - v + d:f - v + d + z] * (.5 + .5 * np.cos(np.pi * np.arange(z) / z))[:, None]; s[f:f + z] = y; s[f + z:] = 0
az = np.random.default_rng(7); n = round(1.5 * R); e = az.normal(size=(n, 2)) * np.exp(-np.arange(n) / R / .24)[:, None]; e = sosfilt(butter(2, [260, 6500], 'bandpass', fs=R, output='sos'), e, axis=0); e /= np.sqrt((e ** 2).sum(0))
u = g(o.fin) - round(.02 * R); z2 = np.zeros((N, 2)); z2[u:f + z] = s[u:f + z]; s += .55 * fftconvolve(z2, e, axes=0)[:N]
s[:480] *= np.linspace(0, 1, 480)[:, None]; j = round(.12 * R); s[-j:] *= np.linspace(1, 0, j)[:, None]
s *= 10 ** (o.pico / 20) / np.abs(resample(s, len(s) * 4)).max()          # el pico de verdad (entre muestras), para que no se sature al comprimir
with tempfile.TemporaryDirectory() as t:
    w = os.path.join(t, 'a.f32'); s.astype(np.float32).tofile(w)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o.video, '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', o.sal], check=True)
