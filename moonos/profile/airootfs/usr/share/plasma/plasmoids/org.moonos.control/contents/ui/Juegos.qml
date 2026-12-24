/*
 * Pestaña «Juegos» del Centro de control: el modo juego (con GameMode: energía al máximo y tareas de fondo en pausa),
 * lo que marcan las temperaturas, y atajos a la barra de juego (clips, capturas, grabar) y a MoonOS Turbo.
 */
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Item {
    id: jug
    property var datos: null
    property bool activo: false
    property bool modoJuego: false
    signal accion(string nombre)

    readonly property color texto: Kirigami.Theme.textColor
    readonly property color tenue: Qt.rgba(texto.r, texto.g, texto.b, 0.6)
    readonly property color tarjeta: Qt.rgba(texto.r, texto.g, texto.b, 0.08)
    readonly property color borde: Qt.rgba(texto.r, texto.g, texto.b, 0.10)
    readonly property int u: Kirigami.Units.gridUnit
    readonly property int sep: Math.round(u * 0.5)
    readonly property bool hay: datos !== null
    function calor(t) { return t < 0 ? tenue : t < 65 ? "#2bc4d8" : t < 80 ? "#ffb347" : "#ff5a5f" }

    component Tarjeta: Rectangle { radius: Math.round(jug.u * 0.9); color: jug.tarjeta; border.color: jug.borde; border.width: 1 }
    component Boton: Tarjeta {
        id: b
        property url icono
        property string nombre
        property string tecla
        property string hace
        Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 1; Layout.preferredHeight: 1
        color: zb.containsMouse ? Qt.rgba(jug.texto.r, jug.texto.g, jug.texto.b, .16) : jug.tarjeta
        Behavior on color { ColorAnimation { duration: 140 } }
        scale: zb.pressed ? .95 : 1
        Behavior on scale { SpringAnimation { spring: 5; damping: .3; epsilon: .002 } }
        ColumnLayout {
            anchors.centerIn: parent; width: parent.width - jug.u * .8; spacing: Math.round(jug.u * .2)
            Kirigami.Icon { Layout.alignment: Qt.AlignHCenter; Layout.preferredWidth: Math.round(jug.u * 1.25); Layout.preferredHeight: Layout.preferredWidth; source: b.icono; color: jug.texto; isMask: true }
            Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; text: b.nombre; color: jug.texto; font.pixelSize: Math.round(jug.u * .62); font.weight: Font.DemiBold; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight }
            Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; text: b.tecla; visible: text !== ""; color: jug.tenue; font.pixelSize: Math.round(jug.u * .54) }
        }
        MouseArea { id: zb; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: jug.accion(b.hace) }
    }

    ColumnLayout {
        anchors.fill: parent; spacing: jug.sep
        // ---- modo juego ----
        Rectangle {
            Layout.fillWidth: true; implicitHeight: Math.round(jug.u * 4.6); radius: Math.round(jug.u * .9)
            border.width: 1; border.color: jug.borde; clip: true; color: jug.tarjeta
            Rectangle {     // el color entra desde el botón, como una burbuja
                readonly property real lleno: jug.modoJuego ? 1 : 0
                property real k: lleno
                Behavior on k { NumberAnimation { duration: 620; easing.type: Easing.InOutCubic } }
                width: parent.width * 2.3 * k; height: width; radius: width / 2; visible: k > .001
                x: parent.width - jug.u * 2.2 - width / 2; y: parent.height / 2 - height / 2
                gradient: Gradient { orientation: Gradient.Horizontal; GradientStop { position: .2; color: "#5b3df5" } GradientStop { position: .75; color: "#b14dff" } }
            }
            RowLayout {
                anchors.fill: parent; anchors.leftMargin: Math.round(jug.u * .9); anchors.rightMargin: Math.round(jug.u * .9); spacing: Math.round(jug.u * .7)
                Kirigami.Icon { Layout.preferredWidth: Math.round(jug.u * 2); Layout.preferredHeight: Layout.preferredWidth; source: Qt.resolvedUrl("../iconos/control.svg"); isMask: true; color: jug.modoJuego ? "#ffffff" : jug.texto }
                ColumnLayout {
                    spacing: 1; Layout.fillWidth: true
                    Text { text: i18n("Modo juego"); color: jug.modoJuego ? "#ffffff" : jug.texto; font.pixelSize: Math.round(jug.u * .88); font.weight: Font.Bold }
                    Text { text: jug.modoJuego ? i18n("Energía al máximo, sin avisos ni tareas de fondo") : i18n("Se prende solo al abrir un juego. Aquí lo prendes tú"); Layout.fillWidth: true; wrapMode: Text.WordWrap; maximumLineCount: 2
                           color: jug.modoJuego ? "#e6ffffff" : jug.tenue; font.pixelSize: Math.round(jug.u * .58) }
                }
                Rectangle {
                    Layout.preferredWidth: Math.round(jug.u * 2.5); Layout.preferredHeight: Math.round(jug.u * 1.45); radius: height / 2
                    color: jug.modoJuego ? "#50ffffff" : Qt.rgba(jug.texto.r, jug.texto.g, jug.texto.b, .18)
                    Behavior on color { ColorAnimation { duration: 200 } }
                    Rectangle {
                        readonly property int m: Math.round(jug.u * .18)
                        y: m; width: parent.height - 2 * m; height: width; radius: width / 2; color: "white"
                        x: jug.modoJuego ? parent.width - width - m : m
                        Behavior on x { SpringAnimation { spring: 4.5; damping: .34; epsilon: .1 } }
                    }
                }
            }
            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: jug.accion("modojuego") }
        }
        // ---- temperaturas ----
        RowLayout {
            spacing: jug.sep
            Repeater {
                model: [[i18n("Procesador"), jug.hay ? jug.datos.tempCpu : -1, jug.hay ? jug.datos.cpu : -1], [i18n("Gráfica"), jug.hay ? jug.datos.tempGpu : -1, jug.hay ? jug.datos.gpu : -1]]
                Tarjeta {
                    required property var modelData
                    readonly property real t: modelData[1]
                    Layout.fillWidth: true; Layout.preferredWidth: 1; implicitHeight: Math.round(jug.u * 3.3)
                    ColumnLayout {
                        anchors.fill: parent; anchors.margins: Math.round(jug.u * .55); spacing: Math.round(jug.u * .15)
                        RowLayout {
                            Text { text: modelData[0]; color: jug.tenue; font.pixelSize: Math.round(jug.u * .6); Layout.fillWidth: true }
                            Text { text: modelData[2] < 0 ? "" : Math.round(modelData[2] * 100) + " %"; color: jug.tenue; font.pixelSize: Math.round(jug.u * .6); font.features: ({ "tnum": 1 }) }
                        }
                        Text { text: t < 0 ? i18n("Sin sensor") : Math.round(t) + " °C"; color: jug.texto; font.pixelSize: Math.round(jug.u * (t < 0 ? .75 : .95)); font.weight: Font.Bold; font.features: ({ "tnum": 1 }) }
                        Rectangle {
                            Layout.fillWidth: true; implicitHeight: Math.round(jug.u * .3); radius: height / 2; color: Qt.rgba(jug.texto.r, jug.texto.g, jug.texto.b, .12)
                            Rectangle { width: parent.width * Math.max(0, Math.min(1, t / 100)); height: parent.height; radius: height / 2; color: jug.calor(t); visible: t > 0
                                        Behavior on width { NumberAnimation { duration: 700; easing.type: Easing.OutCubic } } Behavior on color { ColorAnimation { duration: 400 } } }
                        }
                    }
                }
            }
        }
        // ---- atajos ----
        GridLayout {
            columns: 3; columnSpacing: jug.sep; rowSpacing: jug.sep
            Layout.fillWidth: true; Layout.fillHeight: true
            Boton { icono: Qt.resolvedUrl("../iconos/barras.svg"); nombre: i18n("Barra de juego"); tecla: "Super + G"; hace: "barrajuego" }
            Boton { icono: Qt.resolvedUrl("../iconos/ultimos30.svg"); nombre: i18n("Guardar 30 s"); tecla: "Super + Alt + G"; hace: "clip" }
            Boton { icono: Qt.resolvedUrl("../iconos/grabar.svg"); nombre: i18n("Grabar"); tecla: "Super + Alt + R"; hace: "grabar" }
            Boton { icono: Qt.resolvedUrl("../iconos/camara.svg"); nombre: i18n("Captura"); tecla: "Super + Alt + S"; hace: "captura" }
            Boton { icono: Qt.resolvedUrl("../iconos/turbo.svg"); nombre: i18n("MoonOS Turbo"); tecla: i18n("FPS y ajustes"); hace: "turbo" }
            Boton { icono: Qt.resolvedUrl("../iconos/cerrar.svg"); nombre: i18n("Cerrar una app trabada"); tecla: i18n("y tócala"); hace: "matar" }
        }
        Text {
            Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap
            text: i18n("FPS y temperaturas sobre el juego: pon «mangohud %command%» en las opciones de lanzamiento de Steam.")
            color: jug.tenue; font.pixelSize: Math.round(jug.u * .54)
        }
    }
}
