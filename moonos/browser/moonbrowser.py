#!/usr/bin/env python3
"""MoonBrowser: experimental native Qt browser for MoonOS."""
import sys
import os
import json
import time
import re
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import quote_plus
from PyQt6.QtCore import QUrl, Qt, QSettings, QTimer, QPointF
from PyQt6.QtGui import QAction, QKeySequence, QActionGroup, QIcon, QPixmap, QPainter, QPen, QColor
from PyQt6.QtWidgets import (QApplication, QMainWindow, QTabWidget, QToolBar,
                             QLineEdit, QLabel, QFileDialog, QMessageBox, QDialog, QVBoxLayout,
                             QListWidget, QListWidgetItem, QPushButton, QHBoxLayout, QWidget, QDockWidget, QComboBox, QCheckBox, QFormLayout, QSizePolicy, QProgressBar)
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEngineUrlRequestInterceptor, QWebEnginePage, QWebEngineUrlRequestInfo, QWebEngineDownloadRequest, QWebEngineSettings
from PyQt6.QtWebEngineWidgets import QWebEngineView

DEFAULT_HOME = "https://moonoslinux.com/"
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
        if is_main_frame:
            return url.scheme() in ("http", "https") or url.toString() == "about:blank"
        return url.scheme() in ("http", "https", "about", "data", "blob")


class BrowserView(QWebEngineView):
    def __init__(self, browser):
        super().__init__()
        self.browser = browser

    def createWindow(self, window_type):
        return self.browser.new_tab("about:blank")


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
    elif name == "gaming":
        line((7, 7), (17, 7), (21, 17), (18, 19), (14, 15), (10, 15), (6, 19), (3, 17), (7, 7))
        line((8, 9), (8, 13))
        line((6, 11), (10, 11))
        painter.drawPoint(QPointF(16, 10))
        painter.drawPoint(QPointF(18, 12))
    painter.end()
    pixmap.setDevicePixelRatio(2)
    return QIcon(pixmap)


class StartTab(QWidget):
    """Native, offline new-tab surface; no renderer until navigation."""
    def __init__(self, browser):
        super().__init__()
        self.setObjectName("startTab")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.addStretch(2)
        panel = QWidget()
        panel.setObjectName("startPanel")
        panel.setMaximumWidth(650)
        panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(14)
        eyebrow = QLabel("M O O N O S   /   N A V E G A C I Ó N")
        eyebrow.setObjectName("startEyebrow")
        eyebrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(eyebrow)
        brand = QLabel("MoonBrowser")
        brand.setObjectName("startTitle")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(brand)
        subtitle = QLabel("Busca, descubre y navega a tu ritmo.")
        subtitle.setObjectName("startSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)
        self.search = QLineEdit()
        self.search.setObjectName("startSearch")
        self.search.setPlaceholderText("Busca en la web o introduce una dirección")
        self.search.setAccessibleName("Buscar en la web")
        self.search.returnPressed.connect(lambda: browser.navigate_text(self.search.text()))
        layout.addWidget(self.search)
        accent = browser.ACCENTS.get(browser.accent, browser.ACCENTS["Morado"])
        self.search_action = self.search.addAction(chrome_icon("search", accent), QLineEdit.ActionPosition.LeadingPosition)
        actions = QHBoxLayout()
        for label, icon, fn in (("MoonOS", "home", lambda: browser.open_url(QUrl(HOME))),
                          ("Favoritos", "bookmark", lambda: browser.show_library("bookmarks")),
                          ("Historial", "history", lambda: browser.show_library("history")),
                          ("Personalizar", "settings", browser.customize)):
            button = QPushButton(label)
            button.setObjectName("startShortcut")
            button.setProperty("chromeIcon", icon)
            button.setIcon(chrome_icon(icon, accent))
            button.clicked.connect(fn)
            actions.addWidget(button)
        layout.addLayout(actions)
        center = QHBoxLayout()
        center.addStretch(1)
        center.addWidget(panel, 8)
        center.addStretch(1)
        outer.addLayout(center)
        outer.addStretch(3)
        footer = QLabel("MoonBrowser  ·  Versión experimental")
        footer.setObjectName("startSubtitle")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer.addWidget(footer)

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
        self.setWindowTitle("MoonBrowser · Privado" if private else "MoonBrowser · Experimental")
        self.resize(1200, 780)
        self.profile = QWebEngineProfile(self) if private else QWebEngineProfile("MoonBrowser", self)
        self.profile.setHttpCacheMaximumSize(64 * 1024 * 1024)
        self.shield = MoonShield(self.profile)
        self.profile.setUrlRequestInterceptor(self.shield)
        self.profile.downloadRequested.connect(self.download)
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
        self.tabs.tabBar().setExpanding(False)
        self.tabs.tabBar().setDrawBase(False)
        self.tabs.tabBar().setElideMode(Qt.TextElideMode.ElideRight)
        self.tabs.tabBar().setUsesScrollButtons(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.sync)
        self.setCentralWidget(self.tabs)
        bar = QToolBar("Navegación")
        bar.setMovable(False)
        bar.setFloatable(False)
        bar.setObjectName("navigation")
        bar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        self.navigation = bar
        self.addToolBar(bar)
        for label, fn, shortcut in [
            ("←", lambda: self.with_view(lambda v: v.back()), "Alt+Left"),
            ("→", lambda: self.with_view(lambda v: v.forward()), "Alt+Right"),
            ("↻", lambda: self.with_view(lambda v: v.reload()), "Ctrl+R"),
            ("×", lambda: self.with_view(lambda v: v.stop()), "Esc"),
            ("⌂", lambda: self.open_url(QUrl(HOME)), ""),
            ("+", lambda: self.new_tab(), "Ctrl+T"),
        ]:
            action = QAction(label, self)
            action.setToolTip({"←": "Atrás", "→": "Adelante", "↻": "Recargar", "×": "Detener carga", "⌂": "Inicio MoonOS", "+": "Nueva pestaña"}[label])
            action.triggered.connect(fn)
            icon = {"←": "back", "→": "forward", "↻": "reload", "×": "stop", "⌂": "home", "+": "plus"}[label]
            self._chrome_actions.append((action, icon))
            self._nav_actions[icon] = action
            if shortcut: action.setShortcut(QKeySequence(shortcut))
            bar.addAction(action)
        self.address = QLineEdit()
        self.address.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.address.setMinimumWidth(180)
        self.address.setObjectName("omnibox")
        self.address.setClearButtonEnabled(True)
        self.address.setPlaceholderText("Busca o escribe una dirección")
        self.address.returnPressed.connect(self.navigate)
        bar.addWidget(self.address)
        self.shield_action = QAction("MoonShield", self)
        self.shield_action.setCheckable(True)
        self.shield_action.setChecked(True)
        self.shield_action.toggled.connect(self.toggle_shield)
        bar.addAction(self.shield_action)
        self.settings = QSettings("MoonOS", "MoonBrowser")
        self.shield.domains = frozenset(BLOCKED) | parse_domains(self.settings.value("shield/domains", "", type=str))
        self.shield.exceptions = parse_domains(self.settings.value("shield/exceptions", "", type=str))
        self.performance_action = QAction("Rendimiento", self)
        self.performance_action.setCheckable(True)
        self.performance_action.setToolTip("Reduce efectos visuales de la interfaz")
        self.performance_action.setChecked(self.settings.value("performance/reduced_effects", False, type=bool))
        self.performance_action.toggled.connect(self.set_performance_mode)
        bar.addAction(self.performance_action)
        for label, callback, shortcut in (
            ("Historial", lambda: self.show_library("history"), "Ctrl+H"),
            ("Favoritos", lambda: self.show_library("bookmarks"), "Ctrl+Shift+O"),
            ("Guardar favorito", self.add_bookmark, "Ctrl+D"),
        ):
            action = QAction(label, self)
            action.triggered.connect(callback)
            action.setShortcut(QKeySequence(shortcut))
            self.addAction(action)
        self.restore_action = QAction("Restaurar sesión al iniciar", self)
        self.restore_action.setCheckable(True)
        self.restore_action.setChecked(self.settings.value("session/restore", False, type=bool))
        self.restore_action.toggled.connect(self.set_restore_session)
        self.menuBar().addMenu("Sesión").addAction(self.restore_action)
        self.restore_action.setEnabled(not private)
        menu = self.menuBar().addMenu("Herramientas")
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
            menu.addAction(action)
        self.find_bar = QToolBar("Buscar")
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
        self.progress = QProgressBar()
        self.progress.setObjectName("loadProgress")
        self.progress.setTextVisible(False)
        self.progress.setFixedWidth(115)
        self.progress.setFixedHeight(5)
        self.progress.hide()
        self.statusBar().addPermanentWidget(self.progress)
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

    ACCENTS = {"Morado": "#a78bfa", "Azul": "#60a5fa", "Verde": "#4ade80",
               "Rojo": "#fb7185", "Ámbar": "#fbbf24"}

    def setup_appearance(self):
        self.accent = self.settings.value("appearance/accent", "Morado", type=str)
        self.light = self.settings.value("appearance/light", False, type=bool)
        self.compact = self.settings.value("appearance/compact", False, type=bool)
        self.vertical_tabs = self.settings.value("appearance/vertical_tabs", False, type=bool)
        self.sidebar = QDockWidget("MoonBrowser", self)
        self.sidebar.setObjectName("moonSidebar")
        self.sidebar.setFeatures(QDockWidget.DockWidgetFeature.NoDockWidgetFeatures)
        self.sidebar.setTitleBarWidget(QWidget())
        panel = QWidget()
        panel.setObjectName("sidePanel")
        panel.setMinimumWidth(160)
        panel.setMaximumWidth(220)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 18, 12, 18)
        brand = QLabel("☾  MoonBrowser")
        brand.setObjectName("brand")
        layout.addWidget(brand)
        sub = QLabel("NAVEGACIÓN")
        sub.setObjectName("section")
        layout.addWidget(sub)
        for label, icon, callback in (
            ("Inicio MoonOS", "home", lambda: self.open_url(QUrl(HOME))),
            ("Favoritos", "bookmark", lambda: self.show_library("bookmarks")),
            ("Historial", "history", lambda: self.show_library("history")),
            ("Descargas", "download", self.show_downloads),
            ("Ventana privada", "private", self.open_private),
            ("Guardar favorito", "plus", self.add_bookmark),
        ):
            button = QPushButton(label)
            button.setObjectName("sideButton")
            button.setProperty("chromeIcon", icon)
            button.clicked.connect(callback)
            layout.addWidget(button)
        layout.addStretch()
        button = QPushButton("Personalizar")
        button.setObjectName("sideButton")
        button.setProperty("chromeIcon", "settings")
        button.clicked.connect(self.customize)
        layout.addWidget(button)
        self.sidebar.setWidget(panel)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.sidebar)
        self.sidebar.setVisible(self.settings.value("appearance/sidebar", True, type=bool))
        self.navigation.addAction(self.gaming_action)
        settings_action = self.navigation.addAction("Personalizar", self.customize)
        settings_action.setToolTip("Personalizar MoonBrowser")
        self._chrome_actions.append((settings_action, "settings"))
        appearance = self.menuBar().addMenu("Apariencia")
        appearance.addAction("Personalizar", self.customize)
        appearance.addAction(self.sidebar.toggleViewAction())
        self.apply_appearance()

    def customize(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Personalizar MoonBrowser")
        dialog.setMinimumWidth(390)
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 24, 24, 24)
        form.setSpacing(14)
        heading = QLabel("Hazlo tuyo")
        heading.setObjectName("dialogHeading")
        form.addRow(heading)
        form.addRow(QLabel("Elige cómo quieres navegar."))
        accent = QComboBox()
        accent.addItems(list(self.ACCENTS))
        accent.setCurrentText(self.accent)
        light = QCheckBox("Tema claro")
        light.setChecked(self.light)
        compact = QCheckBox("Interfaz compacta")
        compact.setChecked(self.compact)
        vertical = QCheckBox("Pestañas verticales")
        vertical.setChecked(self.vertical_tabs)
        sidebar = QCheckBox("Mostrar barra lateral")
        sidebar.setChecked(not self.sidebar.isHidden())
        form.addRow("Color de acento", accent)
        for control in (light, compact, vertical, sidebar):
            form.addRow(control)
        def apply():
            self.accent = accent.currentText()
            self.light = light.isChecked()
            self.compact = compact.isChecked()
            self.vertical_tabs = vertical.isChecked()
            self.sidebar.setVisible(sidebar.isChecked())
            self.apply_appearance()
            if not self.private:
                for key, value in (("accent", self.accent), ("light", self.light),
                    ("compact", self.compact), ("vertical_tabs", self.vertical_tabs),
                    ("sidebar", sidebar.isChecked())):
                    self.settings.setValue("appearance/" + key, value)
                self.settings.sync()
        accent.currentTextChanged.connect(lambda _: apply())
        for control in (light, compact, vertical, sidebar):
            control.toggled.connect(lambda _: apply())
        done = QPushButton("Listo")
        done.clicked.connect(dialog.accept)
        form.addRow(done)
        dialog.exec()

    def apply_appearance(self):
        if not hasattr(self, "accent"):
            return
        accent = self.ACCENTS.get(self.accent, self.ACCENTS["Morado"])
        reduced = self.performance_action.isChecked()
        key = (accent, self.light, self.compact, self.vertical_tabs, reduced)
        if key == self._appearance_key:
            return
        self._appearance_key = key
        bg, surface, field, fg, muted, border = (
            ("#f1f2f7", "#ffffff", "#e9eaf2", "#202036", "#57566d", "#d8d9e4")
            if self.light else ("#10101a", "#191827", "#242238", "#f5f2ff", "#b1a9c8", "#343047"))
        radius = 0 if reduced else 10
        pad = 4 if self.compact or reduced else 7
        glow = "#e9e3fa" if self.light else "#29203f"
        start_bg = bg if reduced else f"qradialgradient(cx:0.5,cy:0.37,radius:0.78,stop:0 {glow},stop:1 {bg})"
        for action, icon in self._chrome_actions:
            action.setIcon(chrome_icon(icon, fg))
        for start in self.findChildren(StartTab):
            start.search_action.setIcon(chrome_icon("search", accent))
        for button in self.findChildren(QPushButton):
            icon = button.property("chromeIcon")
            if icon:
                button.setIcon(chrome_icon(icon, accent if button.objectName() == "startShortcut" else muted))
        self.tabs.setTabPosition(QTabWidget.TabPosition.West if self.vertical_tabs else QTabWidget.TabPosition.North)
        self.setStyleSheet(f"""
            QMainWindow, QDialog, QMenuBar, QStatusBar {{background:{bg};color:{fg};}}
            QToolBar {{background:{surface};border:0;spacing:3px;padding:{pad}px;}}
            QMainWindow::separator {{background:{border};width:1px;height:1px;}}
            QProgressBar#loadProgress {{background:{field};border:0;border-radius:2px;}}
            QProgressBar#loadProgress::chunk {{background:{accent};border-radius:2px;}}
            QMenuBar::item {{padding:5px 10px;}}
            QLineEdit#omnibox {{min-height:23px;padding:5px 12px;border-radius:{radius}px;}}
            QWidget#startTab {{background:{start_bg};}}
            QWidget#startPanel {{background:transparent;}}
            QWidget#startTab QLabel {{background:transparent;}}
            QLabel#startTitle {{font-size:48px;font-weight:700;color:{fg};}}
            QLabel#startEyebrow {{font-size:11px;font-weight:600;color:{accent};}}
            QLabel#startSubtitle {{font-size:13px;color:{muted};}}
            QLineEdit#startSearch {{min-height:34px;padding:10px 16px;border-radius:{radius}px;}}
            QPushButton#startShortcut {{background:{surface};border:1px solid {border};padding:15px 8px;}}
            QPushButton#startShortcut:hover {{border-color:{accent};background:{field};}}
            QLabel#dialogHeading {{font-size:23px;font-weight:700;color:{accent};}}
            QToolButton, QPushButton {{background:transparent;color:{fg};border:1px solid transparent;
                border-radius:{radius}px;padding:{pad}px;}}
            QToolButton:hover, QPushButton:hover, QMenu::item:selected {{background:{field};border-color:{border};}}
            QToolButton:checked {{background:{field};border-color:{accent};}}
            QLineEdit, QComboBox, QListWidget {{background:{field};color:{fg};border:1px solid {border};
                border-radius:{radius}px;padding:{pad}px;selection-background-color:{accent};}}
            QLineEdit:focus {{border:1px solid {accent};}}
            QTabWidget::pane {{border:0;background:{bg};}}
            QTabBar {{background:{bg};border:0;}}
            QToolButton:disabled {{color:{muted};background:transparent;}}
            QTabBar::tab {{background:{surface};color:{muted};padding:{pad}px 12px;
                border:1px solid transparent;border-radius:{radius}px;margin:3px 2px;max-width:200px;}}
            QTabBar::tab:hover {{background:{field};color:{fg};}}
            QTabBar::close-button {{subcontrol-position:right;}}
            QTabBar::tab:selected {{color:{fg};border-bottom:2px solid {accent};background:{field};}}
            QMenu {{background:{surface};color:{fg};border:1px solid {border};padding:5px;}}
            QMenuBar::item:selected {{background:{field};}}
            QLabel, QCheckBox {{color:{fg};}}
            QWidget#sidePanel {{background:{surface};border-right:1px solid {border};}}
            QLabel#brand {{color:{accent};font-size:18px;font-weight:700;padding:8px 0;}}
            QLabel#section {{color:{muted};font-size:10px;padding:10px 0 4px;}}
            QPushButton#sideButton {{text-align:left;padding:10px 8px;}}
            QCheckBox {{spacing:9px;}}
            QComboBox {{min-height:22px;}}
            QStatusBar QLabel {{color:{muted};}}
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
        dialog = QDialog(self)
        dialog.setWindowTitle("Historial" if kind == "history" else "Favoritos")
        dialog.resize(650, 450)
        layout = QVBoxLayout(dialog)
        search = QLineEdit()
        search.setPlaceholderText("Buscar páginas")
        layout.addWidget(search)
        listing = QListWidget()
        layout.addWidget(listing)
        buttons = QHBoxLayout()
        open_button = QPushButton("Abrir en pestaña")
        remove_button = QPushButton("Eliminar")
        buttons.addWidget(open_button)
        buttons.addWidget(remove_button)
        if kind == "history":
            clear_button = QPushButton("Borrar historial")
            buttons.addWidget(clear_button)
        layout.addLayout(buttons)

        def refresh():
            listing.clear()
            needle = search.text().casefold()
            for record in self.read_records(key):
                title = str(record.get("title") or record["url"])
                url = record["url"]
                if needle in (title + " " + url).casefold():
                    item = QListWidgetItem(title + "\\n" + url)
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
            if QMessageBox.question(dialog, "Borrar historial", "¿Eliminar todas las páginas del historial?") == QMessageBox.StandardButton.Yes:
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
        QMessageBox.information(self, "MoonShield",
            f"Solicitudes bloqueadas en esta ventana: {self.shield.blocked_requests}\\n"
            f"Dominios en los filtros: {len(self.shield.domains)}\\n"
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
            QMessageBox.warning(self, "MoonShield", str(exc))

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
            QMessageBox.information(self, "Memoria del sistema",
                f"RAM total: {total / 1024:.0f} MiB\nRAM disponible: {available / 1024:.0f} MiB\n"
                "Estas cifras corresponden al sistema completo, no solo al navegador.")
        except (OSError, ValueError, KeyError):
            QMessageBox.information(self, "Memoria", "Medición no disponible.")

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
        dialog = QDialog(self)
        dialog.setWindowTitle("Descargas")
        dialog.resize(620, 420)
        layout = QVBoxLayout(dialog)
        listing = QListWidget()
        layout.addWidget(listing)
        cancel = QPushButton("Cancelar descarga seleccionada")
        layout.addWidget(cancel)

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

    def request_permission(self, page, origin, feature):
        # Deny by default until a dedicated per-origin permission UI is audited.
        page.setFeaturePermission(origin, feature, QWebEnginePage.PermissionPolicy.PermissionDeniedByUser)
        self.statusBar().showMessage("Permiso web bloqueado (protección experimental)", 5000)

    def update_icon(self, view, icon):
        index = self.tabs.indexOf(view)
        if index >= 0:
            self.tabs.setTabIcon(index, icon)

    def renderer_failed(self, view, code):
        if self.tabs.indexOf(view) >= 0:
            self.statusBar().showMessage(f"Proceso de página cerrado ({code}). Pulsa Ctrl+R para reintentar.", 15000)

    def title_changed(self, view, title):
        index = self.tabs.indexOf(view)
        if index >= 0:
            self.tabs.setTabText(index, title[:32] or "Nueva pestaña")
            self.tabs.setTabToolTip(index, title)
    def close_tab(self, index):
        if not 0 <= index < self.tabs.count(): return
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
                self.address.setText(current.url().toString())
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
    window = Browser()
    window.show()
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())
