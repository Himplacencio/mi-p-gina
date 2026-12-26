"""Una página de mentira para probar el navegador: sitio.py <registro>"""
import sys, zlib, struct, http.server
R = open(sys.argv[1], "a", encoding="utf-8")
P = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Sitio de prueba</title><link rel=apple-touch-icon href=/icono.png><body style="font:20px sans-serif;margin:20px">
<h1>Hola desde el sitio</h1><p><a href="/dos">Ir a la dos</a><p><a href="http://localhost:8098/dos">Otro sitio</a><p><a href="tel:123">Llamar</a><p><a href="/baja">Bajar archivo</a><p><button onclick="var v = document.getElementById('v'); (v.requestFullscreen || v.webkitRequestFullscreen).call(v)">Pantalla completa</button><div id=v style="background:#063;color:#fff">Caja verde</div><p><input type=file aria-label="Elegir foto"><div style="height:3000px">Largo</div>"""
def trozo(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
# un cuadrado rojo de 180 × 180, como el ícono grande que ofrecen las páginas
ICONO = b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", struct.pack(">IIBBBBB", 180, 180, 8, 2, 0, 0, 0)) + trozo(b"IDAT", zlib.compress((b"\0" + b"\xd0\x20\x30" * 180) * 180)) + trozo(b"IEND", b"")
class S(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        R.write(s.path + "\n"); R.flush(); c = {"/": P, "/dos": P.replace("Hola desde el sitio", "Esta es la dos")}.get(s.path)
        if s.path == "/baja": b = b"hola desde la descarga"; s.send_response(200); s.send_header("Content-Type", "text/plain"); s.send_header("Content-Disposition", 'attachment; filename="regalo.txt"')
        elif s.path == "/icono.png": b = ICONO; s.send_response(200); s.send_header("Content-Type", "image/png")
        elif c: b = c.encode(); s.send_response(200); s.send_header("Content-Type", "text/html; charset=utf-8")
        else: b = b"no"; s.send_response(404)
        s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", 8098), S).serve_forever()
