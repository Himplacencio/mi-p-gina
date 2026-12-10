# Capturas reales de Actualizaciones en cada estado (buscando, hay, actualizando y listo), con MOONOS_DRY=1.
# Uso: MOONOS_DRY=1 QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR=2 python3 capturas-actualizar.py <moonos-actualizar> <carpeta>/act
import sys, os, types
from importlib.machinery import SourceFileLoader
src = sys.argv[1]; out = sys.argv[2]
code = open(src).read().split('if __name__ == "__main__":')[0]
m = types.ModuleType("act"); m.__file__ = src
exec(compile(code, src, "exec"), m.__dict__)
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
app = QApplication(sys.argv); app.setStyleSheet(m.STYLE)
w = m.Ventana(); w.show()
def buscando():
    w.buscar(); w.hilo.listo.disconnect()  # queda «Buscando…»
    QTimer.singleShot(300, lambda: w.grab().save(out + "-buscando.png"))
    QTimer.singleShot(1200, hay)
def hay():
    w.resultado(*m.buscar())
    QTimer.singleShot(300, lambda: w.grab().save(out + "-hay.png"))
    QTimer.singleShot(600, actualizando)
def actualizando():
    w.pasos = []; w.boton.setEnabled(False); w.barra.show()
    w.poner("⬆", "Actualizando el sistema…", "Te pedirá tu contraseña una vez.", boton=True, texto_boton="Actualizando…")
    w.barra.setRange(0, 100); w.barra.setValue(15)
    QTimer.singleShot(300, lambda: w.grab().save(out + "-actualizando1.png"))
    QTimer.singleShot(500, lambda: (w.detalle.setText("Instalando mesa (3 de 6)"), w.barra.setValue(50)))
    QTimer.singleShot(800, lambda: w.grab().save(out + "-actualizando2.png"))
    QTimer.singleShot(1000, lambda: (w.poner("⬆", "Actualizando las apps…", "No hace falta contraseña.", boton=True, texto_boton="Actualizando…"), w.barra.setValue(85)))
    QTimer.singleShot(1300, lambda: w.grab().save(out + "-actualizando3.png"))
    QTimer.singleShot(1500, lambda: (setattr(w, "errores", []), w.terminado()))
    QTimer.singleShot(1800, lambda: (w.grab().save(out + "-listo.png"), app.quit()))
QTimer.singleShot(800, buscando)
app.exec()
