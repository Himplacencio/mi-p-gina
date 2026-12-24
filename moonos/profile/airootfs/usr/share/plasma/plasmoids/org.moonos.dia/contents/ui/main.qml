/* Día gigante (MoonOS): JUEVES, con la fecha y la hora debajo. La letra «MoonOS Dia» es propia (moonos/fondos/hacer-letra.py).
 * Solo se dibuja de nuevo cuando cambia el minuto; las letras entran una por una al iniciar y al cambiar el día. */
import QtQuick
import QtQuick.Window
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
    // el día y lo de abajo (fecha y hora) eligen su color por separado: pueden caer sobre partes distintas del fondo
    readonly property bool oscuras: Plasmoid.configuration.letrasOscuras
    readonly property bool abajoOscuras: Plasmoid.configuration.abajoOscuras
    property color tinta: oscuras ? "#17181b" : "#ffffff"
    property color tintaAbajo: abajoOscuras ? "#17181b" : "#ffffff"
    Behavior on tinta { ColorAnimation { duration: 700 } }
    Behavior on tintaAbajo { ColorAnimation { duration: 700 } }

    // sombra suave del color contrario; «mezcla» (0 a 1) la refuerza donde el fondo tiene partes claras y oscuras
    component Sombra: MultiEffect {
        property bool oscuro: false
        property real mezcla: 0
        readonly property real base: oscuro ? .28 : .42
        autoPaddingEnabled: true
        shadowEnabled: true; shadowBlur: .9 - .35 * mezcla; shadowVerticalOffset: 3 * (1 - mezcla)
        shadowColor: oscuro ? "#ffffff" : "#000000"; shadowOpacity: base + (1 - base) * mezcla
    }

    fullRepresentation: Item {
        id: caja
        // en proporción a la pantalla: ocupa lo mismo en un notebook chico que en un monitor 4K
        Layout.preferredHeight: Screen.height * .235
        // (un poco menos que lo que pide moonos-fondos: Plasma redondea hacia arriba y quedaba corrido del centro)
        Layout.preferredWidth: Math.min(Screen.height * .235 * 46 / 14, Screen.width * .8) * .95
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
            Row {
                id: letras
                anchors.horizontalCenter: parent.horizontalCenter
                layer.enabled: true
                layer.effect: Sombra { oscuro: root.oscuras; mezcla: Plasmoid.configuration.mezclaArriba }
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
            Column {
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: todo.spacing
                layer.enabled: true
                layer.effect: Sombra { oscuro: root.abajoOscuras; mezcla: Plasmoid.configuration.mezclaAbajo }
                component Linea: Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    anchors.horizontalCenterOffset: font.letterSpacing / 2      // la última letra también trae su espacio
                    color: root.tintaAbajo; opacity: .94
                    font.family: fuente.name; font.pixelSize: Math.max(11, caja.letra * .235); font.letterSpacing: caja.letra * .024
                    renderType: Text.CurveRendering
                }
                Linea { visible: Plasmoid.configuration.mostrarFecha; text: caja.fecha }
                Linea { visible: Plasmoid.configuration.mostrarHora; text: "- " + Qt.formatTime(root.ahora, "hh:mm") + " -" }
            }
        }
    }
}
