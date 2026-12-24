/*
 * El panel del Centro de control (se abre al tocar el ícono de la barra de arriba), como en macOS:
 *   - arriba, por dónde sale el sonido;
 *   - Wi-Fi, Bluetooth y modo avión; al lado, lo que suena (con anterior, pausa y siguiente);
 *   - modo oscuro y bloquear; proyectar (pantallas) y apagar; «No molestar»;
 *   - el brillo de la pantalla y el volumen, con barras que se arrastran;
 *   - «Editar controles» abre la configuración del sistema.
 * Todo lo que cambia el sistema lo hace main.qml (este archivo solo dibuja y avisa con «accion»).
 */
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Item {
    id: centro
    // estado (lo pone main.qml)
    property var wifi: undefined          // true, false o null (sin Wi-Fi)
    property string red: ""
    property var bluetooth: undefined
    property bool avion: false
    property bool oscuro: true
    property var noMolestar: undefined    // undefined = no disponible
    property real brillo: -1              // 0..1, o -1 si la pantalla no deja cambiarlo
    property real volumen: -1
    property bool mudo: false
    property string salida: ""
    property string track: ""
    property string artist: ""
    property string art: ""
    property bool playing: false
    signal accion(string nombre)
    signal brilloPedido(real nivel)
    signal volumenPedido(real nivel)

    readonly property color texto: Kirigami.Theme.textColor
    readonly property color tenue: Qt.rgba(texto.r, texto.g, texto.b, 0.6)
    readonly property color fondoTarjeta: Qt.rgba(texto.r, texto.g, texto.b, 0.08)
    readonly property color bordeTarjeta: Qt.rgba(texto.r, texto.g, texto.b, 0.10)
    readonly property color acento: Kirigami.Theme.highlightColor
    readonly property int u: Kirigami.Units.gridUnit
    readonly property int sep: Math.round(u * 0.5)
    readonly property int ancho: Math.round(u * 18)

    implicitWidth: ancho + 2 * sep
    implicitHeight: columna.implicitHeight + 2 * sep

    // ---------- piezas ----------
    component Tarjeta: Rectangle {
        radius: Math.round(centro.u * 0.9)
        color: centro.fondoTarjeta
        border.color: centro.bordeTarjeta
        border.width: 1
    }

    // círculo con ícono: azul (el color de acento) cuando está encendido
    component Circulo: Rectangle {
        id: circ
        property string icono: ""
        property bool encendido: false
        property bool claro: false        // círculo blanco con ícono de color (modo oscuro, como en macOS)
        property bool disponible: true
        signal tocado()
        width: Math.round(centro.u * 1.75); height: width; radius: width / 2
        opacity: disponible ? 1 : 0.4
        color: claro && encendido ? "#ffffff"
             : encendido ? centro.acento
             : Qt.rgba(centro.texto.r, centro.texto.g, centro.texto.b, zona.containsMouse ? 0.22 : 0.14)
        Behavior on color { ColorAnimation { duration: 150 } }
        Kirigami.Icon {
            anchors.centerIn: parent
            width: Math.round(parent.width * 0.52); height: width
            source: circ.icono
            color: circ.claro && circ.encendido ? centro.acento : (circ.encendido ? "#ffffff" : centro.texto)
            isMask: true
        }
        MouseArea {
            id: zona
            anchors.fill: parent; hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: if (circ.disponible) circ.tocado()
        }
        scale: zona.pressed ? 0.92 : 1
        Behavior on scale { NumberAnimation { duration: 90 } }
    }

    // fila con círculo, nombre y estado (Wi-Fi, Bluetooth, modo avión)
    component Fila: RowLayout {
        id: fila
        property alias icono: c.icono
        property alias encendido: c.encendido
        property alias disponible: c.disponible
        property string nombre: ""
        property string estado: ""
        signal tocado()
        spacing: Math.round(centro.u * 0.45)
        Circulo { id: c; onTocado: fila.tocado() }
        ColumnLayout {
            spacing: 0
            Layout.fillWidth: true
            Text { text: fila.nombre; color: centro.texto; font.pixelSize: Math.round(centro.u * 0.72); font.weight: Font.DemiBold
                   elide: Text.ElideRight; Layout.fillWidth: true }
            Text { text: fila.estado; color: centro.tenue; font.pixelSize: Math.round(centro.u * 0.62)
                   elide: Text.ElideRight; Layout.fillWidth: true; visible: text !== "" }
        }
    }

    // barra que se arrastra (brillo y sonido), con el ícono adentro, como en macOS
    component Barra: Item {
        id: barra
        property real nivel: 0
        property string icono: ""
        property string iconoFin: ""
        property bool disponible: true
        signal pedido(real nivel)
        implicitHeight: Math.round(centro.u * 1.35)
        opacity: disponible ? 1 : 0.4
        Rectangle {
            id: carril
            anchors.left: parent.left; anchors.right: fin.left; anchors.rightMargin: Math.round(centro.u * 0.4)
            anchors.verticalCenter: parent.verticalCenter
            height: parent.height; radius: height / 2
            color: Qt.rgba(centro.texto.r, centro.texto.g, centro.texto.b, 0.14)
            clip: true
            Rectangle {
                width: Math.max(carril.height, carril.width * Math.max(0, Math.min(1, barra.nivel)))
                height: parent.height; radius: height / 2
                color: Qt.rgba(1, 1, 1, 0.92)
                Behavior on width { enabled: !arrastre.pressed; NumberAnimation { duration: 120 } }
            }
            Kirigami.Icon {
                anchors.left: parent.left; anchors.leftMargin: Math.round(carril.height * 0.25)
                anchors.verticalCenter: parent.verticalCenter
                width: Math.round(carril.height * 0.6); height: width
                source: barra.icono; color: "#5b5b66"; isMask: true
            }
            MouseArea {
                id: arrastre
                anchors.fill: parent
                enabled: barra.disponible
                cursorShape: Qt.PointingHandCursor
                function pedir(x) { const n = Math.max(0, Math.min(1, x / width)); barra.nivel = n; barra.pedido(n) }
                onPressed: (m) => pedir(m.x)
                onPositionChanged: (m) => { if (pressed) pedir(m.x) }
            }
        }
        Kirigami.Icon {
            id: fin
            anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
            width: Math.round(centro.u * 0.85); height: width
            source: barra.iconoFin; color: centro.tenue; isMask: true
        }
    }

    // ---------- el panel ----------
    ColumnLayout {
        id: columna
        anchors.fill: parent
        anchors.margins: centro.sep
        spacing: centro.sep

        // por dónde sale el sonido (como la píldora de arriba en el video)
        Rectangle {
            Layout.alignment: Qt.AlignHCenter
            visible: centro.salida !== ""
            implicitWidth: Math.min(centro.ancho, filaSalida.implicitWidth + centro.u)
            implicitHeight: Math.round(centro.u * 1.2)
            radius: height / 2
            color: centro.fondoTarjeta; border.color: centro.bordeTarjeta
            RowLayout {
                id: filaSalida
                anchors.centerIn: parent
                spacing: Math.round(centro.u * 0.3)
                Rectangle { width: Math.round(centro.u * 0.7); height: width; radius: width / 2; color: "#ffb347"
                    Kirigami.Icon { anchors.centerIn: parent; width: parent.width * 0.7; height: width
                                    source: "audio-speakers-symbolic"; color: "#3a2400"; isMask: true } }
                Text { text: centro.salida; color: centro.texto; font.pixelSize: Math.round(centro.u * 0.6)
                       elide: Text.ElideRight; Layout.maximumWidth: centro.ancho - 3 * centro.u }
            }
            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: centro.accion("sonido") }
        }

        GridLayout {
            columns: 2
            columnSpacing: centro.sep; rowSpacing: centro.sep
            Layout.fillWidth: true
            readonly property int col: Math.floor((centro.ancho - centro.sep) / 2)

            // Wi-Fi, Bluetooth y modo avión
            Tarjeta {
                Layout.preferredWidth: parent.col
                Layout.preferredHeight: conexiones.implicitHeight + centro.u
                ColumnLayout {
                    id: conexiones
                    anchors.fill: parent; anchors.margins: Math.round(centro.u * 0.5)
                    spacing: Math.round(centro.u * 0.45)
                    Fila {
                        icono: "network-wireless-symbolic"; nombre: i18n("Wi-Fi")
                        encendido: centro.wifi === true; disponible: centro.wifi !== null
                        estado: centro.wifi === null ? i18n("No disponible") : centro.wifi === true
                                ? (centro.red !== "" ? centro.red : i18n("Sin conectar")) : i18n("Apagado")
                        onTocado: centro.accion("wifi")
                        Layout.fillWidth: true
                    }
                    Fila {
                        icono: "network-bluetooth-symbolic"; nombre: i18n("Bluetooth")
                        encendido: centro.bluetooth === true; disponible: centro.bluetooth !== null
                        estado: centro.bluetooth === null ? i18n("No disponible") : centro.bluetooth ? i18n("Encendido") : i18n("Apagado")
                        onTocado: centro.accion("bluetooth")
                        Layout.fillWidth: true
                    }
                    Fila {
                        icono: "airplane-mode-symbolic"; nombre: i18n("Modo avión")
                        encendido: centro.avion
                        estado: centro.avion ? i18n("Activado") : i18n("Desactivado")
                        onTocado: centro.accion("avion")
                        Layout.fillWidth: true
                    }
                }
            }

            // lo que suena, y debajo modo oscuro y bloquear
            ColumnLayout {
                spacing: centro.sep
                Layout.preferredWidth: parent.col
                Layout.fillHeight: true
                Tarjeta {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    ColumnLayout {
                        anchors.fill: parent; anchors.margins: Math.round(centro.u * 0.5)
                        spacing: Math.round(centro.u * 0.2)
                        RowLayout {
                            spacing: Math.round(centro.u * 0.35)
                            Rectangle {
                                width: Math.round(centro.u * 1.6); height: width; radius: Math.round(centro.u * 0.3)
                                color: Qt.rgba(centro.texto.r, centro.texto.g, centro.texto.b, 0.12); clip: true
                                Image { anchors.fill: parent; source: centro.art; fillMode: Image.PreserveAspectCrop; visible: centro.art !== "" }
                                Kirigami.Icon { anchors.centerIn: parent; width: parent.width * 0.55; height: width; visible: centro.art === ""
                                                source: "media-default-album"; color: centro.tenue; isMask: true }
                            }
                            ColumnLayout {
                                spacing: 0; Layout.fillWidth: true
                                Text { text: centro.track !== "" ? centro.track : i18n("No suena nada"); color: centro.texto
                                       font.pixelSize: Math.round(centro.u * 0.66); font.weight: Font.DemiBold
                                       elide: Text.ElideRight; Layout.fillWidth: true }
                                Text { text: centro.artist; visible: text !== ""; color: centro.tenue
                                       font.pixelSize: Math.round(centro.u * 0.58); elide: Text.ElideRight; Layout.fillWidth: true }
                            }
                        }
                        Item { Layout.fillHeight: true }
                        RowLayout {
                            Layout.alignment: Qt.AlignHCenter
                            spacing: Math.round(centro.u * 0.7)
                            Repeater {
                                model: [["media-skip-backward-symbolic", "anterior"],
                                        [centro.playing ? "media-playback-pause-symbolic" : "media-playback-start-symbolic", "pausa"],
                                        ["media-skip-forward-symbolic", "siguiente"]]
                                Kirigami.Icon {
                                    required property var modelData
                                    width: Math.round(centro.u * 0.95); height: width
                                    source: modelData[0]; color: centro.track !== "" ? centro.texto : centro.tenue; isMask: true
                                    MouseArea { anchors.fill: parent; anchors.margins: -4; cursorShape: Qt.PointingHandCursor
                                                onClicked: centro.accion(parent.modelData[1]) }
                                }
                            }
                        }
                    }
                }
                RowLayout {
                    spacing: centro.sep
                    Layout.alignment: Qt.AlignHCenter
                    Circulo { icono: Qt.resolvedUrl("../iconos/luna.svg"); claro: true; encendido: centro.oscuro; onTocado: centro.accion("oscuro") }
                    Circulo { icono: "system-lock-screen-symbolic"; onTocado: centro.accion("bloquear") }
                }
            }

            // proyectar (pantallas) y apagar
            RowLayout {
                spacing: centro.sep
                Layout.preferredWidth: parent.col
                Layout.alignment: Qt.AlignHCenter
                Item { Layout.fillWidth: true }
                Circulo { icono: "video-display-symbolic"; onTocado: centro.accion("pantallas") }
                Circulo { icono: "system-shutdown-symbolic"; onTocado: centro.accion("apagar") }
                Item { Layout.fillWidth: true }
            }
            // No molestar
            Tarjeta {
                Layout.preferredWidth: parent.col
                Layout.preferredHeight: Math.round(centro.u * 2.5)
                Fila {
                    anchors.fill: parent; anchors.margins: Math.round(centro.u * 0.4)
                    icono: "notifications-disabled-symbolic"; nombre: i18n("No molestar")
                    encendido: centro.noMolestar === true; disponible: centro.noMolestar !== undefined
                    estado: centro.noMolestar === undefined ? i18n("No disponible") : centro.noMolestar ? i18n("Hasta mañana") : ""
                    onTocado: centro.accion("nomolestar")
                }
            }
        }

        // brillo de la pantalla
        Tarjeta {
            Layout.fillWidth: true
            Layout.preferredHeight: colBrillo.implicitHeight + centro.u
            ColumnLayout {
                id: colBrillo
                anchors.fill: parent; anchors.margins: Math.round(centro.u * 0.5)
                spacing: Math.round(centro.u * 0.3)
                Text { text: i18n("Pantalla"); color: centro.texto; font.pixelSize: Math.round(centro.u * 0.68); font.weight: Font.DemiBold }
                Barra {
                    Layout.fillWidth: true
                    icono: "brightness-low-symbolic"; iconoFin: "brightness-high-symbolic"
                    disponible: centro.brillo >= 0
                    nivel: centro.brillo >= 0 ? centro.brillo : 0
                    onPedido: (n) => centro.brilloPedido(n)
                }
            }
        }
        // sonido
        Tarjeta {
            Layout.fillWidth: true
            Layout.preferredHeight: colSonido.implicitHeight + centro.u
            ColumnLayout {
                id: colSonido
                anchors.fill: parent; anchors.margins: Math.round(centro.u * 0.5)
                spacing: Math.round(centro.u * 0.3)
                Text { text: i18n("Sonido"); color: centro.texto; font.pixelSize: Math.round(centro.u * 0.68); font.weight: Font.DemiBold }
                Barra {
                    Layout.fillWidth: true
                    icono: centro.mudo ? "audio-volume-muted-symbolic" : "audio-volume-low-symbolic"
                    iconoFin: "audio-volume-high-symbolic"
                    disponible: centro.volumen >= 0
                    nivel: centro.mudo ? 0 : Math.max(0, centro.volumen)
                    onPedido: (n) => centro.volumenPedido(n)
                }
            }
        }

        // Editar controles
        Rectangle {
            Layout.alignment: Qt.AlignHCenter
            implicitWidth: editar.implicitWidth + centro.u * 1.2
            implicitHeight: Math.round(centro.u * 1.3)
            radius: height / 2
            color: zonaEditar.containsMouse ? Qt.rgba(centro.texto.r, centro.texto.g, centro.texto.b, 0.16) : centro.fondoTarjeta
            border.color: centro.bordeTarjeta
            Text { id: editar; anchors.centerIn: parent; text: i18n("Editar controles"); color: centro.texto
                   font.pixelSize: Math.round(centro.u * 0.62) }
            MouseArea { id: zonaEditar; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                        onClicked: centro.accion("editar") }
        }
    }
}
