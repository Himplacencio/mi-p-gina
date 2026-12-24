"""Compara dos capturas sin comprimir de `adb exec-out screencap`: qué parte de la pantalla cambió (0 a 100).
Uso: comparar.py antes ahora   |   comparar.py --punto x y captura  (color de un punto: r g b)"""
import struct, sys


def lee(f):
    b = open(f, "rb").read()
    if len(b) < 16: return 0, 0, b""
    w, h = struct.unpack("<II", b[:8])
    return w, h, b[len(b) - w * h * 4:]


if sys.argv[1] == "--punto":
    x, y = int(sys.argv[2]), int(sys.argv[3]); w, h, p = lee(sys.argv[4]); i = (y * w + x) * 4
    print(*p[i:i + 3])
else:
    (w, h, a), (w2, h2, b) = lee(sys.argv[1]), lee(sys.argv[2])
    if (w, h) != (w2, h2) or not a: print(100); sys.exit()
    puntos = [(y * w + x) * 4 for y in range(4, h, 16) for x in range(4, w, 16)]
    print(round(100 * sum(max(abs(a[i + c] - b[i + c]) for c in range(3)) > 10 for i in puntos) / len(puntos)))
