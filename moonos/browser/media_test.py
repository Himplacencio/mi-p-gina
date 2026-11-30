"""Exercise actual HTML5 audio/video playback using locally generated fixtures."""
import functools
import json
import os
import subprocess
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PyQt6.QtCore import QUrl, Qt, QCoreApplication, QEvent, QPoint
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication
import moonbrowser
from smoke_test import wait_for


def main():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for key in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"):
            os.environ[key] = str(root / key)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                        "-i", "testsrc2=size=320x180:rate=15", "-t", "5",
                        "-c:v", "libvpx", "-pix_fmt", "yuv420p", str(root / "video.webm")], check=True)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                        "-i", "sine=frequency=440:sample_rate=44100", "-t", "5",
                        "-c:a", "pcm_s16le", str(root / "audio.wav")], check=True)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                        "-i", "testsrc2=size=320x180:rate=15", "-f", "lavfi",
                        "-i", "sine=frequency=440:sample_rate=44100", "-t", "8",
                        "-c:v", "libx264", "-profile:v", "baseline", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-movflags", "+faststart", str(root / "combined.mp4")], check=True)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                        "-i", "sine=frequency=440:sample_rate=44100", "-t", "8",
                        "-c:a", "libopus", str(root / "audio.ogg")], check=True)
        (root / "index.html").write_text("""<!doctype html><html><body style="margin:0">
<button id="playButton" style="width:240px;height:80px">Play</button>
<video id="v" src="video.webm" muted playsinline></video>
<audio id="a" src="audio.wav"></audio>
<video id="mp4" src="combined.mp4" playsinline></video>
<audio id="opus" src="audio.ogg"></audio>
<script>
window.report = {clicks: 0};
document.getElementById("playButton").addEventListener("click", function () {
  window.report.clicks++;
  window.report.trusted = navigator.userActivation.isActive;
  for (const id of ['v','a','mp4','opus']) {
    const m = document.getElementById(id);
    m.play().catch(e => window.report[id] = String(e));
  }
});
</script></body></html>""")
        server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(SimpleHTTPRequestHandler, directory=directory))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        moonbrowser.HOME = f"http://127.0.0.1:{server.server_port}/index.html"
        app = QApplication([])
        browser = moonbrowser.Browser()
        browser.show()
        try:
            view = browser.view()
            loaded = []
            view.loadFinished.connect(loaded.append)
            wait_for(app, lambda: True in loaded, "media fixture loaded", 45)
            browser.raise_()
            browser.activateWindow()
            view.setFocus()
            app.processEvents()
            # Resolve the actual widget under the HTML button, rather than assuming
            # that the focus proxy shares the viewport origin.
            point = view.mapToGlobal(QPoint(100, 35))
            target = QApplication.widgetAt(point)
            if target is None or not (target is view or view.isAncestorOf(target)):
                raise AssertionError("HTML button is not exposed in virtual display")
            QTest.mouseClick(target, Qt.MouseButton.LeftButton, pos=target.mapFromGlobal(point))
            clicked = []
            def clicked_probe():
                view.page().runJavaScript("window.report.clicks", clicked.append)
                return any(value and value > 0 for value in clicked)
            wait_for(app, clicked_probe, "HTML play button received click", 10)
            state = {}
            def sample():
                view.page().runJavaScript("""JSON.stringify({
                  video: document.querySelector('#v').currentTime,
                  audio: document.querySelector('#a').currentTime,
                  width: document.querySelector('#v').videoWidth,
                  mp4: document.querySelector('#mp4').currentTime,
                  mp4Width: document.querySelector('#mp4').videoWidth,
                  opus: document.querySelector('#opus').currentTime,
                  mp4Error: document.querySelector('#mp4').error?.message || null,
                  opusError: document.querySelector('#opus').error?.message || null,
                  events: window.report,
                  videoError: document.querySelector("#v").error?.message || null,
                  audioError: document.querySelector("#a").error?.message || null,
                  codecs: {
                    webm: document.querySelector('#v').canPlayType('video/webm; codecs="vp8"'),
                    h264: document.querySelector('#v').canPlayType('video/mp4; codecs="avc1.42E01E"'),
                    aac: document.querySelector('#a').canPlayType('audio/mp4; codecs="mp4a.40.2"')
                  }})""", lambda value: state.update(json.loads(value)) if value else None)
                return (all(state.get(key, 0) > 0.5 for key in ("video", "audio", "mp4", "opus"))
                        and state.get("width", 0) > 0 and state.get("mp4Width", 0) > 0
                        and state.get("events", {}).get("trusted") is True
                        and not any(state.get(key) for key in ("videoError", "audioError", "mp4Error", "opusError")))
            try:
                wait_for(app, sample, "actual VP8, WAV, H.264/AAC and Opus playback", 35)
            finally:
                print("MEDIA REPORT:", json.dumps(state), flush=True)
                Path("moonbrowser-media.json").write_text(json.dumps(state, indent=2))
                browser.grab().save("moonbrowser-media.png")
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
