"""Fondo musical suave (propio, sin derechos de terceros): acordes de piano eléctrico con eco.
Uso: python3 musica.py salida.wav [segundos]"""
import sys, wave, numpy as np
SR = 44100; DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 31
t = np.arange(int(SR * DUR)) / SR; mezcla = np.zeros_like(t)
def nota(f, ini, largo, vol):
    n = int(largo * SR); tt = np.arange(n) / SR
    env = (1 - np.exp(-tt * 60)) * np.exp(-tt * 1.6)
    onda = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 4) + 0.08 * np.sin(6 * np.pi * f * tt)
    a = int(ini * SR); b = min(len(mezcla), a + n)
    if b > a: mezcla[a:b] += (onda * env * vol)[:b - a]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
acordes = [[48, 55, 64, 71], [45, 52, 60, 67], [41, 48, 57, 64], [43, 50, 59, 62]]  # Cmaj7 Am7 Fmaj7 G6
paso = 3.75
for k in range(int(DUR / paso) + 1):
    ac = acordes[k % 4]; ini = k * paso
    for j, m in enumerate(ac):
        nota(hz(m), ini + j * 0.12, 4.5, 0.10)
    for j, m in enumerate([ac[2] + 12, ac[3] + 12, ac[1] + 12, ac[3] + 12]):   # arpegio suave arriba
        nota(hz(m), ini + 0.9 * (j + 1) - 0.4, 2.0, 0.045)
eco = mezcla.copy()
for d, g in ((0.31, 0.35), (0.62, 0.18), (0.93, 0.09)):
    s = int(d * SR); eco[s:] += mezcla[:-s] * g
eco *= np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 2.5, 0, 1)
eco = eco / np.abs(eco).max() * 0.5
st = np.stack([eco, np.roll(eco, int(0.012 * SR))], 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok")
