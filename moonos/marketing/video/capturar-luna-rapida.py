# Uso: QT_QPA_PLATFORM="offscreen:configfile=pantalla-1920.json" python3 capturar-luna-rapida.py <carpeta>
# Captura cuadros reales de moonos-luna-rapida (pantalla offscreen de 1920x1080) para el video del atajo.
import importlib.machinery, importlib.util, os, sys, time
BIN = "/home/user/mi-p-gina/moonos/profile/airootfs/usr/local/bin/moonos-luna-rapida"
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
os.environ["MOONOS_SHOT"] = "1"   # que no se cierre al perder el foco
l = importlib.machinery.SourceFileLoader("rap", BIN); sp = importlib.util.spec_from_loader("rap", l)
R = importlib.util.module_from_spec(sp); sys.argv = [BIN]; l.exec_module(R)
import types
RELOJ = [1000.0]
R.time = types.SimpleNamespace(monotonic=lambda: RELOJ[0], time=lambda: RELOJ[0], sleep=time.sleep)
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QFont
app = QApplication(sys.argv); app.setFont(QFont("Inter", 10))
w = R.Rapida(); w.show()
# Lo que se le escribe (las respuestas de Luna son las de verdad, de entender(); la de Eclipse es un ejemplo,
# porque aquí no hay IA encendida). No se ejecuta ninguna orden: solo se muestra la respuesta.
PEDIDOS = [("sube el volumen", None), ("activa el modo turbo", None), ("toma una captura de pantalla", None),
           ("¿Cómo subo el FPS?", "Prueba así: activa Turbo, abre el juego con GameMode, baja un poco la resolución "
                                  "o usa FSR, y revisa que tus drivers estén al día.")]
L = R.L
FPS = 30; ABRE = 2.0; CADA = 1.9   # 0–2 s se abre; cada pedido: escribe 0,55 s, piensa 0,35 s y responde 1 s
hechos = set()
for n in range(int((ABRE + CADA * len(PEDIDOS)) * FPS)):
    t = n / FPS; RELOJ[0] = 1000.0 + t
    if t >= ABRE:
        i = min(len(PEDIDOS) - 1, int((t - ABRE) / CADA)); u = (t - ABRE) - i * CADA
        preg, resp = PEDIDOS[i]
        if u < 0.55:
            if (i, "lim") not in hechos:
                hechos.add((i, "lim")); w._limpiar_botones()
            w.campo.setText(preg[:int(len(preg) * u / 0.5)])
        elif u < 0.9:
            if (i, "env") not in hechos:
                hechos.add((i, "env")); w.campo.clear(); w._mostrar(preg, "Pensando"); w.pensando = True
        elif (i, "resp") not in hechos:
            hechos.add((i, "resp")); w.pensando = False; w.pulso = 1.0
            w._mostrar(preg, resp or L.entender(preg).get("respuesta", ""))
    app.processEvents(); w.repaint(); w.grab().save(os.path.join(OUT, f"{n:05d}.png"))
