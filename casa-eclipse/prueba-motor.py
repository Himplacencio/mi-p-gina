#!/usr/bin/env python3
"""Un motor de IA de mentira para las pruebas: contesta de a poco, como llama-server."""
import http.server,json,sys,time
P=int(sys.argv[sys.argv.index("--port")+1])
class H(http.server.BaseHTTPRequestHandler):
    protocol_version="HTTP/1.0"
    def log_message(s,*a):pass
    def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(b'{"status":"ok"}')
    def do_POST(s):
        d=json.loads(s.rfile.read(int(s.headers["Content-Length"]))); q=d["messages"][-1]["content"]; t="Mmm, *buena* pregunta 😀. Yo creo que sí. Eso me dijiste: "+q[-60:]
        for x,cab in (("tonto","<me dijo tonto | dolido | nada> "),("perdon","<pide perdón | cariñoso | nada> "),("echar una mano","<quiere ayudarme | alegre | ayuda> "),("siete","<le fue bien | orgulloso | nada> "),("murio","<perdió a su perro | triste | nada> "),("fantasma","<vio algo raro | asustado | nada> ")):
            if x in q.split("] ")[-1]: t=cab+t; break
        else: t="<pregunta algo | curioso | nada> "+t
        if "año" in q or any("buen año" in m["content"] for m in d["messages"] if m["role"]=="assistant"): t="<saluda | alegre | nada> ¡Ay, no me digas! Me alegra que me digas eso. ¿Y tú? ¿Tuviste un buen año?"      # una IA que se queda pegada copiando lo que ya dijo
        if "Resumes charlas" in d["messages"][0]["content"]: t="Tiene una prueba de ciencias."
        s.send_response(200); s.end_headers()
        if not d.get("stream"): s.wfile.write(json.dumps({"choices":[{"message":{"content":t}}]}).encode()); return
        for w in t.split(" "): s.wfile.write(("data: "+json.dumps({"choices":[{"delta":{"content":w+" "}}]})+"\n\n").encode()); s.wfile.flush(); time.sleep(.03)
        s.wfile.write(b"data: [DONE]\n\n")
http.server.ThreadingHTTPServer(("127.0.0.1",P),H).serve_forever()
