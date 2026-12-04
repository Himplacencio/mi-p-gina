"""Verificación del AISLAMIENTO de páginas en MoonBrowser.

1. Dos sitios distintos (127.0.0.1 y localhost) en dos pestañas corren en procesos distintos.
2. Un iframe de otro sitio no puede leer el documento de la página que lo contiene (ni al revés).
3. Los procesos de las páginas corren encerrados (sandbox): seccomp activo y sin privilegios nuevos.
4. La ventana privada no ve las cookies de la normal, y lo privado no queda guardado.
5. Una página web no puede abrir archivos locales (file://).
Escribe moonbrowser-aislamiento.json y termina con 1 si algo falla.
"""
import functools
import json
import os
import sys
import tempfile
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import psutil
from PyQt6.QtCore import QCoreApplication, QEvent, QUrl
from PyQt6.QtWidgets import QApplication

import moonbrowser


class Silencio(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def esperar(app, cond, timeout=30):
    fin = time.monotonic() + timeout
    while time.monotonic() < fin:
        app.processEvents()
        if cond():
            return True
        time.sleep(0.02)
    return False


def js(app, page, codigo, timeout=10):
    caja = []
    page.runJavaScript(codigo, caja.append)
    esperar(app, lambda: caja, timeout)
    return caja[0] if caja else None


def cargar(app, vista, url):
    listo = []
    vista.loadFinished.connect(listo.append)
    vista.setUrl(QUrl(url))
    esperar(app, lambda: listo, 30)
    vista.loadFinished.disconnect()
    time.sleep(0.5)
    esperar(app, lambda: False, 0.5)


def main():
    res = {}
    falla = False

    def anotar(clave, ok, detalle):
        nonlocal falla
        res[clave] = {"ok": bool(ok), "detalle": detalle}
        falla |= not ok
        print(f"  {'PASA' if ok else 'FALLA'}: {clave}: {detalle}", flush=True)

    with tempfile.TemporaryDirectory() as d:
        raiz = Path(d)
        for k in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"):
            os.environ[k] = str(raiz / k)
        (raiz / "secreto.txt").write_text("dato local secreto")
        srv = ThreadingHTTPServer(("0.0.0.0", 0), functools.partial(Silencio, directory=d))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        p = srv.server_port
        a, b_ = f"http://127.0.0.1:{p}", f"http://localhost:{p}"
        (raiz / "a.html").write_text('<!doctype html><title>A</title><script>document.cookie="sesion=normal; path=/"</script>'
                                     f'<iframe id="f" src="{b_}/b.html"></iframe>')
        (raiz / "a3.html").write_text(f'<!doctype html><title>A3</title><script>window.msj=[];addEventListener("message",e=>msj.push(e.data))</script><iframe id="f" src="http://127.0.0.2:{p}/b.html"></iframe>')
        (raiz / "b.html").write_text("<!doctype html><title>B</title><p>sitio B</p><script>parent.postMessage('cargo:'+location.host,'*')</script>")
        (raiz / "c.html").write_text("<!doctype html><title>C</title><p>otro sitio</p>")
        moonbrowser.HOME = a + "/c.html"

        app = QApplication(sys.argv[:1])
        nav = moonbrowser.Browser()
        nav.show()
        priv = None
        try:
            print("--- Aislamiento de páginas")
            v1 = nav.view()
            cargar(app, v1, a + "/a.html")
            nav.new_tab(b_ + "/c.html")
            v2 = nav.view()
            esperar(app, lambda: not v2.loading, 30)
            esperar(app, lambda: False, 1.0)
            p1, p2 = v1.page().renderProcessPid(), v2.page().renderProcessPid()
            anotar("procesos_por_sitio", p1 and p2 and p1 != p2, f"pestaña 127.0.0.1 → proceso {p1}, pestaña localhost → proceso {p2}")

            leer = js(app, v1.page(), "(()=>{try{return 'LEYO: '+document.getElementById('f').contentDocument.title}"
                                      "catch(e){return 'BLOQUEADO: '+e.name}})()")
            anotar("iframe_de_otro_sitio", leer and ("BLOQUEADO" in leer or leer == "LEYO: undefined"), f"leer el iframe de localhost desde 127.0.0.1 → {leer}")

            # Procesos de páginas: Chromium los crea copiando su proceso «zygote» (por eso llevan ese nombre).
            def zygotes():
                """Todos los procesos hijos de Qt WebEngine, salvo los de GPU y utilidades."""
                vivos = set()
                for h in psutil.Process().children(recursive=True):
                    try:
                        linea = " ".join(h.cmdline())
                    except psutil.Error:
                        linea = ""
                    if "--type=gpu" not in linea and "--type=utility" not in linea:
                        vivos.add(h.pid)
                return vivos

            def arbol():
                for h in psutil.Process().children(recursive=True):
                    try:
                        print(f"     {h.pid:>6} ← {h.ppid():>6} {' '.join(h.cmdline())[:110]}")
                    except psutil.Error as e:
                        print(f"     {h.pid:>6} (no se puede leer: {e.__class__.__name__})")
            sin_sandbox = any("--no-sandbox" in " ".join(h.cmdline()) for h in psutil.Process().children(recursive=True))
            antes = zygotes()
            # el mismo sitio (127.0.0.1) con un iframe de un TERCER sitio (127.0.0.2): con aislamiento por sitio
            # el iframe necesita un proceso nuevo; sin aislamiento comparte el de la página
            cargar(app, v1, a + "/a3.html")
            esperar(app, lambda: False, 2.0)
            despues = zygotes()
            print("  procesos de Qt WebEngine (pid ← padre, orden):"); arbol()
            nuevos = len(despues - antes)
            leer3 = js(app, v1.page(), "(()=>{try{return 'LEYO: '+document.getElementById('f').contentDocument.title}"
                                       "catch(e){return 'BLOQUEADO: '+e.name}})()")
            cargo = js(app, v1.page(), "JSON.stringify(window.msj||[])")
            print(f"  el iframe de 127.0.0.2 avisó que cargó: {cargo}")
            print(f"  opciones de Chromium: {os.environ.get('QTWEBENGINE_CHROMIUM_FLAGS', '')}")
            anotar("iframe_en_otro_proceso", nuevos >= 1 and v1.page().renderProcessPid() == p1,
                   f"la página siguió en su proceso {v1.page().renderProcessPid()} y el iframe de 127.0.0.2 abrió {nuevos} proceso(s) nuevo(s); leerlo → {leer3}")
            encerrados = []
            for pid in sorted({p1, p2} | (despues - antes)):
                try:
                    st = Path(f"/proc/{pid}/status").read_text()
                except OSError:
                    continue
                camp = dict(line.split(":", 1) for line in st.splitlines() if ":" in line)
                encerrados.append((pid, camp.get("Seccomp", "?").strip(), camp.get("NoNewPrivs", "?").strip()))
            sand = bool(encerrados) and all(s_ == "2" and n == "1" for _, s_, n in encerrados)
            anotar("sandbox_de_paginas", sand and not sin_sandbox,
                   f"(proceso, seccomp, sin-privilegios-nuevos): {encerrados}" + (" (¡corre con --no-sandbox!)" if sin_sandbox else ""))

            archivo = js(app, v1.page(), f"fetch('file://{raiz}/secreto.txt').then(r=>r.text()).then(t=>window.r='LEYO').catch(e=>window.r='BLOQUEADO'); 1")
            esperar(app, lambda: False, 1.5)
            r = js(app, v1.page(), "window.r||'sin respuesta'")
            anotar("archivos_locales", r != "LEYO", f"una página web intenta leer un archivo local → {r}")

            print("--- Ventana privada")
            priv = moonbrowser.Browser(private=True)
            priv.show()
            vp = priv.view()
            cargar(app, vp, a + "/c.html")
            cookie_priv = js(app, vp.page(), "document.cookie")
            anotar("privada_no_ve_cookies", cookie_priv in ("", None), f"cookies que ve la ventana privada en 127.0.0.1: «{cookie_priv}»")
            js(app, vp.page(), 'document.cookie="privada=1; path=/"; localStorage.setItem("privado","1"); 1')
            cargar(app, v1, a + "/c.html")
            cookie_norm = js(app, v1.page(), "document.cookie + ' | ' + localStorage.getItem('privado')")
            anotar("normal_no_ve_lo_privado", "privada" not in (cookie_norm or "") and (cookie_norm or "").endswith("null"),
                   f"la ventana normal ve: «{cookie_norm}»")
            anotar("privada_sin_disco", priv.profile.isOffTheRecord(), f"perfil privado fuera del disco: {priv.profile.isOffTheRecord()}")
        finally:
            Path("moonbrowser-aislamiento.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
            for w in (priv, nav):
                if w is None:
                    continue
                w.lifecycle_timer.stop()
                while w.tabs.count():
                    t = w.tabs.widget(0); w.tabs.removeTab(0); t.deleteLater()
                QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
                w.close()
            srv.shutdown()
    print("RESULTADO:", "FALLA" if falla else "PASA")
    sys.exit(1 if falla else 0)


if __name__ == "__main__":
    main()
