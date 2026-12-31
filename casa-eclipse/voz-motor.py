#!/usr/bin/env python3
"""La voz de los personajes: lee una línea de JSON por frase ({"text", "output_file", "voz"}), deja el WAV y contesta con su ruta.

Usa BlueTTS (blue-onnx, MIT; el decodificador es OpenRAIL-M) en el procesador, sin internet. Se arma con hacer-voz.sh, que lo deja como un programa
suelto junto a sus modelos: la persona no instala nada. Las voces son archivos de `voces/`; la de Eclipse no va en el repositorio.
"""
import json, os, re, sys, wave

AQUI = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
os.environ.setdefault("ORT_NUM_THREADS", str(max(1, min(4, (os.cpu_count() or 2) // 2))))      # la IA también necesita procesador
os.environ["BLUE_ES_VARIANT"] = "es-419"      # español latino: de fábrica viene el de España («plaza» con zeta)
COMA, PUNTO, FINAL = 0.2, 0.42, 0.18      # segundos de pausa: el motor a veces se quedaba callado más de uno

def frases(t):
    """Una por una, para que la pausa entre ellas sea siempre pareja. Las muy cortas («¡Hola!») van con la que sigue: solas suenan raras."""
    l = []
    for f in re.findall(r"[^.!?]+(?:[.!?]+[»\")]*|$)", re.sub(r"\.{3,}", ",", t)):
        f = f.strip(" ,")
        if not re.search(r"\w", f): continue
        if l and len(re.findall(r"\w+", l[-1])) < 3: l[-1] += " " + f
        else: l.append(f)
    return l

def pausas(np, a, sr, tope):
    """Recorta los silencios que pasan de `tope` y los de las puntas, cortando siempre en medio del silencio."""
    n = int(sr * .01); a = a[:len(a) // n * n]; m = a.reshape(-1, n); e = np.sqrt((m ** 2).mean(1)); si = e > max(.004, e.max() * .025)
    for g in np.split(np.arange(len(e)), np.flatnonzero(np.diff(si)) + 1):      # un respiro o un chasquido suelto no corta el silencio
        if si[g[0]] and len(g) < 5 and e[g].max() < e.max() * .08: si[g] = False
    suena = np.flatnonzero(si)
    if not len(suena): return a[:0]
    i, f = max(0, suena[0] - 3), min(len(e), np.flatnonzero(e > e.max() * .05)[-1] + 11); partes = []; antes = suena[0]; desde = i; k = int(tope * 100); funde = np.linspace(0, 1, n)
    for s in suena[suena < f][1:]:
        if s - antes - 1 > k:
            fin = antes + 1 + k // 2; p = m[desde:fin].reshape(-1).copy(); p[-n:] *= funde[::-1]; partes.append(p); desde = s - (k - k // 2); m = m.copy(); m[desde] *= funde
        antes = s
    p = m[desde:f].reshape(-1).copy(); p[-n:] *= funde[::-1]; partes.append(p)
    return np.concatenate(partes)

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
            sr = motor.sample_rate; partes = []
            for f in frases(d["text"]):
                x, sr = motor.synthesize(f, lang="es", cfg_scale=4.5)
                x = pausas(np, np.asarray(x).squeeze(), sr, .3 if re.search(r"[.!?].*\w", f) else COMA)
                partes += [x, np.zeros(int(sr * PUNTO), np.float32)]
            if not partes: raise ValueError("no hay nada que decir")
            a = np.concatenate(partes[:-1] + [np.zeros(int(sr * FINAL), np.float32)]); a = a * min(1.0, 0.95 / max(1e-6, float(np.abs(a).max())))
            with wave.open(d["output_file"], "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(int(sr)); w.writeframes((a * 32767).astype("<i2").tobytes())
            print(d["output_file"], file=salida)
        except Exception as e: print("voz:", type(e).__name__, e, file=sys.stderr); print("", file=salida)

main()
