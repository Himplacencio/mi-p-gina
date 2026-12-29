// Cómo quedan las pantallas con cada opción, con sus proporciones de verdad. La principal lleva una luna.
import QtQuick

Item {
    id: d
    property string que: ""
    property var principal
    property var otra
    readonly property bool dos: que === "izquierda" || que === "derecha" || que === "todas"
    readonly property real pw: principal.ancho || 1920
    readonly property real ph: principal.alto || 1080
    readonly property real ow: otra.ancho || 1920
    readonly property real oh: otra.alto || 1080
    readonly property real hueco: 5
    // las dos caben siempre, una al lado de la otra, a la misma escala
    readonly property real k: Math.min((width - hueco) / (pw + ow), (height - 8) / Math.max(ph, oh))
    readonly property real largo: (pw + ow) * k + hueco

    component Monitor: Rectangle {
        property bool luna: false
        property bool prendida: true
        property bool copia: false
        radius: 5
        color: !prendida ? "transparent" : luna || copia ? "#5b86ff" : "#aebfe8"
        opacity: prendida ? 1 : .38
        border { width: 1.5; color: prendida ? "#59ffffff" : "#b9bcc4" }
        Image {
            visible: parent.luna && parent.prendida
            anchors.centerIn: parent
            width: Math.min(parent.width, parent.height) * .5; height: width
            sourceSize: Qt.size(64, 64); source: Qt.resolvedUrl("luna.svg")
        }
    }
    Monitor {
        luna: true
        prendida: d.que !== "otra"
        width: d.pw * d.k; height: d.ph * d.k
        x: (d.width - d.largo) / 2 + (d.que === "izquierda" ? d.ow * d.k + d.hueco : 0)
        anchors.verticalCenter: parent.verticalCenter
    }
    Monitor {
        luna: d.que === "duplicar"
        copia: luna
        prendida: d.que !== "principal"
        width: d.ow * d.k; height: d.oh * d.k
        x: (d.width - d.largo) / 2 + (d.que === "izquierda" ? 0 : d.pw * d.k + d.hueco)
        anchors.verticalCenter: parent.verticalCenter
    }
}
