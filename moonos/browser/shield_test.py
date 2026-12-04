"""Integration test: real HTTP requests must be blocked or allowed as configured."""
import sys
import os
import json
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from PyQt6.QtCore import QCoreApplication, QEvent, QUrl
from PyQt6.QtWidgets import QApplication
import moonbrowser
from smoke_test import wait_for


class Handler(BaseHTTPRequestHandler):
    hits = set()

    def do_GET(self):
        path = urlsplit(self.path).path
        if path.startswith("/resource/"):
            self.hits.add(path)
            body = b"window.fixtureLoaded = true;"
            mime = "application/javascript"
        else:
            case = path.strip("/")
            port = self.server.server_port
            body = f"""<!doctype html><title>Shield {case}</title>
<script>window.outcomes = {{}};</script>
<script src="http://localhost:{port}/resource/ad-{case}"
 onload="outcomes.ad='loaded'" onerror="outcomes.ad='blocked'"></script>
<script src="http://127.0.0.1:{port}/resource/content-{case}"
 onload="outcomes.content='loaded'" onerror="outcomes.content='blocked'"></script>
""".encode()
            mime = "text/html"
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    home = f"http://127.0.0.1:{server.server_port}/"
    moonbrowser.HOME = home + "initial"
    with tempfile.TemporaryDirectory() as directory:
        for key in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"):
            os.environ[key] = str(Path(directory) / key)
        app = QApplication(sys.argv[:1])
        browser = moonbrowser.Browser()
        browser.show()
        try:
            browser.shield.domains = frozenset(("localhost",))
            def scenario(case, expected):
                view = browser.view()
                result = {}
                view.setUrl(QUrl(home + case))
                wait_for(app, lambda: view.title() == "Shield " + case, case + " loaded")
                def probe():
                    view.page().runJavaScript("JSON.stringify(window.outcomes || {})",
                        lambda value: result.update(json.loads(value)) if value else None)
                    return "ad" in result and "content" in result
                wait_for(app, probe, case + " resources completed")
                assert result == {"ad": expected, "content": "loaded"}, result
                assert ("/resource/ad-" + case in Handler.hits) == (expected == "loaded")
                assert "/resource/content-" + case in Handler.hits
                print("PASS: " + case + " network and page outcomes agree", flush=True)

            browser.shield.enabled = True
            scenario("enabled", "blocked")
            assert browser.shield.blocked_requests >= 1
            browser.shield.exceptions = frozenset(("127.0.0.1",))
            scenario("exception", "loaded")
            browser.shield.exceptions = frozenset()
            browser.shield.enabled = False
            scenario("disabled", "loaded")
            browser.shield.enabled = True
            scenario("reenabled", "blocked")
            assert browser.shield.blocked_requests >= 2
            browser.view().setUrl(QUrl(f"http://localhost:{server.server_port}/mainframe"))
            wait_for(app, lambda: browser.view().title() == "Shield mainframe",
                     "top-level navigation not blocked")
        finally:
            browser.lifecycle_timer.stop()
            while browser.tabs.count():
                view = browser.tabs.widget(0)
                browser.tabs.removeTab(0)
                view.deleteLater()
            QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            browser.close()
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    main()
