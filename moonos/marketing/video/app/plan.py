# Qué cuadros 3D hay que dibujar y cómo repartirlos: python plan.py --partes 20 --parte 3 [--fps 60] [--solo ronda,fila]   →  «toma tiempo,tiempo,…», una línea por toma
import sys, math
from ritmo import T, DUR, rejilla
TOMAS = [('lente', 8 * T, 4.60, 2.6), ('esquina', 4.60, 5.10, 2.2), ('atras', 5.10, 5.82, 2.2), ('dia', 5.82, 16 * T, 1.8), ('ronda', 7.52, 9.0, .75), ('ronda', 9.0, 10.1, 1.6), ('ronda', 10.1, 24 * T, .95), ('abanico', 24 * T, 13.0, .95),
         ('abanico', 13.0, 30 * T, 1.7), ('fila', 36 * T, 40 * T, 1.3), ('gesto', 40 * T, 20.8, 1.), ('gesto', 20.8, 44 * T, .5), ('regalo', 64 * T, DUR, 1.1)]     # nombre, desde, hasta y cuánto cuesta cada cuadro (medido)


def cuadros(fps=60, solo=None):
    G = rejilla(fps); p = G // fps; return [(n, k, c) for n, a, z, c in TOMAS if not solo or n in solo for k in range(math.ceil((a - 1e-4) * G), math.ceil(z * G)) if k % p == 0]


if __name__ == '__main__':
    A = sys.argv[1:]; op = {A[i][2:]: A[i + 1] for i in range(0, len(A) - 1, 2)}; fps = int(op.get('fps', 60)); F = cuadros(fps, op.get('solo', '').split(',') if op.get('solo') else None)
    P, i = int(op.get('partes', 1)), int(op.get('parte', 0)); total = sum(c for *_, c in F); mio, s = {}, 0
    for n, k, c in F:
        if min(P - 1, int((s + c / 2) / total * P)) == i: mio.setdefault(n, []).append('%.5f' % (k / rejilla(fps)))
        s += c
    print('\n'.join('%s %s' % (n, ','.join(t)) for n, t in mio.items()))
