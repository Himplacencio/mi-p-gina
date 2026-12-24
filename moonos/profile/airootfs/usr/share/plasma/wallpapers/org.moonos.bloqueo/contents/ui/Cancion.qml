/* La carátula con el nombre de la canción y, si hay, la letra al lado avanzando sola. */
import QtQuick
import QtQuick.Effects

Item {
    id: c
    property var musica
    property real u: 1
    property real paso: 1
    readonly property bool hayLetra: !!musica && musica.letra.length > 0
    readonly property real lado: 400 * u

    Item {
        id: izquierda
        width: c.lado; height: tapa.height + textos.height + 26 * c.u
        y: c.height * .56 - height / 2 + (1 - c.paso) * 60
        x: (c.width - width) / 2 - (c.hayLetra ? c.width * .185 : 0)
        Behavior on x { enabled: c.paso === 1; NumberAnimation { duration: 800; easing.type: Easing.InOutCubic } }
        Item {
            id: tapa
            width: c.lado; height: width; scale: .82 + .18 * c.paso
            RectangularShadow { anchors.fill: parent; radius: 28 * c.u; blur: 60 * c.u; offset.y: 18 * c.u; color: "#8c000000" }
            Rectangle { id: base; anchors.fill: parent; radius: 28 * c.u; gradient: Gradient { GradientStop { position: 0; color: "#b8a8ff" } GradientStop { position: 1; color: "#5a3fd8" } } visible: img.status !== Image.Ready }
            Image { id: img; anchors.fill: parent; source: c.musica ? c.musica.arte : ""; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(800, 800); asynchronous: true; visible: false }
            Item { id: forma; anchors.fill: parent; visible: false; layer.enabled: true; Rectangle { anchors.fill: parent; radius: 28 * c.u; antialiasing: true } }
            MultiEffect {
                anchors.fill: parent; source: img; visible: img.status === Image.Ready
                maskEnabled: true; maskSource: forma; maskThresholdMin: .5; maskSpreadAtMin: 1
            }
        }
        Column {
            id: textos
            anchors { top: tapa.bottom; topMargin: 26 * c.u }
            width: parent.width; spacing: 4 * c.u
            Text { width: parent.width; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; text: c.musica ? c.musica.cancion : ""; color: "white"; font.pixelSize: 28 * c.u; font.weight: Font.Bold }
            Text { width: parent.width; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; text: c.musica ? c.musica.artista : ""; color: "#c8ffffff"; font.pixelSize: 20 * c.u }
        }
    }
    ListView {
        id: lista
        x: c.width * .5 + 20 * c.u; width: c.width * .40
        y: c.height * .56 - height / 2; height: 470 * c.u
        opacity: c.hayLetra ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 700 } }
        visible: opacity > 0; interactive: false; clip: true; spacing: 18 * c.u
        model: c.hayLetra ? c.musica.letra : []
        currentIndex: c.musica ? Math.max(0, c.musica.linea) : 0
        highlightRangeMode: ListView.StrictlyEnforceRange; preferredHighlightBegin: height * .34; preferredHighlightEnd: height * .34
        highlightMoveDuration: 620; highlightResizeDuration: 0
        header: Item { height: lista.height * .34 }
        footer: Item { height: lista.height * .7 }
        delegate: Text {
            required property var modelData
            required property int index
            readonly property int lejos: Math.abs(index - lista.currentIndex)
            readonly property bool aqui: !!c.musica && index === c.musica.linea
            width: lista.width; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight
            text: modelData[1] || "♪"; color: "white"; font.pixelSize: 36 * c.u; font.weight: Font.Bold
            transformOrigin: Item.Left
            opacity: aqui ? 1 : lejos > 3 ? 0 : .42 - .09 * lejos
            scale: aqui ? 1 : .86
            Behavior on opacity { NumberAnimation { duration: 380 } }
            Behavior on scale { NumberAnimation { duration: 460; easing.type: Easing.OutBack } }
        }
    }
}
