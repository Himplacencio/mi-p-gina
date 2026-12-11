#!/usr/bin/env python3
"""Dibuja el fondo de vidrio esmerilado de los menús de MoonOS (tema de Plasma «MoonOS Vidrio»).

Sale en moonos/profile/airootfs/usr/share/moonos/vidrio/dialog-background.svg. Plasma lo usa para el menú
de inicio (tecla Windows) y las ventanitas de la barra (calendario, volumen, red…). Es un «FrameSvg»:
esquinas, bordes y centro por separado; Plasma estira los bordes y el centro al tamaño del menú.
El fondo es oscuro y medio transparente: KWin desenfoca lo que hay detrás (efecto «blur»), y así
se ve como vidrio esmerilado. Lleva un borde fino claro, como el canto de un cristal, y una sombra suave.
"""
from pathlib import Path

R = 18                       # radio de las esquinas (y grosor de los bordes del marco)
S = 30                       # sombra alrededor
ARRIBA = ("#2c2670", 0.42)   # color y opacidad del vidrio arriba
ABAJO = ("#100d2a", 0.55)    # … y abajo
BORDE = 0.20                 # opacidad del borde claro
N = 3 * R                    # tamaño del dibujo del marco


def relleno(color):
    return f'fill="{color[0]}" fill-opacity="{color[1]}"'


def linea(o):
    return f'fill="none" stroke="#fff" stroke-opacity="{o:.2f}" stroke-width="1"'


def marco():
    a, b, h = ARRIBA, ABAJO, R - 0.5
    return [
        f'<g id="topleft"><path d="M0,{R} A{R},{R} 0 0 1 {R},0 L{R},{R} Z" {relleno(a)}/>'
        f'<path d="M0.5,{R} A{h},{h} 0 0 1 {R},0.5" {linea(BORDE + 0.08)}/></g>',
        f'<g id="topright"><path d="M{2*R},0 A{R},{R} 0 0 1 {N},{R} L{2*R},{R} Z" {relleno(a)}/>'
        f'<path d="M{2*R},0.5 A{h},{h} 0 0 1 {N-0.5},{R}" {linea(BORDE + 0.08)}/></g>',
        f'<g id="bottomleft"><path d="M0,{2*R} L{R},{2*R} L{R},{N} A{R},{R} 0 0 1 0,{2*R} Z" {relleno(b)}/>'
        f'<path d="M0.5,{2*R} A{h},{h} 0 0 0 {R},{N-0.5}" {linea(BORDE - 0.06)}/></g>',
        f'<g id="bottomright"><path d="M{2*R},{2*R} L{N},{2*R} A{R},{R} 0 0 1 {2*R},{N} Z" {relleno(b)}/>'
        f'<path d="M{N-0.5},{2*R} A{h},{h} 0 0 1 {2*R},{N-0.5}" {linea(BORDE - 0.06)}/></g>',
        f'<g id="top"><rect x="{R}" y="0" width="{R}" height="{R}" {relleno(a)}/>'
        f'<rect x="{R}" y="0" width="{R}" height="1" fill="#fff" fill-opacity="{BORDE + 0.08:.2f}"/></g>',
        f'<g id="bottom"><rect x="{R}" y="{2*R}" width="{R}" height="{R}" {relleno(b)}/>'
        f'<rect x="{R}" y="{N-1}" width="{R}" height="1" fill="#fff" fill-opacity="{BORDE - 0.06:.2f}"/></g>',
        # los lados y el centro llevan el degradado de arriba a abajo (Plasma los estira con el menú)
        f'<g id="left"><rect x="0" y="{R}" width="{R}" height="{R}" fill="url(#lado)"/>'
        f'<rect x="0" y="{R}" width="1" height="{R}" fill="#fff" fill-opacity="{BORDE:.2f}"/></g>',
        f'<g id="right"><rect x="{2*R}" y="{R}" width="{R}" height="{R}" fill="url(#lado)"/>'
        f'<rect x="{N-1}" y="{R}" width="1" height="{R}" fill="#fff" fill-opacity="{BORDE:.2f}"/></g>',
        f'<rect id="center" x="{R}" y="{R}" width="{R}" height="{R}" fill="url(#lado)"/>',
    ] + mascara() + [
        # sin esto Plasma repite (en vez de estirar) los bordes, y el degradado se ve en escalones
        '<rect id="hint-stretch-borders" x="0" y="0" width="1" height="1" fill="none"/>',
    ]


def mascara():
    """Piezas mask-*: dónde desenfoca KWin. Tapan todo el menú (con las esquinas redondas), para que el
    desenfoque llegue hasta el borde y no quede una franja sin desenfocar alrededor."""
    m = 'fill="#000"'
    return [
        f'<path id="mask-topleft" d="M0,{R} A{R},{R} 0 0 1 {R},0 L{R},{R} Z" {m}/>',
        f'<path id="mask-topright" d="M{2*R},0 A{R},{R} 0 0 1 {N},{R} L{2*R},{R} Z" {m}/>',
        f'<path id="mask-bottomleft" d="M0,{2*R} L{R},{2*R} L{R},{N} A{R},{R} 0 0 1 0,{2*R} Z" {m}/>',
        f'<path id="mask-bottomright" d="M{2*R},{2*R} L{N},{2*R} A{R},{R} 0 0 1 {2*R},{N} Z" {m}/>',
        f'<rect id="mask-top" x="{R}" y="0" width="{R}" height="{R}" {m}/>',
        f'<rect id="mask-bottom" x="{R}" y="{2*R}" width="{R}" height="{R}" {m}/>',
        f'<rect id="mask-left" x="0" y="{R}" width="{R}" height="{R}" {m}/>',
        f'<rect id="mask-right" x="{2*R}" y="{R}" width="{R}" height="{R}" {m}/>',
        f'<rect id="mask-center" x="{R}" y="{R}" width="{R}" height="{R}" {m}/>',
    ]


def sombra(x0):
    """Sombra suave alrededor del menú (KWin la dibuja afuera): las piezas shadow-*."""
    o = 0.32
    pasos = (f'<stop offset="0" stop-color="#000" stop-opacity="{o}"/>'
             f'<stop offset="0.45" stop-color="#000" stop-opacity="{o * 0.35:.3f}"/>'
             f'<stop offset="1" stop-color="#000" stop-opacity="0"/>')
    lin = lambda i, x1, y1, x2, y2: f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{pasos}</linearGradient>'
    rad = lambda i, cx, cy: f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="1" fx="{cx}" fy="{cy}">{pasos}</radialGradient>'
    defs = [lin("s-t", 0, 1, 0, 0), lin("s-b", 0, 0, 0, 1), lin("s-l", 1, 0, 0, 0), lin("s-r", 0, 0, 1, 0),
            rad("s-tl", 1, 1), rad("s-tr", 0, 1), rad("s-bl", 1, 0), rad("s-br", 0, 0)]
    piezas = [("shadow-topleft", 0, 0, "s-tl"), ("shadow-top", 1, 0, "s-t"), ("shadow-topright", 2, 0, "s-tr"),
              ("shadow-left", 0, 1, "s-l"), ("shadow-right", 2, 1, "s-r"),
              ("shadow-bottomleft", 0, 2, "s-bl"), ("shadow-bottom", 1, 2, "s-b"), ("shadow-bottomright", 2, 2, "s-br")]
    rects = [f'<rect id="{i}" x="{x0 + cx * S}" y="{cy * S}" width="{S}" height="{S}" fill="url(#{f})"/>'
             for i, cx, cy, f in piezas]
    return defs, rects


def encabezado():
    """widgets/plasmoidheading.svg: la franja de arriba (nombre y buscador) y la de abajo (Aplicaciones,
    Apagar…) del menú. En Breeze son un bloque gris oscuro; aquí son vidrio con una línea fina que las separa."""
    t = 6
    piezas = []
    for pre, linea_abajo in (("header", True), ("footer", False)):
        y0 = 0 if pre == "header" else 3 * t + 4
        for i, (n, cx, cy) in enumerate([("topleft", 0, 0), ("top", 1, 0), ("topright", 2, 0), ("left", 0, 1),
                                         ("center", 1, 1), ("right", 2, 1), ("bottomleft", 0, 2), ("bottom", 1, 2),
                                         ("bottomright", 2, 2)]):
            x, y = cx * t, y0 + cy * t
            fondo = f'<rect x="{x}" y="{y}" width="{t}" height="{t}" fill="#ffffff" fill-opacity="0.035"/>'
            linea = ""
            if linea_abajo and cy == 2:
                linea = f'<rect x="{x}" y="{y + t - 1}" width="{t}" height="1" fill="#ffffff" fill-opacity="0.12"/>'
            if not linea_abajo and cy == 0:
                linea = f'<rect x="{x}" y="{y}" width="{t}" height="1" fill="#ffffff" fill-opacity="0.12"/>'
            piezas.append(f'<g id="{pre}-{n}">{fondo}{linea}</g>')
    piezas.append('<rect id="hint-stretch-borders" x="0" y="0" width="1" height="1" fill="none"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{3 * t}" height="{6 * t + 4}">' + "".join(piezas) + "</svg>\n")


def main():
    x0 = N + 10
    sdefs, srects = sombra(x0)
    lado = (f'<linearGradient id="lado" gradientUnits="userSpaceOnUse" x1="0" y1="{R}" x2="0" y2="{2*R}">'
            f'<stop offset="0" stop-color="{ARRIBA[0]}" stop-opacity="{ARRIBA[1]}"/>'
            f'<stop offset="1" stop-color="{ABAJO[0]}" stop-opacity="{ABAJO[1]}"/></linearGradient>')
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{x0 + 3 * S}" height="{max(N, 3 * S)}">',
           "<defs>", lado, *sdefs, "</defs>", *marco(), *srects, "</svg>"]
    salida = Path(__file__).resolve().parents[1] / "profile/airootfs/usr/share/moonos/vidrio/dialog-background.svg"
    salida.write_text("\n".join(svg) + "\n")
    print(salida)
    cab = salida.with_name("plasmoidheading.svg")
    cab.write_text(encabezado())
    print(cab)


if __name__ == "__main__":
    main()
