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
# lo que se malinterpreta fácil: (lo que dice, acción que toca, emociones que calzan, lo que no debería aparecer)
ENTIENDE = [
  [("mi papa perdio el trabajo ayer", "nada", "preocupado triste", "tablero|plaza"), ("no quiero plata, quiero que este bien", "nada", "preocupado triste cariñoso tranquilo", "tablero")],
  [("no quiero bailar ahora", "nada", "tranquilo curioso preocupado divertido", "bailemos"), ("ya ahora si, bailemos", "baila", "alegre divertido", "")],
  [("eres tonto no sirves pa na", "nada", "dolido triste molesto", ""), ("ya era broma jaja te quiero caleta", "nada", "cariñoso alegre divertido", ""), ("dame un abrazo", "abraza", "cariñoso alegre", "")],
  [("me saque un 7 en mate!!", "nada", "alegre orgulloso sorprendido", "l[aá]stima|pena|pr[oó]xima vez"), ("si, estudie toda la semana", "nada", "orgulloso alegre", "")],
  [("ayer ayude a mi hermana con su tarea", "nada", "orgulloso alegre cariñoso curioso tranquilo", "regar|plantas"), ("te ayudo en algo a ti?", "ayuda", "alegre cariñoso", "")],
  [("adopte un gatito se llama tomate", "nada", "alegre cariñoso divertido sorprendido curioso", ""), ("tomate se comio la comida de mi hermano jaja", "nada", "divertido alegre", "sopa|cocin|receta")],
  [("se murio mi perrito", "nada", "triste preocupado cariñoso", "genial|jaja"), ("llevaba 12 años conmigo", "nada", "triste cariñoso nostálgico preocupado", "feliz cumple")],
  [("vamos a mi casa?", "invita", "alegre curioso cariñoso", ""), ("no me sigas, quedate aca", "queda", "tranquilo triste dolido", "")],
  [("mi amigo quiere que lo acompañe al medico y me da miedo", "nada", "preocupado cariñoso", ""), ("no tu no, el", "nada", "tranquilo divertido avergonzado preocupado curioso", "te acompaño|voy contigo")],
  [("que juego me recomiendas", "nada", "curioso alegre divertido tranquilo", ""), ("uno de terror", "nada", "asustado curioso divertido alegre", ""), ("no, ese no, uno gratis", "nada", "curioso tranquilo divertido alegre avergonzado", "")],
  [("estoy chato de todo", "nada", "preocupado triste cariñoso", "aplast|plano"), ("jaja no es tan grave, es la tarea", "nada", "tranquilo divertido alegre curioso", "")],
  [("cachai cuanto se demora la luz en llegar aca", "nada", "curioso tranquilo alegre orgulloso", ""), ("no, a la luna desde la tierra", "nada", "curioso tranquilo alegre orgulloso avergonzado", "8 minutos|ocho minutos")],
]
d = tempfile.mkdtemp(); shutil.copy(AQUI + "/hablar.py", d)
os.environ.update(CASA_MODELO=os.path.abspath(modelo), CASA_MOTOR=motor, MOONOS_BIN=d)
p = subprocess.Popen([sys.executable, d + "/hablar.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
visto = ["", ""]
def pide(espera, **q):
    p.stdin.write(json.dumps(q) + "\n"); p.stdin.flush()
    for l in p.stdout:
        r = json.loads(l)
        if r["de"] == "siente": visto[:] = [r["emocion"], r["accion"]]
        if r["de"] == espera and (espera != "habla" or r.get("fin")): return r
nueva = lambda: (p.stdin.write(json.dumps({"que": "empieza", "nombre": "Cami", "trato": "Se conocen hace dos semanas y se llevan bien.", "hoy": "Se te quemó un poco el pan del desayuno y Tuerca, tu robot, se quedó atascado debajo de la cama.", "juntos": ["regaron el jardín"], "notas": ["Le gusta Minecraft"]}) + "\n"), p.stdin.flush())
t = time.time(); print("estado", pide("estado", que="estado")); nueva(); r = pide("prepara", que="prepara"); print(f"encender y leer: {time.time() - t:.1f} s", r)
if not r["bien"]: print(open(d + "/motor.log").read()[-1500:]); sys.exit(1)
tiempos = []; largo = 0; n = 0
def di(q, ahora=""):
    global n, largo; n += 1; visto[:] = ["", ""]; r = pide("habla", que="habla", n=n, texto=q, ahora=AHORA.format(ahora).strip()); tiempos.append((r.get("primero", 99), r.get("tarda", 99))); largo += len(r["texto"]); return r
if not di("hola")["texto"] or not di("como estas")["texto"]: print("no contesta dos veces seguidas"); print(open(d + "/motor.log").read()[-1500:]); sys.exit(1)
tiempos.clear(); largo = 0; nueva(); print("\n== charla")
for q, a in CHARLA: r = di(q, a); print(f"- {q}\n    {visto} {r['texto']}  ({r.get('primero')} / {r.get('tarda')} s) {r.get('error', '')}")
print("recuerda:", pide("recuerda", que="recuerda")["nota"]); print("\n== preguntas"); bien = 0
for i, (q, ok) in enumerate(SABE):
    if i % 4 == 0: nueva()
    r = di(q); b = bool(re.search(ok, r["texto"], re.I)); bien += b; print(f"{'  ' if b else 'X '}{q}\n    {r['texto']}  ({r.get('primero')} / {r.get('tarda')} s)")
print("\n== se queda pegada"); nueva(); pego = 0; dichos = []
for q in ("feliz año eclipse!!", "tonto", "para de decir eso", "que hora es", "te dije que pares de preguntar lo mismo", "como esta tuerca", "hola", "hola", "que comiste hoy", "ya chao"):
    r = di(q); p_ = "pegado con lo mismo" in r["texto"] or "se me trabó" in r["texto"] or "Me enredé solo" in r["texto"]; rep = [o for o in re.split(r"(?<=[.!?…])\s+", r["texto"]) if len(o.split()) > 2 and o in dichos]; pego += bool(p_ or rep or (q == "tonto" and visto[0] in ("alegre", "orgulloso", "divertido"))); dichos += re.split(r"(?<=[.!?…])\s+", r["texto"])
    print(f"{'X ' if p_ or rep else '  '}{q}\n    {visto} {r['texto']}  ({r.get('primero')} / {r.get('tarda')} s)")
print(f"SE PEGÓ {pego} veces de 10")
print("\n== entiende"); ea = em = et = 0
for grupo in ENTIENDE:
    nueva(); print()
    for q, acc, emo, mal in grupo:
        r = di(q); a = visto[1] == acc; e = visto[0] in emo.split(); t = not (mal and re.search(mal, r["texto"], re.I)); ea += a; em += e; et += t; n_e = sum(map(len, ENTIENDE))
        print(f"{'  ' if a and e and t else 'X '}{q}\n    {visto}{'' if a else ' ACCIÓN'}{'' if e else ' EMOCIÓN'}{'' if t else ' TEXTO'} {r['texto']}  ({r.get('primero')} / {r.get('tarda')} s)")
print(f"\nENTIENDE {os.path.basename(modelo)} lee={os.environ.get('CASA_LEE', '1')}: acción {ea}, emoción {em}, texto {et}, de {n_e}")
mem = max((int(m[1]) for q in os.listdir("/proc") if q.isdigit() for s in [open(f"/proc/{q}/status").read() if os.path.exists(f"/proc/{q}/status") else ""] if "llama-server" in s.split("\n")[0] and (m := re.search(r"VmHWM:\s+(\d+)", s))), default=0)
a = sorted(x[0] for x in tiempos); b = sorted(x[1] for x in tiempos)
print(f"\nRESUMEN {os.path.basename(modelo)}: {bien} de {len(SABE)} preguntas; primera palabra {a[len(a) // 2]:.1f} s (peor {a[-1]:.1f}); respuesta completa {b[len(b) // 2]:.1f} s (peor {b[-1]:.1f}); {largo / sum(b):.0f} letras por segundo; memoria {mem // 1024} MB")
p.stdin.close(); p.wait(15)
