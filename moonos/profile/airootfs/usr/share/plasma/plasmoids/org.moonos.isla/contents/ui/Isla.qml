/*
 * La píldora de la Isla de MoonOS (solo QtQuick, sin nada de Plasma, para poder probarla aparte).
 * Tamaños: chica y quieta (una luna pequeña), mediana con la música (carátula + barras que bailan)
 * y ancha con un aviso (volumen o batería) que dura un par de segundos. Lo que está en marcha (un temporizador o una
 * copia de archivos) se ve a la derecha, con un anillo que avanza.
 */
import QtQuick
import QtQuick.Effects

Item {
    id: isla
    property real altura: 26
    property string track: ""
    property string artist: ""
    property string art: ""
    property bool playing: false
    property string avisoTipo: ""      // "", "volumen", "mudo", "cargando", "bateria", "tiempo"
    property real avisoNivel: 0        // 0..1
    property string avisoTexto: ""
    property bool encima: false        // el mouse está encima: crece un poquito
    property string extraTexto: ""     // lo que está en marcha: «4:32» o «45 %»
    property real extraNivel: 0        // 0..1
    property color extraColor: "#ffb454"

    readonly property bool hayAviso: avisoTipo !== ""
    readonly property bool hayMusica: track !== ""
    readonly property bool hayExtra: extraTexto !== "" && !hayAviso
    readonly property real alto: Math.max(18, altura - 4)
    readonly property real anchoMeta: hayAviso ? alto * 10.5
                                    : hayMusica ? Math.min(alto * 11, alto * (hayExtra ? 5.4 : 3.4) + titulo.implicitWidth)
                                    : hayExtra ? alto * 4.6 : alto * 4.4
    width: anchoMeta + (encima ? alto * 0.5 : 0)
    height: alto + (hayAviso ? 2 : 0)
    Behavior on width { SpringAnimation { spring: 3.2; damping: 0.32; epsilon: 0.3 } }
    Behavior on height { SpringAnimation { spring: 3.2; damping: 0.32; epsilon: 0.2 } }

    Rectangle {
        id: pildora
        anchors.fill: parent
        radius: height / 2
        color: "#000000"
        border.width: 1; border.color: "#1affffff"
    }

    // ---------- quieta: una luna chica ----------
    Canvas {
        id: luna
        width: isla.alto * 0.5; height: width
        anchors.centerIn: parent
        opacity: !isla.hayAviso && !isla.hayMusica && !isla.hayExtra ? 0.55 : 0
        Behavior on opacity { NumberAnimation { duration: 220 } }
        onPaint: {
            const c = getContext("2d"), w = width; c.reset()
            c.fillStyle = "#e9e4ff"; c.beginPath(); c.arc(w / 2, w / 2, w * 0.45, 0, 2 * Math.PI); c.fill()
            c.globalCompositeOperation = "destination-out"
            c.beginPath(); c.arc(w * 0.72, w * 0.36, w * 0.38, 0, 2 * Math.PI); c.fill()
        }
    }

    // ---------- música ----------
    Item {
        id: musica
        anchors.fill: parent
        opacity: isla.hayMusica && !isla.hayAviso ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 220 } }

        Item {   // carátula redonda (o una nota)
            id: caratula
            width: isla.alto - 6; height: width
            anchors { left: parent.left; leftMargin: 3; verticalCenter: parent.verticalCenter }
            Rectangle {
                anchors.fill: parent; radius: width / 2
                gradient: Gradient {
                    GradientStop { position: 0; color: "#b8a8ff" }
                    GradientStop { position: 1; color: "#5a3fd8" }
                }
                Text { anchors.centerIn: parent; text: "♪"; color: "white"; font.pixelSize: parent.height * 0.6; visible: img.status !== Image.Ready }
            }
            Image {
                id: img; anchors.fill: parent; source: isla.art; visible: false
                fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(96, 96)
            }
            MultiEffect {
                anchors.fill: img; source: img; visible: img.status === Image.Ready
                maskEnabled: true; maskSource: mascara
            }
            Item { id: mascara; anchors.fill: img; layer.enabled: true; visible: false
                Rectangle { anchors.fill: parent; radius: width / 2 } }
        }
        Text {
            id: titulo
            anchors { left: caratula.right; leftMargin: isla.alto * 0.35; right: barras.left
                      rightMargin: isla.alto * 0.35 + (isla.hayExtra ? marcha.width - barras.width : 0)
                      verticalCenter: parent.verticalCenter }
            text: isla.artist !== "" ? isla.track + "  ·  " + isla.artist : isla.track
            color: "#ffffff"; font.pixelSize: Math.round(isla.alto * 0.5); font.weight: Font.Medium
            elide: Text.ElideRight
        }
        Row {   // barras: altas mientras suena, bajitas en pausa (quietas: antes saltaban al azar
                // varias veces por segundo y hacían redibujar la barra todo el rato)
            id: barras
            opacity: isla.hayExtra ? 0 : 1
            Behavior on opacity { NumberAnimation { duration: 180 } }
            anchors { right: parent.right; rightMargin: isla.alto * 0.45; verticalCenter: parent.verticalCenter }
            spacing: 2
            Repeater {
                model: 4
                Rectangle {
                    id: b
                    width: Math.max(2, isla.alto * 0.11); radius: width / 2
                    anchors.verticalCenter: parent.verticalCenter
                    color: "#c3b1ff"
                    property real nivel: isla.playing ? [0.55, 0.95, 0.7, 0.4][index] : 0.15
                    height: isla.alto * (0.18 + 0.42 * nivel)
                    Behavior on height { NumberAnimation { duration: 170; easing.type: Easing.OutQuad } }
                }
            }
        }
    }

    // ---------- en marcha: temporizador o copia de archivos ----------
    Row {
        id: marcha
        spacing: isla.alto * 0.28
        opacity: isla.hayExtra ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 200 } }
        x: isla.hayMusica ? parent.width - width - isla.alto * 0.45 : (parent.width - width) / 2
        anchors.verticalCenter: parent.verticalCenter
        Canvas {
            width: isla.alto * 0.56; height: width
            anchors.verticalCenter: parent.verticalCenter
            property real nivel: isla.extraNivel
            property color tinta: isla.extraColor
            onNivelChanged: requestPaint()
            onTintaChanged: requestPaint()
            onPaint: {
                const c = getContext("2d"), r = width / 2; c.reset()
                c.lineWidth = Math.max(2, width * 0.17); c.lineCap = "round"
                c.strokeStyle = "#40ffffff"; c.beginPath(); c.arc(r, r, r - c.lineWidth / 2, 0, 2 * Math.PI); c.stroke()
                c.strokeStyle = tinta; c.beginPath(); c.arc(r, r, r - c.lineWidth / 2, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * Math.max(0.02, Math.min(1, nivel))); c.stroke()
            }
        }
        Text {
            anchors.verticalCenter: parent.verticalCenter
            text: isla.extraTexto; color: isla.extraColor
            font.pixelSize: Math.round(isla.alto * 0.5); font.weight: Font.DemiBold; font.features: ({ "tnum": 1 })
        }
    }

    // ---------- aviso: volumen o batería ----------
    Item {
        anchors.fill: parent
        opacity: isla.hayAviso ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 180 } }
        Canvas {
            id: icono
            width: isla.alto * 0.62; height: width
            anchors { left: parent.left; leftMargin: isla.alto * 0.5; verticalCenter: parent.verticalCenter }
            property string tipo: isla.avisoTipo
            onTipoChanged: requestPaint()
            onPaint: {
                const c = getContext("2d"), w = width, h = height; c.reset()
                c.strokeStyle = c.fillStyle = (tipo === "cargando" ? "#7dffa8" : tipo === "tiempo" ? "#ffb454" : "#ffffff")
                c.lineWidth = Math.max(1.5, w * 0.09); c.lineCap = "round"; c.lineJoin = "round"
                if (tipo === "volumen" || tipo === "mudo") {
                    c.beginPath(); c.moveTo(w * 0.08, h * 0.38); c.lineTo(w * 0.28, h * 0.38); c.lineTo(w * 0.52, h * 0.16)
                    c.lineTo(w * 0.52, h * 0.84); c.lineTo(w * 0.28, h * 0.62); c.lineTo(w * 0.08, h * 0.62); c.closePath(); c.fill()
                    if (tipo === "mudo") {
                        c.beginPath(); c.moveTo(w * 0.66, h * 0.36); c.lineTo(w * 0.92, h * 0.64)
                        c.moveTo(w * 0.92, h * 0.36); c.lineTo(w * 0.66, h * 0.64); c.stroke()
                    } else {
                        c.beginPath(); c.arc(w * 0.5, h * 0.5, w * 0.22, -0.8, 0.8); c.stroke()
                        c.beginPath(); c.arc(w * 0.5, h * 0.5, w * 0.4, -0.8, 0.8); c.stroke()
                    }
                } else if (tipo === "tiempo") {
                    c.beginPath(); c.arc(w / 2, h / 2, w * 0.38, 0, 2 * Math.PI); c.moveTo(w / 2, h * 0.28); c.lineTo(w / 2, h / 2); c.lineTo(w * 0.66, h * 0.6); c.stroke()
                } else {   // batería (con rayo si está cargando)
                    c.lineWidth = Math.max(1.2, w * 0.07)
                    c.beginPath(); c.roundedRect(w * 0.04, h * 0.26, w * 0.82, h * 0.48, w * 0.1, w * 0.1); c.stroke()
                    c.fillRect(w * 0.88, h * 0.4, w * 0.08, h * 0.2)
                    c.fillRect(w * 0.12, h * 0.34, w * 0.66 * isla.avisoNivel, h * 0.32)
                }
            }
        }
        Text {
            id: etiqueta
            anchors { left: icono.right; leftMargin: isla.alto * 0.35; verticalCenter: parent.verticalCenter }
            text: isla.avisoTexto
            color: isla.avisoTipo === "cargando" ? "#7dffa8" : isla.avisoTipo === "tiempo" ? "#ffb454" : "#ffffff"
            font.pixelSize: Math.round(isla.alto * 0.5); font.weight: Font.Medium
        }
        Rectangle {   // nivel
            anchors { left: etiqueta.right; leftMargin: isla.alto * 0.45; right: parent.right; rightMargin: isla.alto * 0.6
                      verticalCenter: parent.verticalCenter }
            height: Math.max(3, isla.alto * 0.2); radius: height / 2
            color: "#33ffffff"
            Rectangle {
                height: parent.height; radius: parent.radius
                width: parent.width * Math.max(0, Math.min(1, isla.avisoNivel))
                color: isla.avisoTipo === "cargando" ? "#7dffa8" : isla.avisoTipo === "mudo" ? "#66ffffff" : "#ffffff"
                Behavior on width { NumberAnimation { duration: 160; easing.type: Easing.OutCubic } }
            }
        }
    }
}
