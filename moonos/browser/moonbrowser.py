#!/usr/bin/env python3
"""MoonBrowser: experimental native Qt browser for MoonOS."""
import sys
import json
from datetime import datetime, timezone
from urllib.parse import quote_plus
from PyQt6.QtCore import QUrl, Qt, QSettings, QTimer
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWidgets import (QApplication, QMainWindow, QTabWidget, QToolBar,
                             QLineEdit, QLabel, QFileDialog, QMessageBox, QDialog, QVBoxLayout,
                             QListWidget, QListWidgetItem, QPushButton, QHBoxLayout)
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEngineUrlRequestInterceptor, QWebEnginePage, QWebEngineUrlRequestInfo, QWebEngineDownloadRequest, QWebEngineSettings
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
    def __init__(self, private=False):
        super().__init__()
        self.private = private
        self.private_windows = []
        self.downloads = []
        self.setWindowTitle("MoonBrowser · Privado" if private else "MoonBrowser · Experimental")
        self.resize(1200, 780)
        self.profile = QWebEngineProfile(self) if private else QWebEngineProfile("MoonBrowser", self)
        self.shield = MoonShield(self.profile)
        self.profile.setUrlRequestInterceptor(self.shield)
        self.profile.downloadRequested.connect(self.download)
        self.profile.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, False)
        self.profile.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, False)
        self.profile.settings().setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanAccessClipboard, False)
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
        for label, callback, shortcut in (
            ("Historial", lambda: self.show_library("history"), "Ctrl+H"),
            ("Favoritos", lambda: self.show_library("bookmarks"), "Ctrl+Shift+O"),
            ("Guardar favorito", self.add_bookmark, "Ctrl+D"),
        ):
            action = QAction(label, self)
            action.triggered.connect(callback)
            action.setShortcut(QKeySequence(shortcut))
            bar.addAction(action)
        self.restore_action = QAction("Restaurar sesión al iniciar", self)
        self.restore_action.setCheckable(True)
        self.restore_action.setChecked(self.settings.value("session/restore", False, type=bool))
        self.restore_action.toggled.connect(self.set_restore_session)
        self.menuBar().addMenu("Sesión").addAction(self.restore_action)
        self.restore_action.setEnabled(not private)
        menu = self.menuBar().addMenu("Herramientas")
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
        self.find_input.textChanged.connect(lambda text: self.view().findText(text) if self.view() else None)
        self.find_input.returnPressed.connect(lambda: self.view().findText(self.find_input.text()) if self.view() else None)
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
        self.status = QLabel("Versión experimental · Filtros básicos")
        self.statusBar().addPermanentWidget(self.status)
        saved = self.read_records("session/tabs") if not private and self.restore_action.isChecked() else []
        for entry in saved[:30]:
            if self.safe_url(entry.get("url", "")):
                self.new_tab(entry["url"])
        if not self.tabs.count():
            self.new_tab("about:blank" if private else HOME)
        else:
            selected = self.settings.value("session/selected", 0, type=int)
            self.tabs.setCurrentIndex(max(0, min(selected, self.tabs.count() - 1)))
        self.set_performance_mode(self.performance_action.isChecked(), notify=False)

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
        self.write_records("library/history", records[:1000])

    def add_bookmark(self):
        if self.private:
            self.statusBar().showMessage("Favoritos no disponibles en ventana privada", 4000)
            return
        view = self.view()
        if view is None or not self.safe_url(view.url().toString()):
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
        self.setStyleSheet("""
            QToolButton, QLineEdit, QTabBar::tab { border-radius: 0px; }
        """ if enabled else "")
        if notify:
            self.statusBar().showMessage(
                "Modo rendimiento activado: interfaz simplificada" if enabled
                else "Modo rendimiento desactivado", 5000)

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
    def new_tab(self, url=HOME):
        view = BrowserView(self)
        view.setPage(QWebEnginePage(self.profile, view))
        page = view.page()
        page.featurePermissionRequested.connect(
            lambda origin, feature, p=page: self.request_permission(p, origin, feature))
        index = self.tabs.addTab(view, "Nueva pestaña")
        view.loadProgress.connect(lambda progress, v=view: self.statusBar().showMessage(f"Cargando… {progress}%") if v is self.view() else None)
        view.loadFinished.connect(lambda ok, v=view: self.statusBar().showMessage("Página cargada" if ok else "No se pudo completar la carga", 5000) if v is self.view() else None)
        view.loadFinished.connect(lambda ok, v=view: self.record_visit(v, ok))
        view.iconChanged.connect(lambda icon, v=view: self.update_icon(v, icon))
        view.renderProcessTerminated.connect(lambda _status, code, v=view: self.renderer_failed(v, code))
        view.titleChanged.connect(lambda title, v=view: self.title_changed(v, title))
        view.urlChanged.connect(lambda _url, v=view: self.sync() if v is self.view() else None)
        self.tabs.setCurrentIndex(index)
        view.setUrl(QUrl(url if isinstance(url, str) else HOME))
        return view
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
        if index < 0: return
        if self.tabs.count() == 1:
            self.new_tab("about:blank" if self.private else HOME)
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
