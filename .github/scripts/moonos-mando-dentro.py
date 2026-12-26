#!/usr/bin/env python3
"""Corre como root dentro de la máquina virtual: conecta un mando de mentira y lo usa durante SEGUNDOS.
Uso: moonos-mando-dentro.py <nada|botones|palancas> <libre|usado> <segundos>   («usado»: otro programa, como un juego, lo tiene abierto)"""
import subprocess
import sys
import time

from evdev import AbsInfo, UInput, ecodes as e

que, quien, segundos = sys.argv[1], sys.argv[2], int(sys.argv[3])
palanca = AbsInfo(0, -32768, 32767, 16, 128, 0)
mando = UInput({e.EV_KEY: [e.BTN_SOUTH, e.BTN_EAST, e.BTN_NORTH, e.BTN_WEST, e.BTN_TL, e.BTN_TR, e.BTN_SELECT, e.BTN_START, e.BTN_MODE, e.BTN_THUMBL, e.BTN_THUMBR],
                e.EV_ABS: [(e.ABS_X, palanca), (e.ABS_Y, palanca), (e.ABS_RX, palanca), (e.ABS_RY, palanca), (e.ABS_Z, AbsInfo(0, 0, 255, 0, 0, 0)),
                           (e.ABS_RZ, AbsInfo(0, 0, 255, 0, 0, 0)), (e.ABS_HAT0X, AbsInfo(0, -1, 1, 0, 0, 0)), (e.ABS_HAT0Y, AbsInfo(0, -1, 1, 0, 0, 0))]},
               name="Microsoft X-Box 360 pad", vendor=0x45E, product=0x28E, version=0x110, bustype=3)
time.sleep(3)
print("MANDO", mando.device.path, flush=True)
juego = None
if quien == "usado":
    juego = subprocess.Popen(["sudo", "-u", "liveuser", "python3", "-c", "import sys\nfor _ in open(sys.argv[1],'rb',0): pass", mando.device.path], stderr=subprocess.DEVNULL)
fin, n = time.time() + segundos, 0
while time.time() < fin:
    n += 1
    if que == "botones":
        mando.write(e.EV_KEY, e.BTN_SOUTH, 1); mando.syn(); time.sleep(.1); mando.write(e.EV_KEY, e.BTN_SOUTH, 0); mando.syn()
    elif que == "palancas":
        mando.write(e.EV_ABS, e.ABS_X, 30000 if n % 2 else -30000); mando.syn(); time.sleep(.3); mando.write(e.EV_ABS, e.ABS_X, 0); mando.syn()
    time.sleep(4)
if juego:
    print("EL JUEGO SEGUÍA" if juego.poll() is None else "EL JUEGO SE CERRÓ", flush=True); juego.kill()
