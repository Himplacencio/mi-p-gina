"""Dibuja el logo de MoonOS («Creciente») y el ícono de Cenit («Cometa»), los que eligió el dueño el 28 de diciembre de 2026.
Son dibujos propios. Deja los originales en moonos/iconos/logos/ (.svg) y los PNG donde los usa el sistema y la página.

Uso: python3 moonos/iconos/hacer-logos.py      (necesita Node con Playwright, para dibujar los SVG con Chromium)

Los íconos van en PNG y no en SVG: el dibujante de SVG de Qt no sabe recortar ni hacer sombras, y saldrían sin brillo."""
import json, math, os, subprocess, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
SIS = os.path.join(RAIZ, "moonos/profile/airootfs/usr/share")


def pol(cx, cy, r, g):
    a = math.radians(g)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def cuadro(c=256, r=224, n=5.0, k=240):
    """El cuadrado de esquinas suaves (superelipse) de los dos íconos."""
    p = []
    for i in range(k):
        a, b = math.cos(2 * math.pi * i / k), math.sin(2 * math.pi * i / k)
        p.append(f"{c + r * math.copysign(abs(a) ** (2 / n), a):.2f},{c + r * math.copysign(abs(b) ** (2 / n), b):.2f}")
    return "M" + "L".join(p) + "Z"


def creciente(cx, cy, r, dx, dy, r2):
    """Una luna creciente en un solo trazo: el círculo «r» con un mordisco del círculo «r2»."""
    d = math.hypot(dx, dy)
    a = (r * r - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(r * r - a * a)
    ux, uy = dx / d, dy / d
    p = (cx + a * ux - h * uy, cy + a * uy + h * ux)
    q = (cx + a * ux + h * uy, cy + a * uy - h * ux)
    return f"M{q[0]:.2f},{q[1]:.2f}A{r:g},{r:g} 0 1 0 {p[0]:.2f},{p[1]:.2f}A{r2:g},{r2:g} 0 1 1 {q[0]:.2f},{q[1]:.2f}Z"


FILTROS = '''<filter id="b12" x="-80%" y="-80%" width="260%" height="260%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="12"/></filter>
<filter id="b34" x="-150%" y="-150%" width="400%" height="400%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="34"/></filter>'''


def ficha(arriba, medio, abajo, defs, dentro, chico=False):
    """El fondo casi negro con borde de luz. En los tamaños chicos ocupa todo el lugar y no lleva sombra."""
    f = cuadro(r=250 if chico else 224)
    sombra = "" if chico else ' filter="url(#sombra)"'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512"><defs>{FILTROS}
<filter id="sombra" x="-20%" y="-20%" width="140%" height="150%" color-interpolation-filters="sRGB"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#000" flood-opacity=".38"/></filter>
<clipPath id="corte"><path d="{f}"/></clipPath>
<linearGradient id="fondo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{arriba}"/><stop offset=".55" stop-color="{medio}"/><stop offset="1" stop-color="{abajo}"/></linearGradient>
<linearGradient id="borde" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".42"/><stop offset=".35" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity=".07"/></linearGradient>
{defs}</defs>
<path d="{f}" fill="url(#fondo)"{sombra}/><g clip-path="url(#corte)">{dentro}</g>
<path d="{f}" fill="none" stroke="url(#borde)" stroke-width="{10 if chico else 3}"/></svg>'''


def logo_cenit(chico=False):
    """Cometa: una C hecha de luz, que da la vuelta y llega arriba."""
    cx, cy, R = (250, 258, 146) if chico else (256, 262, 124)
    gordo = 1.35 if chico else 1
    n, ini, fin, noche = 240, 46, 316, (17, 20, 31)

    def color(t):
        c = (92 + 163 * t ** 1.6, 140 + 115 * t ** 1.3, 255)
        m = (.5 if chico else .34) + (.5 if chico else .66) * min(1, t * 1.4) ** 1.1
        return "#%02x%02x%02x" % tuple(int(noche[j] + (c[j] - noche[j]) * m) for j in range(3))

    pts = [(ini + (fin - ini) * k / (n - 1), (9 + 22 * (k / (n - 1)) ** .85) * gordo) for k in range(n)]
    x0, y0 = pol(cx, cy, R, ini)
    cola = f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="{9 * gordo:.1f}" fill="{color(0)}"/>'
    for k in range(n - 1):
        (a, ra), (b, rb) = pts[k], pts[k + 1]
        b += 1.2 if k < n - 2 else 0          # los tramos se pisan un poco: así no se ven las uniones
        p = [pol(cx, cy, R - ra, a), pol(cx, cy, R + ra, a), pol(cx, cy, R + rb, b), pol(cx, cy, R - rb, b)]
        cola += '<path d="M' + "L".join(f"{x:.2f},{y:.2f}" for x, y in p) + f'Z" fill="{color(k / (n - 1))}"/>'
    x, y = pol(cx, cy, R, fin)
    return ficha("#22263a", "#12151f", "#090a10", "",
                 f'<circle cx="{cx}" cy="{cy}" r="112" fill="#2f6bff" opacity=".20" filter="url(#b34)"/>'
                 f'<g opacity=".55" filter="url(#b12)">{cola}</g>{cola}'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{46 * gordo:.0f}" fill="#a9c8ff" filter="url(#b12)"/>'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{33 * gordo:.0f}" fill="#fff"/>', chico)


LUZ = '<linearGradient id="luz" x1="0" y1=".1" x2=".8" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#dfe4f2"/><stop offset="1" stop-color="#8d9ac0"/></linearGradient>'
OSCURO = '<radialGradient id="oscuro" cx=".7" cy=".3" r=".8"><stop offset="0" stop-color="#232a42"/><stop offset="1" stop-color="#121626"/></radialGradient>'


def luna(k=1.0, cx=256, cy=256, disco=True, halo=.22):
    """La luna creciente con volumen; «disco» es la parte en sombra, que apenas se ve."""
    p = creciente(cx, cy, 142 * k, 62 * k, -40 * k, 122 * k)
    return (f'<circle cx="{cx}" cy="{cy}" r="{150 * k:g}" fill="#3f6fff" opacity="{halo}" filter="url(#b34)"/>'
            + (f'<circle cx="{cx}" cy="{cy}" r="{141 * k:g}" fill="url(#oscuro)"/>' if disco else "")
            + f'<path d="{p}" fill="#9db9ff" opacity=".7" filter="url(#b12)"/><path d="{p}" fill="url(#luz)"/>')


def logo_moonos(chico=False):
    return ficha("#1b2136", "#0d101c", "#06070c", LUZ + OSCURO, luna(1.22 if chico else 1), chico)


def luna_sola(ancho=512, alto=512, k=1.35, estrellas=False):
    """Sin la ficha, para la pantalla de carga y el instalador."""
    cielo = ""
    if estrellas:
        import random
        random.seed(8)
        cielo = f'<rect width="{ancho}" height="{alto}" fill="url(#cielo)"/>' + "".join(
            f'<circle cx="{random.uniform(0, ancho):.0f}" cy="{random.uniform(0, alto):.0f}" r="{random.choice([.8, 1, 1.5])}" fill="#fff" opacity="{random.uniform(.2, .7):.2f}"/>'
            for _ in range(70))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}"><defs>{FILTROS}{LUZ}{OSCURO}'
            f'<linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2136"/><stop offset=".55" stop-color="#0d101c"/><stop offset="1" stop-color="#06070c"/></linearGradient></defs>'
            f'{cielo}{luna(k, ancho // 2, alto // 2, disco=estrellas, halo=.3)}</svg>')


def luna_barra():
    """La del botón del menú: una sola tinta, y Plasma la pinta del color de las letras de la barra."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 22 22" width="22" height="22"><style type="text/css" id="current-color-scheme">'
            '.ColorScheme-Text{color:#fcfcfc}</style><path class="ColorScheme-Text" fill="currentColor" d="'
            + creciente(11.2, 11, 8.4, 3.67, -2.37, 7.2) + '"/></svg>\n')


def dibujar(trabajos):
    """Cada trabajo: (svg, ancho, alto, salida). Todos con el mismo Chromium."""
    with tempfile.TemporaryDirectory() as tmp:
        lista = []
        for i, (svg, w, h, salida) in enumerate(trabajos):
            os.makedirs(os.path.dirname(salida), exist_ok=True)
            html = os.path.join(tmp, f"{i}.html")
            with open(html, "w", encoding="utf-8") as f:
                f.write(f'<meta charset="utf-8"><style>body{{margin:0}}svg{{display:block;width:{w}px;height:{h}px}}</style>{svg}')
            lista.append([html, w, h, salida])
        js = os.path.join(tmp, "dibujar.js")
        with open(js, "w", encoding="utf-8") as f:
            f.write("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();for(const [f,w,h,s] of " + json.dumps(lista)
                    + "){const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://'+f);await p.screenshot({path:s,omitBackground:true});await p.close()}await b.close()})()")
        subprocess.run(["node", js], check=True)


def main():
    svgs = {"cenit": logo_cenit(), "cenit-chico": logo_cenit(True), "moonos": logo_moonos(), "moonos-chico": logo_moonos(True)}
    for n, s in svgs.items():
        with open(os.path.join(AQUI, "logos", n + ".svg"), "w", encoding="utf-8") as f:
            f.write(s + "\n")
    with open(os.path.join(SIS, "icons/hicolor/scalable/apps/moonos-barra-symbolic.svg"), "w", encoding="utf-8") as f:
        f.write(luna_barra())
    t = []
    for px in (16, 22, 24, 32, 48, 64, 128, 256, 512):
        for n in ("cenit", "moonos"):
            t.append((svgs[n + "-chico" if px <= 32 else n], px, px, f"{SIS}/icons/hicolor/{px}x{px}/apps/{n}.png"))
    t += [(svgs["moonos"], 512, 512, f"{SIS}/pixmaps/moonos.png"),
          (svgs["moonos"], 256, 256, f"{SIS}/moonos/calamares/branding/moonos/logo.png"),
          (luna_sola(), 256, 256, f"{SIS}/plasma/look-and-feel/org.moonos.splash/contents/splash/images/luna.png"),
          (luna_sola(460, 350, .8, True), 460, 350, f"{SIS}/moonos/calamares/branding/moonos/welcome.png"),
          (svgs["moonos"], 128, 128, os.path.join(RAIZ, "moonos/web/logo.png"))]
    dibujar(t)


if __name__ == "__main__":
    main()
