/*
 * Centro de control de MoonOS (barra de arriba, al lado de la hora), como en macOS.
 * El ícono son dos interruptores; con un clic abre Centro.qml con Wi-Fi, Bluetooth, modo avión, la música,
 * modo oscuro, bloquear, pantallas, apagar, «No molestar», el brillo y el sonido.
 * Las órdenes van por Ejecutar.qml; el volumen y «No molestar» por sus módulos de Plasma (cada uno en un
 * Loader: si alguno falta, el resto sigue funcionando). El brillo lo lee y lo cambia moonos-brillo.
 */
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root

    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    function call(name) { if (player && typeof player[name] === "function") player[name]() }

    Loader { id: cargaVolumen; source: "Volumen.qml" }
    Loader { id: cargaNoMolestar; source: "NoMolestar.qml" }
    Loader { id: ejecutar; source: "Ejecutar.qml" }
    function correr(orden, alTerminar) { if (ejecutar.item) ejecutar.item.correr(orden, alTerminar) }

    // ---------- estado: se lee al abrir el panel ----------
    property var wifi: undefined
    property string red: ""
    property var bluetooth: undefined
    property bool avion: false
    property bool oscuro: true
    property real brillo: -1
    function leerEstado() {
        // null = el equipo no tiene Wi-Fi o Bluetooth (dice «No disponible»)
        correr("nmcli -t -f TYPE device 2>/dev/null | grep -qx wifi && nmcli radio wifi || echo ninguno", function (s) {
            root.wifi = s.indexOf("enabled") >= 0 ? true : s.indexOf("disabled") >= 0 ? false : null })
        correr("nmcli -t -f ACTIVE,SSID device wifi list --rescan no 2>/dev/null | sed -n 's/^yes://p' | head -1", function (s) {
            root.red = s.trim() })
        correr("timeout 3 bluetoothctl show 2>&1 || true", function (s) {
            root.bluetooth = /Powered: yes/.test(s) ? true : /Powered: no/.test(s) ? false : null })
        // modo avión: todas las radios bloqueadas
        correr("rfkill -n -o SOFT 2>/dev/null", function (s) {
            const l = s.split("\n").filter(x => x.trim() !== "")
            root.avion = l.length > 0 && l.every(x => x.trim() === "blocked") })
        correr("kreadconfig6 --file kdeglobals --group General --key ColorScheme", function (s) {
            const n = s.trim(); root.oscuro = n === "" || n === "MoonOS" || /dark|oscur|night|noche/i.test(n) })
        correr("moonos-brillo", function (s) {
            const p = s.trim().split(" ")
            root.brillo = p.length === 2 && Number(p[1]) > 0 ? Number(p[0]) / Number(p[1]) : -1 })
    }
    onExpandedChanged: if (expanded) leerEstado()

    Timer { id: pausaBrillo; interval: 120; property real valor: -1
            onTriggered: root.correr("moonos-brillo " + valor.toFixed(3)) }

    function hacer(nombre) {
        const abrir = {
            "bloquear": "loginctl lock-session",
            "apagar": "dbus-send --session --dest=org.kde.LogoutPrompt --type=method_call /LogoutPrompt org.kde.LogoutPrompt.promptShutDown",
            "pantallas": "kcmshell6 kcm_kscreen",
            "sonido": "kcmshell6 kcm_pulseaudio",
            "editar": "systemsettings"
        }
        if (nombre === "anterior") call("Previous")
        else if (nombre === "siguiente") call("Next")
        else if (nombre === "pausa") call("PlayPause")
        else if (nombre === "wifi") {
            if (root.wifi === null) return
            const on = root.wifi !== true; root.wifi = on
            correr("nmcli radio wifi " + (on ? "on" : "off"), function () { leerEstado() })
        } else if (nombre === "bluetooth") {
            if (root.bluetooth === null) return
            const on = root.bluetooth !== true; root.bluetooth = on
            correr((on ? "rfkill unblock bluetooth; " : "") + "bluetoothctl power " + (on ? "on" : "off"), function () { leerEstado() })
        } else if (nombre === "avion") {
            const on = !root.avion; root.avion = on
            if (on) { root.wifi = root.wifi === null ? null : false; root.bluetooth = root.bluetooth === null ? null : false }
            correr(on ? "nmcli radio all off; rfkill block all" : "rfkill unblock all; nmcli radio all on",
                   function () { leerEstado() })
        } else if (nombre === "oscuro") {
            const on = !root.oscuro; root.oscuro = on
            // con el Estilo Noche puesto, el oscuro es el gris y negro de ese estilo
            correr(on ? "if [ -f \"${XDG_CONFIG_HOME:-$HOME/.config}/moonos-estilo-noche\" ]; then plasma-apply-colorscheme MoonOSNoche; else plasma-apply-colorscheme MoonOS; fi"
                      : "plasma-apply-colorscheme BreezeLight")
        } else if (nombre === "nomolestar") {
            if (cargaNoMolestar.item) cargaNoMolestar.item.alternar()
        } else if (abrir[nombre]) {
            root.expanded = false
            correr(abrir[nombre])
        }
    }

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: compactRepresentation
    toolTipMainText: i18n("Centro de control")
    toolTipSubText: i18n("Wi-Fi, Bluetooth, música, brillo y sonido")

    // ---------- el ícono de la barra: dos interruptores ----------
    compactRepresentation: MouseArea {
        id: zona
        Layout.minimumWidth: Math.round(height * 1.05)
        Layout.preferredWidth: Math.round(height * 1.05)
        Layout.fillHeight: true
        hoverEnabled: true
        onClicked: root.expanded = !root.expanded
        Rectangle {
            anchors.centerIn: parent
            width: Math.round(parent.height * 0.95); height: Math.round(parent.height * 0.8)
            radius: Math.round(height * 0.3)
            color: root.expanded || zona.containsMouse ? Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g,
                                                                  Kirigami.Theme.textColor.b, 0.15) : "transparent"
        }
        Column {
            anchors.centerIn: parent
            spacing: Math.max(2, Math.round(zona.height * 0.09))
            Repeater {
                model: [true, false]
                Rectangle {
                    required property bool modelData
                    width: Math.round(zona.height * 0.62); height: Math.max(5, Math.round(zona.height * 0.22))
                    radius: height / 2
                    color: "transparent"
                    border.color: Kirigami.Theme.textColor; border.width: Math.max(1, Math.round(zona.height * 0.05))
                    Rectangle {
                        width: parent.height - 2 * parent.border.width - 2; height: width; radius: width / 2
                        anchors.verticalCenter: parent.verticalCenter
                        x: modelData ? parent.border.width + 1 : parent.width - width - parent.border.width - 1
                        color: Kirigami.Theme.textColor
                    }
                }
            }
        }
    }

    fullRepresentation: Item {
        Layout.preferredWidth: panel.implicitWidth
        Layout.preferredHeight: panel.implicitHeight
        Layout.minimumWidth: panel.implicitWidth
        Layout.minimumHeight: panel.implicitHeight
        Centro {
            id: panel
            anchors.fill: parent
            wifi: root.wifi; red: root.red; bluetooth: root.bluetooth; avion: root.avion; oscuro: root.oscuro
            noMolestar: cargaNoMolestar.item ? cargaNoMolestar.item.activo : undefined
            brillo: root.brillo
            volumen: cargaVolumen.item ? cargaVolumen.item.nivel : -1
            mudo: cargaVolumen.item ? cargaVolumen.item.mudo : false
            salida: cargaVolumen.item ? cargaVolumen.item.salida : ""
            track: root.player ? (root.player.track || "") : ""
            artist: root.player ? (root.player.artist || "") : ""
            art: root.player ? (root.player.artUrl || "") : ""
            playing: !!root.player && (root.player.playbackStatus === Mpris.PlaybackStatus.Playing || root.player.playbackStatus === 2)
            onAccion: (nombre) => root.hacer(nombre)
            onVolumenPedido: (nivel) => { if (cargaVolumen.item) cargaVolumen.item.poner(nivel) }
            onBrilloPedido: (nivel) => { root.brillo = nivel; pausaBrillo.valor = nivel; pausaBrillo.restart() }
        }
    }
}
