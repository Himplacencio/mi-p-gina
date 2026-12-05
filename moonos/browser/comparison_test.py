"""Run the same fixture and measurement code against either browser revision."""
import importlib.util
import json
import os
import sys
import tempfile
import threading
from pathlib import Path

# Load an unmodified historical browser file when supplied.
if len(sys.argv) != 3:
    raise SystemExit("usage: comparison_test.py BROWSER_SOURCE REPORT")
source, output = map(lambda p: Path(p).resolve(), sys.argv[1:])
spec = importlib.util.spec_from_file_location("moonbrowser", source)
browser_module = importlib.util.module_from_spec(spec)
sys.modules["moonbrowser"] = browser_module
spec.loader.exec_module(browser_module)

from performance_test import Handler, ThreadingHTTPServer, measure, pump, wait_for
from PyQt6.QtCore import QCoreApplication, QEvent, QT_VERSION_STR
from PyQt6.QtWidgets import QApplication
import platform


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    browser_module.HOME = f"http://127.0.0.1:{server.server_port}/"
    report = {"source": str(source), "platform": platform.platform(),
              "qt": QT_VERSION_STR, "logical_cpus": os.cpu_count(),
              "fixture": "16 MiB touched + 1000 DOM nodes + 100 ms timer",
              "gpu_flags": os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", ""), "samples": []}
    with tempfile.TemporaryDirectory() as directory:
        for key in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"):
            os.environ[key] = str(Path(directory) / key)
        app = QApplication(sys.argv[:1])
        browser = browser_module.Browser()
        browser.show()
        try:
            for count in (1, 5, 10, 20):
                browser.gaming_action.setChecked(False)
                while browser.tabs.count() < count:
                    browser.new_tab(browser_module.HOME + str(browser.tabs.count()))
                for i in range(count):
                    browser.tabs.setCurrentIndex(i)
                    wait_for(app, lambda: browser.view().title() == "Benchmark"
                             and browser.view().page().renderProcessPid() > 0,
                             f"tab {i} ready", 90)
                for mode, delay in (("normal", 0), ("gaming_frozen", 45), ("gaming", 65)):
                    browser.gaming_action.setChecked(mode != "normal")
                    pump(app, delay)
                    row = measure(app, browser, mode)
                    row["auxiliary_processes"] = row["processes"] - row["renderer_processes"]
                    report["samples"].append(row)
                    output.write_text(json.dumps(report, indent=2))
                    print("COMPARISON:", json.dumps(row), flush=True)
        finally:
            browser.lifecycle_timer.stop()
            browser.tabs.blockSignals(True)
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
