#!/usr/bin/env python3
"""La voz de los personajes: lee una línea de JSON por frase ({"text", "output_file", "voz"}), deja el WAV y contesta con su ruta.

Usa BlueTTS (blue-onnx, MIT; el decodificador es OpenRAIL-M) en el procesador, sin internet. Se arma con hacer-voz.sh, que lo deja como un programa
suelto junto a sus modelos: la persona no instala nada. Las voces son archivos de `voces/`; la de Eclipse no va en el repositorio.
"""
import json, os, sys, wave

AQUI = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
os.environ.setdefault("ORT_NUM_THREADS", str(max(1, min(4, (os.cpu_count() or 2) // 2))))      # la IA también necesita procesador

def main():
    salida = os.fdopen(os.dup(1), "w", buffering=1); os.dup2(2, 1)      # lo que escriban las bibliotecas no se mezcla con las respuestas
    import numpy as np
    from blue_onnx import BlueTTS
    voces = {f[:-5]: os.path.join(AQUI, "voces", f) for f in sorted(os.listdir(os.path.join(AQUI, "voces"))) if f.endswith(".json")}
    puestas = {}; motor = None
    def pone(v):
        nonlocal motor
        v = v if v in voces else "eclipse" if "eclipse" in voces else next(iter(voces))
        if motor is None: motor = BlueTTS(onnx_dir=os.path.join(AQUI, "modelos"), style_json=voces[v]); puestas[v] = motor.style
        if v not in puestas:
            from blue_onnx import load_voice_style
            puestas[v] = load_voice_style([voces[v]])
        motor.style = puestas[v]
        return v
    pone("eclipse"); motor.synthesize("Hola.", lang="es")      # la primera frase siempre es la más lenta: que no la espere nadie
    print(json.dumps({"listo": True, "voces": list(voces)}), file=salida)
    for l in sys.stdin:
        try:
            d = json.loads(l); pone(d.get("voz", "eclipse"))
            a, sr = motor.synthesize(d["text"], lang="es", speed=float(d.get("speed", 1.0)))
            a = np.asarray(a).squeeze(); a = a * min(1.0, 0.95 / max(1e-6, float(np.abs(a).max())))
            with wave.open(d["output_file"], "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(int(sr)); w.writeframes((a * 32767).astype("<i2").tobytes())
            print(d["output_file"], file=salida)
        except Exception as e: print("voz:", type(e).__name__, e, file=sys.stderr); print("", file=salida)

main()
