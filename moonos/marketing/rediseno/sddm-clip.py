"""Cuadros del inicio de sesión (tema real de SDDM de MoonOS con datos de ejemplo) escribiendo la contraseña.
Uso: QT_QPA_PLATFORM=offscreen python3 sddm-clip.py <carpeta del tema> <carpeta de salida>"""
import sys
from PyQt6.QtCore import QObject, QTimer, QUrl, pyqtProperty, pyqtSignal, pyqtSlot, Qt
from PyQt6.QtGui import QGuiApplication, QStandardItem, QStandardItemModel
from PyQt6.QtQuick import QQuickView

tema, salida = sys.argv[1], sys.argv[2]
app = QGuiApplication(sys.argv[:1])

class Sddm(QObject):
    loginFailed = pyqtSignal(); loginSucceeded = pyqtSignal()
    @pyqtProperty(bool, constant=True)
    def canSuspend(self): return True
    @pyqtProperty(bool, constant=True)
    def canReboot(self): return True
    @pyqtProperty(bool, constant=True)
    def canPowerOff(self): return True
    @pyqtSlot(str, str, int)
    def login(self, u, p, s): QTimer.singleShot(300, self.loginFailed.emit)
    @pyqtSlot()
    def suspend(self): pass
    @pyqtSlot()
    def reboot(self): pass
    @pyqtSlot()
    def powerOff(self): pass

class Teclado(QObject):
    @pyqtProperty(bool, constant=True)
    def capsLock(self): return False

class Config(QObject):
    def __init__(self, ruta):
        super().__init__(); self.v = {}
        for l in open(ruta):
            if "=" in l: k, v = l.strip().split("=", 1); self.v[k] = v
    @pyqtSlot(str, result=str)
    def stringValue(self, k): return self.v.get(k, "")

def modelo(filas, roles):
    m = QStandardItemModel()
    m.setItemRoleNames({Qt.ItemDataRole.UserRole + i: r.encode() for i, r in enumerate(roles)})
    for f in filas:
        it = QStandardItem()
        for i, v in enumerate(f): it.setData(v, Qt.ItemDataRole.UserRole + i)
        m.appendRow(it)
    return m

v = QQuickView()
objs = [Sddm(), Teclado(), Config(tema + "/theme.conf"),
        modelo([("jugador", "Jugador", "")], ["name", "realName", "icon"]),
        modelo([("Plasma (Wayland)",), ("Plasma (X11)",)], ["name"])]
for n, o in zip(("sddm", "keyboard", "config", "userModel", "sessionModel"), objs):
    v.rootContext().setContextProperty(n, o)
v.setSource(QUrl.fromLocalFile(tema + "/Main.qml"))
for e in v.errors(): print("ERROR QML:", e.toString())
v.resize(1920, 1080); v.show()
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtCore import QEvent
import time
n = [0]
def tecla(ch):
    for tp in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
        QGuiApplication.sendEvent(v, QKeyEvent(tp, Qt.Key.Key_A, Qt.KeyboardModifier.NoModifier, ch))
def cuadro():
    i = n[0]
    if i in range(75, 75 + 8 * 6, 6): tecla("x")
    v.grabWindow().save(f"{salida}/s_{i:04d}.png")
    n[0] += 1
    if n[0] >= 270: app.quit()
t = QTimer(); t.timeout.connect(cuadro)
QTimer.singleShot(1200, lambda: t.start(33))
app.exec()
