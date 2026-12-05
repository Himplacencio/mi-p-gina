"""Capture the actual native browser and verify appearance preferences."""
import sys
import os
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from PyQt6.QtCore import QCoreApplication, QEvent, QSize
from PyQt6.QtWidgets import QApplication, QTabWidget
import moonbrowser
from smoke_test import wait_for

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = """<!doctype html><meta charset="utf-8"><title>MoonBrowser · Inicio</title>
<style>body{margin:0;background:#10101c;color:#f2efff;font:16px sans-serif}
main{max-width:720px;margin:70px auto;padding:25px}h1{font-size:46px;margin:0;color:#c4b5fd}
p{color:#aca5c5}section{background:#191827;border:1px solid #38344e;border-radius:16px;padding:25px;margin:24px 0}a{color:#c4b5fd}</style>
<main><h1>☾ MoonBrowser</h1><p>Tu espacio en la web.</p>
<section><h2>Prueba de interfaz</h2><p>Página local de validación gráfica. La barra superior contiene los controles reales del navegador.</p>
<a href="https://moonoslinux.com/">MoonOS</a></section></main>""".encode()
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

def main():
    server = ThreadingHTTPServer(("127.0.0.1",0), Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    moonbrowser.HOME = f"http://127.0.0.1:{server.server_port}/"
    with tempfile.TemporaryDirectory() as directory:
        for key in ("XDG_CONFIG_HOME","XDG_DATA_HOME","XDG_CACHE_HOME"):
            os.environ[key] = str(Path(directory)/key)
        app = QApplication(sys.argv[:1])
        browser = moonbrowser.Browser()
        browser.show()
        try:
            wait_for(app,lambda: browser.view().title()=="MoonBrowser · Inicio","UI fixture loaded")
            assert browser.sidebar.isHidden()
            assert browser.navigation.iconSize() == QSize(16, 16)
            assert browser.browser_menu_button.isVisible()
            assert browser.browser_menu_button.iconSize() == QSize(16, 16)
            assert not browser.browser_menu_button.icon().isNull()
            assert {"Favoritos", "Historial", "Descargas", "Nueva ventana privada", "Personalizar"} <= {
                action.text() for action in browser.browser_menu.actions()
            }
            browser.new_tab(moonbrowser.HOME)
            wait_for(app,lambda: browser.view().title()=="MoonBrowser · Inicio","second tab loaded")
            app.processEvents()
            assert browser.grab().save("moonbrowser-ui-dark.png")
            browser.accent = "Azul"
            browser.light = True
            browser.vertical_tabs = True
            browser.apply_appearance()
            assert "#60a5fa" in browser.styleSheet()
            assert browser.tabs.tabPosition()==QTabWidget.TabPosition.West
            app.processEvents()
            assert browser.grab().save("moonbrowser-ui-light.png")
            browser.performance_action.setChecked(True)
            assert "border-radius:0px" in browser.styleSheet()
            print("PASS: dark/light, accent, vertical tabs, compact performance and browser menu",flush=True)
            # Native new tab has no WebEngine page before real navigation.
            import time
            from PyQt6 import sip
            fixture = moonbrowser.HOME
            moonbrowser.HOME = moonbrowser.DEFAULT_HOME
            browser.performance_action.setChecked(False)
            browser.accent = "Morado"
            browser.light = False
            browser.vertical_tabs = False
            browser.apply_appearance()
            try:
                before = browser.tabs.count()
                t0 = time.perf_counter()
                start = browser.new_tab()
                app.processEvents()
                elapsed = (time.perf_counter() - t0) * 1000
                assert isinstance(start, moonbrowser.StartTab)
                assert browser.view() is start
                assert browser.tabs.count() == before + 1
                assert not start.findChildren(moonbrowser.BrowserView)
                assert browser.address.text() == ""
                assert not browser.shield_exception_action.isEnabled()
                from PyQt6.QtWidgets import QToolButton
                tiles = start.findChildren(QToolButton, "shortcutTile")
                assert [tile.text() for tile in tiles] == ["YouTube", "Twitch", "Discord", "GitHub", "X", "Agregar"]
                assert start.clock.text().count(":") == 1
                assert not moonbrowser.lunar_wallpaper().isNull()
                assert moonbrowser.lunar_wallpaper() is moonbrowser.lunar_wallpaper()
                assert not start.gaming.isChecked()
                start.gaming.click()
                assert browser.gaming_action.isChecked()
                browser.gaming_action.setChecked(False)
                assert not start.gaming.isChecked()
                assert browser.grab().save("moonbrowser-ui-newtab.png")
                browser.wallpaper_enabled = False
                browser.apply_appearance()
                app.processEvents()
                assert browser.grab().save("moonbrowser-ui-no-wallpaper.png")
                browser.wallpaper_enabled = True
                browser.apply_appearance()
                app.processEvents()
                print("PASS: lunar dashboard, shared wallpaper, shortcuts, local clock and gaming toggle", flush=True)
                print(f"NATIVE_NEW_TAB_UI_MS: {elapsed:.3f}", flush=True)
                index = browser.tabs.currentIndex()
                start.search.setText(fixture)
                t0 = time.perf_counter()
                start.search.returnPressed.emit()
                wait_for(app, lambda: isinstance(browser.view(), moonbrowser.BrowserView)
                         and browser.view().title() == "MoonBrowser · Inicio",
                         "native search opens real WebEngine page", 60)
                print(f"NATIVE_TO_WEB_MS: {(time.perf_counter()-t0)*1000:.3f}", flush=True)
                assert browser.tabs.currentIndex() == index
                assert browser.tabs.count() == before + 1
                assert browser.shield_exception_action.isEnabled()
                loaded_view = browser.view()
                wait_for(app, lambda: not loaded_view.loading, "navigation actually finished", 60)
                timing = []
                loaded_view.page().runJavaScript(
                    "JSON.stringify(performance.getEntriesByType('navigation').map(n => ({"
                    "responseStart:n.responseStart,responseEnd:n.responseEnd,"
                    "domInteractive:n.domInteractive,domContentLoaded:n.domContentLoadedEventEnd,"
                    "loadEventEnd:n.loadEventEnd,duration:n.duration})))",
                    timing.append)
                wait_for(app, lambda: bool(timing), "navigation timing received", 30)
                print("NAVIGATION_TIMING_JSON:", timing[0], flush=True)
                assert loaded_view.page().renderProcessPid() > 0
                assert not browser.progress.isVisible()
                # Compare reuse of an existing renderer with native-tab first navigation.
                completed = []
                loaded_view.loadFinished.connect(completed.append)
                t0 = time.perf_counter()
                loaded_view.setUrl(moonbrowser.QUrl(fixture + "?warm=1"))
                wait_for(app, lambda: True in completed, "warm navigation completed", 60)
                print(f"WARM_NAVIGATION_MS: {(time.perf_counter()-t0)*1000:.3f}", flush=True)
                assert browser.grab().save("moonbrowser-ui-navigation.png")
                QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
                assert sip.isdeleted(start)
                assert start not in browser.inactive_since
                assert browser.last_active is not start
                browser.close_tab(index)
                app.processEvents()
                assert browser.tabs.count() == before
                print("PASS: native new tab, real navigation and cleanup", flush=True)
            finally:
                moonbrowser.HOME = fixture
        finally:
            browser.lifecycle_timer.stop()
            while browser.tabs.count():
                view=browser.tabs.widget(0)
                browser.tabs.removeTab(0)
                view.deleteLater()
            QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
            browser.close()
            server.shutdown()
            server.server_close()

if __name__=="__main__":
    main()
