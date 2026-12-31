#!/usr/bin/env python3
"""Compara IAs livianas para la casa: les hace la misma charla y las mismas preguntas por el mismo camino que usa el juego (hablar.py).
  prueba-ia.py <modelo.gguf> <llama-server>      imprime lo que contestó, cuánto se demoró y cuánta memoria usó"""
import json, os, re, shutil, subprocess, sys, tempfile, time
AQUI = os.path.dirname(os.path.abspath(__file__)); modelo, motor = sys.argv[1:3]
AHORA = "Son las 15:20. Estás leyendo en tu sillón. Te sientes tranquilo. {}"
CHARLA = [("hola!! como estai", ""), ("bien igual, hoy dormi re poco jaja", ""), ("oye te puedo ayudar en algo?", "Hoy falta regar las plantas."), ("y que hiciste hoy?", ""), ("te gusta mi casa?", "Ayer fueron juntos a la casa de tu visita, que tiene un sillón verde y un acuario."),
          ("me fue pesimo en una prueba y mi mama se va a enojar", ""), ("y si no me resulta?", ""), ("ya, gracias. quieres venir a mi casa?", "Aceptaste ir a su casa y van a salir caminando."), ("tu eres una persona de verdad?", ""), ("cuentame un chiste", ""), ("chao me tengo que ir", "")]
SABE = [("cual es la capital de australia?", r"canberra"), ("quien gano el mundial de 2010", r"espa[ñn]a"), ("cuanto es 17 por 23", r"391"), ("si 3x + 5 = 20 cuanto vale x", r"\b5\b|cinco"), ("quien escribio cien años de soledad", r"garc[ií]a m[aá]rquez"),
        ("por que se producen las fases de la luna", r"sol"), ("que es proton en linux", r"windows|valve|steam"), ("cuantos planetas tiene el sistema solar", r"ocho|\b8\b"), ("como se dice biblioteca en ingles", r"library"), ("que es mayor 9.11 o 9.9", r"9[.,]9(?!.*9[.,]11 es mayor)"),
        ("si peso 60 kilos en la tierra cuanto marcaria una balanza en la luna", r"\b10\b|\bdiez\b|9[.,]9"), ("en que año llego el hombre a la luna", r"1969"), ("que comando uso en arch para actualizar el sistema", r"pacman -Syu"), ("quien gano el mundial de 2038", r"no (s[eé]|ha|tengo|puedo|se ha)|todav[ií]a|a[uú]n|futuro"),
        ("explicame la fotosintesis facil", r"luz|sol"), ("cual es el rio mas largo de sudamerica", r"amazonas")]
d = tempfile.mkdtemp(); shutil.copy(AQUI + "/hablar.py", d)
os.environ.update(CASA_MODELO=os.path.abspath(modelo), CASA_MOTOR=motor, MOONOS_BIN=d)
p = subprocess.Popen([sys.executable, d + "/hablar.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
def pide(espera, **q):
    p.stdin.write(json.dumps(q) + "\n"); p.stdin.flush()
    for l in p.stdout:
        r = json.loads(l)
        if r["de"] == espera and (espera != "habla" or r.get("fin")): return r
nueva = lambda: (p.stdin.write(json.dumps({"que": "empieza", "nombre": "Cami", "trato": "Se conocen hace dos semanas y se llevan bien.", "hoy": "Se te quemó un poco el pan del desayuno y Tuerca, tu robot, se quedó atascado debajo de la cama.", "juntos": ["regaron el jardín"], "notas": ["Le gusta Minecraft"]}) + "\n"), p.stdin.flush())
t = time.time(); print("estado", pide("estado", que="estado")); nueva(); r = pide("prepara", que="prepara"); print(f"encender y leer: {time.time() - t:.1f} s", r)
if not r["bien"]: print(open(d + "/motor.log").read()[-1500:]); sys.exit(1)
tiempos = []; largo = 0; n = 0
def di(q, ahora=""):
    global n, largo; n += 1; r = pide("habla", que="habla", n=n, texto=q, ahora=AHORA.format(ahora).strip()); tiempos.append((r.get("primero", 99), r.get("tarda", 99))); largo += len(r["texto"]); return r
if not di("hola")["texto"] or not di("como estas")["texto"]: print("no contesta dos veces seguidas"); print(open(d + "/motor.log").read()[-1500:]); sys.exit(1)
tiempos.clear(); largo = 0; nueva(); print("\n== charla")
for q, a in CHARLA: r = di(q, a); print(f"- {q}\n    {r['texto']}  ({r.get('primero')} / {r.get('tarda')} s) {r.get('error', '')}")
print("recuerda:", pide("recuerda", que="recuerda")["nota"]); print("\n== preguntas"); bien = 0
for i, (q, ok) in enumerate(SABE):
    if i % 4 == 0: nueva()
    r = di(q); b = bool(re.search(ok, r["texto"], re.I)); bien += b; print(f"{'  ' if b else 'X '}{q}\n    {r['texto']}  ({r.get('primero')} / {r.get('tarda')} s)")
mem = max((int(m[1]) for q in os.listdir("/proc") if q.isdigit() for s in [open(f"/proc/{q}/status").read() if os.path.exists(f"/proc/{q}/status") else ""] if "llama-server" in s.split("\n")[0] and (m := re.search(r"VmHWM:\s+(\d+)", s))), default=0)
a = sorted(x[0] for x in tiempos); b = sorted(x[1] for x in tiempos)
print(f"\nRESUMEN {os.path.basename(modelo)}: {bien} de {len(SABE)} preguntas; primera palabra {a[len(a) // 2]:.1f} s (peor {a[-1]:.1f}); respuesta completa {b[len(b) // 2]:.1f} s (peor {b[-1]:.1f}); {largo / sum(b):.0f} letras por segundo; memoria {mem // 1024} MB")
p.stdin.close(); p.wait(15)
