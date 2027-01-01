#!/bin/bash
# tamano.sh: por qué Windows cree que la pantalla es de otro tamaño. Prueba varias formas de pedirlo y anota cuál obedece.
o="$(dirname "$0")/moonos-oficina"; export DISPLAY=:8 KRB5_CONFIG=/dev/null; Xvfb :8 -screen 0 1600x900x24 >/dev/null 2>&1 & sleep 1; openbox >/dev/null 2>&1 & sleep 1; xrandr --current; xprop -root _NET_WORKAREA
prueba() { python3 - "$o" "$@" <<'P' > /tmp/args
import importlib.machinery as i, importlib.util as u, sys
sys.dont_write_bytecode = True; l = i.SourceFileLoader("o", sys.argv[1]); m = u.module_from_spec(u.spec_from_loader("o", l)); l.exec_module(m); a = [x for x in m.orden() if not x.startswith(("/size", "+gfx") if "sin-gfx" in sys.argv else "/size")]; e = [x for x in sys.argv[2:] if x != "sin-gfx"]
print("\n".join(e + a if "antes" not in e else a[:-1] + [x for x in e if x != "antes"] + a[-1:]))
P
  xfreerdp3 /args-from:stdin < /tmp/args > /tmp/r.log 2>&1 & p=$!; for s in $(seq 25); do sleep 1; w=$(xwininfo -root -tree | grep "Program Manager" | grep -oE " [0-9]+x[0-9]+\+" | head -1); [ -n "$w" ] && break; done; echo "TAMANO $* ->$w"; kill $p; sleep 55; }      # hay que esperar a que Windows cierre la sesión: si no, la siguiente hereda el tamaño
prueba /size:1600x900; prueba /w:1600 /h:900; prueba /workarea; prueba /size:1600x900 sin-gfx; prueba /size:1600x900 /monitors:0; prueba /size:100%; prueba antes /size:1600x900 -workarea; prueba /size:1600x900 /dynamic-resolution; exit 0
