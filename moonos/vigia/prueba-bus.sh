#!/usr/bin/env bash
# Prueba el pedido de «no bloquear» con un D-Bus de verdad: dbus-run-session -- bash prueba-bus.sh   (necesita python-dbus-next)
cd "$(dirname "$0")"; python3 - <<'P' &
import asyncio
from dbus_next.aio import MessageBus
from dbus_next.service import ServiceInterface, method
class S(ServiceInterface):
    @method()
    def Inhibit(self, app: "s", por: "s") -> "u": print("PIDE", app, por, flush=True); return 4242
    @method()
    def UnInhibit(self, n: "u"): print("RETIRA", n, flush=True)
async def m():
    b = await MessageBus().connect(); b.export("/ScreenSaver", S("org.freedesktop.ScreenSaver")); await b.request_name("org.freedesktop.ScreenSaver"); await asyncio.sleep(40)
asyncio.run(m())
P
S=$!; trap 'kill $S' EXIT; sleep 2; cargo test --locked -- --ignored 2>&1 | grep -E "^test |panicked|error"
