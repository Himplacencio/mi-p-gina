"""Verificación de MoonBrowser: formatos multimedia con sonido REAL y descargas en modo gaming.

Se corre con el código de MoonBrowser de una rama (PYTHONPATH=<rama>/moonos/browser), dentro de una
pantalla virtual (xvfb) y con una salida de audio virtual de PulseAudio («moonbrowser_test»).

1. Formatos: cada archivo se reproduce SOLO, y mientras suena se graba la salida de audio del sistema
   (el «monitor» de la salida virtual). Pasa si el tiempo avanza, no hay error, el video tiene cuadros
   decodificados y la grabación tiene sonido (no silencio).
2. Descargas en modo gaming: con el modo gaming activo y pestañas de fondo «viejas», se descarga un
   archivo de 24 MB servido despacio. Mientras baja, ninguna pestaña de fondo se congela; al terminar,
   el archivo está completo y su SHA-256 coincide.
Escribe moonbrowser-formatos.json y termina con 1 si algo falla.
"""
import functools
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PyQt6.QtCore import QCoreApplication, QEvent, QUrl
from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
from PyQt6.QtWidgets import QApplication, QFileDialog

import moonbrowser

SINK = os.environ.get("MOONBROWSER_SINK", "moonbrowser_test")
FORMATOS = [
    # nombre, archivo, etiqueta, argumentos de ffmpeg (video de prueba + tono de 440 Hz)
    ("H.264 + AAC (MP4)", "h264-aac.mp4", "video", ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart"]),
    ("VP9 + Opus (WebM)", "vp9-opus.webm", "video", ["-c:v", "libvpx-vp9", "-b:v", "300k", "-c:a", "libopus"]),
    ("VP8 + Vorbis (WebM)", "vp8-vorbis.webm", "video", ["-c:v", "libvpx", "-b:v", "300k", "-c:a", "libvorbis"]),
    ("AV1 + Opus (WebM)", "av1-opus.webm", "video", ["-c:v", "libsvtav1", "-preset", "12", "-c:a", "libopus"]),
    ("Opus (Ogg)", "opus.ogg", "audio", ["-vn", "-c:a", "libopus"]),
    ("Opus (WebM)", "opus.webm", "audio", ["-vn", "-c:a", "libopus"]),
    ("AAC (M4A)", "aac.m4a", "audio", ["-vn", "-c:a", "aac"]),
    ("MP3", "audio.mp3", "audio", ["-vn", "-c:a", "libmp3lame"]),
    ("FLAC", "audio.flac", "audio", ["-vn", "-c:a", "flac"]),
    ("WAV", "audio.wav", "audio", ["-vn", "-c:a", "pcm_s16le"]),
]
GRANDE = 24 * 1024 * 1024


def esperar(app, cond, etiqueta, timeout=30):
    fin = time.monotonic() + timeout
    while time.monotonic() < fin:
        app.processEvents()
        if cond():
            return True
        time.sleep(0.02)
    print(f"  (tiempo agotado: {etiqueta})", flush=True)
    return False


def js(app, page, codigo, timeout=10):
    caja = []
    page.runJavaScript(codigo, caja.append)
    esperar(app, lambda: caja, "javascript", timeout)
    return caja[0] if caja else None


def grabar_salida(segundos):
    """Graba la salida de audio del sistema y devuelve el volumen medio y máximo (dB)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "pulse", "-i", f"{SINK}.monitor", "-t", str(segundos),
                        "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, timeout=segundos + 20)
    media = re.search(r"mean_volume: (-?[\d.]+|-inf) dB", r.stderr)
    maximo = re.search(r"max_volume: (-?[\d.]+|-inf) dB", r.stderr)
    conv = lambda m: float(m.group(1)) if m and m.group(1) != "-inf" else -200.0  # noqa: E731
    return conv(media), conv(maximo)


class Lento(SimpleHTTPRequestHandler):
    """Sirve /grande.bin despacio (unos 3 MB/s) para que la descarga dure varios segundos."""
    def do_GET(self):
        if self.path != "/grande.bin":
            return super().do_GET()
        datos = self.server.grande
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Disposition", 'attachment; filename="grande.bin"')
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        for i in range(0, len(datos), 256 * 1024):
            self.wfile.write(datos[i:i + 256 * 1024])
            time.sleep(0.08)

    def log_message(self, *a):
        pass


def main():
    resultado = {"formatos": {}, "descarga_gaming": {}}
    falla = False
    with tempfile.TemporaryDirectory() as d:
        raiz = Path(d)
        for k in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"):
            os.environ[k] = str(raiz / k)
        for nombre, archivo, tipo, args in FORMATOS:
            entrada = ["-f", "lavfi", "-i", "testsrc2=size=640x360:rate=24"] if tipo == "video" else []
            r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *entrada, "-f", "lavfi",
                                "-i", "sine=frequency=440:sample_rate=48000", "-t", "10", *args, str(raiz / archivo)])
            if r.returncode:
                resultado["formatos"][nombre] = {"ok": False, "motivo": "ffmpeg no pudo crear el archivo de prueba"}
        for f in FORMATOS:
            (raiz / f"{f[1]}.html").write_text(
                f'<!doctype html><body style="margin:0;background:#111"><{f[2]} id="m" src="{f[1]}" playsinline '
                f'style="width:640px"></{f[2]}></body>')
        (raiz / "pestana.html").write_text("<!doctype html><title>fondo</title><p>pestaña de fondo</p>")
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Lento, directory=d))
        servidor.grande = os.urandom(GRANDE)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{servidor.server_port}"
        moonbrowser.HOME = base + "/pestana.html"

        app = QApplication(sys.argv[:1])
        b = moonbrowser.Browser()
        b.show()
        try:
            v = b.view()
            # Sin gesto del usuario: la prueba da «play» por JavaScript (el clic real ya lo prueba media_test.py)
            v.settings().setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)
            print("Silencio de base (sin nada sonando):", grabar_salida(2))
            print("--- Formatos (cada uno solo; se graba la salida de audio)")
            for nombre, archivo, tipo, _ in FORMATOS:
                if nombre in resultado["formatos"]:
                    print(f"  {nombre}: no se pudo preparar"); falla = True; continue
                listo = []
                v.loadFinished.connect(listo.append)
                v.setUrl(QUrl(f"{base}/{archivo}.html"))
                esperar(app, lambda: listo, "página cargada", 30)
                v.loadFinished.disconnect()
                puede = js(app, v.page(), "document.getElementById('m').canPlayType("
                           + json.dumps({"video": "video/mp4", "audio": "audio/ogg"}[tipo]) + ")")
                js(app, v.page(), "window.err=null; const m=document.getElementById('m');"
                   "m.onerror=()=>window.err=(m.error&&m.error.message)||'error'; m.play().catch(e=>window.err=String(e)); true")
                time.sleep(1.0)
                # grabar mientras suena (en otro hilo, para que Qt siga trabajando)
                vol = {}
                hilo = threading.Thread(target=lambda: vol.update(zip(("media", "max"), grabar_salida(3))))
                hilo.start()
                while hilo.is_alive():
                    app.processEvents(); time.sleep(0.02)
                estado = js(app, v.page(), """JSON.stringify((()=>{const m=document.getElementById('m');
                  const q=m.getVideoPlaybackQuality?m.getVideoPlaybackQuality():null;
                  return {t:m.currentTime, err:window.err, w:m.videoWidth||0, cuadros:q?q.totalVideoFrames:0,
                          perdidos:q?q.droppedVideoFrames:0, pausado:m.paused};})())""")
                e = json.loads(estado) if estado else {}
                js(app, v.page(), "document.getElementById('m').pause(); true")
                suena = vol.get("max", -200) > -30 and vol.get("media", -200) > -60
                imagen = tipo == "audio" or (e.get("w", 0) > 0 and e.get("cuadros", 0) > 10)
                ok = bool(e) and not e.get("err") and e.get("t", 0) > 1.5 and suena and imagen
                resultado["formatos"][nombre] = {"ok": ok, "suena": suena, "volumen_medio_db": vol.get("media"),
                                                 "volumen_max_db": vol.get("max"), "avance_s": round(e.get("t", 0), 2),
                                                 "error": e.get("err"), "ancho_video": e.get("w"),
                                                 "cuadros": e.get("cuadros"), "canPlayType": puede}
                falla |= not ok
                print(f"  {'PASA' if ok else 'FALLA'}: {nombre}: avance {e.get('t', 0):.1f} s, sonido "
                      f"{'sí' if suena else 'NO'} (medio {vol.get('media')} dB, máx {vol.get('max')} dB)"
                      + (f", video {e.get('w')} px y {e.get('cuadros')} cuadros" if tipo == "video" else "")
                      + (f", error: {e.get('err')}" if e.get("err") else ""), flush=True)
                time.sleep(0.5)

            print("--- Descarga en modo gaming")
            destino = raiz / "descargas" / "grande.bin"
            destino.parent.mkdir()
            QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (str(destino), ""))
            fondo = []
            for _ in range(3):
                b.new_tab(base + "/pestana.html")
                fondo.append(b.view())
            time.sleep(2)
            b.tabs.setCurrentWidget(v)
            app.processEvents()
            b.gaming_action.setChecked(True)
            estado_lc = QWebEnginePage.LifecycleState
            v.setUrl(QUrl(base + "/grande.bin"))
            esperar(app, lambda: b.downloads, "la descarga empezó", 20)
            congeladas = 0
            vueltas = 0
            while b.downloads and b.downloads[-1]["status"] not in ("Completada", "Cancelada", "Interrumpida"):
                for f in fondo:
                    b.inactive_since[f] = time.monotonic() - 200        # «hace mucho que no se usa»
                b.update_lifecycle()
                congeladas = max(congeladas, sum(f.page().lifecycleState() != estado_lc.Active for f in fondo))
                vueltas += 1
                esperar(app, lambda: False, "", 0.25)
                if vueltas > 400:
                    break
            final = b.downloads[-1]["status"] if b.downloads else "sin descarga"
            esperar(app, lambda: destino.exists() and destino.stat().st_size == GRANDE, "archivo completo", 10)
            completo = destino.exists() and hashlib.sha256(destino.read_bytes()).digest() == hashlib.sha256(servidor.grande).digest()
            ok = final == "Completada" and completo and congeladas == 0
            resultado["descarga_gaming"] = {"ok": ok, "estado": final, "sha256_coincide": completo,
                                            "pestanas_de_fondo_congeladas_durante_la_descarga": congeladas,
                                            "revisiones": vueltas}
            falla |= not ok
            print(f"  {'PASA' if ok else 'FALLA'}: descarga {final}, SHA-256 {'coincide' if completo else 'NO coincide'}, "
                  f"pestañas de fondo congeladas mientras bajaba: {congeladas} (revisado {vueltas} veces)", flush=True)
            # al terminar, el modo gaming vuelve a poder congelar las de fondo
            for f in fondo:
                b.inactive_since[f] = time.monotonic() - 200
            b.update_lifecycle()
            resultado["descarga_gaming"]["despues_estados"] = [f.page().lifecycleState().name for f in fondo]
            resultado["descarga_gaming"]["despues_recomendado"] = [f.page().recommendedState().name for f in fondo]
            print("  después de la descarga:", resultado["descarga_gaming"]["despues_estados"],
                  "recomendado por Chromium:", resultado["descarga_gaming"]["despues_recomendado"])
            b.gaming_action.setChecked(False)
        finally:
            Path("moonbrowser-formatos.json").write_text(json.dumps(resultado, indent=2, ensure_ascii=False))
            b.lifecycle_timer.stop()
            while b.tabs.count():
                w = b.tabs.widget(0); b.tabs.removeTab(0); w.deleteLater()
            QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            b.close()
            servidor.shutdown()
    print("RESULTADO:", "FALLA" if falla else "PASA")
    sys.exit(1 if falla else 0)


if __name__ == "__main__":
    main()
