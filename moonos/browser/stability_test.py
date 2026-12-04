"""Exercise repeated navigation, tab churn and recovery in an isolated profile."""
import sys
import os
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PyQt6.QtCore import QCoreApplication, QEvent, QUrl
from PyQt6.QtWidgets import QApplication
import moonbrowser
from smoke_test import wait_for


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        title = self.path.strip("/") or "home"
        if title == "broken":
            self.connection.shutdown(2)
            self.connection.close()
            return
        body = f"<!doctype html><title>{title}</title><p>Local stability fixture</p>".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def dispose(browser):
    browser.lifecycle_timer.stop()
    while browser.tabs.count():
        view = browser.tabs.widget(0)
        browser.tabs.removeTab(0)
        view.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    browser.close()
    browser.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    home = f"http://127.0.0.1:{server.server_port}/"
    moonbrowser.HOME = home
    with tempfile.TemporaryDirectory() as directory:
        for key in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"):
            os.environ[key] = str(Path(directory) / key)
        app = QApplication(sys.argv[:1])
        app.setQuitOnLastWindowClosed(False)
        browser = moonbrowser.Browser()
        browser.show()
        try:
            wait_for(app, lambda: browser.view().title() == "home", "initial page")
            for i in range(30):
                title = f"cycle-{i}"
                view = browser.new_tab(home + title)
                wait_for(app, lambda: view.title() == title, title)
                browser.close_tab(browser.tabs.indexOf(view))
                app.processEvents()
                QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
                assert browser.tabs.count() == 1
                assert browser.view().title() == "home"
            print("PASS: 30 tab creation and destruction cycles", flush=True)
            view = browser.view()
            results = []
            view.loadFinished.connect(results.append)
            view.setUrl(QUrl(home + "broken"))
            wait_for(app, lambda: False in results, "network failure reported")
            view.setUrl(QUrl(home + "recovered"))
            wait_for(app, lambda: view.title() == "recovered", "navigation after failure")
            browser.new_tab(home + "restored")
            wait_for(app, lambda: browser.view().title() == "restored", "session second tab")
            # Simulate renderer termination during loading, without deliberately
            # crashing a shared Chromium process. Check both tab positions.
            background = view
            current = browser.view()
            browser.statusBar().showMessage("active tab status")
            browser.load_started(background)
            browser.renderer_failed(background, 1)
            assert not background.loading and background.progress == 0
            assert browser.statusBar().currentMessage() == "active tab status"
            browser.load_started(current)
            browser.load_progress(current, 50)
            assert browser._nav_actions["stop"].isEnabled()
            browser.renderer_failed(current, 1)
            assert not current.loading and current.progress == 0
            assert not browser._nav_actions["stop"].isEnabled()
            assert not browser.progress.isVisible()
            assert "Ctrl+R" in browser.statusBar().currentMessage()
            reloaded = []
            current.loadFinished.connect(reloaded.append)
            current.reload()
            wait_for(app, lambda: True in reloaded, "reload after simulated renderer termination")
            print("PASS: renderer termination resets loading state", flush=True)
            browser.restore_action.setChecked(True)
            browser.close()
            dispose(browser)
            browser = None
            browser = moonbrowser.Browser()
            browser.show()
            wait_for(app, lambda: browser.tabs.count() == 2 and browser.view().title() == "restored",
                     "session reopened with active tab")
            assert browser.tabs.widget(0).url().toString() == home + "recovered"
            browser.restore_action.setChecked(False)
            print("PASS: session restoration with fresh browser window", flush=True)
        finally:
            if browser is not None:
                dispose(browser)
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    main()
