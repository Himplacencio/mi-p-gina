// Pantalla de inicio de sesión de MoonOS (tema de SDDM, Qt 6), al estilo de macOS:
// fondo «Marea lunar» desenfocado, arriba a la derecha la fecha y la hora en pequeño,
// al centro la foto del usuario, su nombre y una contraseña pequeña con flecha,
// y abajo botones redondos para cambiar de usuario o de sesión, suspender, reiniciar y apagar.
import QtQuick
import QtQuick.Effects

Rectangle {
    id: root
    width: 1920; height: 1080
    color: "#0d0b24"

    readonly property color acento: "#a996ff"
    readonly property color texto: "#ffffff"
    readonly property color suave: "#dcd6ff"
    readonly property var es: Qt.locale("es_ES")
    // escala según la resolución (el diseño está pensado para 1080 px de alto)
    readonly property real u: Math.max(0.75, Math.min(height / 1080, 2))
    function conf(clave, porDefecto) {
        try { const v = config.stringValue ? config.stringValue(clave) : config[clave]; return v ? v : porDefecto }
        catch (e) { return porDefecto }
    }

    // ---------- datos de SDDM ----------
    property int usuario: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
    property int sesion: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    Repeater { id: usuarios; model: userModel
        delegate: Item { property string nombre: model.name; property string real: model.realName || ""; property string icono: model.icon || "" } }
    Repeater { id: sesiones; model: sessionModel
        delegate: Item { property string nombre: model.name } }
    readonly property var actual: usuarios.count > 0 ? usuarios.itemAt(Math.min(usuario, usuarios.count - 1)) : null
    readonly property string nombreUsuario: actual ? actual.nombre : ""
    readonly property string nombreVisible: actual ? (actual.real !== "" ? actual.real : actual.nombre) : "Usuario"
    readonly property string nombreSesion: sesiones.count > 0 && sesiones.itemAt(Math.min(sesion, sesiones.count - 1))
                                           ? sesiones.itemAt(Math.min(sesion, sesiones.count - 1)).nombre : "Plasma"

    function entrar() {
        if (clave.text === "" || ocupado) return
        ocupado = true; aviso.text = ""
        sddm.login(nombreUsuario, clave.text, sesion)
    }
    property bool ocupado: false
    Connections {
        target: sddm
        function onLoginFailed() {
            root.ocupado = false; clave.text = ""; clave.forceActiveFocus()
            aviso.text = "Contraseña incorrecta"; temblor.start()
        }
        function onLoginSucceeded() { aviso.text = "" }
    }

    // ---------- fondo desenfocado ----------
    // Si la tarjeta gráfica no puede desenfocar, se ve la imagen tal cual (que ya viene suavizada).
    Image {
        id: fondo
        anchors.fill: parent
        source: root.conf("background", "fondo.jpg")
        fillMode: Image.PreserveAspectCrop
    }
    MultiEffect {
        anchors.fill: fondo; source: fondo
        blurEnabled: true; blurMax: 64; blur: 1.0
        saturation: 0.15
    }
    Rectangle { anchors.fill: parent; color: "#40070618" }

    // ---------- arriba a la derecha: fecha y hora en pequeño ----------
    Text {
        id: hora
        anchors { right: parent.right; top: parent.top; rightMargin: 22 * root.u; topMargin: 10 * root.u }
        property date ahora: new Date()
        Timer { interval: 1000; running: true; repeat: true; onTriggered: hora.ahora = new Date() }
        text: { const s = root.es.toString(hora.ahora, "ddd d 'de' MMM  HH:mm"); return s.charAt(0).toUpperCase() + s.slice(1) }
        color: root.texto; font.pixelSize: 15 * root.u; font.weight: Font.Medium
    }

    // ---------- al centro: foto, nombre y contraseña ----------
    Column {
        id: centro
        anchors { horizontalCenter: parent.horizontalCenter; verticalCenter: parent.verticalCenter; verticalCenterOffset: 40 * root.u }
        spacing: 14 * root.u

        Item {
            width: 110 * root.u; height: width; anchors.horizontalCenter: parent.horizontalCenter
            Rectangle {
                anchors.fill: parent; radius: width / 2
                gradient: Gradient {
                    GradientStop { position: 0; color: "#c6b8ff" }
                    GradientStop { position: 1; color: "#7663d9" }
                }
                Text {
                    anchors.centerIn: parent; visible: foto.status !== Image.Ready
                    text: root.nombreVisible.charAt(0).toUpperCase()
                    color: "white"; font.pixelSize: 48 * root.u; font.weight: Font.DemiBold
                }
            }
            Image {
                id: foto; anchors.fill: parent
                source: root.actual && root.actual.icono !== "" ? "file://" + root.actual.icono.replace("file://", "") : ""
                fillMode: Image.PreserveAspectCrop; visible: false
            }
            MultiEffect {
                anchors.fill: foto; source: foto; visible: foto.status === Image.Ready
                maskEnabled: true; maskSource: mascara
            }
            Item { id: mascara; anchors.fill: foto; layer.enabled: true; visible: false
                Rectangle { anchors.fill: parent; radius: width / 2 } }
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: root.nombreVisible
            color: root.texto; font.pixelSize: 22 * root.u; font.weight: Font.DemiBold
        }

        // contraseña: pequeña, de vidrio, con la flecha adentro
        Item {
            width: 230 * root.u; height: 34 * root.u; anchors.horizontalCenter: parent.horizontalCenter
            Rectangle {
                id: caja
                width: parent.width; height: parent.height; radius: height / 2
                color: "#33ffffff"
                border.width: 1; border.color: clave.activeFocus ? "#99ffffff" : "#40ffffff"
                SequentialAnimation on x {
                    id: temblor; running: false
                    NumberAnimation { to: -10; duration: 50 } NumberAnimation { to: 10; duration: 70 }
                    NumberAnimation { to: -6; duration: 60 } NumberAnimation { to: 0; duration: 60 }
                }
                TextInput {
                    id: clave; objectName: "clave"
                    anchors { left: parent.left; right: boton.left; verticalCenter: parent.verticalCenter; leftMargin: 14 * root.u; rightMargin: 6 * root.u }
                    echoMode: TextInput.Password; passwordCharacter: "●"
                    color: root.texto; font.pixelSize: 14 * root.u; selectionColor: root.acento
                    focus: true; clip: true
                    Keys.onReturnPressed: root.entrar(); Keys.onEnterPressed: root.entrar()
                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        visible: clave.text === ""; text: "Introduce la contraseña"; color: "#c8ffffff"; font.pixelSize: 14 * root.u
                    }
                }
                Rectangle {
                    id: boton
                    width: parent.height - 8 * root.u; height: width; radius: width / 2
                    anchors { right: parent.right; rightMargin: 4 * root.u; verticalCenter: parent.verticalCenter }
                    color: zona.containsMouse ? "#ffffff" : "#d9ffffff"
                    visible: clave.text !== "" || root.ocupado
                    Canvas {   // flecha →
                        anchors.fill: parent; antialiasing: true
                        onPaint: {
                            const c = getContext("2d"), w = width, h = height
                            c.reset(); c.strokeStyle = "#1c1840"; c.lineWidth = Math.max(1.6, w * 0.09); c.lineCap = "round"; c.lineJoin = "round"
                            c.beginPath(); c.moveTo(w * 0.28, h * 0.5); c.lineTo(w * 0.72, h * 0.5)
                            c.moveTo(w * 0.52, h * 0.3); c.lineTo(w * 0.72, h * 0.5); c.lineTo(w * 0.52, h * 0.7); c.stroke()
                        }
                    }
                    MouseArea { id: zona; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: root.entrar() }
                }
            }
        }
        Text {
            id: aviso
            anchors.horizontalCenter: parent.horizontalCenter
            color: "#ffd0dc"; font.pixelSize: 14 * root.u; text: ""; visible: text !== ""
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            visible: { try { return keyboard.capsLock } catch (e) { return false } }
            text: "Bloq Mayús activado"; color: "#ffe2b0"; font.pixelSize: 13 * root.u
        }
    }

    // ---------- abajo: botones redondos con su nombre ----------
    component Boton: Item {
        id: b
        property string etiqueta: ""
        property string figura: ""      // apagar, reiniciar, suspender, usuario, sesion
        signal pulsado()
        width: 118 * root.u; height: 74 * root.u
        Rectangle {
            id: circulo
            width: 40 * root.u; height: width; radius: width / 2
            anchors.horizontalCenter: parent.horizontalCenter
            color: area.containsMouse ? "#55ffffff" : "#30ffffff"
            border.width: 1; border.color: "#30ffffff"
            Behavior on color { ColorAnimation { duration: 140 } }
            Canvas {
                anchors.fill: parent; anchors.margins: parent.width * 0.27; antialiasing: true
                onPaint: {
                    const c = getContext("2d"), w = width, h = height, cx = w / 2, cy = h / 2
                    c.reset(); c.strokeStyle = "white"; c.fillStyle = "white"
                    c.lineWidth = Math.max(1.5, w * 0.11); c.lineCap = "round"; c.lineJoin = "round"
                    if (b.figura === "apagar") {
                        c.beginPath(); c.arc(cx, cy + h * 0.04, w * 0.4, -Math.PI / 2 + 0.75, -Math.PI / 2 - 0.75 + 2 * Math.PI); c.stroke()
                        c.beginPath(); c.moveTo(cx, cy * 0.12); c.lineTo(cx, cy); c.stroke()
                    } else if (b.figura === "reiniciar") {
                        c.beginPath(); c.arc(cx, cy, w * 0.4, -Math.PI / 2 + 0.6, -Math.PI / 2 + 2 * Math.PI - 0.15); c.stroke()
                        c.beginPath(); c.moveTo(cx - w * 0.02, cy - h * 0.54); c.lineTo(cx + w * 0.2, cy - h * 0.4); c.lineTo(cx - w * 0.02, cy - h * 0.24); c.stroke()
                    } else if (b.figura === "suspender") {   // luna creciente
                        c.beginPath(); c.arc(cx, cy, w * 0.42, 0, 2 * Math.PI); c.fill()
                        c.globalCompositeOperation = "destination-out"
                        c.beginPath(); c.arc(cx + w * 0.22, cy - h * 0.16, w * 0.36, 0, 2 * Math.PI); c.fill()
                    } else if (b.figura === "usuario") {
                        c.beginPath(); c.arc(cx, cy - h * 0.18, w * 0.2, 0, 2 * Math.PI); c.fill()
                        c.beginPath(); c.arc(cx, cy + h * 0.5, w * 0.42, Math.PI, 2 * Math.PI); c.fill()
                    } else {   // sesión: pantalla
                        c.lineWidth = Math.max(1.3, w * 0.09)
                        c.beginPath(); c.roundedRect(w * 0.06, h * 0.12, w * 0.88, h * 0.58, w * 0.08, w * 0.08); c.stroke()
                        c.beginPath(); c.moveTo(cx, h * 0.72); c.lineTo(cx, h * 0.88); c.moveTo(w * 0.3, h * 0.9); c.lineTo(w * 0.7, h * 0.9); c.stroke()
                    }
                }
            }
        }
        Text {
            anchors { horizontalCenter: parent.horizontalCenter; top: circulo.bottom; topMargin: 8 * root.u }
            width: parent.width; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight
            text: b.etiqueta; color: root.texto; font.pixelSize: 13 * root.u
        }
        MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: b.pulsado() }
    }
    Row {
        anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 40 * root.u }
        spacing: 10 * root.u
        Boton { figura: "usuario"; etiqueta: "Cambiar de usuario"; visible: usuarios.count > 1
                onPulsado: { root.usuario = (root.usuario + 1) % usuarios.count; clave.text = ""; aviso.text = ""; clave.forceActiveFocus() } }
        Boton { figura: "sesion"; etiqueta: root.nombreSesion; visible: sesiones.count > 1
                onPulsado: { root.sesion = (root.sesion + 1) % sesiones.count; clave.forceActiveFocus() } }
        Boton { figura: "suspender"; etiqueta: "Suspender"; visible: !sddm || sddm.canSuspend; onPulsado: sddm.suspend() }
        Boton { figura: "reiniciar"; etiqueta: "Reiniciar"; visible: !sddm || sddm.canReboot; onPulsado: sddm.reboot() }
        Boton { figura: "apagar"; etiqueta: "Apagar"; visible: !sddm || sddm.canPowerOff; onPulsado: sddm.powerOff() }
    }

    Component.onCompleted: clave.forceActiveFocus()
}
