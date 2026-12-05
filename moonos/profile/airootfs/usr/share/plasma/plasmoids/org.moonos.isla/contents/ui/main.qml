/*
 * Isla de MoonOS — widget para el centro de la barra de arriba (KDE Plasma 6).
 * Una píldora negra que crece para mostrar la canción que suena, el volumen cuando se cambia
 * y la batería cuando se conecta el cargador. Con un clic se abren los controles de la música.
 * El dibujo está en Isla.qml; el volumen y la batería en Volumen.qml y Bateria.qml.
 */
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root

    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    readonly property string track: player ? (player.track || "") : ""
    readonly property string artist: player ? (player.artist || "") : ""
    readonly property string art: player ? (player.artUrl || "") : ""
    readonly property real lengthUs: player ? (player.length || 0) : 0
    readonly property real positionUs: player ? (player.position || 0) : 0
    readonly property bool playing: !!player && (player.playbackStatus === Mpris.PlaybackStatus.Playing
                                                 || player.playbackStatus === 2)
    function fmt(us) {
        const s = Math.max(0, Math.round(us / 1000000))
        return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0")
    }
    function call(name) { if (player && typeof player[name] === "function") player[name]() }
    Timer { interval: 1000; repeat: true; running: root.playing && root.expanded; onTriggered: root.call("updatePosition") }

    // ---------- avisos (duran 2,2 s) ----------
    property string avisoTipo: ""
    property real avisoNivel: 0
    property string avisoTexto: ""
    function avisar(tipo, nivel, texto) {
        avisoTipo = tipo; avisoNivel = nivel; avisoTexto = texto; finAviso.restart()
    }
    Timer { id: finAviso; interval: 2200; onTriggered: root.avisoTipo = "" }
    Loader {
        source: "Volumen.qml"
        onLoaded: item.cambio.connect(function (nivel, mudo) {
            root.avisar(mudo ? "mudo" : "volumen", nivel, mudo ? i18n("Silencio") : Math.round(nivel * 100) + " %")
        })
    }
    Loader {
        source: "Bateria.qml"
        onLoaded: item.cambio.connect(function (cargando, nivel) {
            root.avisar(cargando ? "cargando" : "bateria", nivel,
                        (cargando ? i18n("Cargando") : i18n("Batería")) + " · " + Math.round(nivel * 100) + " %")
        })
    }

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: compactRepresentation
    toolTipMainText: track !== "" ? track : i18n("Isla de MoonOS")
    toolTipSubText: track !== "" ? artist : i18n("Muestra la música, el volumen y la batería")

    compactRepresentation: Item {
        Layout.minimumWidth: isla.width + 4
        Layout.preferredWidth: isla.width + 4
        Layout.maximumWidth: isla.width + 4
        Layout.fillHeight: true
        Isla {
            id: isla
            anchors.centerIn: parent
            altura: parent.height
            track: root.track; artist: root.artist; art: root.art; playing: root.playing
            avisoTipo: root.avisoTipo; avisoNivel: root.avisoNivel; avisoTexto: root.avisoTexto
            encima: zona.containsMouse
        }
        MouseArea {
            id: zona
            anchors.fill: parent; hoverEnabled: true
            acceptedButtons: Qt.LeftButton | Qt.MiddleButton
            onClicked: (m) => { if (m.button === Qt.MiddleButton) root.call("PlayPause"); else root.expanded = !root.expanded }
        }
    }

    // ---------- al hacer clic: la isla grande con los controles ----------
    fullRepresentation: Item {
        Layout.preferredWidth: Kirigami.Units.gridUnit * 22
        Layout.preferredHeight: Kirigami.Units.gridUnit * 8
        Layout.minimumWidth: Kirigami.Units.gridUnit * 18
        Layout.minimumHeight: Kirigami.Units.gridUnit * 7

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: Kirigami.Units.largeSpacing
            spacing: Kirigami.Units.smallSpacing
            RowLayout {
                spacing: Kirigami.Units.largeSpacing
                Layout.fillWidth: true
                Item {
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 3.6
                    Layout.preferredHeight: Layout.preferredWidth
                    Rectangle {
                        anchors.fill: parent; radius: 12
                        gradient: Gradient {
                            GradientStop { position: 0; color: "#b8a8ff" }
                            GradientStop { position: 1; color: "#5a3fd8" }
                        }
                        Text { anchors.centerIn: parent; text: "♪"; color: "white"; font.pixelSize: parent.height * 0.5; visible: grande.status !== Image.Ready }
                    }
                    Image { id: grande; anchors.fill: parent; source: root.art; fillMode: Image.PreserveAspectCrop; visible: status === Image.Ready }
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2
                    PC3.Label {
                        text: root.track !== "" ? root.track : i18n("Nada sonando")
                        font.bold: true; font.pixelSize: Kirigami.Units.gridUnit * 1.05
                        elide: Text.ElideRight; Layout.fillWidth: true
                    }
                    PC3.Label {
                        text: root.track !== "" ? root.artist : i18n("Abre Música, Spotify o un video y aparecerá aquí")
                        opacity: 0.7; elide: Text.ElideRight; Layout.fillWidth: true; wrapMode: Text.WordWrap
                        maximumLineCount: 2
                    }
                }
            }
            RowLayout {
                visible: root.lengthUs > 0
                spacing: Kirigami.Units.smallSpacing
                PC3.Label { text: root.fmt(root.positionUs); font.family: "monospace"; opacity: 0.8 }
                Rectangle {
                    Layout.fillWidth: true; Layout.preferredHeight: 5; radius: 2.5
                    color: Qt.rgba(1, 1, 1, 0.18)
                    Rectangle {
                        height: parent.height; radius: parent.radius; color: Kirigami.Theme.highlightColor
                        width: root.lengthUs > 0 ? parent.width * Math.min(1, root.positionUs / root.lengthUs) : 0
                    }
                }
                PC3.Label { text: "-" + root.fmt(root.lengthUs - root.positionUs); font.family: "monospace"; opacity: 0.8 }
            }
            RowLayout {
                visible: root.track !== ""
                Layout.alignment: Qt.AlignHCenter
                spacing: Kirigami.Units.gridUnit
                PC3.ToolButton { icon.name: "media-skip-backward"; onClicked: root.call("Previous") }
                PC3.ToolButton {
                    icon.name: root.playing ? "media-playback-pause" : "media-playback-start"
                    icon.width: Kirigami.Units.iconSizes.medium; icon.height: icon.width
                    onClicked: root.call("PlayPause")
                }
                PC3.ToolButton { icon.name: "media-skip-forward"; onClicked: root.call("Next") }
            }
        }
    }
}
