#!/usr/bin/env python3
"""Hace la letra «MoonOS Dia» (mayúsculas y números de trazo cortado) que usan el reloj gigante y la pantalla de bloqueo.
Cada letra está dibujada aquí como líneas: M/L x y · H x · V y · A rx ry (arco de elipse: centro x y, grados desde y hasta).

Uso: hacer-letra.py <salida.ttf>        Necesita shapely y fonttools.
"""
import math
import sys
import unicodedata
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.geometry import LineString, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

G = 12.5            # grosor del trazo (la letra mide 100 de alto)
ENTRE = 27          # espacio entre letras
g = G / 2
LETRAS = {
    "A": (90, "M -.1 110 L 45 0 L 90.1 110"),
    "B": (72, f"M 0 {g} H 44 A 22 21.9 44 28.1 -90 90 H 14 M 44 50 A 22 21.9 44 71.9 -90 90 H 0"),
    "C": (84, f"M 84 {g} H 44 A 37.7 43.7 44 50 -90 -270 H 84"),
    "D": (84, f"M 0 {g} H 40 A 37.7 43.7 40 50 -90 90 H 0"),
    "E": (64, f"M 0 {g} H 64 M 0 50 H 50 M 0 {100-g} H 64"),
    "F": (64, f"M 0 {g} H 64 M {g} 100 V 50 H 52"),
    "G": (88, f"M 84 {g} H 44 A 37.7 43.7 44 50 -90 -270 H {88-g} V 50 H 52"),
    "H": (80, f"M {g} 0 V 100 M {80-g} 0 V 100 M 24 50 H 56"),
    "I": (G, f"M {g} 0 V 100"),
    "J": (62, f"M {62-g} 0 V 62 A 27 31.7 28.7 62 0 90 H 0"),
    "K": (74, f"M {g} 0 V 100 M 78.7 -10 L 28 48 L 80.5 110"),
    "L": (62, f"M {g} 0 V {100-g} H 62"),
    "M": (98, f"M {g} 24 V 100 M -6.5 -10 L 49 66 L 104.5 -10 M {98-g} 24 V 100"),
    "N": (80, f"M {g} 24 V 100 M -7.2 -10 L 87.2 110 M {80-g} 0 V 76"),
    "O": (98, "M? A 42.7 43.7 49 50 -38 296"),
    "P": (70, f"M 0 {g} H 42 A 22 21.9 42 28.1 -90 90 H 22 M {g} 32 V 100"),
    "Q": (98, "M? A 42.7 43.7 49 50 -38 296 M 60 66 L 100 110"),
    "R": (74, f"M 0 {g} H 42 A 22 21.9 42 28.1 -90 90 H 22 M {g} 32 V 100 M 41 60 L 76 110"),
    "S": (72, f"M 70 {g} H 28 A 22 21.9 28 28.1 -90 -270 H 44 A 22 21.9 44 71.9 -90 90 H 2"),
    "T": (78, f"M 0 {g} H 78 M 39 27 V 100"),
    "U": (82, f"M {g} 0 V 56 A 34.7 37.7 41 56 180 0 V 0"),
    "V": (90, "M -.1 -10 L 45 100 L 90.1 -10"),
    "W": (124, "M .9 -10 L 33.5 98 L 62 8 L 90.5 98 L 123.1 -10"),
    "X": (82, "M -3.4 -10 L 85.4 110 M 85.4 -10 L 52 35 M 30 65 L -3.4 110"),
    "Y": (84, "M -3.3 -10 L 42 52 L 87.3 -10 M 42 66 V 100"),
    "Z": (76, f"M 2 {g} H 66 L 8 {100-g} H 76"),
    "0": (80, "M? A 33.7 43.7 40 50 -90 270"), "1": (34, f"M 0 {g+8} L {34-g} {g+1} V 100"),
    "2": (70, f"M 2 {g} H 42 A 21.7 21.9 42 28.1 -90 90 H 30 A 21.7 21.9 30 71.9 -90 -180 V {100-g} H 70"),
    "3": (70, f"M 0 {g} H 42 A 21.7 21.9 42 28.1 -90 90 H 18 M 42 50 A 21.7 21.9 42 71.9 -90 90 H 0"),
    "4": (78, f"M 56.5 -10 L 6 68 H 78 M {60} 38 V 100"),
    "5": (70, f"M 66 {g} H {g} V 44 H 40 A 23.7 24.9 40 68.9 -90 90 H 0"),
    "6": (74, f"M 62 {g} H 40 A 33.7 43.7 40 50 -90 -180 V 70 M? A 30.7 25 37 69 0 360"),
    "7": (68, f"M 0 {g} H 60 L 18 110"),
    "8": (74, "M? A 27 21 37 27.2 -90 270 M? A 30.7 24.6 37 69 -90 270"),
    "9": (74, f"M? A 30.7 25 37 31 0 360 M {74-g} 31 V 50 A 33.7 43.7 34 50 0 90 H 12"),
}
SIGNOS = {" ": (34, ""), "-": (34, "M 0 50 H 34"), ":": (G, f"M {g} 26 V 39 M {g} 66 V 79"), ".": (G, f"M {g} 87 V 100"), "·": (G, f"M {g} 44 V 57")}


def arco(rx, ry, cx, cy, a, b):
    n = max(6, int(abs(b - a) / 4))
    return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def trazos(d):
    t, i, lineas = d.split(), 0, []
    while i < len(t):
        c = t[i]; i += 1
        if c == "M?":
            lineas.append([])
        elif c in "ML":
            p = (float(t[i]), float(t[i + 1])); i += 2
            lineas.append([p]) if c == "M" else lineas[-1].append(p)
        elif c == "H":
            lineas[-1].append((float(t[i]), lineas[-1][-1][1])); i += 1
        elif c == "V":
            lineas[-1].append((lineas[-1][-1][0], float(t[i]))); i += 1
        elif c == "A":
            v = [float(x) for x in t[i:i + 6]]; i += 6
            lineas[-1] += arco(*v)
    return lineas


def forma(d):
    fig = []
    for l in trazos(d):
        limpia = [l[0]] + [b for a, b in zip(l, l[1:]) if math.dist(a, b) > .05]
        cerrada = math.dist(limpia[0], limpia[-1]) < .1 and len(limpia) > 8
        if cerrada:       # un anillo: se traza sin costura
            limpia.append(limpia[1])
        fig.append(LineString(limpia).buffer(g, cap_style="flat", join_style="mitre", mitre_limit=3))
    return unary_union(fig).simplify(.03) if fig else None


ESC = 7.0           # 100 unidades del dibujo = 700 de la letra (mayúscula de 700 sobre 1000)


def glifo(fig, corre=0.0):
    pen = TTGlyphPen(None)
    if fig is not None and not fig.is_empty:
        for p in getattr(fig, "geoms", [fig]):
            p = orient(p, sign=1.0)         # con la Y dada vuelta queda en el sentido que pide TrueType
            for anillo in [p.exterior, *p.interiors]:
                q = [(round((x + corre) * ESC), round((100 - y) * ESC)) for x, y in list(anillo.coords)[:-1]]
                pen.moveTo(q[0])
                for a in q[1:]:
                    pen.lineTo(a)
                pen.closePath()
    return pen.glyph()


def main():
    glifos, anchos, mapa = {".notdef": glifo(None)}, {".notdef": (500, 0)}, {}

    def sumar(car, ancho, fig):
        n = f"uni{ord(car):04X}"
        glifos[n] = glifo(fig, ENTRE / 2); anchos[n] = (round((ancho + ENTRE) * ESC), 0); mapa[ord(car)] = n

    for car, (ancho, d) in {**LETRAS, **SIGNOS}.items():
        fig = forma(d)
        if fig is not None:                  # nada sobresale de la línea de arriba ni de la de abajo
            from shapely.geometry import box
            fig = fig.intersection(box(-3, 0, ancho + 3, 100))
        sumar(car, ancho, fig)
        if car.isalpha():
            mapa[ord(car.lower())] = mapa[ord(car)]
    c = {"´": lambda m: LineString([(m - 7, -13), (m + 13, -32)]).buffer(5, cap_style="flat"),
         "`": lambda m: LineString([(m + 7, -13), (m - 13, -32)]).buffer(5, cap_style="flat"),
         "^": lambda m: LineString([(m - 17, -13), (m, -29), (m + 17, -13)]).buffer(5, cap_style="flat", join_style="mitre"),
         "~": lambda m: LineString([(m - 20, -17), (m - 7, -25), (m + 7, -17), (m + 20, -25)]).buffer(4.5, cap_style="flat"),
         "¨": lambda m: unary_union([LineString([(m - 14, -26), (m - 14, -14)]).buffer(5.5, cap_style="flat"), LineString([(m + 14, -26), (m + 14, -14)]).buffer(5.5, cap_style="flat")])}
    for car, tilde in [*[(x, "´") for x in "ÁÉÍÓÚ"], *[(x, "`") for x in "ÀÈ"], *[(x, "^") for x in "ÂÊÔ"], *[(x, "~") for x in "ÃÕÑ"], ("Ü", "¨")]:
        base = unicodedata.normalize("NFD", car)[0]; ancho, d = LETRAS[base]
        sumar(car, ancho, unary_union([forma(d), c[tilde](ancho / 2)])); mapa[ord(car.lower())] = mapa[ord(car)]
    ancho, d = LETRAS["C"]
    sumar("Ç", ancho, unary_union([forma(d), LineString([(52, 104), (44, 122)]).buffer(5, cap_style="flat")])); mapa[ord("ç")] = mapa[ord("Ç")]

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glifos)); fb.setupCharacterMap(mapa); fb.setupGlyf(glifos); fb.setupHorizontalMetrics(anchos)
    fb.setupHorizontalHeader(ascent=960, descent=-170)
    fb.setupNameTable({"familyName": "MoonOS Dia", "styleName": "Regular", "uniqueFontIdentifier": "MoonOSDia-1", "fullName": "MoonOS Dia",
                       "psName": "MoonOSDia-Regular", "version": "Version 1.0", "copyright": "MoonOS", "licenseDescription": "SIL Open Font License 1.1"})
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-170, usWinAscent=960, usWinDescent=170, sCapHeight=700, sxHeight=700, usWeightClass=400)
    fb.setupPost(); fb.save(sys.argv[1])


main()
