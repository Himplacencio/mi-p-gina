"""Repeatable Linux browser benchmark; PSS avoids double-counting shared pages."""
import sys
import json
import os
import platform
import tempfile
import threading
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PyQt6.QtCore import QCoreApplication, QEvent, QSettings, QT_VERSION_STR
from PyQt6.QtWidgets import QApplication
import psutil
import moonbrowser
from smoke_test import wait_for


class Handler(BaseHTTPRequestHandler):
    requests = Counter()

    def do_GET(self):
        self.requests[self.path] += 1
        body = b"""<!doctype html><title>Benchmark</title><div id="content"></div>
<script>
const root = document.getElementById('content');
for(let i=0;i<1000;i++){const p=document.createElement('p');p.textContent='MoonBrowser fixture '+i;root.appendChild(p);}
// Touch actual memory, not just reserve virtual address space.
const memory = new Uint8Array(16 * 1024 * 1024);
for(let i=0;i<memory.length;i+=4096) memory[i]=1;
window.fixtureMemory=memory;
let count=0;setInterval(()=>{root.dataset.count=++count;},100);
</script>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Cache-Control", "no-store")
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
    pages = [browser.tabs.widget(i).page() for i in range(browser.tabs.count())
             if isinstance(browser.tabs.widget(i), moonbrowser.BrowserView)]
    renderer_pids = set()
    auxiliary = {}
    for proc in processes():
        try:
            args = " ".join(proc.cmdline()).split()
            kind = next((arg.split("=", 1)[1] for arg in args if arg.startswith("--type=")), "unknown")
            if kind == "renderer":
                renderer_pids.add(proc.pid)
            else:
                subtype = next((arg.split("=", 1)[1] for arg in args if arg.startswith("--utility-sub-type=")), kind)
                auxiliary[proc.pid] = "browser" if proc.pid == os.getpid() else subtype
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    # Qt exposes the actual renderer PID even when Chromium rewrites argv.
    live_pids = {key[0] for key in end}
    state = moonbrowser.QWebEnginePage.LifecycleState
    page_renderer_pids = {p.renderProcessPid() for p in pages
                          if p.lifecycleState() != state.Discarded and p.renderProcessPid() > 0}
    renderer_pids.update(page_renderer_pids & live_pids)
    renderer_pids.intersection_update(live_pids)
    process_roles = Counter(auxiliary.get(pid, "unknown") for pid in live_pids - renderer_pids)
    return {"tabs": browser.tabs.count(), "mode": mode,
            "pss_mib": round(sum(v[0] for v in end.values()) / 1048576, 2),
            "rss_mib": round(sum(v[1] for v in end.values()) / 1048576, 2),
            "cpu_percent_one_core": round(100 * cpu / duration, 2),
            "processes": len(end), "process_set_changed": start.keys() != end.keys(),
            "renderer_processes": len(renderer_pids),
            "page_renderer_pids": sorted(page_renderer_pids),
            "auxiliary_process_roles": dict(process_roles),
            "materialized_tabs": len(pages),
            "deferred_tabs": browser.tabs.count() - len(pages),
            "frozen_tabs": sum(p.lifecycleState() == state.Frozen for p in pages),
            "discarded_tabs": sum(p.lifecycleState() == state.Discarded for p in pages)}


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
        app = QApplication(sys.argv[:1])
        settings = QSettings("MoonOS", "MoonBrowser")
        urls = [moonbrowser.HOME + f"restored-{i}" for i in range(10)]
        settings.setValue("session/restore", True)
        settings.setValue("session/tabs", json.dumps([{"url": url} for url in urls]))
        settings.setValue("session/selected", 6)
        settings.sync()
        browser = moonbrowser.Browser()
        browser.show()
        def sample(mode):
            row = measure(app, browser, mode)
            report["samples"].append(row)
            print("BENCHMARK:", json.dumps(row), flush=True)
            Path("moonbrowser-performance.json").write_text(json.dumps(report, indent=2))
            return row
        try:
            wait_for(app, lambda: browser.view().title() == "Benchmark", "restored active tab")
            initial = sample("restore_lazy_10")
            assert browser.tabs.currentIndex() == 6
            assert initial["materialized_tabs"] == 1 and initial["deferred_tabs"] == 9
            assert initial["renderer_processes"] == 1, initial
            assert all(Handler.requests[f"/restored-{i}"] == (1 if i == 6 else 0)
                       for i in range(10)), Handler.requests
            browser.save_session()
            assert [r["url"] for r in browser.read_records("session/tabs")] == urls
            for i in range(10):
                browser.tabs.setCurrentIndex(i)
                wait_for(app, lambda: browser.view().title() == "Benchmark", f"restore tab {i}")
            loaded = sample("restore_all_loaded")
            for _ in range(9):
                browser.close_tab(0)
            QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            pump(app, 10)
            closed = sample("close_9_of_10")
            assert closed["pss_mib"] < loaded["pss_mib"], (loaded, closed)
            # Shared renderer processes can legitimately survive tab closure.
            assert closed["renderer_processes"] <= loaded["renderer_processes"]
            assert closed["processes"] <= loaded["processes"]
            browser.restore_action.setChecked(False)
            for count in (1, 5, 10, 20):
                browser.gaming_action.setChecked(False)
                while browser.tabs.count() < count:
                    browser.new_tab(moonbrowser.HOME + str(browser.tabs.count()))
                wait_for(app, lambda: all(browser.tabs.widget(i).title() == "Benchmark"
                                          for i in range(browser.tabs.count())), f"{count} tabs loaded", 90)
                for mode in ("normal", "gaming"):
                    browser.gaming_action.setChecked(mode == "gaming")
                    if mode == "gaming":
                        # Real idle policy: never force lifecycle states.
                        pump(app, 45)
                        sample("gaming_frozen")
                        pump(app, 65)
                    row = sample(mode)
                    if mode == "normal":
                        normal = row
                    elif count > 1:
                        assert row["discarded_tabs"] > 0, row
                        assert row["pss_mib"] < normal["pss_mib"], (normal, row)
                        assert row["renderer_processes"] <= normal["renderer_processes"]
                        assert row["processes"] <= normal["processes"]
                        # Selecting a discarded tab must reload it.
                        state = moonbrowser.QWebEnginePage.LifecycleState
                        index = next(i for i in range(browser.tabs.count())
                                     if browser.tabs.widget(i).page().lifecycleState() == state.Discarded)
                        target = browser.tabs.widget(index)
                        path = target.url().path()
                        requests_before = Handler.requests[path]
                        loaded_events = []
                        target.loadFinished.connect(loaded_events.append)
                        browser.tabs.setCurrentIndex(index)
                        wait_for(app, lambda: True in loaded_events
                                 and target.page().lifecycleState() == state.Active,
                                 "discarded tab content reloaded", 90)
                        pump(app, 3)
                        assert Handler.requests[path] == requests_before + 1, Handler.requests
                        assert loaded_events == [True], loaded_events
                        target.loadFinished.disconnect(loaded_events.append)
                        browser.gaming_action.setChecked(False)
                        # Reload remaining discarded pages for the next normal sample.
                        for i in range(browser.tabs.count()):
                            browser.tabs.setCurrentIndex(i)
                            wait_for(app, lambda: browser.view().page().renderProcessPid() > 0,
                                     "renderer restored")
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
