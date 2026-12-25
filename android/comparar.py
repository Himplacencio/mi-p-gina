"""Compara dos capturas sin comprimir de `adb exec-out screencap`: qué parte de la pantalla cambió (0 a 100).
Uso: comparar.py antes ahora   |   comparar.py --punto x y captura  (color de un punto: r g b)
     comparar.py --png captura salida.png
     comparar.py --franja y0 y1 antes ahora  (qué parte cambió entre esas dos alturas, a los lados de la isla; FINO=10 nota también un gris sobre negro)
     comparar.py --sobra limpia captura  (cuánto hay arriba a la izquierda, en el inicio, además de nuestra hora: más de 60 es la barra de Android)
     comparar.py --asoma antes captura  (1 si se ve la barra de Android encima de la de MoonOS en el inicio)"""
import os, struct, sys, zlib


def lee(f):
    b = open(f, "rb").read()
    if len(b) < 16: return 0, 0, b""
    w, h = struct.unpack("<II", b[:8])
    return w, h, b[len(b) - w * h * 4:]


if sys.argv[1] == "--punto":
    x, y = int(sys.argv[2]), int(sys.argv[3]); w, h, p = lee(sys.argv[4]); i = (y * w + x) * 4
    print(*p[i:i + 3])
elif sys.argv[1] == "--asoma":          # en x=30 y no más al borde: en Android 8 el celular virtual deja una franja negra a cada lado. Su velo oscurece el fondo, pero el centro de la isla sigue negro (si fuera nuestro panel, los dos puntos serían iguales)
    def luz(c, x, y): w, h, p = c; i = (y * w + x) * 4; return sum(p[i:i + 3]) / 3
    a, b = lee(sys.argv[2]), lee(sys.argv[3]); print(int(bool(a[2] and b[2]) and luz(b, 30, 20) < .75 * luz(a, 30, 20) and luz(b, 30, 20) - luz(b, 540, 50) > 20))
elif sys.argv[1] == "--franja":          # cuánto cambió una franja (0 a 100), sin contar la mitad del centro, donde está la isla, que se mueve con la música
    y0, y1 = int(sys.argv[2]), int(sys.argv[3]); (w, h, a), (w2, h2, b) = lee(sys.argv[4]), lee(sys.argv[5])
    if (w, h) != (w2, h2) or not a: print(100); sys.exit()
    puntos = [(y * w + x) * 4 for y in range(y0, y1, 3) for x in [*range(30, w // 4, 3), *range(w * 3 // 4, w - 30, 3)]]
    print(round(100 * sum(max(abs(a[i + c] - b[i + c]) for c in range(3)) > int(os.environ.get("FINO", 24)) for i in puntos) / len(puntos), 1))
elif sys.argv[1] == "--sobra":          # a la izquierda de la isla solo va nuestra hora: cuenta los puntos blancos que hay fuera de su lugar (la hora de Android, sus íconos o el nombre de la app de un aviso). No importa si cambia el minuto ni la señal
    (w, h, a), (w2, h2, b) = lee(sys.argv[2]), lee(sys.argv[3])
    if (w, h) != (w2, h2) or not a: print(9999); sys.exit()
    negro = lambda x: all(max(a[(y * w + x + d) * 4:(y * w + x + d) * 4 + 3]) < 14 for y in (24, 60) for d in range(0, 24, 4)); isla = next((x for x in range(90, w // 2, 4) if negro(x)), w // 3) - 16
    blancos = lambda p: [x for y in range(6, 78) for x in range(24, isla) if min(p[(y * w + x) * 4:(y * w + x) * 4 + 3]) > 205]
    hora = blancos(a); print(sum(not min(hora) - 20 <= x <= max(hora) + 20 for x in blancos(b)) if hora else 9999)
elif sys.argv[1] == "--png":
    w, h, p = lee(sys.argv[2]); t = lambda n, d: struct.pack(">I", len(d)) + n + d + struct.pack(">I", zlib.crc32(n + d))
    if p: open(sys.argv[3], "wb").write(b"\x89PNG\r\n\x1a\n" + t(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + t(b"IDAT", zlib.compress(b"".join(b"\0" + p[y * w * 4:(y + 1) * w * 4] for y in range(h)), 5)) + t(b"IEND", b""))
else:
    (w, h, a), (w2, h2, b) = lee(sys.argv[1]), lee(sys.argv[2])
    if (w, h) != (w2, h2) or not a: print(100); sys.exit()
    puntos = [(y * w + x) * 4 for y in range(4, h, 16) for x in range(4, w, 16)]
    print(round(100 * sum(max(abs(a[i + c] - b[i + c]) for c in range(3)) > 10 for i in puntos) / len(puntos)))
