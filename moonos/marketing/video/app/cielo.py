# El cielo que anochece en cámara rápida (de 5,2 a 7,9 s del video). Se calcula con ruido: no es una filmación.
#   python cielo.py <carpeta> [ancho=720] [cuadros por segundo=30: mejor los mismos del video]
import sys, os, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
SAL = sys.argv[1]; AN = int(sys.argv[2]) if len(sys.argv) > 2 else 720; FPS = int(sys.argv[3]) if len(sys.argv) > 3 else 30; AL = AN * 16 // 9; T0, T1 = 5.2, 7.9
az = np.random.default_rng(23); N = 128; RUIDO = az.random((8, N, N), dtype=np.float32)


def ruido(x, y, z):
    """Ruido suave que se repite: x e y en el plano de las nubes, z es el tiempo."""
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0).astype(np.float32), (y - y0).astype(np.float32); fx, fy = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    k = int(np.floor(z)); fz = z - k; fz = fz * fz * (3 - 2 * fz); a, b = RUIDO[k % 8], RUIDO[(k + 1) % 8]; x0 %= N; y0 %= N; x1, y1 = (x0 + 1) % N, (y0 + 1) % N
    def cara(r): return (r[y0, x0] * (1 - fx) + r[y0, x1] * fx) * (1 - fy) + (r[y1, x0] * (1 - fx) + r[y1, x1] * fx) * fy
    return cara(a) * (1 - fz) + cara(b) * fz


def nubes(x, y, t, n=6):
    v, a, s = 0, .5, 0
    for i in range(n): v = v + a * ruido(x * 2 ** i + 17.3 * i, y * 2 ** i + 5.1 * i, t * (1 + .5 * i) + i * 1.7); s += a; a *= .54
    return v / s


def color(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) ** 2.2
# momento: (cielo arriba, cielo al medio, horizonte, nube con luz, nube en sombra, cuánta nube)
MOMENTOS = [(5.2, '#8e98a8', '#c9c0b4', '#ffd9a0', '#fff0d8', '#7f848f', .50), (6.0, '#6f83a8', '#cfa98f', '#ffb35c', '#ffd2a0', '#6a6e80', .50), (6.4, '#3f5f9e', '#7f7fb4', '#ff9a63', '#f2a9b8', '#46507a', .48), (6.75, '#17386e', '#2f5488', '#f0703c', '#7d7fa8', '#1e2c50', .46), (7.1, '#0a1f4c', '#163a6c', '#8c3a3a', '#3b4470', '#101c3a', .40), (7.5, '#070d2c', '#0f1f4a', '#3a1f3c', '#5a3344', '#0c1230', .40), (7.9, '#050820', '#0a1436', '#241634', '#4a2c40', '#090d26', .40)]
def momento(t):
    i = max(j for j in range(len(MOMENTOS)) if MOMENTOS[j][0] <= t or j == 0); a = MOMENTOS[i]; b = MOMENTOS[min(i + 1, len(MOMENTOS) - 1)]; u = 0 if a is b else min(1, max(0, (t - a[0]) / (b[0] - a[0]))); u = u * u * (3 - 2 * u)
    return [color(p) * (1 - u) + color(q) * u if isinstance(p, str) else p * (1 - u) + q * u for p, q in zip(a[1:], b[1:])]


def cuadro(n):
    t = T0 + n / FPS; arriba, medio, hor, luz, sombra, cuanta = momento(t); y, x = np.mgrid[0:AL, 0:AN].astype(np.float32); x = (x / AN - .5) * 1.1; e = 1 - y / AL; h0 = .13; h = np.clip((e - h0) / (1 - h0), 0, 1)
    c = medio * (1 - h[..., None] ** .8) + arriba * h[..., None] ** .8; g = np.exp(-h / .13)[..., None]; c = c * (1 - g) + hor * g
    # las nubes van en un techo plano que se aleja hacia el horizonte
    d = 1 / (h * 1.25 + .10); px, py = x * d * 2.1 + 40, d * 1.9 + 60 - (t - T0) * 1.35; mov = (t - T0) * .9; w = nubes(px * .7, py * .7, mov * .5, 3) - .5; px, py = px + w * 1.1, py + w * 1.1
    q = nubes(px, py, mov); q2 = nubes(px, py - .22, mov); den = np.clip((q - (1 - cuanta)) / .17 + .35, 0, 1); den = den * den * (3 - 2 * den); bri = np.clip(.52 + (q - q2) * 4.2, 0, 1) * np.clip(1.25 - den * .55, 0, 1)
    den *= np.clip(h / .05, 0, 1) * .96; nu = sombra * (1 - bri[..., None]) + luz * bri[..., None]; nu = nu * (1 - g * .55) + hor * g * .55; c = c * (1 - den[..., None]) + nu * den[..., None]
    noche = min(1, max(0, (t - 6.9) / .6))                                   # las estrellas
    if noche:
        r = np.random.default_rng(5); m = 260; sx, sy = r.integers(2, AN - 2, m), r.integers(2, int(AL * .8), m); sb = r.random(m) ** 3 * noche * (1 - den[sy, sx]); c[sy, sx] += sb[:, None] * .9
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): c[sy + a, sx + b] += sb[:, None] * .25
    # los cerros, abajo
    for k, (alto, am, os_) in enumerate(((.150, .030, .55), (.105, .022, .22))):
        f = alto + am * (sum(np.sin(x[0] * (3.1 + 4 * j) * (1 + k * .3) + 2.3 * j + 4 * k) / (1.6 ** j) for j in range(6))) * .5; m = np.clip((f[None, :] - e) * AL / 1.5 + .5, 0, 1)[..., None]; c = c * (1 - m) + (hor * .10 + arriba * .16) * os_ * m
    im = np.clip(c, 0, 1) ** (1 / 2.2) + np.random.default_rng(n).normal(0, .004, (AL, AN, 1)); Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(SAL, '%05d.jpg' % (n + 1)), quality=94)


if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True); k = round((T1 - T0) * FPS)
    with ProcessPoolExecutor() as ex: list(ex.map(cuadro, range(k)))
    print(k, 'cuadros de cielo')
