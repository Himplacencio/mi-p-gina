"""Prueba real de los modelos candidatos para MoonAI (se corre en GitHub Actions, que tiene internet).

Para cada modelo: lo descarga de Hugging Face (repositorio oficial de Qwen), levanta llama-server solo
con el procesador (como un PC sin tarjeta de video, el peor caso), le hace preguntas en español y mide:
  - RAM del proceso con el modelo cargado y el pico durante las respuestas (VmRSS / VmHWM)
  - tiempo hasta cargar, tokens por segundo y tiempo total de cada respuesta
Guarda todo en <salida>/resultados.md y resultados.json.

Uso: python3 evaluar.py <carpeta de llama.cpp con llama-server> <salida>
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

MODELOS = [
    # (nombre, repositorio en Hugging Face, preferencias de cuantización, licencia)
    ("Qwen2.5 1.5B", "Qwen/Qwen2.5-1.5B-Instruct-GGUF", ["q4_k_m"], "Apache-2.0"),
    ("Qwen3 1.7B", "Qwen/Qwen3-1.7B-GGUF", ["q4_k_m", "q8_0"], "Apache-2.0"),
    ("Qwen3 4B", "Qwen/Qwen3-4B-GGUF", ["q4_k_m", "q8_0"], "Apache-2.0"),
]
PREGUNTAS = [
    "Hola, ¿quién eres? Responde en una frase.",
    "Mi micrófono no se escucha en Linux con KDE Plasma. Dame 3 pasos cortos para revisarlo.",
    "¿Qué es Proton de Steam? Explícalo a alguien que nunca usó Linux, en 3 frases.",
    "Abre Steam.",
    "¿Cuánto es 17 por 23?",
]
SISTEMA = ("Eres Luna, la asistente de MoonOS, una distribución Linux para jugar. Respondes en español latino, "
           "claro y breve. Si te piden abrir una aplicación, responde solo con ABRIR:<nombre>. "
           "Si no sabes algo, dilo.")
PUERTO = 8091


def http(url, datos=None, espera=600):
    req = urllib.request.Request(url, data=json.dumps(datos).encode() if datos else None,
                                 headers={"Content-Type": "application/json"} if datos else {})
    with urllib.request.urlopen(req, timeout=espera) as r:
        return json.loads(r.read())


def archivo_gguf(repo, prefs):
    info = http(f"https://huggingface.co/api/models/{repo}")
    nombres = [s["rfilename"] for s in info["siblings"] if s["rfilename"].lower().endswith(".gguf")]
    for p in prefs:
        for n in nombres:
            if p in n.lower():
                return n
    raise RuntimeError(f"{repo}: no hay GGUF {prefs} (hay {nombres})")


def memoria(pid):
    campos = {}
    for linea in Path(f"/proc/{pid}/status").read_text().splitlines():
        if linea.startswith(("VmRSS", "VmHWM")):
            k, v = linea.split(":")
            campos[k] = int(v.split()[0]) // 1024
    return campos


def probar(llama, nombre, repo, prefs, licencia, carpeta):
    gguf = archivo_gguf(repo, prefs)
    destino = carpeta / gguf
    if not destino.exists():
        subprocess.run(["curl", "-fsSL", "-o", str(destino), f"https://huggingface.co/{repo}/resolve/main/{gguf}"], check=True)
    tam = destino.stat().st_size // 1048576
    hilos = str(min(4, os.cpu_count() or 1))
    t0 = time.time()
    srv = subprocess.Popen([str(llama / "llama-server"), "-m", str(destino), "-c", "2048", "-t", hilos, "-ngl", "0",
                            "--port", str(PUERTO), "--host", "127.0.0.1"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    try:
        while True:
            try:
                if http(f"http://127.0.0.1:{PUERTO}/health", espera=5).get("status") == "ok":
                    break
            except Exception:
                pass
            if srv.poll() is not None:
                raise RuntimeError("llama-server terminó: " + srv.stderr.read()[-800:])
            time.sleep(.5)
        carga = time.time() - t0
        ram_cargado = memoria(srv.pid)["VmRSS"]
        respuestas = []
        for p in PREGUNTAS:
            texto = p + (" /no_think" if "Qwen3" in nombre else "")
            t1 = time.time()
            r = http(f"http://127.0.0.1:{PUERTO}/v1/chat/completions", {
                "messages": [{"role": "system", "content": SISTEMA}, {"role": "user", "content": texto}],
                "max_tokens": 200, "temperature": 0.4})
            dur = time.time() - t1
            msg = r["choices"][0]["message"]["content"]
            if "</think>" in msg:
                msg = msg.split("</think>", 1)[1]
            tim = r.get("timings", {})
            respuestas.append({"pregunta": p, "respuesta": msg.strip(), "segundos": round(dur, 1),
                               "tokens_por_segundo": round(tim.get("predicted_per_second", 0), 1)})
        mem = memoria(srv.pid)
        return {"modelo": nombre, "archivo": gguf, "licencia": licencia, "tamano_mib": tam, "carga_s": round(carga, 1),
                "ram_cargado_mib": ram_cargado, "ram_pico_mib": mem["VmHWM"], "hilos": hilos, "respuestas": respuestas}
    finally:
        srv.terminate()
        try:
            srv.wait(10)
        except subprocess.TimeoutExpired:
            srv.kill()


def main():
    llama, salida = Path(sys.argv[1]), Path(sys.argv[2])
    salida.mkdir(parents=True, exist_ok=True)
    modelos = salida / "modelos"
    modelos.mkdir(exist_ok=True)
    cpu = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
    resultados = []
    for m in MODELOS:
        try:
            resultados.append(probar(llama, *m, modelos))
        except Exception as e:
            resultados.append({"modelo": m[0], "error": str(e)})
        print(json.dumps(resultados[-1], ensure_ascii=False, indent=1), flush=True)
    (salida / "resultados.json").write_text(json.dumps({"cpu": cpu, "resultados": resultados}, ensure_ascii=False, indent=1))
    md = [f"# Prueba de modelos para MoonAI\n\nProcesador: {cpu} · solo procesador, sin tarjeta de video · contexto 2048\n",
          "| Modelo | Archivo | Tamaño | Carga | RAM cargado | RAM pico | Tokens/s (prom.) |", "|---|---|---|---|---|---|---|"]
    for r in resultados:
        if "error" in r:
            md.append(f"| {r['modelo']} | error: {r['error'][:80]} | | | | | |")
            continue
        tps = sum(x["tokens_por_segundo"] for x in r["respuestas"]) / len(r["respuestas"])
        md.append(f"| {r['modelo']} | {r['archivo']} | {r['tamano_mib']} MiB | {r['carga_s']} s | {r['ram_cargado_mib']} MiB | {r['ram_pico_mib']} MiB | {tps:.1f} |")
    for r in resultados:
        if "error" in r:
            continue
        md.append(f"\n## {r['modelo']}\n")
        for x in r["respuestas"]:
            md.append(f"**{x['pregunta']}** ({x['segundos']} s, {x['tokens_por_segundo']} tokens/s)\n\n> " + x["respuesta"].replace("\n", "\n> ") + "\n")
    (salida / "resultados.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
