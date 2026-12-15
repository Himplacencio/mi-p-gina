#!/usr/bin/env python3
"""Graba la pantalla de la máquina virtual de MoonOS.

Pide a QEMU una captura de pantalla (screendump) cada ~0,2 s por su socket
de monitor y guarda la hora real de cada una, para montar después un video
en tiempo real y sin cortes.

Modos:
  arranque  graba desde que se enciende hasta el final (y abre el menú al final)
  terminal  espera al escritorio, abre Konsole y escribe «fastfetch» y
            «free -h» tecla por tecla; solo graba esa parte
  musica    con el reproductor de demostración: graba la barra de vidrio y
            el widget de música, y usa las teclas multimedia
  luna      con «moonos.demo=luna»: abre a Luna con Super + J y le escribe pedidos
            (abrir la Tienda, volumen, música, RAM, fastfetch, apagar, «borra todo», ajustes)
  recorrido con «moonos.demo=recorrido»: la Bienvenida pasa sola por sus
            páginas y abre la Tienda (Comandos); luego el escritorio y el menú

Uso: grabar-arranque.py <socket-monitor> <carpeta-salida> <segundos> [modo]
"""
import json
import os
import socket
import sys
import time

sock_path, out_dir, total = sys.argv[1], sys.argv[2], float(sys.argv[3])
mode = sys.argv[4] if len(sys.argv) > 4 else "arranque"
os.makedirs(out_dir, exist_ok=True)

s = socket.socket(socket.AF_UNIX)
for _ in range(100):
    try:
        s.connect(sock_path)
        break
    except OSError:
        time.sleep(0.1)
s.settimeout(2)


def cmd(c):
    s.sendall((c + "\n").encode())
    try:
        s.recv(65536)
    except socket.timeout:
        pass


# Mouse: tableta USB (posición absoluta) por QMP, en el mismo directorio que el monitor (qmp.sock)
ANCHO, ALTO = 1920, 1080
qmp = None


def mouse(x, y):
    """Lleva el puntero al píxel (x, y) de la pantalla de 1920x1080."""
    global qmp
    if qmp is None:
        qmp = socket.socket(socket.AF_UNIX)
        qmp.connect(os.path.join(os.path.dirname(sock_path), "qmp.sock"))
        qmp.settimeout(2)
        qmp.recv(65536)
        qmp.sendall(b'{"execute":"qmp_capabilities"}\n'); qmp.recv(65536)
    ev = [{"type": "abs", "data": {"axis": "x", "value": int(x * 32767 / (ANCHO - 1))}},
          {"type": "abs", "data": {"axis": "y", "value": int(y * 32767 / (ALTO - 1))}}]
    qmp.sendall((json.dumps({"execute": "input-send-event", "arguments": {"events": ev}}) + "\n").encode())
    try:
        qmp.recv(65536)
    except socket.timeout:
        pass


def clic():
    """Clic izquierdo donde está el puntero (tableta USB por QMP)."""
    for abajo in (True, False):
        ev = [{"type": "btn", "data": {"down": abajo, "button": "left"}}]
        qmp.sendall((json.dumps({"execute": "input-send-event", "arguments": {"events": ev}}) + "\n").encode())
        try:
            qmp.recv(65536)
        except socket.timeout:
            pass
        time.sleep(0.06)


def rueda(n):
    """Gira la rueda del mouse n pasos hacia abajo (o hacia arriba si n es negativo)."""
    boton = "wheel-down" if n > 0 else "wheel-up"
    for _ in range(abs(n)):
        for abajo in (True, False):
            ev = [{"type": "btn", "data": {"down": abajo, "button": boton}}]
            qmp.sendall((json.dumps({"execute": "input-send-event", "arguments": {"events": ev}}) + "\n").encode())
            try:
                qmp.recv(65536)
            except socket.timeout:
                pass
        time.sleep(0.08)


# La VM usa teclado latinoamericano: el guion está donde en EE. UU. va «/»
KEYS = {" ": "spc", "-": "slash", "\n": "ret", ".": "dot", "/": "shift-7", ";": "shift-comma"}


def type_text(text, start, gap=0.13):
    """Devuelve acciones (segundo, tecla) para escribir el texto como una persona."""
    out, t = [], start
    for ch in text:
        out.append((t, KEYS.get(ch, ch)))
        t += gap + (0.08 if ch == " " else 0)
    return out, t


try:
    s.recv(65536)  # saludo de QEMU
except socket.timeout:
    pass

if mode == "terminal":
    # Plasma tarda ~70 s en la VM; se empieza a grabar con el escritorio listo
    rec_from = 86.0
    actions = [(87.0, "ctrl-alt-t"), (90.5, "meta_l-pgup")]        # abrir Konsole y maximizarla
    actions += [(92.0 + i * 0.35, "ctrl-kp_add") for i in range(3)]  # letra más grande
    a, t = type_text("fastfetch\n", 95.0); actions += a
    a, t = type_text("free -h\n", t + 4.5); actions += a
    total = max(total, t + 6.0)
elif mode == "musica":
    # Arranca con «moonos.demo=musica»: fondo animado + reproductor de demostración.
    # Se usan las teclas multimedia reales del teclado para mostrar los controles.
    rec_from = 84.0
    actions = [(92.0, "audionext"), (98.0, "audioplay"), (101.0, "audioplay"), (105.0, "audioprev")]
    total = max(total, 110.0)
elif mode == "luna":
    rec_from = 72.0
    actions = []
    t = 74.0
    for pedido, espera, despues in [
        ("abre la tienda", 8.0, ["alt-f4"]),
        ("sube el volumen", 7.0, []),
        ("pausa la musica", 7.0, []),
        ("cuanta ram estoy usando", 6.5, ["esc"]),
        ("muestra mi sistema", 8.0, ["ret"]),
        ("apaga el computador", 6.0, ["esc"]),
        ("borra todo", 6.0, ["esc"]),
        ("abre tus ajustes", 9.0, []),
    ]:
        actions.append((t, "meta_l-j"))
        a, fin = type_text(pedido + "\n", t + 1.6)
        actions += a
        t = fin + espera
        for k in despues:
            actions.append((t, k)); t += 1.5
        t += 1.0
    total = max(total, t + 2.0)
elif mode == "diseno":
    # Diseño de vidrio: arranque normal (fondo Seda lunar, se abre la Bienvenida),
    # se cierra la Bienvenida para ver el escritorio limpio y el dock flotante,
    # se abre el menú y luego Luna.
    rec_from = 50.0
    actions = [(84.0, "alt-f4"), (92.0, "meta_l"), (98.0, "esc"), (103.0, "meta_l-j")]
    a, t = type_text("que hora es\n", 105.5)
    actions += a + [(t + 6.0, "esc")]
    total = max(total, t + 10.0)
elif mode == "menu":
    # Para revisar la animación del menú: arranca con «moonos.demo=lento» (las animaciones de KWin duran 4 veces
    # más), cierra la Bienvenida y abre y cierra el menú de inicio dos veces.
    rec_from = 80.0
    actions = [(84.0, "alt-f4"), (90.0, "meta_l"), (95.0, "esc"), (100.0, "meta_l"), (105.0, "esc")]
    total = max(total, 110.0)
elif mode == "novedades":
    # Lo que pidió la gente: Luna conversa, Turbo MoonOS y el color que tiñe todo (arranca con moonos.demo=novedades)
    rec_from = 80.0
    actions = [(84.0, "alt-f4")]
    t = 87.0
    for pedido, espera, despues in [
        ("hola luna", 4.5, []),
        ("cuentame un chiste", 6.5, []),
        ("cuanto es 25 por 4", 5.0, []),
        ("pon un temporizador de 5 minutos", 5.0, ["esc"]),
        ("activa el turbo", 10.0, ["alt-f4"]),
        ("abre los archivos", 6.0, []),
        ("cambia el color a rosa", 5.0, ["esc"]),
        ("cambia el color a menta", 5.0, ["esc"]),
    ]:
        actions.append((t, "meta_l-j"))
        a, fin = type_text(pedido + "\n", t + 1.6)
        actions += a
        t = fin + espera
        for k in despues:
            actions.append((t, k)); t += 1.5
        t += 1.0 if "color" not in pedido else 3.5
    total = max(total, t + 3.0)
elif mode == "instalador":
    # El instalador (Calamares) paso a paso, en un disco virtual vacío (arranca con moonos.demo=instalador:
    # «Borrar disco» viene elegido para no necesitar el ratón)
    rec_from = 82.0
    actions = [(84.0, "alt-f4"), (87.0, "ctrl-alt-t")]
    a, t = type_text("moonos-install\n", 91.0); actions += a
    t += 14.0                       # abre el instalador (bienvenida)
    for espera in (7.0, 7.0, 7.0):  # bienvenida → ubicación → teclado → discos
        actions.append((t, "alt-s")); t += espera
    actions.append((t, "alt-s")); t += 7.0          # discos («Borrar disco») → usuarios
    a, t = type_text("luna moon", t); actions += a   # nombre (el usuario y el equipo se completan solos)
    t += 1.0
    for k in ("tab", "tab", "tab"):
        actions.append((t, k)); t += 0.6
    a, t = type_text("moonos123", t); actions += a   # contraseña
    actions.append((t, "tab")); t += 0.6
    a, t = type_text("moonos123", t); actions += a   # repetir contraseña
    t += 2.0
    actions.append((t, "alt-s")); t += 7.0          # usuarios → resumen
    actions.append((t, "alt-i")); t += 4.0          # «Instalar»
    actions.append((t, "alt-i")); t += 3.0          # confirmar «Instalar ahora»
    total = max(total, t + 240.0)                    # la instalación avanzando (con su presentación)
elif mode == "actualizar":
    # Cómo actualizar: se le pide a Luna «actualiza el sistema», se abre Actualizaciones y busca;
    # después se abren las Novedades
    rec_from = 80.0
    actions = [(84.0, "alt-f4"), (88.0, "meta_l-j")]
    a, t = type_text("actualiza el sistema\n", 89.6); actions += a
    t += 22.0                                   # Actualizaciones abre y busca (checkupdates + flatpak)
    actions += [(t, "meta_l-j")]
    a, t = type_text("que hay de nuevo\n", t + 1.6); actions += a
    total = max(total, t + 14.0)
elif mode == "dock":
    # El dock de MoonOS: el puntero (tableta USB, posición exacta) pasa por encima de los íconos
    # despacio, se queda un momento sobre algunos y vuelve.
    rec_from = 80.0
    actions = [(84.0, "alt-f4"), (88.0, "@960,600")]
    t, y = 90.0, ALTO - 38
    for x in list(range(620, 1300, 6)) + list(range(1300, 620, -6)):
        actions.append((t, f"@{x},{y}")); t += 0.05
        if x in (780, 960, 1140):
            t += 1.2                         # se queda quieto sobre un ícono
    actions.append((t + 0.5, "@960,500"))
    total = max(total, t + 4.0)
elif mode == "dockfull":
    # Prueba del arreglo del dock: con una ventana maximizada la barra se esconde sola. El mouse la hace
    # aparecer desde el borde, pasa por los íconos y sube a los íconos grandes (la «lupa», que es otra
    # ventana). Antes la barra se escondía ahí y los íconos grandes quedaban flotando.
    rec_from = 80.0
    actions = [(84.0, "alt-f4"), (87.0, "ctrl-alt-t"), (91.0, "meta_l-pgup"), (94.0, "@960,500")]
    t = 96.0
    for vuelta in range(2):
        # borde de abajo: KWin muestra la barra cuando el mouse «empuja» contra el borde un rato (con la
        # tableta eso es mandar la misma posición varias veces)
        for k in range(30):
            actions.append((t, f"@{958 + (k % 2) * 4},{ALTO - 1}")); t += 0.06
        t += 0.8
        for y in range(ALTO - 1, ALTO - 40, -3):
            actions.append((t, f"@960,{y}")); t += 0.04
        for x in list(range(960, 700, -6)) + list(range(700, 1220, 6)):
            actions.append((t, f"@{x},{ALTO - 38}")); t += 0.05
        for y in range(ALTO - 38, ALTO - 95, -3):                     # sube a los íconos grandes
            actions.append((t, f"@1150,{y}")); t += 0.06
        t += 2.5                                                      # se queda ahí: la barra no debe esconderse
        for x in range(1150, 800, -6):
            actions.append((t, f"@{x},{ALTO - 90}")); t += 0.05
        t += 1.5
        actions.append((t, "@960,400")); t += 3.0                      # se va: la barra y la lupa se esconden
    total = max(total, t + 2.0)
elif mode == "presentacion":
    # Recorrido por el MoonOS de verdad (fondo y escritorio por defecto, sin modo demo), para
    # los videos: Bienvenida página por página, el explorador pasando por sus carpetas, el menú
    # buscando, Luna, la Tienda, fastfetch en la terminal y la pantalla de bloqueo.
    # Coordenadas en 1920x1080 (con 4K y escala 200 % es lo mismo). «c@x,y» = mover y hacer clic.
    rec_from = 80.0
    actions = []
    t = 82.0
    for x, y in [(300, 248), (290, 292), (284, 336), (290, 204)]:      # Hazlo tuyo, Juegos, Luna, Inicio
        actions.append((t - 0.8, f"@{x + 120},{y + 60}")); actions.append((t, f"c@{x},{y}")); t += 3.2
    actions += [(t, "alt-f4"), (t + 2.0, "@860,700"), (t + 3.0, "c@857,1062")]  # cerrar y abrir el explorador
    t += 7.0
    for carpeta in ("doc", "desc", "ima", "mus"):
        a, t = type_text(carpeta + "\n", t); actions += a
        t += 1.8; actions.append((t, "alt-up")); t += 1.2
    actions.append((t, "alt-f4")); t += 2.0
    actions.append((t, "meta_l")); a, t = type_text("steam", t + 1.5); actions += a
    t += 2.5; actions.append((t, "esc")); t += 1.5
    actions.append((t, "meta_l-j")); a, t = type_text("cuentame un chiste\n", t + 1.8); actions += a
    t += 7.0; actions.append((t, "esc")); t += 1.5
    actions += [(t - 1.0, "@900,800"), (t, "c@974,1062")]               # la Tienda desde el dock
    t += 8.0; actions.append((t, "alt-f4")); t += 2.0
    actions += [(t, "ctrl-alt-t"), (t + 2.5, "meta_l-pgup")]
    actions += [(t + 3.5 + i * 0.35, "ctrl-kp_add") for i in range(3)]
    a, t = type_text("fastfetch\n", t + 5.0); actions += a
    t += 5.0; a, t = type_text("exit\n", t); actions += a
    t += 2.0; actions.append((t, "meta_l-l")); t += 6.0
    actions.append((t, "ret")); t += 4.0
    total = max(total, t)
    actions.sort(key=lambda a: a[0])
elif mode == "notebook":
    # Toma por toma para el video «MoonOS en una notebook» (sistema por defecto, sin modo demo):
    # Bienvenida, el dock con el mouse, la barra de arriba (calendario), el menú buscando Steam,
    # Luna con un chiste, el explorador, la Tienda, fastfetch y el escritorio limpio al final.
    # Coordenadas en 1920x1080 (con 4K y escala 200 % es lo mismo). «c@x,y» = mover y hacer clic.
    rec_from = 80.0
    actions = []
    t = 83.0
    for x, y, espera in [(290, 292, 2.0), (None, None, 2.5), (300, 248, 2.2), (684, 456, 2.5), (500, 456, 2.5),
                         (284, 336, 2.8), (290, 204, 2.0)]:
        if x is None:
            actions.append((t, "@610,506"))                  # el mouse sobre «Abrir Turbo MoonOS»
        else:
            actions.append((t - 0.7, f"@{x + 90},{y + 50}")); actions.append((t, f"c@{x},{y}"))
        t += espera
    actions.append((t, "alt-f4")); t += 2.5                  # Juegos, Hazlo tuyo (rosa y de vuelta al lila), Luna, Inicio
    actions.append((t, "@960,640")); t += 1.5
    y = ALTO - 38                                            # el dock: de izquierda a derecha, despacio
    for x in range(760, 1164, 4):
        actions.append((t, f"@{x},{y}")); t += 0.05
        if x in (936, 1012):
            t += 1.2
    actions.append((t, "@960,560")); t += 2.0
    actions += [(t, "@1700,300"), (t + 0.8, "c@1877,8")]     # la barra de arriba: el reloj abre el calendario
    t += 4.5; actions.append((t, "esc")); t += 2.0
    actions.append((t, "meta_l")); a, t = type_text("steam", t + 1.5); actions += a   # el menú buscando
    t += 3.0; actions.append((t, "esc")); t += 2.0
    actions.append((t, "meta_l-j")); a, t = type_text("cuentame un chiste\n", t + 1.8); actions += a
    t += 7.5; actions.append((t, "esc")); t += 2.0
    actions += [(t - 1.0, "@860,800"), (t, "c@863,1045")]   # el explorador desde el dock
    t += 4.5
    for carpeta in ("doc", "desc", "ima", "mus"):
        a, t = type_text(carpeta + "\n", t); actions += a
        t += 1.8; actions.append((t, "alt-up")); t += 1.2
    actions.append((t, "alt-f4")); t += 2.0
    actions += [(t - 1.0, "@900,800"), (t, "c@977,1045")]   # la Tienda desde el dock
    t += 5.5; actions.append((t, "@760,520")); t += 1.0; actions.append((t, "@802,470")); t += 3.0
    actions.append((t, "alt-f4")); t += 2.0
    actions += [(t, "ctrl-alt-t"), (t + 2.5, "meta_l-pgup")]   # terminal con fastfetch
    actions += [(t + 3.5 + i * 0.35, "ctrl-kp_add") for i in range(3)]
    a, t = type_text("fastfetch\n", t + 5.0); actions += a
    t += 6.0; a, t = type_text("exit\n", t); actions += a
    t += 1.5; actions.append((t, "@1500,300")); t += 8.0   # escritorio limpio (para la notebook)
    total = max(total, t)
    actions.sort(key=lambda a: a[0])
elif mode == "rediseno":
    # El rediseño estilo macOS (íconos MoonOS-Sur, isla dinámica con su panel, dock y botones de
    # ventana a la izquierda). Antes de grabar se enciende el reproductor de demostración desde una
    # terminal, para que la isla tenga música. Coordenadas en 1920x1080. «c@x,y» = mover y hacer clic.
    rec_from = 90.0
    actions = [(80.0, "ctrl-alt-t")]
    a, t = type_text("setsid -f moonos-demo-musica --forzar\n", 83.5); actions += a
    a, t = type_text("exit\n", t + 1.5); actions += a
    t = 91.0
    actions += [(t - 0.8, "@420,310"), (t, "c@300,248")]        # Bienvenida: «Hazlo tuyo»
    actions.append((t + 1.5, "w@820,520,7"))                     # baja hasta «Estilo del escritorio» (casilla Estilo macOS)
    t += 6.0; actions.append((t, "alt-f4")); t += 1.0
    actions.append((t, "@960,640")); t += 3.0                    # el escritorio limpio con la isla
    y = ALTO - 36                                                # el mouse pasa por el dock
    for x in range(800, 1124, 4):
        actions.append((t, f"@{x},{y}")); t += 0.04
    actions.append((t, "@960,500")); t += 1.2
    actions += [(t, "@960,60"), (t + 0.6, "@960,18"), (t + 1.2, "c@960,18")]   # abrir el panel de la isla
    t += 3.5
    actions += [(t, "@1100,104"), (t + 0.8, "c@1110,104")]      # siguiente canción
    t += 2.8
    actions += [(t, "@900,206"), (t + 0.7, "c@1040,206")]       # volumen
    t += 2.5
    for x in (820, 880, 940, 1000, 1060, 1120):                  # los accesos rápidos
        actions.append((t, f"@{x},380")); t += 0.45
    t += 1.0; actions.append((t, "esc")); t += 1.5
    actions.append((t, "meta_l-e")); t += 4.5                    # el explorador: botones redondos a la izquierda
    actions.append((t, "@700,400")); t += 3.0
    actions.append((t, "alt-f4")); t += 1.5
    actions += [(t, "@1500,600"), (t + 0.5, "audionext")]        # la isla cambia de canción
    t += 3.0
    actions += [(t, "volumeup"), (t + 0.6, "volumeup"), (t + 1.2, "volumeup")]   # la isla muestra el volumen
    t += 4.5
    total = max(total, t)
    actions.sort(key=lambda a: a[0])
elif mode == "cerca":
    # Para el video «una mirada de cerca» (estilo de tomas cercanas sobre una notebook): escritorio,
    # pantalla de bloqueo con el reloj, Clima, Música (reproductor y letra), explorador, dock y
    # «Acerca de MoonOS». Las canciones de demostración y la ciudad de Clima llegan en un disco FAT
    # de solo lectura (lo arma .github/scripts/demo-musica.py). Coordenadas en 1920x1080.
    rec_from = 92.0
    actions = [(80.0, "ctrl-alt-t")]
    a, t = type_text("sudo mount -o ro /dev/vdb1 /mnt; bash /mnt/preparar.sh; exit\n", 83.5); actions += a
    actions += [(t + 2.0, "alt-f4"), (t + 3.0, "@1915,700")]      # cierra Bienvenida; el mouse a un costado

    def app(nombre, t):
        acc = [(t, "ctrl-alt-t")]
        a, t = type_text(f"setsid -f {nombre}; exit\n", t + 2.5)
        return acc + a, t

    t = 93.0 + 4.0                                               # escritorio limpio
    actions.append((t, "meta_l-l")); t += 7.0                    # bloqueo: el reloj grande
    actions.append((t, "ret")); t += 1.5                         # el 1.º Enter muestra la contraseña,
    actions.append((t, "ret")); t += 3.5                         # el 2.º desbloquea (la sesión en vivo no tiene)
    a, t = app("moonos-clima", t); actions += a; t += 5.0         # Clima
    actions.append((t, "meta_l-pgup")); t += 6.0                 # Clima a pantalla completa
    actions.append((t, "alt-f4")); t += 1.5
    a, t = app("moonos-musica", t); actions += a; t += 6.0        # Música (espera a que la ventana abra)
    actions.append((t, "spc")); t += 4.0                         # play: portada y lista de canciones
    actions.append((t, "meta_l-left")); t += 1.5                 # Música a la mitad izquierda
    actions.append((t, "meta_l-e")); t += 4.0                    # el explorador al lado
    actions.append((t, "meta_l-right")); t += 5.0                # explorador a la mitad derecha: las dos ventanas
    actions.append((t, "alt-f4")); t += 1.5                      # cierra el explorador; Música queda activa
    actions.append((t, "l")); t += 1.5                           # letra sincronizada
    actions.append((t, "meta_l-pgup")); t += 7.0                 # letra a pantalla completa
    actions.append((t, "alt-f4")); t += 1.5
    y = ALTO - 36                                                # el mouse pasa por el dock
    for x in range(800, 1124, 4):
        actions.append((t, f"@{x},{y}")); t += 0.04
    actions.append((t, "@1915,700")); t += 1.5
    a, t = app("moonos-acerca", t); actions += a; t += 6.0        # Acerca de MoonOS
    actions.append((t, "alt-f4")); t += 4.0                      # escritorio al final
    total = max(total, t)
    actions.sort(key=lambda a: a[0])
elif mode == "general":
    # Para el video general (estilo anuncio): todo lo nuevo en movimiento. Saludo al encender, dock,
    # Launchpad (Super + A), buscador (Super + Espacio), todas las ventanas (Super + W), minimizar
    # como genio, barra de juego (Super + G), Eclipse (Super + J), Música con letra, «Hazlo tuyo» y
    # bloqueo. Usa el disco de demostración (canciones y general.sh). Coordenadas en 1920x1080.
    rec_from = 92.0
    actions = [(80.0, "ctrl-alt-t")]
    a, t = type_text("sudo mount -o ro /dev/vdb1 /mnt; bash /mnt/preparar.sh; bash /mnt/general.sh; exit\n", 83.5); actions += a
    actions += [(t + 2.0, "alt-f4"), (t + 3.0, "@1915,700")]      # cierra Bienvenida; el mouse a un costado

    def app(nombre, t):
        acc = [(t, "ctrl-alt-t")]
        a, t = type_text(f"setsid -f {nombre}; exit\n", t + 2.5)
        return acc + a, t

    t = 93.0 + 3.0
    if os.environ.get("MOONOS_SALUDO") == "1":                   # solo con una ISO que ya tenga el saludo
        a, t = app("moonos-luna --saludar --ya", t); actions += a; t += 6.0
    y = ALTO - 36                                                # el mouse pasa por el dock
    for x in range(780, 1144, 4):
        actions.append((t, f"@{x},{y}")); t += 0.04
    actions.append((t, "@1915,700")); t += 1.5
    actions.append((t, "meta_l-a")); t += 2.5                    # Launchpad
    for x in range(400, 1300, 25):
        actions.append((t, f"@{x},420")); t += 0.05
    t += 1.0; actions.append((t, "esc")); actions.append((t + 0.3, "@1915,700")); t += 2.0
    actions.append((t, "meta_l-spc")); t += 1.8                  # buscador al centro
    a, t = type_text("steam", t, 0.22); actions += a; t += 2.5
    actions.append((t, "esc")); t += 1.5
    actions.append((t, "meta_l-e")); t += 4.5                    # explorador
    actions.append((t, "meta_l-w")); t += 3.5                    # todas las ventanas
    actions.append((t, "esc")); t += 2.0
    actions.append((t, "meta_l-pgdn")); t += 3.0                 # minimizar como genio
    actions.append((t, "meta_l-g")); t += 4.5                    # barra de juego
    actions.append((t, "esc")); t += 2.0
    actions.append((t, "meta_l-j")); t += 3.0                    # Eclipse
    a, t = type_text("hola\n", t, 0.18); actions += a; t += 4.0
    actions.append((t, "esc")); t += 2.0
    a, t = app("moonos-musica", t); actions += a; t += 6.0        # Música
    actions.append((t, "spc")); t += 3.0
    actions.append((t, "l")); t += 1.5                           # letra
    actions.append((t, "meta_l-pgup")); t += 6.0                 # letra a pantalla completa
    actions.append((t, "alt-f4")); t += 1.5
    a, t = app("moonos-bienvenida", t); actions += a; t += 6.0    # Bienvenida: «Hazlo tuyo»
    actions += [(t - 0.8, "@420,310"), (t, "c@300,248")]
    actions.append((t + 2.0, "w@820,520,6")); t += 4.5
    actions.append((t, "w@820,520,8")); t += 4.0
    actions.append((t, "alt-f4")); actions.append((t + 0.3, "@1915,700")); t += 2.0
    actions.append((t, "meta_l-l")); t += 6.0                    # bloqueo: el reloj grande
    actions.append((t, "ret")); t += 1.5
    actions.append((t, "ret")); t += 4.0                         # escritorio al final
    total = max(total, t)
    actions.sort(key=lambda a: a[0])
elif mode == "recorrido":
    rec_from = 45.0  # desde la pantalla de carga de MoonOS
    total = max(total, 140.0)
    actions = [(total - 12, "meta_l"), (total - 5, "esc")]
else:
    rec_from = 0.0
    actions = [(total - 9, "meta_l"), (total - 4, "esc")]  # abrir y cerrar el menú al final

# 4K: la VM arranca a 3840x2160 y se pone la escala al 200 % (mismo tamaño, el doble de detalle)
# con una terminal antes de empezar a grabar; todo lo demás se corre esos segundos.
# El mouse sigue usando coordenadas de 1920x1080: la tableta USB es absoluta.
if os.environ.get("MOONOS_ESCALA", "1") != "1" and rec_from > 60:
    ESPERA = 16.0
    inicio = min([rec_from] + [a for a, _ in actions]) - 2.0
    pre = [(inicio, "ctrl-alt-t")]
    a, t = type_text("kscreen-doctor output.1.scale.2\n", inicio + 3.0); pre += a
    a, t = type_text("exit\n", t + 3.0); pre += a
    actions = pre + [(x + ESPERA, k) for x, k in actions]
    rec_from += ESPERA
    total += ESPERA

acciones = [{"t": round(a - rec_from, 2), "accion": k} for a, k in actions]  # para dibujar el mouse en los videos
frames = []
t0 = time.time()
while (now := time.time() - t0) < total:
    while actions and actions[0][0] <= now:
        k = actions.pop(0)[1]
        if k.startswith("w@"):           # «w@x,y,n»: mover y girar la rueda n pasos
            x, y, n = map(int, k[2:].split(",")); mouse(x, y); time.sleep(0.05); rueda(n)
        elif k.startswith("c@"):
            mouse(*map(int, k[2:].split(","))); time.sleep(0.05); clic()
        elif k.startswith("@"):
            mouse(*map(int, k[1:].split(",")))
        else:
            cmd(k[1:] if k.startswith("!") else f"sendkey {k}")
    if now >= rec_from:
        name = f"f_{len(frames):05d}.ppm"
        cmd(f"screendump {out_dir}/{name}")
        frames.append({"file": name, "t": round(now - rec_from, 3)})
        time.sleep(0.12)
    else:
        time.sleep(0.05)

json.dump({"frames": frames, "duracion": total - rec_from, "modo": mode, "desde": rec_from, "acciones": acciones}, open(f"{out_dir}/frames.json", "w"))
print(f"{len(frames)} capturas en {total - rec_from:.0f} s (modo {mode})")
