#!/usr/bin/env python3
"""Recibe por PUT (puerto 8002) las capturas que manda la máquina virtual y las deja en la carpeta actual."""
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class Recibir(BaseHTTPRequestHandler):
    def do_PUT(self):
        n = int(self.headers.get("Content-Length", 0))
        open("captura-" + os.path.basename(self.path), "wb").write(self.rfile.read(n))
        self.send_response(201); self.end_headers()


HTTPServer(("", 8002), Recibir).serve_forever()
