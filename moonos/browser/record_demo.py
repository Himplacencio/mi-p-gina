"""Record actual QtWebEngine window interactions on Xvfb using FFmpeg."""
import sys
import os
import subprocess
import tempfile
import threading
from pathlib import Path
from http.server import ThreadingHTTPServer
from PyQt6.QtCore import QCoreApplication, QEvent, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QPushButton, QCheckBox, QToolButton
import moonbrowser
from ui_test import Handler
from smoke_test import wait_for
from performance_test import pump

def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    fixture = f"http://127.0.0.1:{server.server_port}/"
    moonbrowser.HOME = moonbrowser.DEFAULT_HOME
    with tempfile.TemporaryDirectory() as directory:
        for key in ("XDG_CONFIG_HOME","XDG_DATA_HOME","XDG_CACHE_HOME"):
            os.environ[key] = str(Path(directory)/key)
        app = QApplication(sys.argv[:1])
        browser = moonbrowser.Browser()
        browser.setGeometry(0,0,1280,900)
        browser.show()
        wait_for(app, lambda: isinstance(browser.view(), moonbrowser.StartTab), "native start page loaded")
        recorder = subprocess.Popen(["ffmpeg","-y","-loglevel","warning","-f","x11grab",
            "-framerate","30","-video_size","1280x900","-i",os.environ["DISPLAY"]+"+0,0",
            "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",
            "moonbrowser-real.mp4"],stdin=subprocess.PIPE)
        try:
            pump(app,1)
            browser.new_tab()
            pump(app,1)
            browser.view().search.setText(fixture)
            browser.view().search.returnPressed.emit()
            wait_for(app,lambda: isinstance(browser.view(), moonbrowser.BrowserView) and not browser.view().loading and browser.view().title()=="MoonBrowser · Inicio","real local navigation",60)
            pump(app,1)
            browser.new_tab()
            pump(app,1)
            # Invoke the genuine customization dialog and operate its controls.
            from PyQt6.QtCore import QTimer
            def interact():
                dialog = app.activeModalWidget()
                if dialog is None:
                    QTimer.singleShot(300,interact)
                    return
                def color(nombre):
                    for muestra in dialog.findChildren(QToolButton, "accentSwatch"):
                        if muestra.property("accent") == nombre:
                            muestra.click()
                color("Rojo")
                pump(app,3)
                color("Azul")
                pump(app,3)
                for boton in dialog.findChildren(QPushButton, "segment"):
                    if boton.text()=="Claro":
                        boton.click()
                pump(app,3)
                for box in dialog.findChildren(QCheckBox):
                    if box.accessibleName()=="Pestañas verticales":
                        box.setChecked(True)
                pump(app,3)
                dialog.accept()
            QTimer.singleShot(800,interact)
            browser.customize()
            pump(app,1)
            browser.shield_action.setChecked(False)
            pump(app,2)
            browser.shield_action.setChecked(True)
            pump(app,2)
            browser.gaming_action.setChecked(True)
            browser.performance_action.setChecked(True)
            pump(app,2)
            browser.accent="Morado"
            browser.light=False
            browser.vertical_tabs=False
            browser.performance_action.setChecked(False)
            browser.apply_appearance()
            pump(app,4)
        finally:
            recorder.communicate(b"q\n", timeout=30)
            if recorder.returncode:
                raise RuntimeError("FFmpeg recording failed")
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
