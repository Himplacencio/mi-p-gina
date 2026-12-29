"""El logo «Creciente» de MoonOS para las apps de Android, con el mismo dibujo del sistema (moonos/iconos/hacer-logos.py).
Uso: python3 android/herramientas/logo.py [carpeta]     (con carpeta, deja además el ícono de 512 px para la Play Store)"""
import importlib.util, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
e = importlib.util.spec_from_file_location("logos", os.path.join(RAIZ, "moonos/iconos/hacer-logos.py")); L = importlib.util.module_from_spec(e); e.loader.exec_module(L)


def caja(dentro, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512"><defs>{L.FILTROS}{L.LUZ}{L.OSCURO}{defs}</defs>{dentro}</svg>'


CIELO = '<linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#232b45"/><stop offset=".5" stop-color="#0f1322"/><stop offset="1" stop-color="#06070c"/></linearGradient>'
R = os.path.join(RAIZ, "android/res/drawable")
# el frente del ícono (Android pone el fondo y lo recorta) y la luna de la barra y del disco de la música
t = [(caja(L.luna(.85)), 432, 432, os.path.join(R, "luna_icono.png")), (caja(L.luna(1.8, halo=0)), 96, 96, os.path.join(R, "luna_barra.png"))]
if len(sys.argv) > 1:          # cuadrado y sin esquinas redondas: la Play Store las recorta sola
    t.append((caja('<rect width="512" height="512" fill="url(#cielo)"/>' + L.luna(1.2), CIELO), 512, 512, os.path.join(os.path.abspath(sys.argv[1]), "icono-512.png")))
L.dibujar(t)
