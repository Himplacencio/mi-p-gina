"""Un servicio de IA de mentira, con el formato de OpenAI, para probar «Mi API» sin internet ni llave."""
import http.server, json, sys
class S(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(json.dumps({"data": [{"id": "models/modelo-nuevo"}, {"id": "text-embedding-1"}]}).encode())
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); buena = self.headers.get("Authorization") == "Bearer llave-de-prueba"
        open(sys.argv[1], "a").write(json.dumps({"ruta": self.path, "llave": buena, "modelo": d["model"], "mensajes": len(d["messages"]), "ultimo": d["messages"][-1]["content"]}, ensure_ascii=False) + "\n")
        self.send_response(200 if buena else 401); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
        if buena:
            for p in ("Hola, ", "soy el **servicio** ", "de prueba con ñandú."): self.wfile.write(("data: " + json.dumps({"choices": [{"delta": {"content": p}}]}) + "\n\n").encode())
            self.wfile.write(b"data: [DONE]\n\n")
http.server.HTTPServer(("127.0.0.1", 8099), S).serve_forever()
