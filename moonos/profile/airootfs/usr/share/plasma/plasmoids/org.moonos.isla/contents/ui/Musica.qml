/*
 * La parte de música del panel de la Isla: un disco con la carátula que gira mientras suena, el fondo con los
 * colores del álbum (la carátula desenfocada), los botones, la barra para adelantar y la letra que avanza sola.
 * Solo dibuja y avisa: «accion», «irA» (0..1) y «pedirLetra». Todo se mueve únicamente con el panel abierto.
 */
import QtQuick
import QtQuick.Layouts
import QtQuick.Effects

Item {
    id: m
    property string track
    property string artist
    property string art
    property bool playing: false
    property bool abierto: true          // el panel se está viendo
    property real progreso: 0
    property real msAhora: 0             // por dónde va la canción, en milisegundos
    property string tiempo
    property string falta
    property string letraEstado: ""      // "", buscando, apagada, ok, simple, nada, sin-internet
    property var letra: []               // [[ms, "texto"], …]
    signal accion(string nombre)
    signal irA(real parte)
    signal pedirLetra()

    readonly property bool conLetra: letraEstado === "ok" && letra.length > 0
    readonly property int linea: {       // la última línea que ya empezó
        if (!conLetra) return -1;
        let a = 0, b = letra.length - 1, r = -1;
        while (a <= b) { const c = (a + b) >> 1; if (letra[c][0] <= msAhora + 180) { r = c; a = c + 1; } else b = c - 1; }
        return r;
    }
    implicitHeight: arriba.height + 28 + (zonaLetra.visible ? zonaLetra.height + 8 : 0)
    Behavior on implicitHeight { NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }

    // ---- fondo: la carátula muy desenfocada, con las esquinas redondas ----
    Rectangle { anchors.fill: parent; radius: 20; gradient: Gradient { GradientStop { position: 0; color: "#4a35b8" } GradientStop { position: 1; color: "#1a1240" } } }
    Image { id: grande; anchors.fill: parent; source: m.art; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(160, 160); asynchronous: true; visible: false }
    Item { id: forma; anchors.fill: parent; visible: false; layer.enabled: true; Rectangle { anchors.fill: parent; radius: 20; antialiasing: true } }
    MultiEffect {
        anchors.fill: parent; source: grande; visible: grande.status === Image.Ready
        blurEnabled: true; blur: 1; blurMax: 64; saturation: .2; autoPaddingEnabled: false
        maskEnabled: true; maskSource: forma; maskThresholdMin: .5; maskSpreadAtMin: 1
    }
    Rectangle { anchors.fill: parent; radius: 20; color: "#000000"; opacity: .44 }
    Rectangle { anchors.fill: parent; radius: 20; color: "transparent"; border.width: 1; border.color: "#24ffffff" }

    Item {
        id: arriba
        x: 14; y: 14; width: parent.width - 28; height: 124
        // ---- el disco ----
        Item {
            id: disco
            width: 124; height: 124
            RotationAnimator on rotation { from: disco.rotation; to: disco.rotation + 360; duration: 9000; loops: Animation.Infinite; running: m.playing && m.abierto && m.visible }
            Canvas {
                anchors.fill: parent
                onPaint: {
                    const c = getContext("2d"), r = width / 2; c.reset();
                    c.fillStyle = "#0d0d10"; c.beginPath(); c.arc(r, r, r - 1, 0, 6.2832); c.fill();
                    c.lineWidth = .8;
                    for (let k = r * .62; k < r - 3; k += 3) { c.strokeStyle = "rgba(255,255,255," + (.05 + .04 * ((k | 0) % 3)) + ")"; c.beginPath(); c.arc(r, r, k, 0, 6.2832); c.stroke(); }
                    const g = c.createConicalGradient(r, r, .6);       // brillo del vinilo
                    for (const [p, a] of [[0, .16], [.09, 0], [.41, 0], [.5, .16], [.59, 0], [.91, 0], [1, .16]]) g.addColorStop(p, "rgba(255,255,255," + a + ")");
                    c.fillStyle = g; c.beginPath(); c.arc(r, r, r - 1, 0, 6.2832); c.fill();
                }
            }
            Item {
                anchors.centerIn: parent; width: 76; height: 76
                Rectangle { anchors.fill: parent; radius: width / 2; gradient: Gradient { GradientStop { position: 0; color: "#b8a8ff" } GradientStop { position: 1; color: "#5a3fd8" } }
                            Icono { anchors.centerIn: parent; width: 28; height: 28; nombre: "musica"; visible: tapa.status !== Image.Ready } }
                Image { id: tapa; anchors.fill: parent; source: m.art; fillMode: Image.PreserveAspectCrop; visible: false; sourceSize: Qt.size(192, 192); asynchronous: true }
                Item { id: redondo; anchors.fill: parent; layer.enabled: true; visible: false; Rectangle { anchors.fill: parent; radius: width / 2 } }
                MultiEffect { anchors.fill: parent; source: tapa; visible: tapa.status === Image.Ready; maskEnabled: true; maskSource: redondo; maskThresholdMin: .5; maskSpreadAtMin: 1 }
                Rectangle { anchors.centerIn: parent; width: 14; height: 14; radius: 7; color: "#101014"; border.width: 2; border.color: "#59ffffff" }
            }
        }
        ColumnLayout {
            anchors { left: disco.right; leftMargin: 16; right: parent.right; top: parent.top; bottom: parent.bottom }
            spacing: 2
            Text { Layout.fillWidth: true; Layout.topMargin: 4; elide: Text.ElideRight; color: "white"; font.pixelSize: 17; font.weight: Font.Bold; text: m.track }
            Text { Layout.fillWidth: true; elide: Text.ElideRight; color: "#c8ffffff"; font.pixelSize: 13; text: m.artist }
            Item { Layout.fillHeight: true }
            Row {
                Layout.alignment: Qt.AlignHCenter; spacing: 14
                Repeater {
                    model: [["anterior", 20, 36], [m.playing ? "pausa" : "play", 22, 46], ["siguiente", 20, 36]]
                    Item {
                        required property var modelData
                        required property int index
                        width: modelData[2]; height: 46
                        Rectangle {
                            anchors.centerIn: parent; width: parent.modelData[2]; height: width; radius: width / 2
                            color: parent.index === 1 ? "#ffffff" : zb.containsMouse ? "#33ffffff" : "transparent"
                            scale: zb.pressed ? .88 : zb.containsMouse && parent.index === 1 ? 1.06 : 1
                            Behavior on scale { SpringAnimation { spring: 5; damping: .28; epsilon: .002 } }
                            Icono { anchors.centerIn: parent; width: modelData[1]; height: width; nombre: modelData[0]; color: index === 1 ? "#17141f" : "white" }
                        }
                        MouseArea { id: zb; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                                    onClicked: m.accion(parent.modelData[0] === "play" ? "pausa" : parent.modelData[0]) }
                    }
                }
            }
            Item { Layout.fillHeight: true }
            Item {      // la barra: con un clic se adelanta
                visible: m.tiempo !== ""; Layout.fillWidth: true; implicitHeight: 26
                Rectangle {
                    id: riel; y: 4; width: parent.width; height: zr.containsMouse ? 6 : 4; radius: 3; color: "#40ffffff"
                    Behavior on height { NumberAnimation { duration: 120 } }
                    Rectangle { height: parent.height; radius: 3; color: "white"; width: parent.width * Math.max(0, Math.min(1, m.progreso)); Behavior on width { NumberAnimation { duration: 380 } } }
                }
                MouseArea { id: zr; y: -4; width: parent.width; height: 18; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: e => m.irA(e.x / width) }
                Text { y: 13; text: m.tiempo; color: "#b3ffffff"; font.pixelSize: 10; font.features: ({ "tnum": 1 }) }
                Text { y: 13; anchors.right: parent.right; text: m.falta; color: "#b3ffffff"; font.pixelSize: 10; font.features: ({ "tnum": 1 }) }
            }
        }
    }

    // ---- la letra ----
    Item {
        id: zonaLetra
        x: 18; y: arriba.y + arriba.height + 10; width: parent.width - 36
        visible: m.letraEstado !== ""
        height: m.conLetra || m.letraEstado === "simple" ? 108 : 30
        clip: true
        ListView {
            id: lista
            anchors.fill: parent; visible: m.conLetra
            model: m.conLetra ? m.letra : []
            interactive: false; spacing: 7
            preferredHighlightBegin: 28; preferredHighlightEnd: 28; highlightRangeMode: ListView.StrictlyEnforceRange
            highlightMoveDuration: 520; highlightResizeDuration: 0; highlightFollowsCurrentItem: true
            currentIndex: Math.max(0, m.linea)
            header: Item { height: 28 }
            footer: Item { height: 80 }
            delegate: Text {
                required property var modelData
                required property int index
                readonly property bool aqui: index === m.linea
                width: lista.width; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight
                text: modelData[1] || "♪"; color: "white"; font.pixelSize: 17; font.weight: Font.Bold
                transformOrigin: Item.Left
                opacity: aqui ? 1 : index < m.linea ? .28 : .45
                scale: aqui ? 1 : .88
                Behavior on opacity { NumberAnimation { duration: 320 } }
                Behavior on scale { NumberAnimation { duration: 420; easing.type: Easing.OutBack } }
            }
        }
        Flickable {      // letra sin tiempos: se lee con la rueda
            anchors.fill: parent; visible: m.letraEstado === "simple"; contentHeight: simple.implicitHeight; boundsBehavior: Flickable.StopAtBounds
            Text { id: simple; width: parent.width; wrapMode: Text.WordWrap; color: "#e6ffffff"; font.pixelSize: 14; lineHeight: 1.25; text: m.letraEstado === "simple" ? m.letra.map(l => l[1]).join("\n") : "" }
        }
        Text {
            anchors.centerIn: parent; visible: text !== ""; color: zl.enabled && zl.containsMouse ? "#ffffff" : "#c0ffffff"; font.pixelSize: 12; font.underline: zl.enabled && zl.containsMouse
            text: ({ "apagada": "Mostrar la letra de las canciones (se busca en internet)", "buscando": "Buscando la letra…", "nada": "No encontré la letra de esta canción",
                     "sin-internet": "Sin internet para buscar la letra" })[m.letraEstado] ?? ""
            MouseArea { id: zl; anchors.fill: parent; anchors.margins: -6; enabled: m.letraEstado === "apagada"; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: m.pedirLetra() }
        }
    }
}
