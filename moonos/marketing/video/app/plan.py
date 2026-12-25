# Qué cuadros 3D hay que dibujar y cómo repartirlos: python plan.py --partes 20 --parte 3 [--fps 60] [--solo ronda,fila]   →  «toma tiempo,tiempo,…», una línea por toma
import sys, math
from ritmo import T, DUR
TOMAS = [('lente', 8 * T, 4.60, 1.3), ('esquina', 4.60, 5.10, .7), ('atras', 5.10, 5.82, 1.2), ('dia', 5.82, 16 * T, 1.1), ('ronda', 7.52, 24 * T, 1.), ('abanico', 24 * T, 30 * T, 1.), ('fila', 36 * T, 40 * T, 1.), ('gesto', 40 * T, 44 * T, 1.1), ('regalo', 64 * T, DUR, .9)]     # nombre, desde, hasta y cuánto cuesta cada cuadro


def cuadros(fps=60, solo=None):
    p = 60 // fps; return [(n, k, c) for n, a, z, c in TOMAS if not solo or n in solo for k in range(math.ceil((a - 1e-4) * 60), math.ceil(z * 60)) if k % p == 0]


if __name__ == '__main__':
    A = sys.argv[1:]; op = {A[i][2:]: A[i + 1] for i in range(0, len(A) - 1, 2)}; F = cuadros(int(op.get('fps', 60)), op.get('solo', '').split(',') if op.get('solo') else None)
    P, i = int(op.get('partes', 1)), int(op.get('parte', 0)); total = sum(c for *_, c in F); mio, s = {}, 0
    for n, k, c in F:
        if min(P - 1, int((s + c / 2) / total * P)) == i: mio.setdefault(n, []).append('%.4f' % (k / 60))
        s += c
    print('\n'.join('%s %s' % (n, ','.join(t)) for n, t in mio.items()))
