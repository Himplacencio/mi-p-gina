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
PREG = "¿Cómo subo el FPS?"
RESP = ("Prueba así: activa Turbo, abre el juego con GameMode, baja un poco la resolución o usa FSR, "
        "y revisa que tus drivers estén al día.")
FPS = 30; marcas = []
for n in range(int(7.6 * FPS)):
    t = n / FPS; RELOJ[0] = 1000.0 + t
    if 2.1 <= t < 3.3:
        k = int(len(PREG) * (t - 2.1) / 1.0); w.campo.setText(PREG[:max(0, min(len(PREG), k))])
    elif t >= 3.3 and "env" not in marcas:
        marcas.append("env"); w.campo.clear(); w._mostrar(PREG, "Pensando"); w.pensando = True
    if t >= 4.3 and "resp" not in marcas:
        marcas.append("resp"); w.pensando = False; w.pulso = 1.0; w._mostrar(PREG, RESP)
    app.processEvents(); w.repaint(); w.grab().save(os.path.join(OUT, f"{n:05d}.png"))
