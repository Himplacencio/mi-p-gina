/* Día gigante (MoonOS): JUEVES, con la fecha y la hora debajo. La letra «MoonOS Dia» es propia (moonos/fondos/hacer-letra.py).
 * Solo se dibuja de nuevo cuando cambia el minuto; las letras entran una por una al iniciar y al cambiar el día. */
import QtQuick
import QtQuick.Layouts
import QtQuick.Effects
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root
    property date ahora: new Date()
    // despierta justo al cambiar el minuto
    Timer {
        interval: 60000 - (Date.now() % 60000) + 40; running: true; repeat: true
        onTriggered: { root.ahora = new Date(); interval = 60000 - (Date.now() % 60000) + 40; }
    }

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    // se carga directo del archivo: sirve aunque la letra se haya instalado con la sesión ya abierta
    FontLoader { id: fuente; source: "file:///usr/share/fonts/moonos/MoonOSDia.ttf" }
    readonly property bool oscuras: Plasmoid.configuration.letrasOscuras
    property color tinta: oscuras ? "#17181b" : "#ffffff"
    Behavior on tinta { ColorAnimation { duration: 700 } }

    fullRepresentation: Item {
        id: caja
        Layout.preferredWidth: Kirigami.Units.gridUnit * 44
        Layout.preferredHeight: Kirigami.Units.gridUnit * 14
        Layout.minimumWidth: Kirigami.Units.gridUnit * 12
        Layout.minimumHeight: Kirigami.Units.gridUnit * 5

        readonly property string dia: Qt.locale().toString(root.ahora, "dddd").replace(/-feira/, "").toUpperCase()
        readonly property string fecha: Qt.locale().toString(root.ahora, "d MMM yyyy").replace(/\./g, "").toUpperCase()
        // el tamaño sale del ancho: siempre cabe entero
        readonly property real letra: Math.min(height * .56, width / Math.max(1, medida.advanceWidth) * 100)
        TextMetrics { id: medida; font.family: fuente.name; font.pixelSize: 100; text: caja.dia }

        Column {
            id: todo
            anchors.centerIn: parent
            spacing: caja.letra * .06
            layer.enabled: true
            layer.effect: MultiEffect {      // sombra suave para que se lea sobre cualquier fondo
                autoPaddingEnabled: true
                shadowEnabled: true; shadowBlur: .9; shadowVerticalOffset: 3
                shadowColor: root.oscuras ? "#ffffff" : "#000000"; shadowOpacity: root.oscuras ? .28 : .42
            }
            Row {
                id: letras
                anchors.horizontalCenter: parent.horizontalCenter
                Repeater {
                    model: caja.dia.length
                    delegate: Text {
                        id: l
                        required property int index
                        text: caja.dia[index] ?? ""
                        color: root.tinta
                        font.family: fuente.name; font.pixelSize: caja.letra
                        renderType: Text.CurveRendering
                        opacity: 0
                        transform: Translate { id: sube; y: caja.letra * .35 }
                        SequentialAnimation {
                            running: true
                            PauseAnimation { duration: 500 + l.index * 70 }
                            ParallelAnimation {
                                NumberAnimation { target: l; property: "opacity"; to: 1; duration: 520; easing.type: Easing.OutCubic }
                                NumberAnimation { target: sube; property: "y"; to: 0; duration: 760; easing.type: Easing.OutExpo }
                            }
                        }
                    }
                }
            }
            Text {
                visible: Plasmoid.configuration.mostrarFecha
                anchors.horizontalCenter: parent.horizontalCenter
                text: caja.fecha
                color: root.tinta; opacity: .92
                font.family: fuente.name; font.pixelSize: Math.max(11, caja.letra * .235); font.letterSpacing: caja.letra * .024
                renderType: Text.CurveRendering
            }
            Text {
                visible: Plasmoid.configuration.mostrarHora
                anchors.horizontalCenter: parent.horizontalCenter
                text: "- " + Qt.formatTime(root.ahora, "hh:mm") + " -"
                color: root.tinta; opacity: .92
                font.family: fuente.name; font.pixelSize: Math.max(11, caja.letra * .235); font.letterSpacing: caja.letra * .024
                renderType: Text.CurveRendering
            }
        }
    }
}
