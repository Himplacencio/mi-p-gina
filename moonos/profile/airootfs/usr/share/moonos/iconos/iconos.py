"""Iconos de línea de MoonOS (en vez de emojis).

Las apps de MoonOS (Bienvenida, Tienda, Luna) escriben sus textos con emojis porque es
cómodo, y este módulo los cambia por iconos dibujados del mismo estilo y color:
  - en botones: quita el emoji del texto y le pone el icono
  - en etiquetas: cambia el emoji por el icono dentro del texto
Uso:  import iconos; iconos.vigilar(app)   (después de crear QApplication)
"""
import html
import re

from PyQt6.QtCore import QByteArray, QEvent, QObject, QSize, Qt
from PyQt6.QtGui import QIcon, QImage, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import QApplication, QLabel, QPushButton

COLOR = "#c9b8ff"         # violeta de MoonOS
COLOR_OSCURO = "#14112e"  # sobre los botones principales (fondo violeta claro)

# Dibujos de 24x24, solo trazos (estilo línea, como los iconos de macOS / Lucide)
D = {
    "inicio": '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h5v-6h4v6h5V10"/>',
    "pincel": '<circle cx="12" cy="12" r="9"/><circle cx="8" cy="10" r="1.2"/><circle cx="12" cy="7.5" r="1.2"/><circle cx="16" cy="10" r="1.2"/><path d="M12 21a3 3 0 0 1 0-6h2"/>',
    "mando": '<path d="M6 8h12a4 4 0 0 1 3.9 4.8l-1 4.4A2.5 2.5 0 0 1 16.5 18L15 16H9l-1.5 2a2.5 2.5 0 0 1-4.4-.8l-1-4.4A4 4 0 0 1 6 8z"/><path d="M8 11v3M6.5 12.5h3"/><circle cx="15.5" cy="11.5" r=".6"/><circle cx="17.5" cy="13.5" r=".6"/>',
    "micro": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
    "instalar": '<path d="M12 3v12M7 10l5 5 5-5"/><path d="M4 17v3h16v-3"/>',
    "aviso": '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.01"/>',
    "tienda": '<path d="M5 8h14l-1 13H6z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
    "idea": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0 0 12 3z"/>',
    "bicho": '<rect x="7" y="8" width="10" height="12" rx="5"/><path d="M9 8a3 3 0 0 1 6 0M12 12v8M3 13h4M17 13h4M4 19l3-2M20 19l-3-2M4 7l3 2M20 7l-3 2"/>',
    "luna": '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
    "sol": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "chispas": '<path d="M10 3l1.8 5.2L17 10l-5.2 1.8L10 17l-1.8-5.2L3 10l5.2-1.8z"/><path d="M18 14l.8 2.2L21 17l-2.2.8L18 20l-.8-2.2L15 17l2.2-.8z"/>',
    "imagen": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-9 9"/>',
    "ondas": '<path d="M2 8c3-3 5 3 8 0s5 3 8 0 3-1 4 0M2 13c3-3 5 3 8 0s5 3 8 0 3-1 4 0M2 18c3-3 5 3 8 0s5 3 8 0 3-1 4 0"/>',
    "ventana": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 16h18"/>',
    "dock": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 7h18M8 17h8"/>',
    "musica": '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
    "candado": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "ajustes": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
    "monitor": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
    "terminal": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9l3 3-3 3M12 15h5"/>',
    "lista": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 3h6v3H9zM9 11h6M9 15h6"/>',
    "globo": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
    "estrella": '<path d="M12 3l2.8 5.7 6.2.9-4.5 4.4 1 6.2L12 17.3 6.5 20.2l1-6.2L3 9.6l6.2-.9z"/>',
    "lupa": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
    "paquete": '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/>',
    "pieza": '<path d="M5 8h4a2 2 0 1 1 4 0h4v4a2 2 0 1 1 0 4v4H5v-4a2 2 0 1 0 0-4z"/>',
    "documento": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 13h6M9 17h6"/>',
    "video": '<rect x="3" y="6" width="13" height="12" rx="2"/><path d="M16 10l5-3v10l-5-3"/>',
    "play": '<path d="M7 4l13 8-13 8z"/>',
    "check": '<path d="M4 12l5 5L20 6"/>',
    "cerrar": '<path d="M6 6l12 12M18 6L6 18"/>',
    "actualizar": '<path d="M12 20V5M6 11l6-6 6 6"/>',
    "teclado": '<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10"/>',
    "lento": '<path d="M10 7l5 5-5 5"/>',
    "rapido": '<path d="M6 7l5 5-5 5M13 7l5 5-5 5"/>',
}
# emoji → icono (los que no están aquí se quitan, si van al principio o al final de un texto)
EMOJI = {
    "🏠": "inicio", "🎨": "pincel", "🎮": "mando", "🎙": "micro", "💬": "chat", "💿": "instalar",
    "⚠": "aviso", "🛍": "tienda", "💡": "idea", "🐛": "bicho", "🌙": "luna", "☀": "sol", "✨": "chispas",
    "🎉": "chispas", "🖼": "imagen", "🌊": "ondas", "▭": "ventana", "🎵": "musica", "🔒": "candado",
    "⚙": "ajustes", "💻": "monitor", "🖥": "monitor", "📋": "lista", "🌐": "globo", "⭐": "estrella",
    "🔍": "lupa", "📦": "paquete", "🧩": "pieza", "📄": "documento", "▶": "play", "✓": "check",
    "✕": "cerrar", "🐢": "lento", "🐇": "rapido", "🔊": "musica", "📹": "video", "⬆": "actualizar", "⌨": "teclado", "🔄": "actualizar", "🚀": "rapido",
}
_VS = "️"
_EMO = re.compile("(" + "|".join(re.escape(e) for e in sorted(EMOJI, key=len, reverse=True)) + ")" + _VS + "?")
_OTRO = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐←-⇿⬀-⯿⌀-⏿]" + _VS + "?")
_cache = {}


def svg(nombre, color=COLOR, grosor=1.8):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{grosor}" stroke-linecap="round" stroke-linejoin="round">{D[nombre]}</svg>')


def pixmap(nombre, lado=18, color=COLOR):
    clave = (nombre, lado, color)
    if clave not in _cache:
        ratio = 2.0
        img = QImage(int(lado * ratio), int(lado * ratio), QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(Qt.GlobalColor.transparent)
        p = QPainter(img)
        QSvgRenderer(QByteArray(svg(nombre, color).encode())).render(p)
        p.end()
        pm = QPixmap.fromImage(img); pm.setDevicePixelRatio(ratio)
        _cache[clave] = pm
    return _cache[clave]


def icono(nombre, color=COLOR):
    return QIcon(pixmap(nombre, 24, color))


def _ruta(nombre, color):
    """Archivo temporal del icono (para usarlo dentro del texto de una etiqueta)."""
    import os, tempfile
    carpeta = os.path.join(tempfile.gettempdir(), f"moonos-iconos-{os.getuid()}")
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, f"{nombre}-{color.lstrip('#')}.svg")
    if not os.path.exists(ruta):
        open(ruta, "w").write(svg(nombre, color))
    return ruta


def quitar(texto):
    """Texto sin emojis (para avisos y títulos)."""
    t = _OTRO.sub("", _EMO.sub("", texto))
    return re.sub(r"\s{2,}", " ", t).strip()


def _boton(b):
    t = b.text()
    m = _EMO.match(t.lstrip())
    if m:
        nombre = EMOJI[m.group(1)]
        oscuro = b.objectName() in ("primary", "principal", "install")
        # una ventana puede pedir otro color (Eclipse, la IA de Luna, usa tonos dorados): propiedad «iconoColor»
        propio = b.property("iconoColor") or (b.window().property("iconoColor") if b.window() else None)
        ic = icono(nombre, COLOR_OSCURO if oscuro else (propio or COLOR))
        if b.isCheckable():  # elegido = fondo violeta claro → icono oscuro
            ic.addPixmap(pixmap(nombre, 24, COLOR_OSCURO), QIcon.Mode.Normal, QIcon.State.On)
        b.setIcon(ic)
        b.setIconSize(QSize(18, 18))
        resto = t.lstrip()[m.end():].strip()
        b.setText(("  " + resto) if resto else "")
    elif _OTRO.search(t) or _EMO.search(t):
        b.setText(quitar(t))


def _etiqueta(l):
    t = l.text()
    if not t or not (_EMO.search(t) or _OTRO.search(t)):
        return
    if l.objectName() in ("h1", "brand") or l.property("sin_iconos"):
        l.setText(quitar(t)); return
    rico = l.textFormat() == Qt.TextFormat.RichText or Qt.mightBeRichText(t)
    base = t if rico else html.escape(t)
    alto = max(14, round(l.fontMetrics().ascent() * 1.05))

    def img(m):
        return f'<img src="{_ruta(EMOJI[m.group(1)], COLOR)}" width="{alto}" height="{alto}" style="vertical-align:middle">'
    nuevo = _OTRO.sub("", _EMO.sub(img, base)).replace("\n", "<br>")
    l.setTextFormat(Qt.TextFormat.RichText)
    l.setText(nuevo)


def aplicar(w):
    if isinstance(w, QPushButton):
        _boton(w)
    elif isinstance(w, QLabel):
        _etiqueta(w)


class _Vigia(QObject):
    def eventFilter(self, obj, ev):
        # Paint también: así se cubren los textos que cambian con la ventana ya abierta
        if ev.type() in (QEvent.Type.Show, QEvent.Type.Paint) and isinstance(obj, (QPushButton, QLabel)):
            try:
                aplicar(obj)
            except Exception:
                pass
        return False


_vigia = None


def vigilar(app=None):
    """Cambia los emojis por iconos en todas las ventanas de la app, también las que se creen después."""
    global _vigia
    app = app or QApplication.instance()
    if _vigia is None:
        _vigia = _Vigia(app)
        app.installEventFilter(_vigia)
