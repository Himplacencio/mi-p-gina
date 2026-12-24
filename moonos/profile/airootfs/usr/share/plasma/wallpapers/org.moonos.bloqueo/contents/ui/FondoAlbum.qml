/* La carátula muy desenfocada de fondo a fondo. Al cambiar de canción se funde con la nueva. */
import QtQuick
import QtQuick.Effects

Item {
    id: f
    property string arte
    onArteChanged: cambiar()
    Component.onCompleted: cambiar()
    property bool alterna: false
    function cambiar() { if (alterna) a.arte = arte; else b.arte = arte; alterna = !alterna; }
    component Capa: Item {
        id: c
        property string arte
        anchors.fill: parent
        opacity: 0
        Behavior on opacity { NumberAnimation { duration: 900; easing.type: Easing.InOutQuad } }
        layer.enabled: opacity > 0      // el desenfoque se calcula una vez y queda guardado
        Image { id: i; anchors.fill: parent; source: c.arte; sourceSize: Qt.size(96, 96); fillMode: Image.PreserveAspectCrop; asynchronous: true; visible: false; readonly property bool lista: status === Image.Ready }
        MultiEffect { anchors.fill: parent; source: i; visible: i.lista; blurEnabled: true; blur: 1; blurMax: 64; blurMultiplier: 2; saturation: .25; autoPaddingEnabled: false }
        Rectangle { anchors.fill: parent; color: "#000000"; opacity: .42 }
    }
    Capa { id: a; opacity: !f.alterna ? 1 : 0 }
    Capa { id: b; opacity: f.alterna ? 1 : 0 }
}
