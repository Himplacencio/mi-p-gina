"""Repeatable Linux browser benchmark; PSS avoids double-counting shared pages."""
import json
import os
import platform
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PyQt6.QtCore import QCoreApplication, QEvent, QT_VERSION_STR
from PyQt6.QtWidgets import QApplication
import psutil
import moonbrowser
from smoke_test import wait_for


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"""<!doctype html><title>Benchmark</title><div id="content"></div>
<script>
const root = document.getElementById('content');
for(let i=0;i<1000;i++){const p=document.createElement('p');p.textContent='MoonBrowser fixture '+i;root.appendChild(p);}
let count=0;setInterval(()=>{root.dataset.count=++count;},100);
</script>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def pump(app, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        app.processEvents()
        time.sleep(.03)


def processes():
    root = psutil.Process()
    return [root] + root.children(recursive=True)


def snapshot():
    result = {}
    for proc in processes():
        try:
            memory = proc.memory_full_info()
            cpu = proc.cpu_times()
            result[(proc.pid, proc.create_time())] = (memory.pss, memory.rss, cpu.user + cpu.system)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return result


def measure(app, browser, mode):
    pump(app, 3)
    start = snapshot()
    begin = time.monotonic()
    pump(app, 5)
    end = snapshot()
    duration = time.monotonic() - begin
    # CPU is summed across processes, 100% = one logical core.
    cpu = sum(max(0, value[2] - start.get(key, (0, 0, 0))[2])
              for key, value in end.items() if key in start)
    state = moonbrowser.QWebEnginePage.LifecycleState
    return {"tabs": browser.tabs.count(), "mode": mode,
            "pss_mib": round(sum(v[0] for v in end.values()) / 1048576, 2),
            "rss_mib": round(sum(v[1] for v in end.values()) / 1048576, 2),
            "cpu_percent_one_core": round(100 * cpu / duration, 2),
            "processes": len(end), "process_set_changed": start.keys() != end.keys(),
            "frozen_tabs": sum(browser.tabs.widget(i).page().lifecycleState() == state.Frozen
                               for i in range(browser.tabs.count()))}


def main():
    report = {"platform": platform.platform(), "qt": QT_VERSION_STR,
              "logical_cpus": os.cpu_count(), "fixture": "local synthetic DOM and timer",
              "gpu_flags": os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", ""),
              "samples": []}
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    moonbrowser.HOME = f"http://127.0.0.1:{server.server_port}/"
    with tempfile.TemporaryDirectory() as directory:
        for key in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"):
            os.environ[key] = str(Path(directory) / key)
        app = QApplication([])
        browser = moonbrowser.Browser()
        browser.show()
        try:
            for count in (1, 5, 10, 20):
                browser.gaming_action.setChecked(False)
                while browser.tabs.count() < count:
                    browser.new_tab(moonbrowser.HOME + str(browser.tabs.count()))
                wait_for(app, lambda: all(browser.tabs.widget(i).title() == "Benchmark"
                                          for i in range(browser.tabs.count())), f"{count} tabs loaded", 90)
                for mode in ("normal", "gaming"):
                    browser.gaming_action.setChecked(mode == "gaming")
                    if mode == "gaming":
                        # Wait for the actual 60-second idle policy, without forcing lifecycle state.
                        pump(app, 78)
                    row = measure(app, browser, mode)
                    report["samples"].append(row)
                    print("BENCHMARK:", json.dumps(row), flush=True)
                    Path("moonbrowser-performance.json").write_text(json.dumps(report, indent=2))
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
