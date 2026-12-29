/*
 * Lo que se ve en la Isla de MoonOS abierta (solo QtQuick, para poder probarlo aparte): la hora y cómo está el PC,
 * música, copias en marcha, últimos avisos, temporizador, volumen, Wi-Fi, Bluetooth y accesos rápidos.
 * No hace nada por sí mismo: avisa con «accion(nombre)», «temporizador(minutos)» y «volumenPedido(nivel)», y main.qml
 * ejecuta lo que corresponde.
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
    property real msAhora: 0
    property bool abierto: true
    property string letraEstado: ""
    property var letra: []
    signal irA(real parte)
    signal pedirLetra()
    property real volumen: -1            // -1: no se sabe (no se muestra la barra)
    property bool mudo: false
    property var wifi: undefined         // true / false / undefined (no se sabe)
    property var bluetooth: undefined
    property bool conFondo: true         // dentro de Plasma el fondo lo pone la ventana emergente
    signal accion(string nombre)
    signal volumenPedido(real nivel)
    // arriba: la hora y cómo está el PC (-1: no se sabe, no se muestra)
    property date ahora: new Date()
    property bool fija: false
    property real bateria: -1
    property bool cargando: false
    property real ram: -1
    property real temp: -1
    // temporizador
    property real faltaTemp: 0           // segundos que faltan (0: no hay)
    property real duraTemp: 0
    signal temporizador(real minutos)    // 0 lo quita; con uno en marcha, suma minutos
    // avisos y copias en marcha (los modelos de Avisos.qml)
    property var avisos: null
    property var copias: null
    property real altoMax: 1000          // en una pantalla baja se muestran menos avisos, para que todo quepa
    readonly property int cabenAvisos: Math.floor((altoMax - 345 - (track !== "" ? cartaMusica.implicitHeight + 10 : 92) - (copias ? copias.count * 58 : 0)) / 58)
    signal abrirAviso(int cual)
    signal quitarAviso(int cual)

    // los textos de los avisos traen etiquetas (<b>, <a>…): se muestran solo las palabras
    function limpio(t) { return String(t || "").replace(/<[^>]*>/g, " ").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, "\"").replace(/&amp;/g, "&").replace(/\s+/g, " ").trim() }
    function hace(d) {
        const m = Math.floor((ahora.getTime() - new Date(d).getTime()) / 60000)
        return isNaN(m) ? "" : m < 1 ? "ahora" : m < 60 ? "hace " + m + " min" : m < 1440 ? "hace " + Math.floor(m / 60) + " h" : "hace " + Math.floor(m / 1440) + " d"
    }
    function reloj(s) {
        s = Math.max(0, Math.ceil(s)); const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, dos = (n) => String(n).padStart(2, "0")
        return h > 0 ? h + ":" + dos(m) + ":" + dos(s % 60) : m + ":" + dos(s % 60)
    }
    readonly property real para2027: (new Date(2027, 0, 1).getTime() - ahora.getTime()) / 1000
    readonly property bool fiesta: para2027 > -86400      // la cuenta regresiva, y el primer día del año

    implicitWidth: 432; implicitHeight: col.implicitHeight + 30
    radius: 28
    color: conFondo ? "#000000" : "transparent"
    border.width: conFondo ? 1 : 0; border.color: "#1fffffff"
    readonly property color tarjeta: "#1affffff"

    component Tarjeta: Rectangle { radius: 18; color: panel.tarjeta }
    component BotonRedondo: Item {
        id: br
        property string icono; property string etiqueta; property real lado: 38
        width: lado + 11; height: lado + 22
        Rectangle {
            id: circ; width: br.lado; height: br.lado; radius: width / 2; anchors.horizontalCenter: parent.horizontalCenter
            color: ma.pressed ? "#55ffffff" : ma.containsMouse ? "#38ffffff" : panel.tarjeta
            Behavior on color { ColorAnimation { duration: 120 } }
            Icono { anchors.centerIn: parent; width: br.lado * 0.46; height: width; nombre: br.icono }
        }
        Text { anchors { top: circ.bottom; topMargin: 5; horizontalCenter: parent.horizontalCenter }
               text: br.etiqueta; color: "#d9ffffff"; font.pixelSize: 10 }
        MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: panel.accion(br.icono) }
    }
    component Dato: Rectangle {           // batería, memoria o temperatura
        id: dato
        property string valor; property string nombre; property color tinta: "white"
        implicitWidth: filaDato.implicitWidth + 20; implicitHeight: 28; radius: 14; color: panel.tarjeta
        Row {
            id: filaDato; anchors.centerIn: parent; spacing: 5
            Text { text: dato.nombre; color: "#99ffffff"; font.pixelSize: 11 }
            Text { text: dato.valor; color: dato.tinta; font.pixelSize: 11; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) }
        }
    }
    component Pastilla: Rectangle {       // botón de texto
        id: pas
        property string texto; property color tinta: "white"
        signal clic()
        implicitWidth: textoPas.implicitWidth + 22; implicitHeight: 28; radius: 14
        color: zonaPas.pressed ? "#55ffffff" : zonaPas.containsMouse ? "#38ffffff" : "#1fffffff"
        Behavior on color { ColorAnimation { duration: 120 } }
        Text { id: textoPas; anchors.centerIn: parent; text: pas.texto; color: pas.tinta; font.pixelSize: 12; font.weight: Font.Medium }
        MouseArea { id: zonaPas; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: pas.clic() }
    }
    component Interruptor: Rectangle {
        id: sw
        property string icono; property string etiqueta; property var encendido: undefined
        Layout.fillWidth: true; height: 54; radius: 18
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

    // un clic arriba, donde estaba la píldora, también la fija: suele llegar cuando la isla ya se abrió sola
    MouseArea { width: parent.width; height: 58; onClicked: panel.accion("fijar") }

    ColumnLayout {
        id: col
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 16; topMargin: 14 }
        spacing: 10

        // ---------- la hora y cómo está el PC ----------
        RowLayout {
            Layout.fillWidth: true; Layout.leftMargin: 4; spacing: 6
            Column {
                Layout.fillWidth: true
                Text { text: Qt.formatTime(panel.ahora, "HH:mm"); color: "white"; font.pixelSize: 24; font.weight: Font.Bold; font.features: ({ "tnum": 1 }) }
                Text { text: Qt.locale("es").toString(panel.ahora, "dddd d 'de' MMMM"); color: "#b3ffffff"; font.pixelSize: 12 }
            }
            Dato { visible: panel.temp > 0; nombre: "CPU"; valor: Math.round(panel.temp) + " °C"; tinta: panel.temp >= 85 ? "#ff7a6b" : panel.temp >= 70 ? "#ffd166" : "white" }
            Dato { visible: panel.ram >= 0; nombre: "RAM"; valor: Math.round(panel.ram * 100) + " %"; tinta: panel.ram >= 0.9 ? "#ff7a6b" : "white" }
            Dato { visible: panel.bateria >= 0; nombre: panel.cargando ? "⚡" : "Batería"; valor: Math.round(panel.bateria * 100) + " %"
                   tinta: panel.cargando ? "#7dffa8" : panel.bateria <= 0.2 ? "#ff7a6b" : "white" }
            Item {      // fijarla: se queda abierta aunque el puntero se vaya
                implicitWidth: 28; implicitHeight: 28
                Rectangle { anchors.fill: parent; radius: 14; color: panel.fija ? "#a996ff" : zonaFija.containsMouse ? "#38ffffff" : panel.tarjeta; Behavior on color { ColorAnimation { duration: 140 } } }
                Icono { anchors.centerIn: parent; width: 15; height: 15; nombre: panel.fija ? "fijada" : "fijar"; color: panel.fija ? "#1b1240" : "white" }
                MouseArea { id: zonaFija; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: panel.accion("fijar") }
            }
        }

        // ---------- música: con el disco y la letra si algo suena ----------
        Musica {
            id: cartaMusica
            Layout.fillWidth: true; visible: panel.track !== ""
            track: panel.track; artist: panel.artist; art: panel.art; playing: panel.playing; abierto: panel.abierto
            progreso: panel.progreso; msAhora: panel.msAhora; tiempo: panel.tiempo; falta: panel.falta
            letraEstado: panel.letraEstado; letra: panel.letra
            onAccion: (nombre) => panel.accion(nombre)
            onIrA: (parte) => panel.irA(parte)
            onPedirLetra: panel.pedirLetra()
        }
        // ---------- sin música: cuánto falta para 2027 ----------
        Tarjeta {
            visible: panel.track === "" && panel.fiesta
            Layout.fillWidth: true; implicitHeight: 82
            gradient: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: "#4a35b8" } GradientStop { position: 1; color: "#241a5c" } }
            Column {
                anchors.centerIn: parent; spacing: 4
                Row {
                    visible: panel.para2027 > 0; anchors.horizontalCenter: parent.horizontalCenter; spacing: 22
                    Repeater {
                        model: [["DÍAS", 86400, 1e9], ["HORAS", 3600, 24], ["MIN", 60, 60], ["SEG", 1, 60]]
                        Column {
                            required property var modelData
                            Text { anchors.horizontalCenter: parent.horizontalCenter; color: "white"; font.pixelSize: 25; font.weight: Font.Bold; font.features: ({ "tnum": 1 })
                                   text: String(Math.floor(Math.max(0, Math.ceil(panel.para2027)) / modelData[1]) % modelData[2]).padStart(2, "0") }
                            Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData[0]; color: "#b3ffffff"; font.pixelSize: 9; font.letterSpacing: 1 }
                        }
                    }
                }
                Text { anchors.horizontalCenter: parent.horizontalCenter; color: panel.para2027 > 0 ? "#ccffffff" : "white"
                       text: panel.para2027 > 0 ? "para 2027, el año de MoonOS completo" : "Feliz 2027"
                       font.pixelSize: panel.para2027 > 0 ? 11 : 24; font.weight: panel.para2027 > 0 ? Font.Normal : Font.Bold }
            }
        }
        Tarjeta {
            visible: panel.track === "" && !panel.fiesta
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
                }
            }
        }

        // ---------- copias y descargas en marcha ----------
        Repeater {
            model: panel.copias
            delegate: Tarjeta {
                id: copia
                required property var model
                readonly property real parte: Math.max(0, Math.min(1, (model.percentage || 0) / 100))
                Layout.fillWidth: true; implicitHeight: 48
                Icono { id: icCopia; anchors { left: parent.left; leftMargin: 14; verticalCenter: parent.verticalCenter } width: 18; height: 18; nombre: "copia"; color: "#7dd3ff" }
                Text { id: tCopia; anchors { left: icCopia.right; leftMargin: 12; right: nCopia.left; rightMargin: 10; top: parent.top; topMargin: 9 }
                       elide: Text.ElideRight; textFormat: Text.PlainText; color: "white"; font.pixelSize: 13; font.weight: Font.Medium; text: panel.limpio(copia.model.summary) }
                Text { id: nCopia; anchors { right: parent.right; rightMargin: 14; verticalCenter: tCopia.verticalCenter }
                       color: "#d9ffffff"; font.pixelSize: 12; font.features: ({ "tnum": 1 }); text: Math.round(copia.parte * 100) + " %" }
                Rectangle {
                    anchors { left: tCopia.left; right: nCopia.right; bottom: parent.bottom; bottomMargin: 11 }
                    height: 4; radius: 2; color: "#26ffffff"
                    Rectangle { height: parent.height; radius: 2; color: "#7dd3ff"; width: parent.width * copia.parte; Behavior on width { NumberAnimation { duration: 200 } } }
                }
            }
        }

        // ---------- los últimos avisos ----------
        Repeater {
            model: panel.avisos
            delegate: Rectangle {
                id: aviso
                required property var model
                required property int index
                visible: index < panel.cabenAvisos
                Layout.fillWidth: true; implicitHeight: 48; radius: 18
                color: zonaAviso.containsMouse ? "#2affffff" : panel.tarjeta
                Behavior on color { ColorAnimation { duration: 120 } }
                Rectangle { id: punto; anchors { left: parent.left; leftMargin: 18; verticalCenter: parent.verticalCenter } width: 8; height: 8; radius: 4; color: "#a996ff" }
                Column {
                    anchors { left: punto.right; leftMargin: 14; right: equis.left; rightMargin: 8; verticalCenter: parent.verticalCenter }
                    Text { width: parent.width; elide: Text.ElideRight; textFormat: Text.PlainText; color: "white"; font.pixelSize: 13; font.weight: Font.DemiBold
                           text: panel.limpio(aviso.model.summary) || panel.limpio(aviso.model.applicationName) }
                    Text { width: parent.width; elide: Text.ElideRight; textFormat: Text.PlainText; color: "#b3ffffff"; font.pixelSize: 11
                           text: [panel.limpio(aviso.model.applicationName), panel.hace(aviso.model.created), panel.limpio(aviso.model.body)].filter(x => x !== "").join(" · ") }
                }
                MouseArea { id: zonaAviso; anchors.fill: parent; hoverEnabled: true
                            cursorShape: aviso.model.hasDefaultAction ? Qt.PointingHandCursor : Qt.ArrowCursor
                            onClicked: if (aviso.model.hasDefaultAction) panel.abrirAviso(aviso.index) }
                Item {
                    id: equis; anchors { right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter } width: 26; height: 26
                    Rectangle { anchors.fill: parent; radius: 13; color: zonaEquis.containsMouse ? "#38ffffff" : "transparent" }
                    Icono { anchors.centerIn: parent; width: 12; height: 12; nombre: "cerrar"; color: "#b3ffffff" }
                    MouseArea { id: zonaEquis; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: panel.quitarAviso(aviso.index) }
                }
            }
        }

        // ---------- temporizador ----------
        Tarjeta {
            Layout.fillWidth: true; implicitHeight: 48; clip: true
            readonly property bool enMarcha: panel.faltaTemp > 0
            Rectangle { visible: parent.enMarcha; height: parent.height; radius: 18; color: "#33ffb454"
                        width: Math.max(36, parent.width * Math.min(1, panel.duraTemp > 0 ? panel.faltaTemp / panel.duraTemp : 0)); Behavior on width { NumberAnimation { duration: 900 } } }
            Icono { id: icReloj; anchors { left: parent.left; leftMargin: 14; verticalCenter: parent.verticalCenter } width: 18; height: 18; nombre: "reloj"; color: parent.enMarcha ? "#ffb454" : "white" }
            Text { anchors { left: icReloj.right; leftMargin: 12; verticalCenter: parent.verticalCenter }
                   text: parent.enMarcha ? panel.reloj(panel.faltaTemp) : "Temporizador"; color: parent.enMarcha ? "#ffb454" : "white"
                   font.pixelSize: parent.enMarcha ? 19 : 13; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) }
            Row {
                anchors { right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter } spacing: 6
                Repeater {
                    model: panel.faltaTemp > 0 ? [["+1 min", 1], ["+5 min", 5], ["Quitar", 0]] : [["5 min", 5], ["10", 10], ["25", 25], ["60", 60]]
                    Pastilla { required property var modelData; texto: modelData[0]; onClic: panel.temporizador(modelData[1]) }
                }
            }
        }

        // ---------- volumen ----------
        Tarjeta {
            Layout.fillWidth: true; implicitHeight: 46; visible: panel.volumen >= 0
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
                BotonRedondo { icono: "fondos"; etiqueta: "Fondos" }
                BotonRedondo { icono: "eclipse"; etiqueta: "Eclipse" }
                BotonRedondo { icono: "ajustes"; etiqueta: "Ajustes" }
                BotonRedondo { icono: "bloquear"; etiqueta: "Bloquear" }
                BotonRedondo { icono: "apagar"; etiqueta: "Apagar" }
            }
        }
    }
}
