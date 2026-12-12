"""Capturas de la app Eclipse con respuestas reales (la usa probar-eclipse.sh).
Uso: capturas-eclipse.py <carpeta de moonos-eclipse> <carpeta de salida>"""
import importlib.machinery, sys
from pathlib import Path
B, OUT = sys.argv[1], Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
ec = importlib.machinery.SourceFileLoader("ec", B + "/moonos-eclipse").load_module()
ec.hacer = lambda p: f"(prueba: no se hizo «{p}»)"
from PyQt6.QtCore import QTimer
a, v = ec.app()
def foto(n): v.grab().save(str(OUT / n)); print("captura", n, flush=True)
def cuando_termine(f):
    def r():
        QTimer.singleShot(300, r) if v.pensador else QTimer.singleShot(400, f)
    return r
def internet(si):
    v.internet.blockSignals(True); v.internet.setChecked(si); v.internet.blockSignals(False); v.actualizar_internet()
PREGUNTAS = [("1-inicio.png", None, False), ("2-proton.png", "¿Qué es Proton y cómo lo uso en Steam?", False),
             ("3-juego-lento.png", "Mi juego va lento, ¿qué puedo hacer?", False),
             ("4-con-internet.png", "¿Quién fue Gabriela Mistral?", True),
             ("5-accion.png", "Prepara todo para jugar: abre Steam y Discord", False),
             ("6-revisa-pc.png", "Mi PC va lenta, revisa qué pasa", False),
             ("7-instalar.png", "Instala Discord", False),
             ("8-a-fondo.png", "Tengo 3 cajas con 12 manzanas cada una, regalo 7 y me como 2. ¿Cuántas me quedan?", "a fondo")]
def siguiente(i=0):
    if i >= len(PREGUNTAS):
        a.quit(); return
    nombre, texto, red = PREGUNTAS[i]
    if texto is None:
        foto(nombre); siguiente(i + 1); return
    v.nuevo(); internet(red is True); v.profundo.setChecked(red == "a fondo"); v.entrada.setPlainText(texto); v.enviar()
    QTimer.singleShot(500, cuando_termine(lambda: (foto(nombre), siguiente(i + 1))))
QTimer.singleShot(800, siguiente)
QTimer.singleShot(840_000, a.quit)
a.exec()
