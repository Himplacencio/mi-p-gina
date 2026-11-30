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


class Browser(QMainWindow):
    def __init__(self, private=False):
        super().__init__()
        self.private = private
        self.private_windows = []
        self.downloads = []
        self.inactive_since = {}
        self.last_active = None
        self.setWindowTitle("MoonBrowser · Privado" if private else "MoonBrowser · Experimental")
        self.resize(1200, 780)
        self.profile = QWebEngineProfile(self) if private else QWebEngineProfile("MoonBrowser", self)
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
            bar.addAction(action)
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
        self.gaming_action.setToolTip("Suspende pestañas de fondo cuando Chromium considera seguro hacerlo")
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
        if view is None or not self.safe_url(view.url().toString()):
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
            if self.last_active is not None and self.tabs.indexOf(self.last_active) >= 0:
                self.inactive_since[self.last_active] = now
            self.last_active = active
        # Never discard tabs; only freeze when Qt recommends it.
        for i in range(self.tabs.count()):
            view = self.tabs.widget(i)
            page = view.page()
            if view is active or not self.gaming_action.isChecked() or page.recentlyAudible():
                if page.lifecycleState() != state.Active:
                    page.setLifecycleState(state.Active)
                continue
            if any(record.get("status") not in ("Completada", "Cancelada", "Interrumpida") for record in self.downloads):
                continue
            since = self.inactive_since.setdefault(view, now)
            if now - since >= 60 and page.recommendedState() in (state.Frozen, state.Discarded):
                if page.lifecycleState() == state.Active:
                    page.setLifecycleState(state.Frozen)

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
    def new_tab(self, url=HOME):
        view = BrowserView(self)
        view.setPage(SecurePage(self.profile, view))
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
        self.inactive_since.pop(view, None)
        if self.last_active is view:
            self.last_active = None
        view.stop()
        view.deleteLater()
    def sync(self, *_):
        if self.view() and hasattr(self, "address"):
            self.address.setText(self.view().url().toString())
            if hasattr(self, "shield_exception_action"):
                self.shield_exception_action.blockSignals(True)
                self.shield_exception_action.setChecked(domain_match(self.view().url().host(), self.shield.exceptions))
                self.shield_exception_action.blockSignals(False)
            self.update_lifecycle()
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
        if self.safe_url(url.toString()):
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
    # Local history and settings should not be readable by other local users.
    os.umask(0o077)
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
