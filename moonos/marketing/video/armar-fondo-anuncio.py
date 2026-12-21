#!/usr/bin/env python3
# Arma el audio de fondo del video «MoonOS, con Luna» con el fondo del anuncio de referencia SIN la voz
# (separado con demucs: python3 -m demucs --two-stems=vocals -n htdemucs ref.wav → no_vocals.wav).
#
# Cada escena de MoonOS toma la parte del fondo original de la escena que le corresponde (con sus «whoosh»,
# clics y teclado), con un fundido corto en cada corte. Además pone el clic del original («Send», 17,9 s) en
# los clics de MoonOS. Pedido del dueño (21 de diciembre de 2026). El audio no se guarda en el repositorio.
#
# Uso: python3 armar-fondo-anuncio.py <no_vocals.wav> <salida.wav>
import subprocess, sys
import numpy as np

SR = 44100
# (segundo en MoonOS, segundo en el original): desde ese corte, MoonOS usa el fondo del original desde ahí
CORTES = [(0.0, 0.0), (5.9, 5.55), (10.1, 10.3), (15.8, 20.4), (28.9, 39.6), (31.8, 42.3),
          (51.6, 64.8), (54.0, 66.2), (61.4, 75.0)]
DUR = 68.0
FIN_ORIGINAL = 82.5          # después viene el cierre de TikTok: ningún corte llega hasta ahí
CLIC = (17.82, 18.12)        # el clic en «Send» del original
CLICS_MOONOS = [14.8, 40.1, 50.5]   # «Enviar» de Luna, «Mi juego va lento» y «Hacerlo»
FUNDIDO = 0.12

def leer(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()

def main(entrada, salida):
    x = leer(entrada)
    n = int(DUR * SR)
    y = np.zeros((n, 2), np.float32)
    f = int(FUNDIDO * SR)
    for i, (t, o) in enumerate(CORTES):
        fin = CORTES[i + 1][0] if i + 1 < len(CORTES) else DUR
        largo = int((fin - t) * SR) + f
        a = int(o * SR)
        trozo = x[a:a + largo].copy()
        if len(trozo) < largo:
            trozo = np.pad(trozo, ((0, largo - len(trozo)), (0, 0)))
        rampa = np.linspace(0, 1, f, dtype=np.float32)[:, None]
        if i > 0:
            trozo[:f] *= rampa
        trozo[-f:] *= rampa[::-1]
        b = int(t * SR)
        m = min(largo, n - b)
        y[b:b + m] += trozo[:m]
    clic = x[int(CLIC[0] * SR):int(CLIC[1] * SR)].copy()
    clic *= np.linspace(1, 0, len(clic), dtype=np.float32)[:, None] ** .5
    for t in CLICS_MOONOS:
        b = int(t * SR)
        y[b:b + len(clic)] += clic * .9
    # fundido final
    g = int(1.2 * SR)
    y[-g:] *= np.linspace(1, 0, g, dtype=np.float32)[:, None]
    y = np.clip(y, -1, 1)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', salida],
                   input=y.tobytes(), check=True)
    print('Listo:', salida)

if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Uso: python3 armar-fondo-anuncio.py <no_vocals.wav> <salida.wav>')
    main(*sys.argv[1:])
