import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as Controls
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root
    property bool hoverEnabled: false
    property bool compactHovered: false
    property bool panelHovered: false
    property date now: new Date()
    property bool pinned: false

    function scheduleClose() {
        if (!pinned && !compactHovered && !panelHovered)
            closeTimer.restart()
    }

    Timer {
        id: closeTimer
        interval: 350
        onTriggered: if (!root.pinned && !root.compactHovered && !root.panelHovered) root.expanded = false
    }
    Timer {
        interval: 60000
        running: root.expanded
        repeat: true
        onTriggered: root.now = new Date()
    }
    onExpandedChanged: if (expanded) now = new Date()

    compactRepresentation: Rectangle {
        implicitWidth: Kirigami.Units.gridUnit * 5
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
                if (hovered && root.hoverEnabled) {
                    closeTimer.stop()
                    root.expanded = true
                } else if (!hovered && root.hoverEnabled) root.scheduleClose()
            }
        }
        TapHandler {
            onTapped: {
                root.expanded = !root.expanded
                root.pinned = root.expanded
            }
        }
    }

    fullRepresentation: Item {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 16
        Layout.minimumHeight: Kirigami.Units.gridUnit * 10
        Layout.preferredWidth: Kirigami.Units.gridUnit * 18
        Layout.preferredHeight: Kirigami.Units.gridUnit * 11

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
                Controls.Label { text: "Orbit · prototipo" }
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
