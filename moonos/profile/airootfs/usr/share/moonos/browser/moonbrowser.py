#!/usr/bin/env python3
"""MoonBrowser: native Qt browser for MoonOS (beta)."""
import sys
import os
import json
import time
import re
import random
import tempfile
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import quote_plus
from PyQt6.QtCore import QUrl, Qt, QSettings, QTimer, QPointF, QRectF, QSize, QPoint, QEvent, QObject
from PyQt6.QtGui import QAction, QKeySequence, QActionGroup, QIcon, QPixmap, QPainter, QPen, QColor, QPainterPath, QLinearGradient, QRadialGradient, QBrush
from PyQt6.QtWidgets import (QApplication, QMainWindow, QTabWidget, QToolBar,
                             QLineEdit, QLabel, QFileDialog, QMessageBox, QDialog, QVBoxLayout,
                             QListWidget, QListWidgetItem, QPushButton, QHBoxLayout, QWidget, QDockWidget, QComboBox, QCheckBox, QFormLayout, QSizePolicy, QProgressBar, QToolButton, QGridLayout, QInputDialog, QMenu, QGraphicsDropShadowEffect, QFrame, QButtonGroup)
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEngineUrlRequestInterceptor, QWebEnginePage, QWebEngineUrlRequestInfo, QWebEngineDownloadRequest, QWebEngineSettings
from PyQt6.QtWebEngineWidgets import QWebEngineView

VERSION = "0.2 beta"
DEFAULT_HOME = "https://moonoslinux.com/"
# Sitios que exigen Widevine (DRM de Google). Qt WebEngine no lo trae y MoonOS no puede redistribuirlo.
DRM_SITES = ("netflix.com", "open.spotify.com", "disneyplus.com", "primevideo.com", "max.com", "hbomax.com", "crunchyroll.com")
HOME = DEFAULT_HOME
# Conservative starter rules, not a complete ad-blocking engine.
BLOCKED = ("doubleclick.net", "googlesyndication.com", "googleadservices.com",
           "adnxs.com", "scorecardresearch.com")

def parse_domains(text):
    """Accept hosts-style and plain domain lists; never interpret arbitrary rules."""
    domains = set()
    for line in text.splitlines():
        parts = line.split("#", 1)[0].lower().split()
        if len(parts) == 2 and parts[0] in ("0.0.0.0", "127.0.0.1", "::"):
            parts = parts[1:]
        if len(parts) != 1:
            continue
        host = parts[0].rstrip(".")
        if re.fullmatch(r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", host):
            domains.add(host)
    return frozenset(domains)


def domain_match(host, domains):
    host = host.lower().rstrip(".")
    while host:
        if host in domains:
            return True
        _, separator, host = host.partition(".")
        if not separator:
            break
    return False


class MoonShield(QWebEngineUrlRequestInterceptor):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.enabled = True
        self.domains = frozenset(BLOCKED)
        self.exceptions = frozenset()
        self.blocked_requests = 0

    def interceptRequest(self, info):
        host = info.requestUrl().host().lower().rstrip(".")
        if (self.enabled and info.resourceType() != QWebEngineUrlRequestInfo.ResourceType.ResourceTypeMainFrame
                and not domain_match(info.firstPartyUrl().host(), self.exceptions)
                and domain_match(host, self.domains)):
            info.block(True)
            self.blocked_requests += 1

class SecurePage(QWebEnginePage):
    def __init__(self, profile, parent):
        super().__init__(profile, parent)
        self.certificateError.connect(self.reject_certificate)

    def reject_certificate(self, error):
        error.rejectCertificate()

    def acceptNavigationRequest(self, url, navigation_type, is_main_frame):
        # No external protocol launches or local files from web pages.
        if url.scheme() in ("http", "https"):
            return url.isValid() and bool(url.host()) and not url.userInfo()
        if is_main_frame:
            return url.toString() == "about:blank"
        return url.scheme() in ("about", "data", "blob")


class BrowserView(QWebEngineView):
    def __init__(self, browser):
        super().__init__()
        self.browser = browser

    def createWindow(self, window_type):
        return self.browser.new_tab("about:blank")

    def contextMenuEvent(self, event):
        # Copia las acciones del menú de Qt a un menú ya creado sin marco,
        # así se ve redondeado y no se cierra al soltar el clic.
        estandar = self.createStandardContextMenu()
        menu = redondear_menu(QMenu(self))
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        menu.addActions(estandar.actions())
        menu.destroyed.connect(estandar.deleteLater)
        menu.popup(event.globalPos())


class DeferredTab(QWidget):
    """A restored tab with no WebEngine page until selected."""
    def __init__(self, url):
        super().__init__()
        self.pending_url = QUrl(url)

    def url(self):
        return QUrl(self.pending_url)


def chrome_icon(name, color):
    """Small scalable native line icons; no web resources or emoji fonts."""
    pixmap = QPixmap(48, 48)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.scale(2, 2)
    pen = QPen(QColor(color), 1.65, Qt.PenStyle.SolidLine,
               Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    def line(*points):
        for a, b in zip(points, points[1:]):
            painter.drawLine(QPointF(*a), QPointF(*b))
    if name in ("back", "forward"):
        if name == "forward":
            painter.translate(24, 0)
            painter.scale(-1, 1)
        line((14, 5), (7, 12), (14, 19))
        line((7, 12), (21, 12))
    elif name == "reload":
        painter.drawArc(4, 4, 16, 16, 35 * 16, 280 * 16)
        line((20, 3), (20, 10), (13, 10))
    elif name == "stop":
        line((6, 6), (18, 18))
        line((18, 6), (6, 18))
    elif name == "home":
        line((3, 11), (12, 4), (21, 11))
        line((6, 10), (6, 20), (18, 20), (18, 10))
        line((10, 20), (10, 14), (14, 14), (14, 20))
    elif name == "plus":
        line((12, 5), (12, 19))
        line((5, 12), (19, 12))
    elif name == "menu":
        for x in (5, 12, 19):
            painter.drawEllipse(QPointF(x, 12), 0.9, 0.9)
    elif name == "search":
        painter.drawEllipse(4, 4, 11, 11)
        line((14, 14), (20, 20))
    elif name == "shield":
        line((12, 3), (20, 6), (19, 14), (16, 18), (12, 21), (8, 18), (5, 14), (4, 6), (12, 3))
        line((8, 12), (11, 15), (16, 9))
    elif name == "history":
        painter.drawEllipse(4, 4, 16, 16)
        line((12, 7), (12, 12), (16, 14))
    elif name == "download":
        line((12, 4), (12, 15))
        line((7, 10), (12, 15), (17, 10))
        line((4, 16), (4, 20), (20, 20), (20, 16))
    elif name == "bookmark":
        line((6, 4), (18, 4), (18, 20), (12, 15), (6, 20), (6, 4))
    elif name == "private":
        painter.drawEllipse(3, 8, 8, 8)
        painter.drawEllipse(13, 8, 8, 8)
        line((11, 11), (13, 11))
    elif name == "settings":
        for y, x in ((6, 9), (12, 15), (18, 7)):
            line((3, y), (21, y))
            painter.setBrush(QColor(color))
            painter.drawEllipse(QPointF(x, y), 2.2, 2.2)
    elif name == "sidebar":
        painter.drawRoundedRect(QRectF(3, 5, 18, 14), 3, 3)
        line((9, 5), (9, 19))
    elif name == "close":
        line((8, 8), (16, 16))
        line((16, 8), (8, 16))
    elif name == "gaming":
        line((7, 7), (17, 7), (21, 17), (18, 19), (14, 15), (10, 15), (6, 19), (3, 17), (7, 7))
        line((8, 9), (8, 13))
        line((6, 11), (10, 11))
        painter.drawPoint(QPointF(16, 10))
        painter.drawPoint(QPointF(18, 12))
    painter.end()
    pixmap.setDevicePixelRatio(2)
    return QIcon(pixmap)


_ICON_DIR = None


def switch_file(on, accent, light):
    """Interruptor redondeado (como en macOS/iPhone) guardado como PNG para la hoja de estilo."""
    global _ICON_DIR
    if _ICON_DIR is None:
        _ICON_DIR = tempfile.mkdtemp(prefix="moonbrowser-ui-")
    path = os.path.join(_ICON_DIR, f"switch-{int(on)}-{accent.strip('#')}-{int(light)}.png")
    if not os.path.exists(path):
        pix = QPixmap(76, 44)
        pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(accent) if on else (QColor(18, 16, 40, 40) if light else QColor(255, 255, 255, 46)))
        p.drawRoundedRect(QRectF(2, 2, 72, 40), 20, 20)
        p.setBrush(QColor(0, 0, 0, 40))
        x = 54 if on else 22
        p.drawEllipse(QPointF(x, 23), 17, 17)
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(QPointF(x, 22), 17, 17)
        p.end()
        pix.save(path)
    return path.replace(os.sep, "/")


def icon_file(name, color):
    """Guarda un ícono como PNG para usarlo en la hoja de estilo (Qt solo acepta archivos ahí)."""
    global _ICON_DIR
    if _ICON_DIR is None:
        _ICON_DIR = tempfile.mkdtemp(prefix="moonbrowser-ui-")
    path = os.path.join(_ICON_DIR, f"{name}-{color.strip('#')}.png")
    if not os.path.exists(path):
        chrome_icon(name, color).pixmap(QSize(24, 24), 2.0).save(path)
    return path.replace(os.sep, "/")


# One shared offline wallpaper, generated once at a fixed resolution. No network,
# animation, extra Chromium process or repaint-time image scaling is required.
_WALLPAPER = None
_SCALED_WALLPAPER = (None, None, None)
_CUSTOM_WALLPAPERS = {}


def start_wallpaper(path=""):
    """Fondo de la página de inicio: la imagen que eligió la persona o, si no hay o no se puede leer,
    el predeterminado «Seda lunar»."""
    if path:
        if path not in _CUSTOM_WALLPAPERS:
            image = QPixmap(path)
            if not image.isNull() and max(image.width(), image.height()) > 3840:
                image = image.scaled(3840, 3840, Qt.AspectRatioMode.KeepAspectRatio,
                                     Qt.TransformationMode.SmoothTransformation)
            _CUSTOM_WALLPAPERS.clear()          # solo se guarda una imagen propia en memoria
            _CUSTOM_WALLPAPERS[path] = image
        if not _CUSTOM_WALLPAPERS[path].isNull():
            return _CUSTOM_WALLPAPERS[path]
    return lunar_wallpaper()
FONDO = Path(__file__).resolve().parent / "fondo-seda.jpg"


def lunar_wallpaper():
    """Fondo «Seda lunar», el mismo estilo del escritorio de MoonOS. Se carga una sola vez.
    Si falta el archivo, se dibuja un degradado nocturno sencillo (sin red ni recursos externos)."""
    global _WALLPAPER
    if _WALLPAPER is not None:
        return _WALLPAPER
    image = QPixmap(str(FONDO)) if FONDO.exists() else QPixmap()
    if image.isNull():
        w, h = 1440, 900
        image = QPixmap(w, h)
        p = QPainter(image)
        cielo = QLinearGradient(0, 0, w, h)
        for at, color in ((0, "#0d0b24"), (.55, "#2a2266"), (1, "#5b4aa8")):
            cielo.setColorAt(at, QColor(color))
        p.fillRect(image.rect(), QBrush(cielo))
        luz = QRadialGradient(w * .78, h * .22, w * .55)
        luz.setColorAt(0, QColor(243, 232, 210, 70))
        luz.setColorAt(1, QColor(243, 232, 210, 0))
        p.fillRect(image.rect(), QBrush(luz))
        p.end()
    _WALLPAPER = image
    return image


class RoundedDialog(QDialog):
    """Ventana con esquinas redondeadas (como las hojas de macOS): sin marco del sistema, con su propio
    título, botón de cerrar y sombra suave. Se mueve arrastrando cualquier parte vacía."""
    SOMBRA = 14
    RADIO = 18

    def __init__(self, browser, titulo):
        super().__init__(browser)
        self.browser = browser
        self.setWindowTitle(titulo)
        self.setObjectName("roundedDialog")
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        exterior = QVBoxLayout(self)
        m = self.SOMBRA
        exterior.setContentsMargins(m, m, m, m)
        self.cuerpo = QWidget()
        self.cuerpo.setObjectName("roundedBody")
        exterior.addWidget(self.cuerpo)
        self.contenido = QVBoxLayout(self.cuerpo)
        self.contenido.setContentsMargins(24, 16, 24, 20)
        self.contenido.setSpacing(10)
        cabecera = QHBoxLayout()
        self.titulo = QLabel(titulo)
        self.titulo.setObjectName("sheetTitle")
        cabecera.addWidget(self.titulo)
        cabecera.addStretch()
        cerrar = QToolButton()
        cerrar.setObjectName("sheetClose")
        cerrar.setToolTip("Cerrar")
        cerrar.setAccessibleName("Cerrar")
        cerrar.setIcon(chrome_icon("close", browser.tema["muted"]))
        cerrar.setIconSize(QSize(14, 14))
        cerrar.setFixedSize(26, 26)
        cerrar.clicked.connect(self.reject)
        cabecera.addWidget(cerrar)
        self.contenido.addLayout(cabecera)
        self._arrastre = None

    def paintEvent(self, event):
        t = self.browser.tema
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        m, r = self.SOMBRA, self.RADIO
        caja = QRectF(self.rect()).adjusted(m, m, -m, -m)
        p.setPen(Qt.PenStyle.NoPen)
        for i in range(m, 0, -2):          # sombra suave alrededor
            p.setBrush(QColor(0, 0, 0, int(26 * (1 - i / m)) + 2))
            p.drawRoundedRect(caja.adjusted(-i, -i + 3, i, i + 3), r + i, r + i)
        p.setBrush(QColor(t["dialog"]))
        p.setPen(QPen(QColor(t["borde"]), 1))
        p.drawRoundedRect(caja, r, r)
        p.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.windowHandle() is not None:
            if not self.windowHandle().startSystemMove():
                self._arrastre = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._arrastre is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._arrastre)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._arrastre = None
        super().mouseReleaseEvent(event)


def redondear_menu(menu):
    """Quita el marco cuadrado del menú para que se vean sus esquinas redondeadas."""
    menu.setWindowFlags(menu.windowFlags() | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
    menu.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    return menu


class StartTab(QWidget):
    """Offline native dashboard with shared static wallpaper and real controls."""
    DEFAULT_SHORTCUTS = (
        ("YouTube", "https://www.youtube.com/", "▶", "#ff454d"),
        ("Twitch", "https://www.twitch.tv/", "T", "#a78bfa"),
        ("Discord", "https://discord.com/", "D", "#7888ef"),
        ("GitHub", "https://github.com/", "G", "#f4f1ff"),
        ("X", "https://x.com/", "X", "#f4f1ff"),
    )
    def __init__(self, browser):
        super().__init__()
        self.browser = browser
        self.setObjectName("startTab")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 24, 32, 22)
        outer.setSpacing(0)
        outer.addStretch(3)
        self.clock = QLabel()
        self.clock.setObjectName("startClock")
        self.clock.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.date = QLabel()
        self.date.setObjectName("startDate")
        self.date.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer.addWidget(self.clock)
        outer.addWidget(self.date)
        outer.addSpacing(28)
        self.clock_timer = QTimer(self)
        self.clock_timer.setInterval(15000)
        self.clock_timer.timeout.connect(self.update_clock)
        self.update_clock()
        panel = QWidget()
        panel.setObjectName("startPanel")
        panel.setMaximumWidth(680)
        panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)
        self.search = QLineEdit()
        self.search.setObjectName("startSearch")
        self.search.setPlaceholderText("Buscar en la web o escribir una dirección")
        self.search.setAccessibleName("Buscar en la web")
        self.search.returnPressed.connect(lambda: browser.navigate_text(self.search.text()))
        layout.addWidget(self.search)
        self.search_action = self.search.addAction(chrome_icon("search", "#ffffff"), QLineEdit.ActionPosition.LeadingPosition)
        layout.addSpacing(12)
        section = QLabel("Favoritos")
        section.setObjectName("startSection")
        layout.addWidget(section)
        self.shortcuts = QGridLayout()
        self.shortcuts.setHorizontalSpacing(6)
        self.shortcuts.setVerticalSpacing(6)
        layout.addLayout(self.shortcuts)
        self.refresh_shortcuts()
        center = QHBoxLayout()
        center.addStretch(1)
        center.addWidget(panel, 9)
        center.addStretch(1)
        outer.addLayout(center)
        outer.addStretch(4)
        bottom = QHBoxLayout()
        self.gaming = QPushButton("Modo gaming")
        self.gaming.setObjectName("gamingPill")
        self.gaming.setCheckable(True)
        self.gaming.setChecked(browser.gaming_action.isChecked())
        self.gaming.setIcon(chrome_icon("gaming", "#ffffff"))
        self.gaming.toggled.connect(browser.gaming_action.setChecked)
        browser.gaming_action.toggled.connect(self.gaming.setChecked)
        bottom.addWidget(self.gaming)
        bottom.addStretch()
        customize = QPushButton("Personalizar")
        customize.setObjectName("glassPill")
        customize.setIcon(chrome_icon("settings", "#ffffff"))
        customize.clicked.connect(browser.customize)
        bottom.addWidget(customize)
        outer.addLayout(bottom)
        for etiqueta in (self.clock, self.date, section):
            sombra = QGraphicsDropShadowEffect(etiqueta)
            sombra.setBlurRadius(22)
            sombra.setOffset(0, 1)
            sombra.setColor(QColor(10, 6, 30, 150))
            etiqueta.setGraphicsEffect(sombra)
        # Superficies de vidrio: el fondo se ve desenfocado detrás de ellas
        self._glass = [(self.search, 14), (self.gaming, 18), (customize, 18)]

    def update_clock(self):
        now = datetime.now()
        days = ("Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom")
        months = ("ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic")
        self.clock.setText(now.strftime("%H:%M"))
        self.date.setText(f"{days[now.weekday()]}, {now.day} de {months[now.month-1]}")

    def showEvent(self, event):
        super().showEvent(event)
        self.update_clock()
        self.clock_timer.start()

    def hideEvent(self, event):
        self.clock_timer.stop()
        super().hideEvent(event)

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.browser.performance_action.isChecked() or not self.browser.wallpaper_enabled or not self.width() or not self.height():
            return
        global _SCALED_WALLPAPER
        clave = (self.size().width(), self.size().height(), self.browser.wallpaper_file)
        if _SCALED_WALLPAPER[0] != clave:
            fondo = start_wallpaper(self.browser.wallpaper_file).scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                             Qt.TransformationMode.SmoothTransformation)
            # desenfoque suave (como el vidrio de macOS): achicar a la mitad varias veces y volver a
            # agrandar al doble por pasos; así no quedan bordes escalonados
            borroso = fondo.toImage()
            tamanos = []
            for _ in range(5):
                tamanos.append(borroso.size())
                borroso = borroso.scaled(max(1, borroso.width() // 2), max(1, borroso.height() // 2),
                                         Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
            for tam in reversed(tamanos):
                borroso = borroso.scaled(tam, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
            borroso = QPixmap.fromImage(borroso)
            _SCALED_WALLPAPER = (clave, fondo, borroso)
        _, fondo, borroso = _SCALED_WALLPAPER
        ox, oy = (self.width() - fondo.width()) // 2, (self.height() - fondo.height()) // 2
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.drawPixmap(ox, oy, fondo)
        p.fillRect(self.rect(), QColor(16, 12, 42, 92))
        for widget, radio in self._glass:
            if not widget.isVisible():
                continue
            r = QRectF(widget.geometry().translated(widget.parentWidget().mapTo(self, QPoint(0, 0))))
            forma = QPainterPath()
            forma.addRoundedRect(r, radio, radio)
            p.save()
            p.setClipPath(forma)
            p.drawPixmap(ox, oy, borroso)
            p.fillRect(r, QColor(255, 255, 255, 18))
            p.restore()
        p.end()

    def refresh_shortcuts(self):
        while self.shortcuts.count():
            item = self.shortcuts.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        data = list(self.DEFAULT_SHORTCUTS)
        data.extend((str(r.get("title") or QUrl(r["url"]).host()), r["url"], "↗", "#f4f1ff")
                    for r in self.browser.read_records("appearance/shortcuts")[:6])
        def tile(glyph, color, glass=False):
            """Ícono de Favoritos al estilo Safari: cuadrado redondeado de 52 px con una letra o símbolo."""
            pix = QPixmap(104, 104)
            pix.fill(Qt.GlobalColor.transparent)
            p = QPainter(pix)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            if glass:
                p.setPen(QPen(QColor(255, 255, 255, 110), 2))
                p.setBrush(QColor(255, 255, 255, 46))
            else:
                p.setPen(Qt.PenStyle.NoPen)
                grad = QLinearGradient(0, 0, 0, 104)
                base = QColor(color)
                grad.setColorAt(0, base.lighter(112))
                grad.setColorAt(1, base.darker(108))
                p.setBrush(QBrush(grad))
            p.drawRoundedRect(QRectF(4, 4, 96, 96), 24, 24)
            p.setPen(QColor("#27203f" if color == "#f4f1ff" else "#ffffff"))
            font = p.font()
            font.setPixelSize(46)
            font.setBold(True)
            p.setFont(font)
            p.drawText(pix.rect(), Qt.AlignmentFlag.AlignCenter, glyph)
            p.end()
            pix.setDevicePixelRatio(2)
            return QIcon(pix)

        def boton(label, tip, icono):
            button = QToolButton()
            button.setObjectName("shortcutTile")
            button.setText(label[:16])
            button.setToolTip(tip)
            button.setAccessibleName(label)
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            button.setIconSize(QSize(52, 52))
            button.setIcon(icono)
            sombra = QGraphicsDropShadowEffect(button)
            sombra.setBlurRadius(18)
            sombra.setOffset(0, 2)
            sombra.setColor(QColor(10, 6, 30, 120))
            button.setGraphicsEffect(sombra)
            return button

        for n, (label,url,glyph,color) in enumerate(data):
            button = boton(label, url, tile(glyph, color))
            button.clicked.connect(lambda checked=False, u=url: self.browser.open_url(QUrl(u)))
            self.shortcuts.addWidget(button,n//6,n%6)
        add = boton("Agregar", "Agregar un sitio a Favoritos", tile("+", "#ffffff", glass=True))
        add.setAccessibleName("Agregar acceso directo")
        add.setEnabled(len(data)<11)
        add.clicked.connect(self.add_shortcut)
        self.shortcuts.addWidget(add,len(data)//6,len(data)%6)

    def add_shortcut(self):
        caja = RoundedDialog(self.browser, "Agregar a Favoritos")
        caja.setFixedWidth(420 + 2 * RoundedDialog.SOMBRA)
        nombre = QLineEdit()
        nombre.setPlaceholderText("Nombre (por ejemplo: Steam)")
        direccion = QLineEdit()
        direccion.setPlaceholderText("Dirección (por ejemplo: store.steampowered.com)")
        for campo in (nombre, direccion):
            campo.setObjectName("sheetField")
            caja.contenido.addWidget(campo)
        caja.contenido.addSpacing(6)
        pie = QHBoxLayout()
        pie.addStretch()
        cancelar = QPushButton("Cancelar")
        cancelar.setObjectName("dialogSecondary")
        cancelar.clicked.connect(caja.reject)
        agregar = QPushButton("Agregar")
        agregar.setObjectName("dialogPrimary")
        agregar.setDefault(True)
        agregar.clicked.connect(caja.accept)
        pie.addWidget(cancelar)
        pie.addWidget(agregar)
        caja.contenido.addLayout(pie)
        nombre.setFocus()
        if caja.exec() != QDialog.DialogCode.Accepted:
            return
        title, url = nombre.text(), direccion.text().strip()
        if not title.strip() or not url:
            return
        if not url.startswith(("https://","http://")):
            url = "https://" + url
        if not self.browser.safe_url(url):
            self.browser.statusBar().showMessage("Dirección inválida",4000)
            return
        data = self.browser.read_records("appearance/shortcuts")[:6]
        if len(data)<6:
            data.append({"title":title.strip()[:40],"url":url})
            self.browser.write_records("appearance/shortcuts",data)
            for tab in self.browser.findChildren(StartTab):
                tab.refresh_shortcuts()

    def url(self):
        return QUrl("about:blank")

    def title(self):
        return "Nueva pestaña"


class Browser(QMainWindow):
    def __init__(self, private=False):
        super().__init__()
        self.private = private
        self.private_windows = []
        self.downloads = []
        self.inactive_since = {}
        self.last_active = None
        self._syncing = False
        self._appearance_key = None
        self._chrome_actions = []
        self._nav_actions = {}
        self._address_view = None
        self.setWindowTitle("MoonBrowser · Privado" if private else f"MoonBrowser {VERSION}")
        self.tema = {"dialog": "#2a2740", "borde": "#4a4566", "muted": "#a9a5c0"}
        self._fullscreen_view = None
        self._fullscreen_restore = []
        self.resize(1200, 780)
        self.profile = QWebEngineProfile(self) if private else QWebEngineProfile("MoonBrowser", self)
        self.profile.setHttpCacheMaximumSize(64 * 1024 * 1024)
        self.shield = MoonShield(self.profile)
        self.profile.setUrlRequestInterceptor(self.shield)
        self.profile.downloadRequested.connect(self.download)
        self.profile.settings().setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
        self.profile.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, False)
        self.profile.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, False)
        self.profile.settings().setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanAccessClipboard, False)
        self.profile.settings().setAttribute(QWebEngineSettings.WebAttribute.AllowRunningInsecureContent, False)
        self.profile.settings().setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, True)
        self.profile.settings().setUnknownUrlSchemePolicy(QWebEngineSettings.UnknownUrlSchemePolicy.DisallowUnknownUrlSchemes)
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabBar().setExpanding(True)
        self.tabs.tabBar().setDrawBase(False)
        self.tabs.tabBar().setElideMode(Qt.TextElideMode.ElideRight)
        self.tabs.tabBar().setUsesScrollButtons(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.sync)
        self.tabs.currentChanged.connect(lambda _i: self.leave_fullscreen_shortcut() if self._fullscreen_view is not None and self.view() is not self._fullscreen_view else None)
        salir = QAction(self)
        salir.setShortcut(QKeySequence(Qt.Key.Key_Escape))
        salir.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
        salir.triggered.connect(lambda: self.leave_fullscreen_shortcut() if self._fullscreen_view is not None else None)
        self.addAction(salir)
        self.setCentralWidget(self.tabs)
        bar = QToolBar("Navegación")
        bar.setMovable(False)
        bar.setFloatable(False)
        bar.setObjectName("navigation")
        bar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        bar.setIconSize(QSize(16, 16))
        self.navigation = bar
        self.addToolBar(bar)
        self.sidebar_action = QAction("Barra lateral", self)
        self.sidebar_action.setToolTip("Mostrar u ocultar la barra lateral")
        self.sidebar_action.triggered.connect(self.toggle_sidebar)
        self._chrome_actions.append((self.sidebar_action, "sidebar"))
        bar.addAction(self.sidebar_action)
        acciones = {}
        for icon, label, fn, shortcut in [
            ("back", "Atrás", lambda: self.with_view(lambda v: v.back()), "Alt+Left"),
            ("forward", "Adelante", lambda: self.with_view(lambda v: v.forward()), "Alt+Right"),
            ("reload", "Recargar", lambda: self.with_view(lambda v: v.reload()), "Ctrl+R"),
            ("stop", "Detener carga", lambda: self.with_view(lambda v: v.stop()), "Esc"),
            ("home", "Inicio MoonOS", lambda: self.open_url(QUrl(HOME)), ""),
            ("plus", "Nueva pestaña", lambda: self.new_tab(), "Ctrl+T"),
        ]:
            action = QAction(label, self)
            action.setToolTip(label)
            action.triggered.connect(fn)
            self._chrome_actions.append((action, icon))
            self._nav_actions[icon] = action
            if shortcut: action.setShortcut(QKeySequence(shortcut))
            self.addAction(action)
            acciones[icon] = action
        bar.addAction(acciones["back"])
        bar.addAction(acciones["forward"])
        # Dirección al centro, como en Safari
        centro = QWidget()
        centro.setObjectName("addressHolder")
        centro.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        fila = QHBoxLayout(centro)
        fila.setContentsMargins(0, 0, 0, 0)
        fila.addStretch(1)
        self.address = QLineEdit()
        self.address.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.address.setMinimumWidth(180)
        self.address.setMaximumWidth(760)
        self.address.setFixedHeight(30)
        self._address_full = ""
        self.address.setObjectName("omnibox")
        self.address.setPlaceholderText("Busca o escribe una dirección")
        self.address.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.address.returnPressed.connect(self.navigate)
        self.address.installEventFilter(self)
        fila.addWidget(self.address, 8)
        fila.addStretch(1)
        bar.addWidget(centro)
        self.shield_action = QAction("MoonShield", self)
        self.shield_action.setCheckable(True)
        self.shield_action.setChecked(True)
        self.shield_action.setToolTip("MoonShield: bloquea publicidad y rastreadores conocidos")
        self.shield_action.toggled.connect(self.toggle_shield)
        self.address.addAction(self.shield_action, QLineEdit.ActionPosition.LeadingPosition)
        self.address.addAction(self._nav_actions["reload"], QLineEdit.ActionPosition.TrailingPosition)
        self.address.addAction(self._nav_actions["stop"], QLineEdit.ActionPosition.TrailingPosition)
        self._nav_actions["stop"].setVisible(False)
        self._chrome_actions.append((self.shield_action,"shield"))
        self.settings = QSettings("MoonOS", "MoonBrowser")
        self.shield.domains = frozenset(BLOCKED) | parse_domains(self.settings.value("shield/domains", "", type=str))
        self.shield.exceptions = parse_domains(self.settings.value("shield/exceptions", "", type=str))
        self.performance_action = QAction("Menos efectos (rendimiento)", self)
        self.performance_action.setCheckable(True)
        self.performance_action.setToolTip("Reduce efectos visuales de la interfaz")
        self.performance_action.setChecked(self.settings.value("performance/reduced_effects", False, type=bool))
        self.performance_action.toggled.connect(self.set_performance_mode)
        self.browser_menu_button = QToolButton(bar)
        self.browser_menu_button.setObjectName("browserMenu")
        self.browser_menu_button.setToolTip("Menú de MoonBrowser")
        self.browser_menu_button.setAccessibleName("Menú de MoonBrowser")
        self.browser_menu_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self._chrome_actions.append((self.browser_menu_button, "menu"))
        self.browser_menu_button.setIconSize(QSize(16, 16))
        self.browser_menu = QMenu(self.browser_menu_button)
        self.browser_menu_button.setMenu(self.browser_menu)
        for label, callback, shortcut in (
            ("Historial", lambda: self.show_library("history"), "Ctrl+H"),
            ("Favoritos", lambda: self.show_library("bookmarks"), "Ctrl+Shift+O"),
            ("Guardar favorito", self.add_bookmark, "Ctrl+D"),
        ):
            action = QAction(label, self)
            action.triggered.connect(callback)
            action.setShortcut(QKeySequence(shortcut))
            self.addAction(action)
            self.browser_menu.addAction(action)
        self.restore_action = QAction("Restaurar sesión al iniciar", self)
        self.restore_action.setCheckable(True)
        self.restore_action.setChecked(self.settings.value("session/restore", False, type=bool))
        self.restore_action.toggled.connect(self.set_restore_session)
        self.restore_action.setEnabled(not private)
        self.browser_menu.addAction(self._nav_actions["home"])
        menu = self.browser_menu.addMenu("Herramientas")
        menu.addAction(self.performance_action)
        for m in (self.browser_menu, menu):
            redondear_menu(m)
        menu.addAction(self.restore_action)
        menu.addAction("Importar lista de dominios MoonShield", self.import_filters)
        menu.addAction("Estadísticas MoonShield", self.show_shield_stats)
        self.shield_exception_action = QAction("Permitir anuncios en este sitio", self)
        self.shield_exception_action.setCheckable(True)
        self.shield_exception_action.toggled.connect(self.toggle_site_exception)
        menu.addAction(self.shield_exception_action)
        self.gaming_action = QAction("Modo gaming", self)
        self.gaming_action.setCheckable(True)
        self.gaming_action.setToolTip("Congela y descarta pestañas de fondo cuando Chromium lo recomienda; las descartadas se recargan al seleccionarlas")
        self.gaming_action.toggled.connect(self.update_lifecycle)
        menu.addAction(self.gaming_action)
        menu.addAction("Consumo de memoria del sistema", self.show_memory)
        self.lifecycle_timer = QTimer(self)
        self.lifecycle_timer.setInterval(15000)
        self.lifecycle_timer.timeout.connect(self.update_lifecycle)
        self.lifecycle_timer.start()
        for label, callback, shortcut in (
            ("Nueva ventana privada", self.open_private, "Ctrl+Shift+N"),
            ("Descargas", self.show_downloads, "Ctrl+J"),
            ("Buscar en página", self.find_text, "Ctrl+F"),
        ):
            action = QAction(label, self)
            action.triggered.connect(callback)
            action.setShortcut(QKeySequence(shortcut))
            self.addAction(action)
            self.browser_menu.addAction(action)
        self.browser_menu.insertSeparator(menu.menuAction())
        self.find_bar = QToolBar("Buscar")
        self.find_bar.setObjectName("findBar")
        self.find_bar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.BottomToolBarArea, self.find_bar)
        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText("Buscar en esta página")
        self.find_input.textChanged.connect(lambda text: self.with_view(lambda v: v.findText(text)))
        self.find_input.returnPressed.connect(lambda: self.with_view(lambda v: v.findText(self.find_input.text())))
        self.find_bar.addWidget(self.find_input)
        self.find_bar.addAction("Cerrar", self.close_find)
        self.find_bar.hide()
        focus = QAction(self)
        focus.setShortcut(QKeySequence("Ctrl+L"))
        focus.triggered.connect(self.focus_address)
        self.addAction(focus)
        close = QAction(self)
        close.setShortcut(QKeySequence("Ctrl+W"))
        close.triggered.connect(lambda: self.close_tab(self.tabs.currentIndex()))
        self.addAction(close)
        self.setup_appearance()
        self.status = QLabel("MoonShield activo · Beta en desarrollo")
        self.statusBar().addPermanentWidget(self.status)
        self.statusBar().hide()          # los mensajes se muestran en un aviso flotante (self.toast)
        self.toast = QLabel(self)
        self.toast.setObjectName("toast")
        self.toast.hide()
        self.statusBar().messageChanged.connect(self.show_toast)
        self.progress = QProgressBar(self.address)
        self.progress.setObjectName("loadProgress")
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(2)
        self.progress.hide()
        saved = self.read_records("session/tabs") if not private and self.restore_action.isChecked() else []
        if saved:
            blocked = self.tabs.blockSignals(True)
            try:
                for entry in saved[:30]:
                    self.new_tab(entry["url"], deferred=True)
                selected = self.settings.value("session/selected", 0, type=int)
                self.tabs.setCurrentIndex(max(0, min(selected, self.tabs.count() - 1)))
            finally:
                self.tabs.blockSignals(blocked)
            self.sync()
        else:
            self.new_tab("about:blank" if private else None)
        self.set_performance_mode(self.performance_action.isChecked(), notify=False)

    def show_toast(self, text):
        if not text:
            self.toast.hide()
            return
        self.toast.setText(text)
        self.toast.setWordWrap(len(text) > 70)
        self.toast.setMaximumWidth(max(260, self.width() // 2))
        self.toast.adjustSize()
        self.place_toast()
        self.toast.show()
        self.toast.raise_()

    def place_toast(self):
        if hasattr(self, "toast"):
            area = self.centralWidget().geometry() if self.centralWidget() else self.rect()
            self.toast.move(area.left() + 14, area.bottom() - self.toast.height() - 14)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.place_toast()

    @staticmethod
    def pretty_address(texto):
        """Como Safari: solo el sitio (sin «https://» ni «www.») mientras no se está escribiendo."""
        url = QUrl(texto)
        if url.scheme() in ("http", "https") and url.host():
            host = url.host()
            return host[4:] if host.startswith("www.") else host
        return "" if texto == "about:blank" else texto

    def set_address(self, texto):
        self._address_full = texto
        self.address.setText(texto if self.address.hasFocus() else self.pretty_address(texto))
        self.address.setModified(False)

    def aviso(self, titulo, texto, pregunta=False, padre=None):
        """Mensaje en ventana redondeada. Con pregunta=True devuelve True si se eligió «Sí»."""
        caja = RoundedDialog(self, titulo)
        caja.setFixedWidth(420 + 2 * RoundedDialog.SOMBRA)
        cuerpo = QLabel(texto)
        cuerpo.setObjectName("sheetText")
        cuerpo.setWordWrap(True)
        caja.contenido.addWidget(cuerpo)
        caja.contenido.addSpacing(6)
        pie = QHBoxLayout()
        pie.addStretch()
        if pregunta:
            no = QPushButton("Cancelar")
            no.setObjectName("dialogSecondary")
            no.clicked.connect(caja.reject)
            pie.addWidget(no)
        si = QPushButton("Sí" if pregunta else "Aceptar")
        si.setObjectName("dialogPrimary")
        si.setDefault(True)
        si.clicked.connect(caja.accept)
        pie.addWidget(si)
        caja.contenido.addLayout(pie)
        return caja.exec() == QDialog.DialogCode.Accepted

    def toggle_sidebar(self):
        self.sidebar.setVisible(self.sidebar.isHidden())
        if not self.private:
            self.settings.setValue("appearance/sidebar", not self.sidebar.isHidden())

    def eventFilter(self, obj, event):
        if obj is getattr(self, "address", None):
            tipo = event.type()
            if tipo == QEvent.Type.FocusIn:
                obj.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                if not obj.isModified() and self._address_full:
                    obj.setText(self._address_full)
                QTimer.singleShot(0, obj.selectAll)
            elif tipo == QEvent.Type.FocusOut:
                obj.setAlignment(Qt.AlignmentFlag.AlignCenter)
                if not obj.isModified():
                    obj.setText(self.pretty_address(self._address_full))
                obj.setCursorPosition(0)
            elif tipo == QEvent.Type.Resize and hasattr(self, "progress"):
                self.progress.setGeometry(12, obj.height() - 3, max(0, obj.width() - 24), 2)
        return super().eventFilter(obj, event)

    ACCENTS = {"Morado": "#a78bfa", "Azul": "#60a5fa", "Verde": "#4ade80",
               "Rojo": "#fb7185", "Ámbar": "#fbbf24"}

    def setup_appearance(self):
        self.accent = self.settings.value("appearance/accent", "Morado", type=str)
        self.light = self.settings.value("appearance/light", False, type=bool)
        self.compact = self.settings.value("appearance/compact", False, type=bool)
        self.vertical_tabs = self.settings.value("appearance/vertical_tabs", False, type=bool)
        self.wallpaper_enabled = self.settings.value("appearance/wallpaper", True, type=bool)
        self.wallpaper_file = self.settings.value("appearance/wallpaper_file", "", type=str)
        if self.wallpaper_file and not os.path.isfile(self.wallpaper_file):
            self.wallpaper_file = ""            # la imagen se borró o se movió: vuelve Seda lunar
        self.sidebar = QDockWidget("MoonBrowser", self)
        self.sidebar.setObjectName("moonSidebar")
        self.sidebar.setFeatures(QDockWidget.DockWidgetFeature.NoDockWidgetFeatures)
        self.sidebar.setTitleBarWidget(QWidget())
        panel = QWidget()
        panel.setObjectName("sidePanel")
        panel.setFixedWidth(64)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(8, 14, 8, 14)
        layout.setSpacing(9)
        brand = QLabel("☾")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand.setObjectName("brand")
        layout.addWidget(brand)
        layout.addSpacing(16)
        for label, icon, callback in (
            ("Inicio MoonOS", "home", lambda: self.open_url(QUrl(HOME))),
            ("Favoritos", "bookmark", lambda: self.show_library("bookmarks")),
            ("Historial", "history", lambda: self.show_library("history")),
            ("Descargas", "download", self.show_downloads),
            ("Ventana privada", "private", self.open_private),
            ("Guardar favorito", "plus", self.add_bookmark),
        ):
            button = QPushButton()
            button.setToolTip(label)
            button.setAccessibleName(label)
            button.setFixedSize(46,46)
            button.setIconSize(QSize(22,22))
            button.setObjectName("sideButton")
            button.setProperty("chromeIcon", icon)
            button.clicked.connect(callback)
            layout.addWidget(button)
        layout.addStretch()
        button = QPushButton()
        button.setToolTip("Personalizar")
        button.setAccessibleName("Personalizar")
        button.setFixedSize(46,46)
        button.setIconSize(QSize(22,22))
        button.setObjectName("sideButton")
        button.setProperty("chromeIcon", "settings")
        button.clicked.connect(self.customize)
        layout.addWidget(button)
        self.sidebar.setWidget(panel)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.sidebar)
        self.sidebar.setVisible(self.settings.value("appearance/sidebar", False, type=bool))
        self.navigation.addAction(self.gaming_action)
        self._chrome_actions.append((self.gaming_action,"gaming"))
        self.navigation.addAction(self._nav_actions["plus"])
        self.navigation.addWidget(self.browser_menu_button)
        settings_action = self.browser_menu.addAction("Personalizar", self.customize)
        settings_action.setToolTip("Personalizar MoonBrowser")
        self._chrome_actions.append((settings_action, "settings"))
        self.apply_appearance()

    def customize(self):
        """Ventana «Personalizar», al estilo de los Ajustes de macOS: tarjetas con filas, interruptores,
        círculos de color y una vista previa del fondo."""
        dialog = RoundedDialog(self, "Personalizar MoonBrowser")
        dialog.setObjectName("customizeDialog")
        dialog.setFixedWidth(480 + 2 * RoundedDialog.SOMBRA)
        dialog.titulo.setText("Hazlo tuyo")
        dialog.titulo.setObjectName("dialogHeading")
        raiz = dialog.contenido
        raiz.setContentsMargins(26, 14, 26, 22)
        sub = QLabel("Colores, pestañas y fondo de MoonBrowser.")
        sub.setObjectName("dialogSub")
        raiz.addWidget(sub)
        raiz.addSpacing(6)

        def tarjeta(titulo):
            etiqueta = QLabel(titulo.upper())
            etiqueta.setObjectName("cardTitle")
            raiz.addWidget(etiqueta)
            caja = QFrame()
            caja.setObjectName("card")
            capas = QVBoxLayout(caja)
            capas.setContentsMargins(14, 4, 14, 4)
            capas.setSpacing(0)
            raiz.addWidget(caja)
            raiz.addSpacing(4)
            return capas

        def fila(capas, texto, control, primera=False):
            if not primera:
                linea = QFrame()
                linea.setObjectName("rowLine")
                linea.setFixedHeight(1)
                capas.addWidget(linea)
            renglon = QHBoxLayout()
            renglon.setContentsMargins(0, 9, 0, 9)
            nombre = QLabel(texto)
            nombre.setObjectName("rowLabel")
            renglon.addWidget(nombre)
            renglon.addStretch()
            if isinstance(control, QHBoxLayout):
                renglon.addLayout(control)
            else:
                renglon.addWidget(control)
            capas.addLayout(renglon)

        def interruptor(texto, activo):
            caja = QCheckBox()
            caja.setObjectName("switch")
            caja.setAccessibleName(texto)
            caja.setToolTip(texto)
            caja.setChecked(activo)
            caja.setCursor(Qt.CursorShape.PointingHandCursor)
            return caja

        # --- Apariencia
        capas = tarjeta("Apariencia")
        tema = QHBoxLayout()
        tema.setSpacing(0)
        oscuro = QPushButton("Oscuro")
        claro = QPushButton("Claro")
        grupo_tema = QButtonGroup(dialog)
        for i, boton in enumerate((oscuro, claro)):
            boton.setObjectName("segment")
            boton.setProperty("lado", "izq" if i == 0 else "der")
            boton.setCheckable(True)
            boton.setCursor(Qt.CursorShape.PointingHandCursor)
            grupo_tema.addButton(boton)
            tema.addWidget(boton)
        (claro if self.light else oscuro).setChecked(True)
        fila(capas, "Tema", tema, primera=True)
        colores = QHBoxLayout()
        colores.setSpacing(9)
        grupo_color = QButtonGroup(dialog)
        anillo = "#1d1b29" if self.light else "#ffffff"
        for nombre_color, hexa in self.ACCENTS.items():
            muestra = QToolButton()
            muestra.setObjectName("accentSwatch")
            muestra.setProperty("accent", nombre_color)
            muestra.setAccessibleName(nombre_color)
            muestra.setToolTip(nombre_color)
            muestra.setCheckable(True)
            muestra.setFixedSize(24, 24)
            muestra.setCursor(Qt.CursorShape.PointingHandCursor)
            muestra.setStyleSheet(f"QToolButton{{background:{hexa};border-radius:12px;border:2px solid rgba(0,0,0,0);}}"
                                  f"QToolButton:checked{{border:2px solid {anillo};}}"
                                  f"QToolButton:hover{{background:{hexa};}}")
            muestra.setChecked(nombre_color == self.accent)
            grupo_color.addButton(muestra)
            colores.addWidget(muestra)
        fila(capas, "Color de acento", colores)
        compact = interruptor("Interfaz compacta", self.compact)
        fila(capas, "Interfaz compacta", compact)

        # --- Pestañas y barras
        capas = tarjeta("Pestañas y barras")
        vertical = interruptor("Pestañas verticales", self.vertical_tabs)
        fila(capas, "Pestañas verticales", vertical, primera=True)
        sidebar = interruptor("Mostrar barra lateral", not self.sidebar.isHidden())
        fila(capas, "Barra lateral", sidebar)

        # --- Página de inicio
        capas = tarjeta("Página de inicio")
        wallpaper = interruptor("Fondo en nuevas pestañas", self.wallpaper_enabled)
        fila(capas, "Mostrar fondo", wallpaper, primera=True)
        linea = QFrame()
        linea.setObjectName("rowLine")
        linea.setFixedHeight(1)
        capas.addWidget(linea)
        bloque = QHBoxLayout()
        bloque.setContentsMargins(0, 12, 0, 12)
        bloque.setSpacing(14)
        vista = QLabel()
        vista.setObjectName("wallpaperPreview")
        vista.setFixedSize(132, 82)
        bloque.addWidget(vista)
        derecha = QVBoxLayout()
        derecha.setSpacing(6)
        fondo_nombre = QLabel()
        fondo_nombre.setObjectName("rowLabel")
        fondo_detalle = QLabel()
        fondo_detalle.setObjectName("rowHint")
        derecha.addWidget(fondo_nombre)
        derecha.addWidget(fondo_detalle)
        derecha.addStretch()
        botones = QHBoxLayout()
        botones.setSpacing(8)
        elegir = QPushButton("Elegir imagen…")
        predeterminado = QPushButton("Usar Seda lunar")
        for b in (elegir, predeterminado):
            b.setObjectName("dialogSecondary")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            botones.addWidget(b)
        botones.addStretch()
        derecha.addLayout(botones)
        bloque.addLayout(derecha)
        capas.addLayout(bloque)

        def mostrar_fondo():
            propio = bool(self.wallpaper_file)
            fondo_nombre.setText(os.path.basename(self.wallpaper_file) if propio else "Seda lunar")
            fondo_detalle.setText("Imagen propia" if propio else "Predeterminado de MoonOS")
            imagen = start_wallpaper(self.wallpaper_file).scaled(vista.size() * 2, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                                                 Qt.TransformationMode.SmoothTransformation)
            redonda = QPixmap(vista.size() * 2)
            redonda.fill(Qt.GlobalColor.transparent)
            pintor = QPainter(redonda)
            pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
            forma = QPainterPath()
            forma.addRoundedRect(QRectF(1, 1, redonda.width() - 2, redonda.height() - 2), 16, 16)
            pintor.setClipPath(forma)
            pintor.drawPixmap((redonda.width() - imagen.width()) // 2, (redonda.height() - imagen.height()) // 2, imagen)
            pintor.setClipping(False)
            pintor.setPen(QPen(QColor(255, 255, 255, 60) if not self.light else QColor(0, 0, 0, 40), 2))
            pintor.drawPath(forma)
            pintor.end()
            redonda.setDevicePixelRatio(2)
            vista.setPixmap(redonda)
            vista.setEnabled(wallpaper.isChecked())
            predeterminado.setEnabled(propio)

        def cambiar_fondo(ruta):
            self.wallpaper_file = ruta
            if not self.private:
                self.settings.setValue("appearance/wallpaper_file", ruta)
                self.settings.sync()
            mostrar_fondo()
            for start in self.findChildren(StartTab):
                start.update()

        def elegir_fondo():
            inicio = os.path.expanduser("~/Imágenes")
            ruta, _ = QFileDialog.getOpenFileName(dialog, "Elegir fondo", inicio if os.path.isdir(inicio) else os.path.expanduser("~"),
                                                  "Imágenes (*.png *.jpg *.jpeg *.webp *.bmp)")
            if not ruta:
                return
            if QPixmap(ruta).isNull():
                self.aviso("Fondo", "No se pudo abrir esa imagen.")
                return
            wallpaper.setChecked(True)
            cambiar_fondo(ruta)

        elegir.clicked.connect(elegir_fondo)
        predeterminado.clicked.connect(lambda: cambiar_fondo(""))
        mostrar_fondo()

        def apply():
            elegido = grupo_color.checkedButton()
            self.accent = elegido.property("accent") if elegido else self.accent
            self.light = claro.isChecked()
            self.compact = compact.isChecked()
            self.vertical_tabs = vertical.isChecked()
            self.wallpaper_enabled = wallpaper.isChecked()
            self.sidebar.setVisible(sidebar.isChecked())
            self.apply_appearance()
            anillo = "#1d1b29" if self.light else "#ffffff"
            for muestra in grupo_color.buttons():
                hexa = self.ACCENTS[muestra.property("accent")]
                muestra.setStyleSheet(f"QToolButton{{background:{hexa};border-radius:12px;border:2px solid rgba(0,0,0,0);}}"
                                      f"QToolButton:checked{{border:2px solid {anillo};}}"
                                      f"QToolButton:hover{{background:{hexa};}}")
            vista.setEnabled(self.wallpaper_enabled)
            if not self.private:
                for key, value in (("accent", self.accent), ("light", self.light),
                    ("compact", self.compact), ("vertical_tabs", self.vertical_tabs),
                    ("sidebar", sidebar.isChecked()), ("wallpaper", self.wallpaper_enabled)):
                    self.settings.setValue("appearance/" + key, value)
                self.settings.sync()

        grupo_color.buttonClicked.connect(lambda _b: apply())
        grupo_tema.buttonClicked.connect(lambda _b: apply())
        for control in (compact, vertical, sidebar, wallpaper):
            control.toggled.connect(lambda _: apply())
        raiz.addSpacing(6)
        pie = QHBoxLayout()
        pie.addStretch()
        done = QPushButton("Listo")
        done.setObjectName("dialogPrimary")
        done.setDefault(True)
        done.setCursor(Qt.CursorShape.PointingHandCursor)
        done.clicked.connect(dialog.accept)
        pie.addWidget(done)
        raiz.addLayout(pie)
        dialog.exec()

    def apply_appearance(self):
        if not hasattr(self, "accent"):
            return
        accent = self.ACCENTS.get(self.accent, self.ACCENTS["Morado"])
        reduced = self.performance_action.isChecked()
        key = (accent, self.light, self.compact, self.vertical_tabs, reduced, self.wallpaper_enabled)
        if key == self._appearance_key:
            return
        self._appearance_key = key
        light = self.light
        # Paleta inspirada en Safari: barra unificada, vidrio suave y líneas finas
        if light:
            top, bottom = "#f8f7fc", "#eeedf4"
            fg, muted = "#1d1b29", "#6b6880"
            field, field_focus = "rgba(18,16,40,14)", "#ffffff"
            hover, pressed = "rgba(18,16,40,12)", "rgba(18,16,40,22)"
            hair = "rgba(18,16,40,26)"
            tab_sel, tab_sel_border = "rgba(255,255,255,235)", "rgba(18,16,40,22)"
            menu_bg, menu_border = "rgba(250,249,253,246)", "rgba(18,16,40,30)"
            toast_bg, toast_fg = "rgba(255,255,255,240)", "#1d1b29"
            surface, solid_field = "#ffffff", "#e9e8f0"
        else:
            top, bottom = "#2b2840", "#232134"
            fg, muted = "#f3f1fb", "#a9a5c0"
            field, field_focus = "rgba(255,255,255,18)", "rgba(255,255,255,28)"
            hover, pressed = "rgba(255,255,255,16)", "rgba(255,255,255,26)"
            hair = "rgba(255,255,255,20)"
            tab_sel, tab_sel_border = "rgba(255,255,255,26)", "rgba(255,255,255,30)"
            menu_bg, menu_border = "rgba(40,37,58,246)", "rgba(255,255,255,30)"
            toast_bg, toast_fg = "rgba(32,30,48,236)", "#f3f1fb"
            surface, solid_field = "#34314b", "#3f3b58"
        chrome = bottom if reduced else f"qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 {top},stop:1 {bottom})"
        if reduced:
            field, field_focus, tab_sel = solid_field, solid_field, solid_field
        radius = 0 if reduced else 12
        small = 0 if reduced else 9
        pad = 3 if self.compact or reduced else 5
        bar_pad = "3px 8px" if self.compact else "6px 10px"
        self.address.setFixedHeight(26 if self.compact else 30)
        self.tema = {"dialog": "#f7f6fb" if light else "#262338", "borde": "#d6d4e0" if light else "#3d3957",
                     "muted": muted}
        switch_on = switch_file(True, accent, light)
        switch_off = switch_file(False, accent, light)
        card_bg = "rgba(255,255,255,200)" if light else "rgba(255,255,255,10)"
        close_icon = icon_file("close", muted)
        close_hover = icon_file("close", fg)
        font = "font-family:'Inter','Noto Sans','Cantarell',sans-serif;"
        apagado = "#bdbbc9" if light else "#5f5b78"
        for action, icon in self._chrome_actions:
            color = accent if (icon == "shield" and self.shield_action.isChecked()) else fg
            imagen = chrome_icon(icon, color)
            imagen.addPixmap(chrome_icon(icon, apagado).pixmap(QSize(24, 24), 2.0), QIcon.Mode.Disabled)
            action.setIcon(imagen)
        for start in self.findChildren(StartTab):
            start.update()
        for button in self.findChildren(QPushButton):
            icon = button.property("chromeIcon")
            if icon:
                button.setIcon(chrome_icon(icon, accent if button.objectName() == "startShortcut" else muted))
        vertical = self.vertical_tabs
        self.tabs.setTabPosition(QTabWidget.TabPosition.West if vertical else QTabWidget.TabPosition.North)
        self.tabs.tabBar().setExpanding(not vertical)
        self.tabs.tabBar().setAutoHide(not vertical)
        tab_size = ("min-width:170px;max-width:240px;" if vertical else "min-width:90px;")
        self.setStyleSheet(f"""
            * {{{font}}}
            QMainWindow {{background:{chrome};color:{fg};}}
            QDialog {{background:{bottom};color:{fg};}}
            QDialog#roundedDialog, QDialog#customizeDialog {{background:transparent;}}
            QWidget#roundedBody {{background:transparent;}}
            QLabel#sheetTitle {{font-size:17px;font-weight:700;color:{fg};}}
            QLabel#sheetText {{font-size:13px;color:{fg};line-height:140%;}}
            QToolButton#sheetClose {{background:{field};border:0;border-radius:13px;padding:0;}}
            QToolButton#sheetClose:hover {{background:{pressed};}}
            QLineEdit#sheetField {{min-height:22px;padding:7px 12px;border-radius:{radius}px;}}
            QListWidget {{border-radius:{radius}px;padding:6px;outline:0;}}
            QListWidget::item {{padding:8px 10px;border-radius:{small}px;margin:1px 0;}}
            QListWidget::item:hover {{background:{hover};}}
            QListWidget::item:selected {{background:{accent};color:#160f30;}}
            QScrollBar:vertical {{background:transparent;width:10px;margin:4px 2px;}}
            QScrollBar::handle:vertical {{background:{pressed};border-radius:3px;min-height:30px;}}
            QScrollBar::handle:vertical:hover {{background:{muted};}}
            QScrollBar:horizontal {{background:transparent;height:10px;margin:2px 4px;}}
            QScrollBar::handle:horizontal {{background:{pressed};border-radius:3px;min-width:30px;}}
            QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{background:transparent;border:0;width:0;height:0;}}
            QToolBar#findBar {{background:{bottom};border:0;border-top:1px solid {hair};padding:6px 10px;spacing:6px;}}
            QToolBar {{background:transparent;border:0;spacing:4px;padding:{pad}px;}}
            QToolBar#navigation {{background:transparent;border:0;padding:{bar_pad};spacing:2px;}}
            QToolBar#navigation > QToolButton {{min-width:26px;min-height:26px;padding:3px;border-radius:{small}px;}}
            QToolButton#browserMenu::menu-indicator {{image:none;}}
            QWidget#addressHolder {{background:transparent;}}
            QLineEdit#omnibox {{padding:0 6px;background:{field};color:{fg};
                border:1px solid transparent;border-radius:{radius}px;font-size:13px;selection-background-color:{accent};}}
            QLineEdit#omnibox:hover {{background:{field_focus};}}
            QLineEdit#omnibox:focus {{background:{field_focus};border:1px solid {accent};}}
            QLineEdit#omnibox QToolButton {{padding:0;margin:0;border:0;border-radius:5px;min-width:0;min-height:0;background:transparent;}}
            QLineEdit#omnibox QToolButton:hover {{background:{hover};}}
            QProgressBar#loadProgress {{background:transparent;border:0;border-radius:1px;}}
            QProgressBar#loadProgress::chunk {{background:{accent};border-radius:1px;}}
            QLabel#toast {{background:{toast_bg};color:{toast_fg};border:1px solid {hair};border-radius:{radius}px;
                padding:8px 14px;font-size:12px;}}
            QMainWindow::separator {{background:{hair};width:1px;height:1px;}}
            QTabWidget::pane {{border:0;border-top:1px solid {hair};background:{bottom};margin:0;}}
            QTabWidget::tab-bar {{left:0;}}
            QTabBar {{background:transparent;border:0;qproperty-drawBase:0;}}
            QTabBar::tab {{background:transparent;color:{muted};padding:{pad + 1}px 10px;margin:0 3px 6px 3px;
                border:1px solid transparent;border-radius:{small}px;font-size:12px;{tab_size}}}
            QTabBar::tab:first {{margin-left:10px;}}
            QTabBar::tab:last {{margin-right:10px;}}
            QTabBar::tab:hover {{background:{hover};color:{fg};}}
            QTabBar::tab:selected {{background:{tab_sel};color:{fg};border:1px solid {tab_sel_border};}}
            QTabBar::close-button {{image:url({close_icon});subcontrol-position:right;width:14px;height:14px;
                border-radius:4px;margin:1px;}}
            QTabBar::close-button:hover {{image:url({close_hover});background:{hover};}}
            QTabBar QToolButton {{background:{bottom};border:0;}}
            QWidget#startTab {{background:{"#2a2640" if reduced else "transparent"};}}
            QWidget#startPanel {{background:transparent;}}
            QWidget#startTab QLabel {{background:transparent;}}
            QLabel#startClock {{font-size:84px;font-weight:200;color:white;letter-spacing:2px;}}
            QLabel#startDate {{font-size:16px;font-weight:500;color:rgba(255,255,255,220);}}
            QLabel#startSection {{font-size:13px;font-weight:700;color:rgba(255,255,255,235);padding-left:6px;}}
            QLineEdit#startSearch {{min-height:26px;padding:12px 18px;border-radius:{0 if reduced else 14}px;
                background:{"#3f3b58" if reduced else "rgba(255,255,255,30)"};border:1px solid rgba(255,255,255,60);
                color:white;font-size:15px;selection-background-color:{accent};}}
            QLineEdit#startSearch:focus {{background:{"#3f3b58" if reduced else "rgba(255,255,255,44)"};border:1px solid rgba(255,255,255,120);}}
            QToolButton#shortcutTile {{min-width:84px;max-width:96px;min-height:92px;padding:8px 4px 6px;
                background:transparent;border:1px solid transparent;border-radius:{0 if reduced else 16}px;color:white;font-size:12px;}}
            QToolButton#shortcutTile:hover {{background:rgba(255,255,255,30);border-color:rgba(255,255,255,40);}}
            QPushButton#glassPill, QPushButton#gamingPill {{padding:9px 16px;
                background:{"#3f3b58" if reduced else "rgba(255,255,255,26)"};border:1px solid rgba(255,255,255,55);
                color:white;border-radius:{0 if reduced else 18}px;font-size:13px;font-weight:600;}}
            QPushButton#glassPill:hover, QPushButton#gamingPill:hover {{background:rgba(255,255,255,44);}}
            QPushButton#gamingPill:checked {{background:{accent};color:#160f30;border-color:rgba(255,255,255,140);}}
            QLabel#dialogHeading {{font-size:24px;font-weight:700;color:{fg};}}
            QLabel#dialogSub {{font-size:13px;color:{muted};}}
            QLabel#cardTitle {{font-size:11px;font-weight:600;color:{muted};letter-spacing:1px;padding:6px 0 0 4px;}}
            QFrame#card {{background:{card_bg};border:1px solid {hair};border-radius:{0 if reduced else 12}px;}}
            QFrame#rowLine {{background:{hair};border:0;}}
            QLabel#rowLabel {{font-size:13px;color:{fg};background:transparent;}}
            QLabel#rowHint {{font-size:12px;color:{muted};background:transparent;}}
            QLabel#wallpaperPreview {{background:transparent;}}
            QCheckBox#switch {{background:transparent;spacing:0;}}
            QCheckBox#switch::indicator {{width:38px;height:22px;image:url({switch_off});}}
            QCheckBox#switch::indicator:checked {{image:url({switch_on});}}
            QPushButton#segment {{background:{field};color:{fg};border:1px solid {hair};padding:5px 16px;font-size:12px;font-weight:500;}}
            QPushButton#segment[lado="izq"] {{border-top-left-radius:{small}px;border-bottom-left-radius:{small}px;
                border-top-right-radius:0;border-bottom-right-radius:0;border-right:0;}}
            QPushButton#segment[lado="der"] {{border-top-right-radius:{small}px;border-bottom-right-radius:{small}px;
                border-top-left-radius:0;border-bottom-left-radius:0;}}
            QPushButton#segment:checked {{background:{accent};color:#160f30;border-color:{accent};font-weight:600;}}
            QDialog QPushButton#dialogPrimary {{background:{accent};color:#160f30;font-weight:600;padding:7px 26px;border:0;border-radius:{small}px;}}
            QToolButton, QPushButton {{background:transparent;color:{fg};border:1px solid transparent;
                border-radius:{small}px;padding:{pad}px;}}
            QToolButton:hover, QPushButton:hover {{background:{hover};}}
            QToolButton:pressed, QPushButton:pressed {{background:{pressed};}}
            QToolButton:checked {{background:{hover};border-color:{accent};}}
            QToolButton:disabled {{background:transparent;}}
            QDialog QPushButton#dialogSecondary {{background:{field};color:{fg};font-weight:500;padding:6px 14px;border:1px solid {hair};border-radius:{small}px;}}
            QDialog QPushButton#dialogSecondary:hover {{background:{hover};}}
            QDialog QPushButton#dialogSecondary:disabled {{color:{muted};}}
            QDialog QPushButton {{background:{accent};color:#160f30;font-weight:600;padding:7px 18px;border-radius:{small}px;}}
            QLineEdit, QComboBox, QListWidget {{background:{field};color:{fg};border:1px solid {hair};
                border-radius:{small}px;padding:{pad}px;selection-background-color:{accent};}}
            QLineEdit:focus, QComboBox:focus {{border:1px solid {accent};}}
            QMenu {{background:{menu_bg};color:{fg};border:1px solid {menu_border};border-radius:{0 if reduced else 12}px;padding:6px;}}
            QMenu::item {{padding:6px 26px 6px 12px;border-radius:{small}px;}}
            QMenu::item:selected {{background:{accent};color:#160f30;}}
            QMenu::item:disabled {{color:{muted};}}
            QMenu::separator {{height:1px;background:{hair};margin:5px 8px;}}
            QLabel, QCheckBox {{color:{fg};}}
            QWidget#sidePanel {{background:transparent;border:0;border-right:1px solid {hair};}}
            QLabel#brand {{color:{accent};font-size:26px;font-weight:600;padding:6px 0;}}
            QLabel#section {{color:{muted};font-size:10px;padding:10px 0 4px;}}
            QPushButton#sideButton {{padding:4px;border-radius:{radius}px;}}
            QCheckBox {{spacing:9px;}}
            QComboBox {{min-height:22px;}}
            QStatusBar {{background:{bottom};color:{muted};}}
            QToolTip {{background:{menu_bg};color:{fg};border:1px solid {menu_border};padding:5px 10px;border-radius:{0 if reduced else 8}px;}}
        """)

    @staticmethod
    def safe_url(value):
        if not isinstance(value, str):
            return False
        url = QUrl(value)
        return url.isValid() and url.scheme() in ("http", "https") and bool(url.host()) and not url.userInfo()

    def read_records(self, key):
        try:
            records = json.loads(self.settings.value(key, "[]", type=str))
            return [r for r in records if isinstance(r, dict) and self.safe_url(r.get("url"))] if isinstance(records, list) else []
        except (ValueError, TypeError):
            return []

    def write_records(self, key, records):
        self.settings.setValue(key, json.dumps(records, ensure_ascii=False))
        self.settings.sync()

    def record_visit(self, view, ok):
        if self.private or not ok or self.tabs.indexOf(view) < 0:
            return
        url = view.url().toString()
        if not self.safe_url(url):
            return
        records = self.read_records("library/history")
        records = [r for r in records if r["url"] != url]
        records.insert(0, {"url": url, "title": view.title() or url,
                           "visited": datetime.now(timezone.utc).isoformat()})
        # QSettings batches writes; avoid synchronous disk flush in loadFinished.
        self.settings.setValue("library/history", json.dumps(records[:1000], ensure_ascii=False))

    def add_bookmark(self):
        if self.private:
            self.statusBar().showMessage("Favoritos no disponibles en ventana privada", 4000)
            return
        view = self.view()
        if not isinstance(view, BrowserView) or not self.safe_url(view.url().toString()):
            return
        url = view.url().toString()
        records = self.read_records("library/bookmarks")
        if not any(r["url"] == url for r in records):
            records.insert(0, {"url": url, "title": view.title() or url})
            self.write_records("library/bookmarks", records)
        self.statusBar().showMessage("Favorito guardado", 3000)

    def show_library(self, kind):
        if self.private:
            self.statusBar().showMessage("Biblioteca no disponible en ventana privada", 4000)
            return
        key = "library/" + kind
        dialog = RoundedDialog(self, "Historial" if kind == "history" else "Favoritos")
        dialog.resize(650, 470)
        layout = dialog.contenido
        search = QLineEdit()
        search.setPlaceholderText("Buscar páginas")
        layout.addWidget(search)
        listing = QListWidget()
        layout.addWidget(listing)
        buttons = QHBoxLayout()
        open_button = QPushButton("Abrir en pestaña")
        open_button.setObjectName("dialogPrimary")
        remove_button = QPushButton("Eliminar")
        remove_button.setObjectName("dialogSecondary")
        buttons.addWidget(remove_button)
        if kind == "history":
            clear_button = QPushButton("Borrar historial")
            clear_button.setObjectName("dialogSecondary")
            buttons.addWidget(clear_button)
        buttons.addStretch()
        buttons.addWidget(open_button)
        layout.addLayout(buttons)

        def refresh():
            listing.clear()
            needle = search.text().casefold()
            for record in self.read_records(key):
                title = str(record.get("title") or record["url"])
                url = record["url"]
                if needle in (title + " " + url).casefold():
                    item = QListWidgetItem(title + "\n" + url)
                    item.setData(Qt.ItemDataRole.UserRole, url)
                    listing.addItem(item)

        def open_selected():
            item = listing.currentItem()
            if item:
                self.new_tab(item.data(Qt.ItemDataRole.UserRole))
                dialog.accept()

        def remove_selected():
            item = listing.currentItem()
            if item:
                url = item.data(Qt.ItemDataRole.UserRole)
                self.write_records(key, [r for r in self.read_records(key) if r["url"] != url])
                refresh()

        def clear_history():
            if self.aviso("Borrar historial", "¿Eliminar todas las páginas del historial?", pregunta=True):
                self.write_records(key, [])
                refresh()

        search.textChanged.connect(refresh)
        open_button.clicked.connect(open_selected)
        remove_button.clicked.connect(remove_selected)
        listing.itemDoubleClicked.connect(lambda _: open_selected())
        if kind == "history":
            clear_button.clicked.connect(clear_history)
        refresh()
        dialog.exec()

    def set_restore_session(self, enabled):
        if self.private:
            return
        self.settings.setValue("session/restore", enabled)
        if not enabled:
            self.settings.remove("session/tabs")
            self.settings.remove("session/selected")
        self.settings.sync()

    def save_session(self):
        if self.private or not self.restore_action.isChecked():
            return
        records = []
        selected = 0
        for i in range(self.tabs.count()):
            url = self.tabs.widget(i).url().toString()
            if self.safe_url(url):
                if i <= self.tabs.currentIndex():
                    selected = len(records)
                records.append({"url": url})
        self.write_records("session/tabs", records[:30])
        self.settings.setValue("session/selected", min(selected, max(0, len(records[:30]) - 1)))
        self.settings.sync()

    def closeEvent(self, event):
        self.save_session()
        if not self.private:
            self.settings.sync()
        super().closeEvent(event)

    def set_performance_mode(self, enabled, notify=True):
        # Only affect browser chrome, never web content or Chromium security.
        if not self.private:
            self.settings.setValue("performance/reduced_effects", enabled)
            self.settings.sync()
        for widget in (self, *self.findChildren(QToolBar), self.tabs.tabBar(), self.address):
            effect = widget.graphicsEffect()
            if effect is not None:
                effect.setEnabled(not enabled)
        self.apply_appearance()
        if notify:
            self.statusBar().showMessage(
                "Modo rendimiento activado: interfaz simplificada" if enabled
                else "Modo rendimiento desactivado", 5000)

    def show_shield_stats(self):
        self.aviso("MoonShield",
            f"Solicitudes bloqueadas en esta ventana: {self.shield.blocked_requests}\n"
            f"Dominios en los filtros: {len(self.shield.domains)}\n"
            "El contador no equivale a anuncios visibles ni registra direcciones.")

    def import_filters(self):
        if self.private:
            return
        path, _ = QFileDialog.getOpenFileName(self, "Lista de dominios o hosts", "", "Text files (*.txt);;All files (*)")
        if not path:
            return
        try:
            with open(path, "rb") as source:
                data = source.read(5 * 1024 * 1024 + 1)
            if len(data) > 5 * 1024 * 1024:
                raise ValueError("Lista demasiado grande")
            domains = parse_domains(data.decode("utf-8"))
            if not domains or len(domains) > 100000:
                raise ValueError("Lista vacía o demasiado extensa")
            self.shield.domains = frozenset(BLOCKED) | domains
            self.settings.setValue("shield/domains", "\n".join(sorted(domains)))
            self.settings.sync()
            self.statusBar().showMessage(f"MoonShield: {len(self.shield.domains)} dominios", 5000)
        except (OSError, ValueError) as exc:
            self.aviso("MoonShield", str(exc))

    def toggle_site_exception(self, enabled):
        view = self.view()
        if not isinstance(view, BrowserView) or not self.safe_url(view.url().toString()):
            return
        host = view.url().host().lower().rstrip(".")
        exceptions = set(self.shield.exceptions)
        if enabled:
            exceptions.add(host)
        else:
            exceptions = {domain for domain in exceptions if not domain_match(host, {domain})}
        self.shield.exceptions = frozenset(exceptions)
        if not self.private:
            self.settings.setValue("shield/exceptions", "\n".join(sorted(exceptions)))
            self.settings.sync()
        view.reload()

    def update_lifecycle(self, *_):
        if not hasattr(self, "gaming_action"):
            return
        now = time.monotonic()
        active = self.view()
        state = QWebEnginePage.LifecycleState
        if self.last_active is not active:
            if isinstance(self.last_active, BrowserView) and self.tabs.indexOf(self.last_active) >= 0:
                self.inactive_since[self.last_active] = now
            self.last_active = active
        downloads_active = any(record.get("status") not in
                               ("Completada", "Cancelada", "Interrumpida")
                               for record in self.downloads)
        for i in range(self.tabs.count()):
            view = self.tabs.widget(i)
            if not isinstance(view, BrowserView):
                continue
            page = view.page()
            current = page.lifecycleState()
            if view is active or view.loading or page.recentlyAudible() or not self.gaming_action.isChecked():
                self.inactive_since.pop(view, None)
                # Do not reload discarded background tabs just by disabling gaming.
                if current == state.Frozen or (view is active and current == state.Discarded):
                    page.setLifecycleState(state.Active)
                continue
            if downloads_active:
                self.inactive_since.pop(view, None)
                if current == state.Frozen:
                    page.setLifecycleState(state.Active)
                continue
            if current == state.Discarded:
                continue
            recommended = page.recommendedState()
            if recommended == state.Active:
                self.inactive_since.pop(view, None)
                if current == state.Frozen:
                    page.setLifecycleState(state.Active)
                continue
            elapsed = now - self.inactive_since.setdefault(view, now)
            if current == state.Active and elapsed >= 30 and recommended in (state.Frozen, state.Discarded):
                page.setLifecycleState(state.Frozen)
            elif current == state.Frozen and elapsed >= 90 and recommended == state.Discarded:
                page.setLifecycleState(state.Discarded)

    def show_memory(self):
        try:
            fields = {}
            for line in Path("/proc/meminfo").read_text().splitlines():
                key, value = line.split(":", 1)
                fields[key] = int(value.split()[0])
            total = fields["MemTotal"]
            available = fields["MemAvailable"]
            self.aviso("Memoria del sistema",
                f"RAM total: {total / 1024:.0f} MiB\nRAM disponible: {available / 1024:.0f} MiB\n"
                "Estas cifras corresponden al sistema completo, no solo al navegador.")
        except (OSError, ValueError, KeyError):
            self.aviso("Memoria", "Medición no disponible.")

    def open_private(self):
        window = Browser(private=True)
        window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.private_windows.append(window)
        window.destroyed.connect(lambda: self.private_windows.remove(window) if window in self.private_windows else None)
        window.show()
        return window

    def find_text(self):
        self.find_bar.show()
        self.find_input.setFocus()
        self.find_input.selectAll()

    def close_find(self):
        self.find_input.clear()
        self.find_bar.hide()

    def show_downloads(self):
        dialog = RoundedDialog(self, "Descargas")
        dialog.resize(620, 440)
        layout = dialog.contenido
        listing = QListWidget()
        layout.addWidget(listing)
        cancel = QPushButton("Cancelar descarga seleccionada")
        cancel.setObjectName("dialogSecondary")
        fila_cancelar = QHBoxLayout()
        fila_cancelar.addStretch()
        fila_cancelar.addWidget(cancel)
        layout.addLayout(fila_cancelar)

        def refresh():
            selected = listing.currentRow()
            listing.clear()
            for record in self.downloads:
                listing.addItem(f'{record["name"]} — {record["status"]}')
            if 0 <= selected < listing.count():
                listing.setCurrentRow(selected)

        def cancel_selected():
            index = listing.currentRow()
            if 0 <= index < len(self.downloads):
                request = self.downloads[index]["request"]
                if not request.isFinished():
                    request.cancel()
                refresh()

        cancel.clicked.connect(cancel_selected)
        timer = QTimer(dialog)
        timer.timeout.connect(refresh)
        timer.start(750)
        refresh()
        dialog.exec()

    def view(self):
        return self.tabs.currentWidget()
    def with_view(self, callback):
        view = self.view()
        if isinstance(view, BrowserView):
            return callback(view)

    def new_tab(self, url=None, *, deferred=False):
        if url is None:
            if not self.private and HOME == DEFAULT_HOME:
                start = StartTab(self)
                index = self.tabs.addTab(start, "Nueva pestaña")
                self.tabs.setCurrentIndex(index)
                return start
            url = "about:blank" if self.private else HOME
        if deferred:
            if not self.safe_url(url):
                raise ValueError("Invalid deferred URL")
            placeholder = DeferredTab(url)
            index = self.tabs.addTab(placeholder, placeholder.url().host())
            self.tabs.setTabToolTip(index, url)
            return placeholder
        view = self.create_view()
        index = self.tabs.addTab(view, "Nueva pestaña")
        self.tabs.setCurrentIndex(index)
        view.setUrl(QUrl(url if isinstance(url, str) else HOME))
        return view

    def create_view(self):
        view = BrowserView(self)
        view.loading = False
        view.progress = 0
        view.setPage(SecurePage(self.profile, view))
        page = view.page()
        page.featurePermissionRequested.connect(
            lambda origin, feature, p=page: self.request_permission(p, origin, feature))
        page.fullScreenRequested.connect(lambda request, v=view: self.fullscreen_requested(v, request))
        view.loadStarted.connect(lambda v=view: self.load_started(v))
        view.loadProgress.connect(lambda progress, v=view: self.load_progress(v, progress))
        view.loadFinished.connect(lambda ok, v=view: self.load_finished(v, ok))
        view.loadFinished.connect(lambda ok, v=view: self.record_visit(v, ok))
        view.iconChanged.connect(lambda icon, v=view: self.update_icon(v, icon))
        view.renderProcessTerminated.connect(lambda _status, code, v=view: self.renderer_failed(v, code))
        view.titleChanged.connect(lambda title, v=view: self.title_changed(v, title))
        view.urlChanged.connect(lambda _url, v=view: self.sync() if v is self.view() else None)
        return view
    def update_navigation_controls(self):
        view = self.view()
        live = isinstance(view, BrowserView)
        for name, enabled in (("back", live and view.history().canGoBack()),
                              ("forward", live and view.history().canGoForward()),
                              ("reload", live), ("stop", live and view.loading)):
            self._nav_actions[name].setEnabled(bool(enabled))
        cargando = live and view.loading
        self._nav_actions["stop"].setVisible(bool(cargando))
        self._nav_actions["reload"].setVisible(live and not cargando)

    def load_started(self, view):
        view.loading = True
        view.progress = 0
        self.load_progress(view, 0)
        if view is self.view():
            self.update_navigation_controls()

    def load_progress(self, view, progress):
        view.progress = progress
        if view is self.view() and hasattr(self, "progress"):
            self.progress.setValue(progress)
            self.progress.setVisible(view.loading)

    def load_finished(self, view, ok):
        view.loading = False
        if view is self.view():
            self.progress.hide()
            self.update_navigation_controls()
            self.statusBar().showMessage("Página cargada" if ok else "No se pudo completar la carga", 3000)
            self.drm_notice(view)

    # ---- Pantalla completa (videos de YouTube, juegos web, etc.)
    def fullscreen_requested(self, view, request):
        request.accept()
        if request.toggleOn():
            self.enter_fullscreen(view)
        else:
            self.exit_fullscreen()

    def enter_fullscreen(self, view):
        if self._fullscreen_view is not None:
            return
        self._fullscreen_view = view
        barras = [w for w in self.findChildren((QToolBar, QDockWidget)) if w.parent() is self]
        barras += [self.tabs.tabBar(), self.statusBar()]
        self._fullscreen_restore = [(w, w.isVisible()) for w in barras]
        self._fullscreen_was_maximized = self.isMaximized()
        for w, _ in self._fullscreen_restore:
            w.hide()
        self.showFullScreen()
        self.statusBar().showMessage("Pulsa Esc para salir de la pantalla completa", 4000)

    def exit_fullscreen(self, *_):
        if self._fullscreen_view is None:
            return
        self._fullscreen_view = None
        for w, visible in self._fullscreen_restore:
            w.setVisible(visible)
        self._fullscreen_restore = []
        self.showMaximized() if self._fullscreen_was_maximized else self.showNormal()

    def leave_fullscreen_shortcut(self):
        view = self._fullscreen_view
        if view is not None and self.tabs.indexOf(view) >= 0:
            view.page().triggerAction(QWebEnginePage.WebAction.ExitFullScreen)
        self.exit_fullscreen()

    def drm_notice(self, view):
        host = view.url().host().lower()
        if any(host == d or host.endswith("." + d) for d in DRM_SITES):
            self.statusBar().showMessage(
                "Este sitio necesita Widevine (protección anticopia de Google), que MoonBrowser beta no incluye. "
                "Para ver o escuchar aquí, usa Firefox.", 15000)

    def request_permission(self, page, origin, feature):
        Policy = QWebEnginePage.PermissionPolicy
        host = origin.host()
        if feature == QWebEnginePage.Feature.Notifications and origin.scheme() == "https" and host and not self.private:
            # Solo las notificaciones se pueden permitir; se pregunta una vez y se recuerda por sitio.
            key = "permisos/notificaciones/" + host.replace("/", "_")
            saved = self.settings.value(key, "", type=str)
            if not saved:
                answer = QMessageBox.question(
                    self, "Notificaciones",
                    f"{host} quiere mostrarte notificaciones.\n¿Lo permites?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
                saved = "si" if answer == QMessageBox.StandardButton.Yes else "no"
                self.settings.setValue(key, saved)
            page.setFeaturePermission(origin, feature, Policy.PermissionGrantedByUser if saved == "si" else Policy.PermissionDeniedByUser)
            return
        # El resto (cámara, micrófono, ubicación…) sigue bloqueado hasta tener una ventana de permisos revisada.
        page.setFeaturePermission(origin, feature, Policy.PermissionDeniedByUser)
        self.statusBar().showMessage("Permiso web bloqueado (protección experimental)", 5000)

    def update_icon(self, view, icon):
        index = self.tabs.indexOf(view)
        if index >= 0:
            self.tabs.setTabIcon(index, icon)

    def renderer_failed(self, view, code):
        if self.tabs.indexOf(view) < 0:
            return
        # A terminated renderer may never emit loadFinished. Clear stale
        # loading state so the toolbar and lifecycle policy remain usable.
        view.loading = False
        view.progress = 0
        if view is self.view():
            self.load_progress(view, 0)
            self.update_navigation_controls()
            self.statusBar().showMessage(f"Proceso de página cerrado ({code}). Pulsa Ctrl+R para reintentar.", 15000)

    def title_changed(self, view, title):
        index = self.tabs.indexOf(view)
        if index >= 0:
            self.tabs.setTabText(index, title[:32] or "Nueva pestaña")
            self.tabs.setTabToolTip(index, title)
    def close_tab(self, index):
        if not 0 <= index < self.tabs.count(): return
        if self._fullscreen_view is not None and self.tabs.widget(index) is self._fullscreen_view:
            self.exit_fullscreen()
        if self.tabs.count() == 1:
            self.new_tab("about:blank" if self.private else None)
        view = self.tabs.widget(index)
        if isinstance(view, BrowserView):
            view.blockSignals(True)
            page = view.page()
            page.blockSignals(True)
            view.stop()
        self.inactive_since.pop(view, None)
        if self.last_active is view:
            self.last_active = None
        if self._address_view is view:
            self._address_view = None
        self.tabs.removeTab(index)
        # SecurePage is parented to BrowserView. Destroy the view first so
        # Qt can detach its page safely; QObject then destroys the child page.
        # Independently deleting the attached page can crash Qt WebEngine.
        view.deleteLater()
    def sync(self, *_):
        if self._syncing:
            return
        self._syncing = True
        try:
            self._sync_current()
        finally:
            self._syncing = False

    def _sync_current(self):
        view = self.view()
        if isinstance(view, DeferredTab):
            index = self.tabs.currentIndex()
            url = view.url()
            live = self.create_view()
            blocked = self.tabs.blockSignals(True)
            try:
                self.tabs.removeTab(index)
                self.tabs.insertTab(index, live, url.host())
                self.tabs.setCurrentIndex(index)
            finally:
                self.tabs.blockSignals(blocked)
            self.inactive_since.pop(view, None)
            if self.last_active is view:
                self.last_active = None
            view.deleteLater()
            live.setUrl(url)
        if isinstance(self.view(), StartTab) and hasattr(self, "address"):
            self.address.clear()
            self._address_full = ""
            self._address_view = self.view()
            self.update_navigation_controls()
            if hasattr(self, "shield_exception_action"):
                self.shield_exception_action.setEnabled(False)
            self.progress.hide()
            if self.last_active is not self.view():
                self.update_lifecycle()
        elif isinstance(self.view(), BrowserView) and hasattr(self, "address"):
            current = self.view()
            # Preserve text being edited during a redirect, but always refresh when switching tabs.
            if self._address_view is not current or not (self.address.hasFocus() and self.address.isModified()):
                self.set_address(current.url().toString())
            self._address_view = current
            self.update_navigation_controls()
            if hasattr(self, "shield_exception_action"):
                self.shield_exception_action.setEnabled(True)
                self.shield_exception_action.blockSignals(True)
                self.shield_exception_action.setChecked(domain_match(self.view().url().host(), self.shield.exceptions))
                self.shield_exception_action.blockSignals(False)
            self.load_progress(self.view(), self.view().progress)
            if self.last_active is not self.view():
                self.update_lifecycle()
    def focus_address(self):
        self.address.setFocus()
        self.address.selectAll()
    def navigate(self):
        value = self.address.text()
        self.address.setModified(False)
        self.navigate_text(value)

    def navigate_text(self, text):
        value = text.strip()
        if not value: return
        if value.startswith(("http://", "https://")):
            url = QUrl(value)
        elif " " not in value and "." in value and ":" not in value:
            url = QUrl("https://" + value)
        else:
            url = QUrl("https://duckduckgo.com/?q=" + quote_plus(value))
        if self.safe_url(url.toString()):
            self.open_url(url)
        else:
            self.statusBar().showMessage("Dirección inválida", 5000)

    def open_url(self, url):
        if not self.safe_url(url.toString()):
            return
        view = self.view()
        if isinstance(view, StartTab):
            index = self.tabs.currentIndex()
            live = self.create_view()
            blocked = self.tabs.blockSignals(True)
            try:
                self.tabs.removeTab(index)
                self.tabs.insertTab(index, live, "Cargando…")
                self.tabs.setCurrentIndex(index)
            finally:
                self.tabs.blockSignals(blocked)
            self.inactive_since.pop(view, None)
            if self.last_active is view:
                self.last_active = None
            view.deleteLater()
            live.setUrl(url)
            self.sync()
        elif isinstance(view, BrowserView):
            view.setUrl(url)

    def toggle_shield(self, enabled):
        self.shield.enabled = enabled
        self._appearance_key = None
        self.apply_appearance()
        self.status.setText("MoonShield activo · Filtros básicos" if enabled else "MoonShield desactivado")
        self.with_view(lambda v: v.reload())
    def download(self, request):
        path, _ = QFileDialog.getSaveFileName(self, "Guardar descarga", request.downloadFileName())
        if not path:
            request.cancel()
            return
        from pathlib import Path
        target = Path(path)
        request.setDownloadDirectory(str(target.parent))
        request.setDownloadFileName(target.name)
        record = {"name": target.name, "status": "En curso", "request": request}
        self.downloads.append(record)

        def update_download():
            state = request.state()
            if state == QWebEngineDownloadRequest.DownloadState.DownloadCompleted:
                record["status"] = "Completada"
            elif state == QWebEngineDownloadRequest.DownloadState.DownloadCancelled:
                record["status"] = "Cancelada"
            elif state == QWebEngineDownloadRequest.DownloadState.DownloadInterrupted:
                record["status"] = "Interrumpida"
            else:
                received = request.receivedBytes()
                total = request.totalBytes()
                record["status"] = f"{received * 100 // total}%" if total > 0 else f"{received // 1024} KiB"

        request.receivedBytesChanged.connect(update_download)
        request.stateChanged.connect(lambda _: update_download())
        request.isFinishedChanged.connect(
            lambda: self.statusBar().showMessage(
                f"Descarga finalizada: {target.name}" if request.state() == request.DownloadState.DownloadCompleted
                else f"Descarga no completada: {target.name}", 10000
            ) if request.isFinished() else None
        )
        request.accept()
        self.statusBar().showMessage(f"Descarga iniciada: {target.name}", 5000)

def main():
    # Local history and settings should not be readable by other local users.
    os.umask(0o077)
    app = QApplication(sys.argv)
    app.setApplicationName("MoonBrowser")
    app.setOrganizationName("MoonOS")
    app.setDesktopFileName("moonbrowser")   # Wayland: el ícono y el nombre del menú en la barra de tareas
    window = Browser()
    window.show()
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())
