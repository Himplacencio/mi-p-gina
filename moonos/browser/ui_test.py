"""Capture the actual native browser and verify appearance preferences."""
import os
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from PyQt6.QtCore import QCoreApplication, QEvent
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
<section><h2>Prueba de interfaz</h2><p>Página local de validación gráfica. La barra superior y lateral son los controles reales del navegador.</p>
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
        app = QApplication([])
        browser = moonbrowser.Browser()
        browser.show()
        try:
            wait_for(app,lambda: browser.view().title()=="MoonBrowser · Inicio","UI fixture loaded")
            assert browser.sidebar.isVisible()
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
            browser.sidebar.hide()
            assert browser.sidebar.isHidden()
            print("PASS: dark/light, accent, vertical tabs, compact performance and sidebar",flush=True)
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
