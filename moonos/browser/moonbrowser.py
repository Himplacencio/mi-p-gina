#!/usr/bin/env python3
"""MoonBrowser: experimental native Qt browser for MoonOS."""
import sys
from urllib.parse import quote_plus
from PyQt6.QtCore import QUrl, Qt, QSettings
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWidgets import (QApplication, QMainWindow, QTabWidget, QToolBar,
                             QLineEdit, QLabel, QFileDialog, QMessageBox)
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEngineUrlRequestInterceptor, QWebEnginePage, QWebEngineUrlRequestInfo
from PyQt6.QtWebEngineWidgets import QWebEngineView

HOME = "https://moonoslinux.com/"
# Conservative starter rules, not a complete ad-blocking engine.
BLOCKED = ("doubleclick.net", "googlesyndication.com", "googleadservices.com",
           "adnxs.com", "scorecardresearch.com")

class MoonShield(QWebEngineUrlRequestInterceptor):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.enabled = True
    def interceptRequest(self, info):
        host = info.requestUrl().host().lower().rstrip(".")
        if (self.enabled and info.resourceType() != QWebEngineUrlRequestInfo.ResourceType.ResourceTypeMainFrame
                and any(host == d or host.endswith("." + d) for d in BLOCKED)):
            info.block(True)

class BrowserView(QWebEngineView):
    def __init__(self, browser):
        super().__init__()
        self.browser = browser

    def createWindow(self, window_type):
        return self.browser.new_tab("about:blank")


class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MoonBrowser · Experimental")
        self.resize(1200, 780)
        self.profile = QWebEngineProfile("MoonBrowser", self)
        self.shield = MoonShield(self.profile)
        self.profile.setUrlRequestInterceptor(self.shield)
        self.profile.downloadRequested.connect(self.download)
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.sync)
        self.setCentralWidget(self.tabs)
        bar = QToolBar("Navegación")
        bar.setMovable(False)
        self.addToolBar(bar)
        for label, fn, shortcut in [
            ("←", lambda: self.view().back(), "Alt+Left"),
            ("→", lambda: self.view().forward(), "Alt+Right"),
            ("↻", lambda: self.view().reload(), "Ctrl+R"),
            ("Detener", lambda: self.view().stop(), "Esc"),
            ("Inicio", lambda: self.view().setUrl(QUrl(HOME)), ""),
            ("+", lambda: self.new_tab(), "Ctrl+T"),
        ]:
            action = QAction(label, self)
            action.triggered.connect(fn)
            if shortcut: action.setShortcut(QKeySequence(shortcut))
            bar.addAction(action)
        self.address = QLineEdit()
        self.address.setPlaceholderText("Busca o escribe una dirección")
        self.address.returnPressed.connect(self.navigate)
        bar.addWidget(self.address)
        self.shield_action = QAction("MoonShield", self)
        self.shield_action.setCheckable(True)
        self.shield_action.setChecked(True)
        self.shield_action.toggled.connect(self.toggle_shield)
        bar.addAction(self.shield_action)
        self.settings = QSettings("MoonOS", "MoonBrowser")
        self.performance_action = QAction("Rendimiento", self)
        self.performance_action.setCheckable(True)
        self.performance_action.setToolTip("Reduce efectos visuales de la interfaz")
        self.performance_action.setChecked(self.settings.value("performance/reduced_effects", False, type=bool))
        self.performance_action.toggled.connect(self.set_performance_mode)
        bar.addAction(self.performance_action)
        focus = QAction(self)
        focus.setShortcut(QKeySequence("Ctrl+L"))
        focus.triggered.connect(self.focus_address)
        self.addAction(focus)
        close = QAction(self)
        close.setShortcut(QKeySequence("Ctrl+W"))
        close.triggered.connect(lambda: self.close_tab(self.tabs.currentIndex()))
        self.addAction(close)
        self.status = QLabel("Versión experimental · Filtros básicos")
        self.statusBar().addPermanentWidget(self.status)
        self.new_tab(HOME)
        self.set_performance_mode(self.performance_action.isChecked(), notify=False)

    def set_performance_mode(self, enabled, notify=True):
        # Only affect browser chrome, never web content or Chromium security.
        self.settings.setValue("performance/reduced_effects", enabled)
        self.settings.sync()
        for widget in (self, *self.findChildren(QToolBar), self.tabs.tabBar(), self.address):
            effect = widget.graphicsEffect()
            if effect is not None:
                effect.setEnabled(not enabled)
        self.setStyleSheet("""
            QToolButton, QLineEdit, QTabBar::tab { border-radius: 0px; }
        """ if enabled else "")
        if notify:
            self.statusBar().showMessage(
                "Modo rendimiento activado: interfaz simplificada" if enabled
                else "Modo rendimiento desactivado", 5000)

    def view(self):
        return self.tabs.currentWidget()
    def new_tab(self, url=HOME):
        view = BrowserView(self)
        view.setPage(QWebEnginePage(self.profile, view))
        index = self.tabs.addTab(view, "Nueva pestaña")
        view.loadProgress.connect(lambda progress, v=view: self.statusBar().showMessage(f"Cargando… {progress}%") if v is self.view() else None)
        view.loadFinished.connect(lambda ok, v=view: self.statusBar().showMessage("Página cargada" if ok else "No se pudo completar la carga", 5000) if v is self.view() else None)
        view.iconChanged.connect(lambda icon, v=view: self.update_icon(v, icon))
        view.renderProcessTerminated.connect(lambda _status, code, v=view: self.renderer_failed(v, code))
        view.titleChanged.connect(lambda title, v=view: self.title_changed(v, title))
        view.urlChanged.connect(lambda _url, v=view: self.sync() if v is self.view() else None)
        self.tabs.setCurrentIndex(index)
        view.setUrl(QUrl(url if isinstance(url, str) else HOME))
        return view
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
        if index < 0: return
        if self.tabs.count() == 1:
            self.new_tab()
        view = self.tabs.widget(index)
        self.tabs.removeTab(index)
        view.stop()
        view.deleteLater()
    def sync(self, *_):
        if self.view() and hasattr(self, "address"):
            self.address.setText(self.view().url().toString())
    def focus_address(self):
        self.address.setFocus()
        self.address.selectAll()
    def navigate(self):
        value = self.address.text().strip()
        if not value: return
        if value.startswith(("http://", "https://")):
            url = QUrl(value)
        elif " " not in value and "." in value and ":" not in value:
            url = QUrl("https://" + value)
        else:
            url = QUrl("https://duckduckgo.com/?q=" + quote_plus(value))
        if url.isValid() and url.host():
            self.view().setUrl(url)
        else:
            self.statusBar().showMessage("Dirección inválida", 5000)
    def toggle_shield(self, enabled):
        self.shield.enabled = enabled
        self.status.setText("MoonShield activo · Filtros básicos" if enabled else "MoonShield desactivado")
        self.view().reload()
    def download(self, request):
        path, _ = QFileDialog.getSaveFileName(self, "Guardar descarga", request.downloadFileName())
        if not path:
            request.cancel()
            return
        from pathlib import Path
        target = Path(path)
        request.setDownloadDirectory(str(target.parent))
        request.setDownloadFileName(target.name)
        request.isFinishedChanged.connect(
            lambda: self.statusBar().showMessage(
                f"Descarga finalizada: {target.name}" if request.state() == request.DownloadState.DownloadCompleted
                else f"Descarga no completada: {target.name}", 10000
            ) if request.isFinished() else None
        )
        request.accept()
        self.statusBar().showMessage(f"Descarga iniciada: {target.name}", 5000)

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("MoonBrowser")
    app.setOrganizationName("MoonOS")
    app.setStyleSheet("""
    QMainWindow,QToolBar,QStatusBar,QTabWidget::pane {background:#171329;color:#f4efff;}
    QToolBar {spacing:8px;padding:10px;border:0;}
    QToolButton {color:#eee7ff;padding:8px;border-radius:8px;}
    QToolButton:hover,QToolButton:checked {background:#554080;}
    QLineEdit {background:#24203b;color:#ffffff;border:1px solid #51446e;border-radius:10px;padding:9px;}
    QTabBar::tab {background:#26213e;color:#c6badf;padding:10px 18px;border-top-left-radius:8px;border-top-right-radius:8px;}
    QTabBar::tab:selected {background:#493769;color:white;}
    QLabel {color:#c6badf;}
    """)
    window = Browser()
    window.show()
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())
