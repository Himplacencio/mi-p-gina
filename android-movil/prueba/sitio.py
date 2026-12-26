"""Una página de mentira para probar el navegador: sitio.py <registro>"""
import sys, http.server
R = open(sys.argv[1], "a", encoding="utf-8")
P = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Sitio de prueba</title><body style="font:20px sans-serif;margin:20px">
<h1>Hola desde el sitio</h1><p><a href="/dos">Ir a la dos</a><p><a href="tel:123">Llamar</a><p><a href="/baja">Bajar archivo</a><p><button onclick="var v = document.getElementById('v'); (v.requestFullscreen || v.webkitRequestFullscreen).call(v)">Pantalla completa</button><div id=v style="background:#063;color:#fff">Caja verde</div><p><input type=file aria-label="Elegir foto"><div style="height:3000px">Largo</div>"""
class S(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        R.write(s.path + "\n"); R.flush(); c = {"/": P, "/dos": P.replace("Hola desde el sitio", "Esta es la dos")}.get(s.path)
        if s.path == "/baja": b = b"hola desde la descarga"; s.send_response(200); s.send_header("Content-Type", "text/plain"); s.send_header("Content-Disposition", 'attachment; filename="regalo.txt"')
        elif c: b = c.encode(); s.send_response(200); s.send_header("Content-Type", "text/html; charset=utf-8")
        else: b = b"no"; s.send_response(404)
        s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", 8098), S).serve_forever()
