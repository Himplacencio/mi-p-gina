"""Prueba de pantalla completa y del aviso de sitios con DRM en MoonBrowser.

1. Una página pide pantalla completa con un clic real (como el botón de YouTube): la ventana pasa a
   pantalla completa y se ocultan pestañas y barras.
2. Esc sale: vuelven las barras y la página deja de estar en pantalla completa.
3. Cambiar de pestaña durante la pantalla completa también sale.
4. En Netflix/Spotify aparece el aviso de que falta Widevine (sin abrir esos sitios: se simula la dirección).
5. Fondo de la página de inicio: «Seda lunar» por defecto, imagen propia y vuelta al predeterminado.
Uso: QT_QPA_PLATFORM=xcb xvfb-run python3 fullscreen_test.py
"""
import functools
import os
import sys
import tempfile
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PyQt6.QtCore import QPoint, Qt, QUrl
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moonbrowser  # noqa: E402


class Silencio(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def esperar(app, cond, seg=15):
    fin = time.monotonic() + seg
    while time.monotonic() < fin:
        app.processEvents()
        if cond():
            return True
        time.sleep(0.02)
    return False


def js(app, page, codigo):
    caja = []
    page.runJavaScript(codigo, caja.append)
    esperar(app, lambda: caja, 10)
    return caja[0] if caja else None


def main():
    fallas = []

    def revisar(nombre, ok, detalle=""):
        print(f"  {'PASA' if ok else 'FALLA'}: {nombre} {detalle}", flush=True)
        if not ok:
            fallas.append(nombre)

    with tempfile.TemporaryDirectory() as d:
        for k in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"):
            os.environ[k] = str(Path(d) / k)
        Path(d, "video.html").write_text(
            '<!doctype html><title>Video</title><style>body{margin:0}button{position:fixed;left:0;top:0;width:100vw;height:100vh}</style>'
            '<button id="b" onclick="document.documentElement.requestFullscreen()">pantalla completa</button>')
        srv = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Silencio, directory=d))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{srv.server_port}/video.html"
        moonbrowser.HOME = url

        app = QApplication(sys.argv[:1])
        nav = moonbrowser.Browser()
        nav.resize(1100, 750)
        nav.show()
        v = nav.view()
        esperar(app, lambda: isinstance(v, moonbrowser.BrowserView) and not v.loading and v.url().toString() == url, 30)
        esperar(app, lambda: False, 1.0)
        print("Título de la ventana:", nav.windowTitle())
        revisar("versión beta en el título", "0.2 beta" in nav.windowTitle(), f"«{nav.windowTitle()}»")

        def clic():
            """Como una persona: clic sobre el botón; si el motor aún no lo recibe, Enter con el botón enfocado.
            Las dos cuentan como acción de la persona, que es lo que exige la pantalla completa."""
            for intento in range(6):
                esperar(app, lambda: False, 0.6)
                destino = v.focusProxy() or v
                QTest.mouseMove(destino, QPoint(300, 300))
                QTest.mouseClick(destino, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, QPoint(300, 300))
                if esperar(app, lambda: nav.isFullScreen(), 2):
                    return
                js(app, v.page(), "document.getElementById('b').focus(); 1")
                QTest.keyClick(v.focusProxy() or v, Qt.Key.Key_Return)
                if esperar(app, lambda: nav.isFullScreen(), 2):
                    return
                print(f"  (intento {intento + 1}: el motor todavía no recibió el clic)")

        pestanas_antes = nav.tabs.tabBar().isVisible()   # con una sola pestaña la fila se oculta, como en Safari
        clic()
        entro = esperar(app, lambda: nav.isFullScreen() and nav._fullscreen_view is v, 10)
        esperar(app, lambda: False, 0.8)
        doc = js(app, v.page(), "!!document.fullscreenElement")
        revisar("entra a pantalla completa con un clic", entro and doc is True,
                f"(ventana completa: {nav.isFullScreen()}, la página lo ve: {doc})")
        revisar("oculta pestañas y barras", not nav.tabs.tabBar().isVisible() and not nav.navigation.isVisible())

        QTest.keyClick(nav, Qt.Key.Key_Escape)
        salio = esperar(app, lambda: not nav.isFullScreen() and nav._fullscreen_view is None, 10)
        esperar(app, lambda: False, 0.8)
        doc = js(app, v.page(), "!!document.fullscreenElement")
        revisar("Esc sale de pantalla completa", salio and doc is False, f"(ventana completa: {nav.isFullScreen()}, la página lo ve: {doc})")
        revisar("vuelven las pestañas y la barra", nav.tabs.tabBar().isVisible() == pestanas_antes and nav.navigation.isVisible())

        clic()
        esperar(app, lambda: nav.isFullScreen(), 10)
        nav.new_tab(url)
        salio = esperar(app, lambda: not nav.isFullScreen() and nav._fullscreen_view is None, 10)
        revisar("cambiar de pestaña sale de pantalla completa", salio)
        nav.tabs.setCurrentIndex(0)
        esperar(app, lambda: False, 0.8)
        revisar("la página anterior ya no está en pantalla completa", js(app, v.page(), "!!document.fullscreenElement") is False)

        class Falsa:
            def __init__(self, u):
                self._u = QUrl(u)

            def url(self):
                return self._u

        for sitio, debe in (("https://www.netflix.com/browse", True), ("https://open.spotify.com/", True),
                            ("https://www.youtube.com/", False)):
            nav.statusBar().clearMessage()
            nav.drm_notice(Falsa(sitio))
            aviso = "Widevine" in nav.statusBar().currentMessage()
            revisar(f"aviso de DRM en {QUrl(sitio).host()}", aviso == debe, f"(aviso: {aviso})")

        # Fondo propio: la persona elige una imagen; si se borra, vuelve el predeterminado «Seda lunar»
        from PyQt6.QtGui import QColor, QPixmap
        roja = Path(d) / "mi-fondo.png"
        img = QPixmap(800, 500)
        img.fill(QColor("#c0392b"))
        img.save(str(roja))
        seda = moonbrowser.lunar_wallpaper()
        revisar("Seda lunar es el fondo predeterminado", nav.wallpaper_file == "" and seda.width() >= 1440,
                f"({seda.width()}×{seda.height()})")
        revisar("usa la imagen elegida", moonbrowser.start_wallpaper(str(roja)).size() == img.size())
        revisar("si la imagen no existe vuelve Seda lunar", moonbrowser.start_wallpaper(str(Path(d) / "no-existe.png")) is seda)
        nav.wallpaper_file = str(roja)
        inicio = moonbrowser.StartTab(nav)          # la página de inicio propia (sin motor web)
        nav.tabs.setCurrentIndex(nav.tabs.addTab(inicio, "Nueva pestaña"))
        esperar(app, lambda: False, 1.0)
        muestra = inicio.grab().toImage().pixelColor(inicio.width() - 20, inicio.height() // 2)
        revisar("la página de inicio muestra el fondo propio", muestra.red() > muestra.blue() + 40,
                f"(color de muestra {muestra.name()})")

        for w in (nav,):
            w.lifecycle_timer.stop()
            w.close()
        srv.shutdown()
    print("RESULTADO:", "FALLA " + ", ".join(fallas) if fallas else "PASA")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
