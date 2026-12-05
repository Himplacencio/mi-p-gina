/*
 * El panel que abre la Isla de MoonOS con un clic (solo QtQuick, para poder probarlo aparte):
 * música, volumen, Wi-Fi, Bluetooth y accesos rápidos. No hace nada por sí mismo: avisa con
 * «accion(nombre)» y «volumenPedido(nivel)», y main.qml ejecuta lo que corresponde.
 */
import QtQuick
import QtQuick.Layouts
import QtQuick.Effects

Rectangle {
    id: panel
    property string track: ""
    property string artist: ""
    property string art: ""
    property bool playing: false
    property real progreso: 0            // 0..1
    property string tiempo: ""
    property string falta: ""
    property real volumen: -1            // -1: no se sabe (no se muestra la barra)
    property bool mudo: false
    property var wifi: undefined         // true / false / undefined (no se sabe)
    property var bluetooth: undefined
    property bool conFondo: true         // dentro de Plasma el fondo lo pone la ventana emergente
    signal accion(string nombre)
    signal volumenPedido(real nivel)

    implicitWidth: 380; implicitHeight: col.implicitHeight + 32
    radius: 28
    color: conFondo ? "#f2000000" : "transparent"
    border.width: conFondo ? 1 : 0; border.color: "#1fffffff"
    readonly property color tarjeta: "#1affffff"

    component Tarjeta: Rectangle { radius: 18; color: panel.tarjeta }
    component BotonRedondo: Item {
        id: br
        property string icono; property string etiqueta; property real lado: 46
        width: lado + 14; height: lado + 26
        Rectangle {
            id: circ; width: br.lado; height: br.lado; radius: width / 2; anchors.horizontalCenter: parent.horizontalCenter
            color: ma.pressed ? "#55ffffff" : ma.containsMouse ? "#38ffffff" : panel.tarjeta
            Behavior on color { ColorAnimation { duration: 120 } }
            Icono { anchors.centerIn: parent; width: br.lado * 0.46; height: width; nombre: br.icono }
        }
        Text { anchors { top: circ.bottom; topMargin: 6; horizontalCenter: parent.horizontalCenter }
               text: br.etiqueta; color: "#d9ffffff"; font.pixelSize: 11 }
        MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: panel.accion(br.icono) }
    }
    component Interruptor: Rectangle {
        id: sw
        property string icono; property string etiqueta; property var encendido: undefined
        Layout.fillWidth: true; height: 62; radius: 18
        color: sw.encendido === true ? "#a996ff" : ma2.containsMouse ? "#2affffff" : panel.tarjeta
        Behavior on color { ColorAnimation { duration: 160 } }
        Rectangle {
            id: bola; width: 36; height: 36; radius: 18; anchors { left: parent.left; leftMargin: 12; verticalCenter: parent.verticalCenter }
            color: sw.encendido === true ? "#ffffff" : "#26ffffff"
            Icono { anchors.centerIn: parent; width: 20; height: 20; nombre: sw.icono; color: sw.encendido === true ? "#3b2a99" : "white" }
        }
        Column {
            anchors { left: bola.right; leftMargin: 10; verticalCenter: parent.verticalCenter }
            Text { text: sw.etiqueta; color: sw.encendido === true ? "#1b1240" : "white"; font.pixelSize: 14; font.weight: Font.DemiBold }
            Text { text: sw.encendido === undefined ? "…" : sw.encendido === null ? "No disponible" : sw.encendido ? "Encendido" : "Apagado"
                   color: sw.encendido === true ? "#3b2a99" : "#b3ffffff"; font.pixelSize: 12 }
        }
        MouseArea { id: ma2; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: panel.accion(sw.icono) }
    }

    ColumnLayout {
        id: col
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 16 }
        spacing: 12

        // ---------- música ----------
        Tarjeta {
            Layout.fillWidth: true; implicitHeight: musica.implicitHeight + 24
            ColumnLayout {
                id: musica
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: 12 }
                spacing: 10
                RowLayout {
                    spacing: 12
                    Item {
                        Layout.preferredWidth: 56; Layout.preferredHeight: 56
                        Rectangle {
                            anchors.fill: parent; radius: 12
                            gradient: Gradient { GradientStop { position: 0; color: "#b8a8ff" } GradientStop { position: 1; color: "#5a3fd8" } }
                            Icono { anchors.centerIn: parent; width: 26; height: 26; nombre: "musica"; visible: img.status !== Image.Ready }
                        }
                        Image { id: img; anchors.fill: parent; source: panel.art; fillMode: Image.PreserveAspectCrop; visible: false; sourceSize: Qt.size(128, 128) }
                        MultiEffect { anchors.fill: img; source: img; visible: img.status === Image.Ready; maskEnabled: true; maskSource: masc }
                        Item { id: masc; anchors.fill: img; layer.enabled: true; visible: false; Rectangle { anchors.fill: parent; radius: 12 } }
                    }
                    ColumnLayout {
                        Layout.fillWidth: true; spacing: 2
                        Text { Layout.fillWidth: true; elide: Text.ElideRight; color: "white"; font.pixelSize: 15; font.weight: Font.DemiBold
                               text: panel.track !== "" ? panel.track : "Nada sonando" }
                        Text { Layout.fillWidth: true; elide: Text.ElideRight; color: "#b3ffffff"; font.pixelSize: 13
                               text: panel.track !== "" ? panel.artist : "Abre Música o Spotify" }
                    }
                    Row {
                        spacing: 4; visible: panel.track !== ""
                        Repeater {
                            model: [["anterior", 18], [panel.playing ? "pausa" : "play", 22], ["siguiente", 18]]
                            Item {
                                width: 34; height: 34
                                Rectangle { anchors.fill: parent; radius: 17; color: mb.containsMouse ? "#2affffff" : "transparent" }
                                Icono { anchors.centerIn: parent; width: modelData[1]; height: width; nombre: modelData[0] }
                                MouseArea { id: mb; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                                            onClicked: panel.accion(modelData[0] === "play" ? "pausa" : modelData[0]) }
                            }
                        }
                    }
                }
                RowLayout {
                    visible: panel.track !== "" && panel.tiempo !== ""
                    spacing: 8
                    Text { text: panel.tiempo; color: "#b3ffffff"; font.pixelSize: 11; font.family: "monospace" }
                    Rectangle {
                        Layout.fillWidth: true; height: 4; radius: 2; color: "#26ffffff"
                        Rectangle { height: parent.height; radius: 2; color: "white"; width: parent.width * Math.max(0, Math.min(1, panel.progreso)) }
                    }
                    Text { text: panel.falta; color: "#b3ffffff"; font.pixelSize: 11; font.family: "monospace" }
                }
            }
        }

        // ---------- volumen ----------
        Tarjeta {
            Layout.fillWidth: true; implicitHeight: 50; visible: panel.volumen >= 0
            Item {
                id: icVol; width: 34; height: 34; anchors { left: parent.left; leftMargin: 10; verticalCenter: parent.verticalCenter }
                Icono { anchors.centerIn: parent; width: 20; height: 20; nombre: panel.mudo ? "mudo" : "volumen" }
                MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: panel.accion("mudo") }
            }
            Item {
                id: pista
                anchors { left: icVol.right; leftMargin: 8; right: pct.left; rightMargin: 12; verticalCenter: parent.verticalCenter }
                height: 22
                Rectangle { anchors.verticalCenter: parent.verticalCenter; width: parent.width; height: 8; radius: 4; color: "#26ffffff" }
                Rectangle { anchors.verticalCenter: parent.verticalCenter; height: 8; radius: 4; color: panel.mudo ? "#66ffffff" : "white"
                            width: Math.max(8, parent.width * Math.min(1, panel.volumen)) }
                MouseArea {
                    anchors.fill: parent; cursorShape: Qt.PointingHandCursor
                    function pedir(x) { panel.volumenPedido(Math.max(0, Math.min(1, x / width))) }
                    onPressed: (m) => pedir(m.x); onPositionChanged: (m) => { if (pressed) pedir(m.x) }
                    onWheel: (w) => panel.volumenPedido(Math.max(0, Math.min(1, panel.volumen + (w.angleDelta.y > 0 ? 0.05 : -0.05))))
                }
            }
            Text { id: pct; anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter }
                   text: Math.round(panel.volumen * 100) + " %"; color: "#d9ffffff"; font.pixelSize: 12; font.family: "monospace" }
        }

        // ---------- Wi-Fi y Bluetooth ----------
        RowLayout {
            Layout.fillWidth: true; spacing: 12
            Interruptor { icono: "wifi"; etiqueta: "Wi-Fi"; encendido: panel.wifi }
            Interruptor { icono: "bluetooth"; etiqueta: "Bluetooth"; encendido: panel.bluetooth }
        }

        // ---------- accesos rápidos ----------
        Tarjeta {
            Layout.fillWidth: true; implicitHeight: accesos.implicitHeight + 20
            Row {
                id: accesos
                anchors.centerIn: parent
                spacing: 0
                BotonRedondo { icono: "captura"; etiqueta: "Captura" }
                BotonRedondo { icono: "musica"; etiqueta: "Música" }
                BotonRedondo { icono: "clima"; etiqueta: "Clima" }
                BotonRedondo { icono: "ajustes"; etiqueta: "Ajustes" }
                BotonRedondo { icono: "bloquear"; etiqueta: "Bloquear" }
                BotonRedondo { icono: "apagar"; etiqueta: "Apagar" }
            }
        }
    }
}
