#!/usr/bin/env python3
"""Con una IA de mentira que se queda pegada, mira que Eclipse no repita lo mismo.   prueba-repite.py
Así pasó de verdad el 1 de enero de 2027: le dijeron «tonto», contestó alegre y después repitió la misma pregunta a todo."""
import json, os, shutil, subprocess, sys, tempfile
A = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(); shutil.copy(A + "/hablar.py", d); open(d + "/m.gguf", "w").close()
os.chmod(A + "/prueba-motor.py", 0o755) if not os.access(A + "/prueba-motor.py", os.X_OK) else None
p = subprocess.Popen([sys.executable, d + "/hablar.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env={**os.environ, "CASA_MODELO": d + "/m.gguf", "CASA_MOTOR": A + "/prueba-motor.py", "MOONOS_BIN": d})
mal = 0
def revisa(q, b, x=""):
    global mal; mal += not b; print("bien:" if b else "MAL:", q, x)
def di(n, t):
    p.stdin.write(json.dumps({"que": "habla", "n": n, "texto": t, "ahora": "Son las 15:20."}) + "\n"); p.stdin.flush(); s = None; j = ""
    for l in p.stdout:
        r = json.loads(l)
        if r["de"] == "siente": s = r["emocion"]
        if r["de"] == "habla":
            j += r.get("trozo", "")
            if r.get("fin"): revisa("lo mostrado de a pedazos es lo que dijo", j.strip() == r["texto"], r.get("error", "")); return s, r["texto"]
p.stdin.write('{"que": "empieza", "nombre": "Cami"}\n')
s, a = di(1, "feliz año"); revisa("la primera vez lo dice completo", "¿Tuviste un buen año?" in a and "Me alegra" in a, a)
s, b = di(2, "tonto"); revisa("a un insulto no responde alegre", s == "dolido", s); revisa("no repite", "buen año" not in b and "Me alegra" not in b and b, b)
vistas = [b]
for n, t in enumerate(("para de decir eso", "hola", "que hora es"), 3):
    s, r = di(n, t); revisa(f"«{t}»: no repite ni queda mudo", "buen año" not in r and r and r not in vistas[-2:], r); vistas.append(r)
p.stdin.close(); p.wait(15); sys.path.insert(0, d); sys.dont_write_bytecode = True; import hablar as h
for t, b in (("tonto", 1), ("eres tonto", 1), ("oye que eres pesado", 1), ("eres tonto no sirves pa na", 1), ("no sirves para nada", 1), ("esto no sirve para nada", 0), ("malo", 0), ("muy mal", 0), ("no eres tonto", 0), ("mi hermano es tonto", 0), ("feo", 0), ("tonto el ultimo", 0)): revisa(f"insulto: «{t}» {'sí' if b else 'no'}", h.insulto(t) == bool(b))
u = {h.norma("Me alegra que me digas eso.")}
revisa("espera mientras va igual", h.sin_repetir("Hola. Me alegra que ", u) == "Hola."); revisa("sale apenas cambia", h.sin_repetir("Hola. Me alegra verte", u) == "Hola. Me alegra verte"); revisa("no corta 9.11", h.sin_repetir("Es 9.11 exacto.", u, True) == "Es 9.11 exacto.")
shutil.rmtree(d); print("RESULTADO:", "todo bien" if not mal else f"{mal} MAL"); sys.exit(bool(mal))
