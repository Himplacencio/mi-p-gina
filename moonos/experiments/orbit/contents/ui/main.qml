import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as Controls
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as Plasma5Support
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root
    property bool hoverEnabled: true
    property bool compactHovered: false
    property bool panelHovered: false
    property date now: new Date()
    property bool pinned: false
    property bool gaming: false
    property bool gameStatusKnown: false
    readonly property bool paused: gaming || !gameStatusKnown
    Plasmoid.status: paused ? PlasmaCore.Types.HiddenStatus : PlasmaCore.Types.ActiveStatus
    Layout.minimumWidth: paused ? 0 : Kirigami.Units.gridUnit * 5
    Layout.preferredWidth: Layout.minimumWidth

    // Only this lightweight query continues during play. No game process scanning.
    Plasma5Support.DataSource {
        engine: "executable"
        connectedSources: ["/usr/bin/gamemoded -s"]
        interval: 5000
        onNewData: function(sourceName, data) {
            const status = String(data["stdout"] || "").trim().toLowerCase()
            if (Number(data["exit code"]) === 0 && /(?:^|\n)gamemode is (active|inactive)$/.test(status)) {
                root.gaming = /(?:^|\n)gamemode is active$/.test(status)
                root.gameStatusKnown = true
            } else {
                root.gameStatusKnown = false
            }
        }
    }
    onPausedChanged: {
        if (paused) {
            closeTimer.stop()
            pinned = false
            expanded = false
        }
    }

    Plasma5Support.DataSource {
        id: launcher
        engine: "executable"
        onNewData: function(source, data) { disconnectSource(source) }
    }

    function launchFixed(command) {
        if (paused) return
        if (["/usr/local/bin/moonos-luna --escribir", "/usr/local/bin/moonos-turbo", "/usr/bin/systemsettings"].indexOf(command) === -1) return
        launcher.connectSource(command)
        pinned = false
        expanded = false
    }

    function scheduleClose() {
        if (!paused && !pinned && !compactHovered && !panelHovered)
            closeTimer.restart()
    }

    Timer {
        id: closeTimer
        interval: 350
        onTriggered: if (!root.pinned && !root.compactHovered && !root.panelHovered) root.expanded = false
    }
    Timer {
        interval: 60000
        running: root.expanded && !root.paused
        repeat: true
        onTriggered: root.now = new Date()
    }
    onExpandedChanged: {
        if (expanded && paused) expanded = false
        else if (expanded) now = new Date()
    }

    compactRepresentation: Rectangle {
        visible: !root.paused
        enabled: !root.paused
        implicitWidth: root.paused ? 0 : Kirigami.Units.gridUnit * 5
        implicitHeight: Kirigami.Units.gridUnit * 2
        radius: height / 2
        color: Kirigami.Theme.backgroundColor
        border.color: Kirigami.Theme.highlightColor
        Controls.Label {
            anchors.centerIn: parent
            text: "Orbit"
        }
        HoverHandler {
            onHoveredChanged: {
                root.compactHovered = hovered
                if (hovered && root.hoverEnabled && !root.paused) {
                    closeTimer.stop()
                    root.expanded = true
                } else if (!hovered && root.hoverEnabled) root.scheduleClose()
            }
        }
        TapHandler {
            onTapped: {
                if (root.paused) return
                root.expanded = !root.expanded
                root.pinned = root.expanded
            }
        }
    }

    fullRepresentation: Item {
        visible: !root.paused
        enabled: !root.paused
        Layout.minimumWidth: Kirigami.Units.gridUnit * 16
        Layout.minimumHeight: Kirigami.Units.gridUnit * 22
        Layout.preferredWidth: Kirigami.Units.gridUnit * 18
        Layout.preferredHeight: Kirigami.Units.gridUnit * 25

        HoverHandler {
            onHoveredChanged: {
                root.panelHovered = hovered
                if (hovered) closeTimer.stop()
                else if (root.hoverEnabled) root.scheduleClose()
            }
        }
        Rectangle {
            anchors.fill: parent
            radius: 18
            color: Kirigami.Theme.backgroundColor
            border.color: Kirigami.Theme.highlightColor
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: Kirigami.Units.largeSpacing
                Controls.Label {
                    text: Qt.formatTime(root.now, "hh:mm")
                    font.pixelSize: 32
                }
                Controls.Label { text: Qt.formatDate(root.now, "dddd d MMMM") }
                Loader {
                    Layout.fillWidth: true
                    active: root.expanded && !root.paused
                    sourceComponent: ColumnLayout {
                        Mpris.Mpris2Model { id: media }
                        readonly property var player: media.currentPlayer
                        Controls.Label {
                            Layout.fillWidth: true
                            text: player && player.track ? player.track : "Sin reproducción"
                            elide: Text.ElideRight
                            font.bold: true
                        }
                        Controls.Label {
                            Layout.fillWidth: true
                            text: player && player.artist ? player.artist : ""
                            elide: Text.ElideRight
                        }
                        RowLayout {
                            Controls.Button {
                                text: "Anterior"
                                enabled: !!player
                                onClicked: if (player && typeof player.Previous === "function") player.Previous()
                            }
                            Controls.Button {
                                text: player && player.playbackStatus === Mpris.PlaybackStatus.Playing ? "Pausar" : "Reproducir"
                                enabled: !!player
                                onClicked: if (player && typeof player.PlayPause === "function") player.PlayPause()
                            }
                            Controls.Button {
                                text: "Siguiente"
                                enabled: !!player
                                onClicked: if (player && typeof player.Next === "function") player.Next()
                            }
                        }
                    }
                }
                Loader {
                    Layout.fillWidth: true
                    active: root.expanded && !root.paused
                    sourceComponent: ColumnLayout {
                        id: memoryPanel
                        property string ram: "RAM: no disponible"
                        Plasma5Support.DataSource {
                            engine: "executable"
                            connectedSources: ["/usr/bin/cat /proc/meminfo"]
                            interval: 10000
                            onNewData: function(source, data) {
                                const output = String(data["stdout"] || "")
                                const total = output.match(/^MemTotal:\s+(\d+)/m)
                                const available = output.match(/^MemAvailable:\s+(\d+)/m)
                                if (total && available && Number(total[1]) >= Number(available[1]))
                                    memoryPanel.ram = "RAM: " + ((Number(total[1]) - Number(available[1])) / 1048576).toFixed(2) + " GiB"
                                else memoryPanel.ram = "RAM: no disponible"
                            }
                        }
                        Controls.Label { text: memoryPanel.ram }
                    }
                }
                RowLayout {
                    Controls.Button {
                        text: "Luna"
                        onClicked: root.launchFixed("/usr/local/bin/moonos-luna --escribir")
                    }
                    Controls.Button {
                        text: "Rendimiento"
                        onClicked: root.launchFixed("/usr/local/bin/moonos-turbo")
                    }
                    Controls.Button {
                        text: "Ajustes"
                        onClicked: root.launchFixed("/usr/bin/systemsettings")
                    }
                }
                Controls.Label { text: "Orbit · pausa automática al jugar" }
                Controls.CheckBox {
                    text: "Abrir al pasar el cursor"
                    checked: root.hoverEnabled
                    onToggled: root.hoverEnabled = checked
                }
                Controls.CheckBox {
                    text: "Mantener abierto"
                    checked: root.pinned
                    onToggled: root.pinned = checked
                }
                Controls.Button {
                    text: "Cerrar"
                    onClicked: { root.pinned = false; root.expanded = false }
                }
            }
        }
    }
}
