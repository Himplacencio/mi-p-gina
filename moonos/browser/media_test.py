"""Exercise actual HTML5 audio/video playback using locally generated fixtures."""
import sys
import functools
import json
import os
import subprocess
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PyQt6.QtCore import Qt, QCoreApplication, QEvent, QPoint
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
<button id="playButton" style="width:240px;height:80px;display:block">Play</button>
<video id="v" src="video.webm" muted playsinline loop></video>
<audio id="a" src="audio.wav" loop></audio>
<video id="mp4" src="combined.mp4" playsinline></video>
<audio id="opus" src="audio.ogg"></audio>
<script>
window.pageReady = false;
requestAnimationFrame(() => requestAnimationFrame(() => { window.pageReady = true; }));
window.report = {clicks: 0, trusted: false};
document.getElementById("playButton").addEventListener("click", function (event) {
  window.report.clicks++;
  window.report.trusted = event.isTrusted && Boolean(navigator.userActivation?.isActive);
  for (const id of ['v','a','mp4','opus']) {
    const m = document.getElementById(id);
    m.play().catch(e => window.report[id] = String(e));
  }
});
</script></body></html>""")
        server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(SimpleHTTPRequestHandler, directory=directory))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        moonbrowser.HOME = f"http://127.0.0.1:{server.server_port}/index.html"
        app = QApplication(sys.argv[:1])
        browser = moonbrowser.Browser()
        browser.show()
        state = {"stage": "loading"}
        try:
            view = browser.view()
            loaded = []
            view.loadFinished.connect(loaded.append)
            wait_for(app, lambda: True in loaded, "media fixture loaded", 45)
            state["stage"] = "compositor"
            browser.raise_()
            browser.activateWindow()
            view.setFocus(Qt.FocusReason.MouseFocusReason)
            geometry = {}
            def ready_probe():
                view.page().runJavaScript("""JSON.stringify(window.pageReady ? (() => {
                    const r = document.getElementById('playButton').getBoundingClientRect();
                    const x = r.left + r.width / 2, y = r.top + r.height / 2;
                    return {x, y, hit: document.elementFromPoint(x,y)?.id,
                            dpr: window.devicePixelRatio};
                })() : {})""", lambda value: geometry.update(json.loads(value)) if value else None)
                return geometry.get("hit") == "playButton"
            wait_for(app, ready_probe, "compositor and button geometry ready", 20)
            state["button_geometry"] = geometry
            state["stage"] = "click_delivery"
            clicked = []
            def clicked_probe():
                view.page().runJavaScript("window.report.clicks", clicked.append)
                return any(isinstance(value, (int, float)) and value > 0 for value in clicked)
            # Use native X11/XTEST input instead of synthetic Qt widget events.
            # CI explicitly fixes device scale to 1; account for Qt logical coordinates.
            scale = view.devicePixelRatioF()
            point = view.mapToGlobal(QPoint(round(geometry["x"] * geometry["dpr"] / scale),
                                            round(geometry["y"] * geometry["dpr"] / scale)))
            for attempt in range(2):
                subprocess.run(["xdotool", "mousemove", "--sync", str(round(point.x()*scale)),
                                str(round(point.y()*scale)), "click", "1"], check=True, timeout=10)
                try:
                    wait_for(app, clicked_probe, "HTML play button received click", 8)
                    break
                except AssertionError:
                    if attempt == 1:
                        raise
            state["stage"] = "playback_probing"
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
                    aac: document.querySelector('#a').canPlayType('audio/mp4; codecs="mp4a.40.2"'),
                    opus: document.querySelector('#opus').canPlayType('audio/ogg; codecs="opus"')
                  }})""", lambda value: state.update(json.loads(value)) if value else None)
                return (all(state.get(key, 0) > 0.5 for key in ("video", "audio", "mp4", "opus"))
                        and state.get("width", 0) > 0 and state.get("mp4Width", 0) > 0
                        and state.get("events", {}).get("trusted") is True
                        and not any(state.get(key) for key in ("videoError", "audioError", "mp4Error", "opusError")))
            wait_for(app, sample, "actual VP8, WAV, H.264/AAC and Opus playback", 35)
            # Test background lifecycle protection using actual media and Qt state.
            import time
            lifecycle = moonbrowser.QWebEnginePage.LifecycleState
            browser.new_tab("about:blank")
            browser.gaming_action.setChecked(True)
            wait_for(app, lambda: view.page().recentlyAudible(), "actual audible background page", 15)
            for age in (35, 100):
                browser.inactive_since[view] = time.monotonic() - age
                browser.update_lifecycle()
                assert view.page().lifecycleState() == lifecycle.Active, "audible page suspended"
            state["gaming_audio_protected"] = True
            # Stop every audible element; keep only the muted looping video.
            paused = []
            view.page().runJavaScript("for(const id of ['a','mp4','opus']) document.getElementById(id).pause(); true", paused.append)
            wait_for(app, lambda: True in paused, "audible elements paused")
            wait_for(app, lambda: not view.page().recentlyAudible(), "recent audio cleared", 90)
            playing = []
            view.page().runJavaScript("!document.querySelector('#v').paused && document.querySelector('#v').muted", playing.append)
            wait_for(app, lambda: True in playing, "muted video still playing")
            state["muted_video_recommended_state"] = view.page().recommendedState().name
            for age in (35, 100):
                browser.inactive_since[view] = time.monotonic() - age
                browser.update_lifecycle()
                assert view.page().lifecycleState() == lifecycle.Active, "muted video suspended"
            state["gaming_muted_video_protected"] = True
            browser.gaming_action.setChecked(False)
            state["stage"] = "passed"
        finally:
            print("MEDIA REPORT:", json.dumps(state), flush=True)
            Path("moonbrowser-media.json").write_text(json.dumps(state, indent=2))
            browser.grab().save("moonbrowser-media.png")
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
