"""Arma el tema de íconos «MoonOS-Sur»: WhiteSur-dark, pero sin el logo de Apple ni las copias de
los íconos de las apps de Apple (Finder, App Store, Safari, Fotos, Música…). Esos nombres se
cambian por el logo de MoonOS o por el ícono equivalente de Breeze (KDE); lo demás sigue igual.

Uso: python3 hacer-moonos-sur.py <carpeta WhiteSur> <carpeta breeze-icons/icons> <salida MoonOS-Sur>
  - <carpeta WhiteSur>: /usr/share/icons/WhiteSur del paquete whitesur-icon-theme
  - <carpeta breeze-icons/icons>: del repositorio de KDE (para saber qué nombres tiene Breeze)
La salida son enlaces simbólicos a /usr/share/icons/breeze/... (se resuelven en el PC)."""
import collections, os, sys

WS, BREEZE, SALIDA = sys.argv[1:4]
LOGO = "/usr/share/pixmaps/moonos.png"
LUNA = "/usr/share/icons/hicolor/scalable/apps/moonos-barra-symbolic.svg"     # de una tinta, para el botón del menú

# archivo de WhiteSur que copia a Apple → ícono de Breeze que se usa si no hay uno con el mismo nombre
APPLE = {
    "start-here": None, "start-here-symbolic": None,          # el logo de Apple → logo de MoonOS
    "file-manager": "system-file-manager",                     # Finder
    "system-software-install": "plasmadiscover", "softwarecenter": "plasmadiscover",   # App Store
    "system-software-update": "system-software-update",
    "web-browser": "internet-web-browser", "safari": "internet-web-browser",           # Safari
    "shotwell": "gwenview",                                    # Fotos
    "gnome-music": "elisa", "multimedia-player": "elisa",      # Música, iPod
    "calendar": "office-calendar",
    "internet-mail": "internet-mail",                          # Mail
    "addressbook": "kaddressbook",                             # Contactos
    "accessories-dictionary": "accessories-character-map",
    "accessories-podcast": "elisa",                            # Podcasts
    "gnome-books": "okular",                                   # Libros
    "gnome-maps": "puremaps",                                    # Mapas
    "gnome-disks": "partitionmanager",                         # Utilidad de Discos
    "okular": "okular", "accessories-document-viewer": "okular",   # Vista Previa
    "calc": "accessories-calculator",
    "accessories-text-editor": "accessories-text-editor",     # TextEdit
    "fonts": "kfontview",                                      # Catálogo Tipográfico
    "camera-photo": "kamoso", "camera-video": "kamoso", "accessories-camera": "kamoso",  # Photo Booth, FaceTime
    "empathy": "konversation",                                 # Mensajes
    "basket": "korganizer",                                    # Recordatorios
    "terminal": "utilities-terminal",
    "utilities-system-monitor": "utilities-system-monitor",   # Monitor de Actividad
    "preferences-system": "systemsettings",                    # Preferencias del Sistema
    "preferences-desktop-keyboard": "preferences-desktop-keyboard",
    "preferences-system-search": "kfind", # Spotlight
    "preferences-system-time": "preferences-system-time",
    "indicator-weather": "weather-few-clouds",
    "homebank": "kmymoney",                                    # Casa
}

# nombres que tiene Breeze (cualquier carpeta), con su ruta
breeze = {}
for d, _, fs in os.walk(BREEZE):
    for f in fs:
        if f.endswith(".svg"):
            n = f[:-4]; rel = os.path.relpath(os.path.join(d, f), BREEZE)
            # preferir íconos grandes de apps (48) a los chicos
            if n not in breeze or ("/48" in rel and "/48" not in breeze[n]):
                breeze[n] = rel

# grupos de WhiteSur: un archivo real y todos los nombres que apuntan a él
grupos = collections.defaultdict(list)
for d, _, fs in os.walk(WS):
    if not d.endswith("scalable"):
        continue
    for f in fs:
        if f.endswith(".svg"):
            grupos[os.path.basename(os.path.realpath(os.path.join(d, f)))[:-4]].append(f[:-4])

dest = os.path.join(SALIDA, "scalable")
os.makedirs(dest, exist_ok=True)
hechos, sin_breeze = 0, []
for real, defecto in APPLE.items():
    for nombre in sorted(set(grupos.get(real, []) + [real])):
        destino = os.path.join(dest, nombre + (".png" if defecto is None and not nombre.endswith("symbolic") else ".svg"))
        if defecto is None:
            objetivo = LUNA if nombre.endswith("symbolic") else LOGO
        elif nombre in breeze:
            objetivo = "/usr/share/icons/breeze/" + breeze[nombre]
        elif defecto in breeze:
            objetivo = "/usr/share/icons/breeze/" + breeze[defecto]
        else:
            sin_breeze.append(nombre); continue
        if os.path.lexists(destino):
            os.remove(destino)
        os.symlink(objetivo, destino); hechos += 1

with open(os.path.join(SALIDA, "index.theme"), "w") as f:
    f.write("""[Icon Theme]
Name=MoonOS-Sur
Comment=WhiteSur oscuro sin el logo ni los íconos de Apple (MoonOS)
Inherits=WhiteSur-dark,breeze-dark,hicolor
Directories=scalable

[scalable]
Size=48
MinSize=8
MaxSize=512
Type=Scalable
Context=Applications
""")
print(f"{hechos} íconos reemplazados")
if sin_breeze:
    print("sin equivalente en Breeze (se quedan los de WhiteSur):", " ".join(sorted(sin_breeze)))
