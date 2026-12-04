"""Mide cuánto entiende Luna con ruido de fondo, con el MISMO reconocedor (Vosk) y las mismas reglas que usa.

Frases: órdenes reales dichas por voces de Piper (las de Luna). Ruidos: ventilador (ruido rosa), otra
persona hablando (otra voz de Piper) y música (acordes). Cada mezcla a 20, 10, 5 y 0 dB de relación
señal/ruido. Para cada una se compara:
  - «actual»: el audio tal cual (como funciona Luna hoy);
  - «compuerta PR8»: la compuerta de sensibilidad del PR #8 (con el filtro activado, sensibilidad 60);
  - «webrtc»: supresión de ruido WebRTC (la misma biblioteca que trae PipeWire en su filtro echo-cancel).
Cuenta una orden como entendida si Luna hace lo mismo que con la frase limpia (misma acción).

Uso: luna-ruido.py <moonos-luna> <carpeta-voces> <carpeta-modelo-vosk> <libvosk.so> <piper>
"""
import array
import ctypes
import os
import json
import math
import random
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

luna_src, voces, modelo, libvosk, piper = sys.argv[1:6]

# Cargar Luna sin abrir ventanas: solo la parte de funciones (hasta la línea de comandos)
codigo = Path(luna_src).read_text()
corte = codigo.index("#  Línea de comandos")
codigo = codigo[:codigo.rindex("\n# ====", 0, corte)]
ns = {"__name__": "luna", "__file__": luna_src}
exec(compile(codigo, luna_src, "exec"), ns)
ns["LIB"] = Path(libvosk).parent
ns["MODELO"] = Path(modelo)
Oido, entender = ns["Oido"], ns["entender"]
_OIDO = None


def nuevo_oido():
    """El modelo se carga una sola vez; cada frase usa un reconocedor nuevo (y se libera el anterior)."""
    global _OIDO
    if _OIDO is None:
        _OIDO = Oido(RATE)
    else:
        _OIDO.lib.vosk_recognizer_free(_OIDO.rec)
        _OIDO.rec = _OIDO.lib.vosk_recognizer_new(_OIDO.modelo, float(RATE))
    return _OIDO
filtrar_audio = ns.get("filtrar_audio")

FRASES = ["abre steam", "sube el volumen", "qué hora es", "cuánta memoria ram estoy usando", "abre la tienda",
          "pon música", "baja el brillo", "activa el modo juego", "cuéntame un chiste", "abre el navegador",
          "busca recetas de pizza en internet", "pon un temporizador de cinco minutos", "cómo está el clima",
          "apaga la computadora", "abre la configuración"]
CHARLA = ("ayer fuimos al mercado y compramos frutas, después vimos una película larga en la casa de mi tía "
          "mientras llovía muchísimo y los perros ladraban sin parar toda la tarde")
RATE = 16000


def leer(ruta):
    with wave.open(str(ruta)) as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2
        return array.array("h", w.readframes(w.getnframes())), w.getframerate()


def a_16k(ruta, destino):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(ruta), "-ac", "1", "-ar", str(RATE), str(destino)], check=True)


def decir(texto, voz, destino):
    crudo = destino.with_suffix(".raw.wav")
    subprocess.run([piper, "--model", str(voz), "--output_file", str(crudo)], input=texto.encode(), check=True,
                   capture_output=True)
    a_16k(crudo, destino)


def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(1, len(x))) or 1.0


def mezclar(voz, ruido, snr_db):
    """Pone 0,6 s de ruido antes y después (como en una sala) y mezcla a la relación pedida."""
    import numpy as np
    v = np.frombuffer(voz.tobytes(), dtype=np.int16).astype(np.float64)
    pre = int(0.6 * RATE)
    total = len(v) + 2 * pre
    r = np.resize(np.frombuffer(ruido.tobytes(), dtype=np.int16).astype(np.float64), total)
    k = np.sqrt(np.mean(v ** 2)) / (np.sqrt(np.mean(r ** 2)) * 10 ** (snr_db / 20))
    out = r * k
    out[pre:pre + len(v)] += v
    return array.array("h", np.clip(out, -32768, 32767).astype(np.int16).tobytes())


def palabras_bien(dicho, frase):
    """Porcentaje de palabras de la frase que aparecen bien en lo que entendió (sin tildes)."""
    a, b = normalizar_simple(frase).split(), normalizar_simple(dicho).split()
    # distancia de edición por palabras
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (x != y))
    return max(0.0, 1 - d[len(b)] / max(1, len(a)))


def normalizar_simple(t):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def reconocer(muestras, proceso=None):
    o = nuevo_oido()
    texto = ""
    datos = muestras.tobytes()
    for i in range(0, len(datos), 3200):        # bloques de 0,1 s, como Luna
        d = datos[i:i + 3200]
        if proceso:
            d = proceso(d)
        fin, t = o.oir(d)
        if fin and t:
            texto += " " + t
    return (texto + " " + o.final()).strip()


def reconocer_palabras(muestras, margen_db=12):
    """Mejora propuesta: Vosk dice en qué momento se dijo cada palabra; se quitan las palabras cuyo volumen
    queda más de «margen_db» por debajo de la palabra más fuerte (quien habla a Luna está más cerca)."""
    import numpy as np
    o = nuevo_oido()
    o.lib.vosk_recognizer_set_words.argtypes = [ctypes.c_void_p, ctypes.c_int]
    o.lib.vosk_recognizer_set_words(o.rec, 1)
    datos = muestras.tobytes()
    palabras = []
    for i in range(0, len(datos), 3200):
        if o.lib.vosk_recognizer_accept_waveform(o.rec, datos[i:i + 3200], len(datos[i:i + 3200])):
            palabras += json.loads(o.lib.vosk_recognizer_result(o.rec) or b"{}").get("result", [])
    palabras += json.loads(o.lib.vosk_recognizer_final_result(o.rec) or b"{}").get("result", [])
    if not palabras:
        return ""
    x = np.frombuffer(datos, dtype=np.int16).astype(np.float64)
    def nivel(w):
        seg = x[int(w["start"] * RATE):max(int(w["end"] * RATE), int(w["start"] * RATE) + 160)]
        return 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)
    niveles = [nivel(w) for w in palabras]
    tope = max(niveles)
    return " ".join(w["word"] for w, n in zip(palabras, niveles) if n >= tope - margen_db)


def accion(dicho):
    a = entender(dicho)
    return json.dumps({k: v for k, v in a.items() if k not in ("respuesta", "entendido")}, sort_keys=True, ensure_ascii=False)


def main():
    procesos = {"actual": None}
    if filtrar_audio:
        procesos["compuerta PR8"] = lambda d: filtrar_audio(d, 60, True)[0]
    try:
        from webrtc_noise_gain import AudioProcessor
        ap = AudioProcessor(0, 3)   # sin ganancia automática, supresión de ruido nivel 3
        def webrtc(d):
            out = b""
            for i in range(0, len(d), 320):     # WebRTC trabaja con bloques de 10 ms
                b = d[i:i + 320]
                if len(b) < 320:
                    b += bytes(320 - len(b))
                out += ap.Process10ms(b).audio
            return out
        procesos["webrtc"] = webrtc
    except ImportError:
        print("(sin webrtc_noise_gain: se omite ese método)")

    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        lista = sorted(Path(voces).glob("*.onnx"))
        print("Voces:", [v.stem for v in lista])
        # ruidos
        ruidos = {}
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=color=pink:duration=20:sample_rate=16000",
                        "-af", "lowpass=f=3000", str(d / "ventilador.wav")], check=True)
        ruidos["ventilador"] = leer(d / "ventilador.wav")[0]
        decir(CHARLA, lista[-1], d / "charla.wav")
        ruidos["otra persona"] = leer(d / "charla.wav")[0]
        acordes = "+".join(f"0.25*sin({f}*2*PI*t)*(0.6+0.4*sin(2*PI*{v}*t))" for f, v in ((220, 1.5), (277, 1), (330, 2), (110, .5)))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{acordes}':s=16000:d=20",
                        "-af", "aecho=0.8:0.7:60:0.4", str(d / "musica.wav")], check=True)
        ruidos["música"] = leer(d / "musica.wav")[0]

        resultados = {}
        palabras = {}
        casos = []
        solo = os.environ.get("RUIDO")
        for i, frase in enumerate(FRASES):
            voz = lista[i % max(1, len(lista) - 1)]   # la última voz se usa para la «otra persona»
            decir(frase, voz, d / f"f{i}.wav")
            limpio = leer(d / f"f{i}.wav")[0]
            esperado = accion(frase)
            oido_limpio = reconocer(limpio)
            ok_limpio = accion(oido_limpio) == esperado
            if esperado == accion("blablá cualquier cosa sin sentido"):
                print(f"  (se omite «{frase}»: Luna no la trata como orden ni escrita)"); continue
            casos.append((frase, limpio, esperado))
            print(f"  limpia [{voz.stem}] «{frase}» → «{oido_limpio}» {'✓' if ok_limpio else '✗'}", flush=True)
            resultados.setdefault("limpio", []).append(ok_limpio)
        palabras["limpio"] = [palabras_bien(reconocer(c[1]), c[0]) for c in casos]
        lf = [palabras_bien(reconocer_palabras(c[1]), c[0]) for c in casos]
        print(f"Sin ruido: actual {100 * sum(palabras['limpio']) / len(casos):.1f} % de palabras bien · palabras fuertes {100 * sum(lf) / len(casos):.1f} %")
        for nombre_ruido, ruido in ruidos.items():
            if solo and nombre_ruido != solo:
                continue
            for snr in ((20, 10, 5) if nombre_ruido == "otra persona" else (20, 10, 5, 0)):
                for metodo, proc in list(procesos.items()) + [("palabras fuertes", "palabras")]:
                    clave = f"{nombre_ruido} {snr:>2} dB | {metodo}"
                    oks, pal = [], []
                    for frase, limpio, esperado in casos:
                        mezcla = mezclar(limpio, ruido, snr)
                        oido = reconocer_palabras(mezcla) if proc == "palabras" else reconocer(mezcla, proc)
                        oks.append(accion(oido) == esperado)
                        pal.append(palabras_bien(oido, frase))
                    resultados[clave] = oks
                    palabras[clave] = pal
                    print(f"{clave:<38} {sum(oks):>2}/{len(oks)} órdenes entendidas · {100 * sum(pal) / len(pal):5.1f} % de palabras bien", flush=True)
        resumen = {k: {"ordenes": f"{sum(v)}/{len(v)}", "palabras_pct": round(100 * sum(palabras.get(k, [0])) / max(1, len(palabras.get(k, [0]))), 1)}
                   for k, v in resultados.items()}
        Path(f"luna-ruido-{solo or 'todo'}.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    random.seed(1)
    main()
