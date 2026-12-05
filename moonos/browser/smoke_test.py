import sys
import os
import ssl
import subprocess
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PyQt6.QtCore import QUrl
from PyQt6.QtWebEngineCore import QWebEngineSettings, QWebEnginePage
from PyQt6.QtWidgets import QApplication
import moonbrowser


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        title = "MoonBrowser test" if self.path == "/" else ("Private page" if self.path == "/private" else "Second page")
        body = f'<html><head><title>{title}</title></head><body><h1>{title}</h1><a href="/second" target="_blank">Open tab</a></body></html>'.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def wait_for(app, condition, label, timeout=25):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        app.processEvents()
        if condition():
            print("PASS:", label, flush=True)
            return
        time.sleep(0.02)
    raise AssertionError("Timeout: " + label)


def main():
    domains = moonbrowser.parse_domains("0.0.0.0 ads.example.com\ntracker.example.net\n||bad.example^\n# comment")
    assert domains == frozenset(("ads.example.com", "tracker.example.net"))
    assert moonbrowser.domain_match("a.ads.example.com", domains)
    assert not moonbrowser.domain_match("notads.example.com", domains)
    print("PASS: domain parsing and matching", flush=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    home = f"http://127.0.0.1:{server.server_port}/"
    moonbrowser.HOME = home
    with tempfile.TemporaryDirectory() as profile:
        os.environ["XDG_DATA_HOME"] = profile
        os.environ["XDG_CACHE_HOME"] = profile
        os.environ["XDG_CONFIG_HOME"] = profile
        app = QApplication(sys.argv[:1])
        app.setApplicationName("MoonBrowserTest")
        browser = moonbrowser.Browser()
        browser.show()
        try:
            wait_for(app, lambda: browser.view().title() == "MoonBrowser test", "startup and local page")
            page = browser.view().page()
            attr = QWebEngineSettings.WebAttribute
            for setting in (attr.LocalContentCanAccessRemoteUrls, attr.LocalContentCanAccessFileUrls,
                            attr.JavascriptCanAccessClipboard, attr.AllowRunningInsecureContent):
                assert not page.settings().testAttribute(setting), setting
            assert page.settings().testAttribute(attr.PlaybackRequiresUserGesture)
            assert page.settings().unknownUrlSchemePolicy() == QWebEngineSettings.UnknownUrlSchemePolicy.DisallowUnknownUrlSchemes
            navigation = QWebEnginePage.NavigationType.NavigationTypeLinkClicked
            for bad in ("file:///etc/passwd", "custom-app://run", "javascript:alert(1)"):
                assert not page.acceptNavigationRequest(QUrl(bad), navigation, True)
            for bad in ("https://user:secret@example.org/", "https:///missing-host"):
                assert not page.acceptNavigationRequest(QUrl(bad), navigation, True)
                assert not page.acceptNavigationRequest(QUrl(bad), navigation, False)
            assert page.acceptNavigationRequest(QUrl(home), navigation, True)
            assert not browser.safe_url("https://user:secret@example.org/")
            print("PASS: security settings and navigation policy", flush=True)
            # Local HTTPS server with a deliberately untrusted certificate.
            cert = str(Path(profile) / "test-cert.pem")
            key = str(Path(profile) / "test-key.pem")
            subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048",
                            "-nodes", "-keyout", key, "-out", cert, "-days", "1",
                            "-subj", "/CN=localhost"], check=True, capture_output=True)
            tls_server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
            tls_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            tls_context.load_cert_chain(cert, key)
            tls_server.socket = tls_context.wrap_socket(tls_server.socket, server_side=True)
            threading.Thread(target=tls_server.serve_forever, daemon=True).start()
            try:
                tls_view = browser.new_tab("about:blank")
                results = []
                errors = []
                tls_view.loadFinished.connect(results.append)
                tls_view.page().certificateError.connect(lambda error: errors.append(True))
                tls_url = QUrl(f"https://127.0.0.1:{tls_server.server_port}/")
                tls_view.setUrl(tls_url)
                wait_for(app, lambda: bool(errors) and False in results, "untrusted TLS rejected")
                browser.close_tab(browser.tabs.indexOf(tls_view))
            finally:
                tls_server.shutdown()
                tls_server.server_close()
            browser.address.setText(home + "second")
            browser.navigate()
            wait_for(app, lambda: browser.view().title() == "Second page", "address navigation")
            browser.view().back()
            wait_for(app, lambda: browser.view().title() == "MoonBrowser test", "back navigation")
            browser.view().page().runJavaScript("document.querySelector('a').click()")
            wait_for(app, lambda: browser.tabs.count() == 2 and browser.view().title() == "Second page", "new-window link")
            browser.close_tab(browser.tabs.currentIndex())
            wait_for(app, lambda: browser.tabs.count() == 1, "close tab")
            browser.shield_action.setChecked(False)
            assert not browser.shield.enabled
            browser.shield_action.setChecked(True)
            assert browser.shield.enabled
            print("PASS: shield toggle (not filter effectiveness)", flush=True)
            browser.performance_action.setChecked(True)
            assert browser.settings.value("performance/reduced_effects", False, type=bool)
            browser.performance_action.setChecked(False)
            assert not browser.settings.value("performance/reduced_effects", True, type=bool)
            print("PASS: performance preference", flush=True)
            wait_for(app, lambda: any(r["url"] == home for r in browser.read_records("library/history")), "history recorded")
            browser.add_bookmark()
            browser.add_bookmark()
            assert len(browser.read_records("library/bookmarks")) == 1
            print("PASS: bookmark persistence and deduplication", flush=True)
            browser.new_tab(home + "second")
            wait_for(app, lambda: browser.view().title() == "Second page", "second session tab")
            browser.restore_action.setChecked(True)
            browser.save_session()
            assert [r["url"] for r in browser.read_records("session/tabs")] == [home, home + "second"]
            assert browser.settings.value("session/selected", -1, type=int) == 1
            browser.restore_action.setChecked(False)
            assert not browser.read_records("session/tabs")
            print("PASS: opt-in session save and disable", flush=True)
            wait_for(app, lambda: browser.read_records("library/history") and browser.read_records("library/history")[0]["url"] == home + "second", "normal history settled")
            history_before = browser.read_records("library/history")
            private = browser.open_private()
            try:
                assert private.profile.isOffTheRecord()
                private.view().setUrl(QUrl(home + "private"))
                wait_for(app, lambda: private.view().title() == "Private page", "private navigation")
                private.add_bookmark()
                assert all(r["url"] != home + "private" for r in browser.read_records("library/history"))
                assert {r["url"] for r in browser.read_records("library/history")} == {r["url"] for r in history_before}
                assert len(browser.read_records("library/bookmarks")) == 1
                assert not private.restore_action.isEnabled()
                print("PASS: private profile and library isolation", flush=True)
            finally:
                while private.tabs.count():
                    view = private.tabs.widget(0)
                    private.tabs.removeTab(0)
                    view.deleteLater()
                from PyQt6.QtCore import QCoreApplication, QEvent
                QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
                private.close()
            browser.find_text()
            assert browser.find_bar.isVisible()
            browser.find_input.setText("Second")
            browser.close_find()
            assert not browser.find_bar.isVisible()
            print("PASS: find toolbar", flush=True)
            browser.gaming_action.setChecked(True)
            browser.update_lifecycle()
            assert browser.view().page().lifecycleState() == moonbrowser.QWebEnginePage.LifecycleState.Active
            browser.gaming_action.setChecked(False)
            assert all(browser.tabs.widget(i).page().lifecycleState() == moonbrowser.QWebEnginePage.LifecycleState.Active for i in range(browser.tabs.count()))
            print("PASS: gaming active tab and disable", flush=True)
            app.processEvents()
            assert browser.grab().save(str(Path("moonbrowser-smoke.png").resolve()))
        finally:
            while browser.tabs.count():
                view = browser.tabs.widget(0)
                browser.tabs.removeTab(0)
                view.deleteLater()
            from PyQt6.QtCore import QCoreApplication, QEvent
            QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
