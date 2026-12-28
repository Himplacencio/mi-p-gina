/*
 * Centro de control de MoonOS (barra de arriba, al lado de la hora), como en macOS.
 * El ícono son dos interruptores; con un clic abre Centro.qml con Wi-Fi, Bluetooth, modo avión, la música,
 * modo oscuro, bloquear, pantallas, apagar, «No molestar», el brillo y el sonido. Arriba tiene pestañas:
 * Controles (Centro.qml), Monitor (Monitor.qml) y Juegos (Juegos.qml). Con «pildoras» también muestra en la barra
 * la memoria usada y la temperatura (los números los da Sensores.qml, que solo existe mientras se mira).
 * Las órdenes van por Ejecutar.qml; el volumen y «No molestar» por sus módulos de Plasma (cada uno en un
 * Loader: si alguno falta, el resto sigue funcionando). El brillo lo lee y lo cambia moonos-brillo.
 */
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root

    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    function call(name) { if (player && typeof player[name] === "function") player[name]() }

    Loader { id: cargaVolumen; source: "Volumen.qml" }
    Loader { id: cargaNoMolestar; source: "NoMolestar.qml" }
    Loader { id: ejecutar; source: "Ejecutar.qml" }
    property int pestana: 0
    readonly property bool pildoras: Plasmoid.configuration.pildoras
    readonly property bool mirando: expanded && pestana > 0
    Loader { id: cargaSensores; active: root.pildoras || root.mirando; source: "Sensores.qml"
             Binding { target: cargaSensores.item; property: "todo"; value: root.mirando; when: cargaSensores.item !== null }
             Binding { target: cargaSensores.item; property: "cada"; value: root.mirando ? 1500 : 4000; when: cargaSensores.item !== null } }
    readonly property var sensores: cargaSensores.item
    function correr(orden, alTerminar) { if (ejecutar.item) ejecutar.item.correr(orden, alTerminar) }

    // ---------- estado: se lee al abrir el panel ----------
    property var wifi: undefined
    property string red: ""
    property var bluetooth: undefined
    property bool avion: false
    property bool oscuro: true
    property real brillo: -1
    property bool modoJuego: false
    property bool callado: false          // «No molestar» lo puso el modo juego (y lo saca al terminar)
    function leerEstado() {
        correr("systemctl --user is-active moonos-modo-juego.service", function (s) { root.modoJuego = s.trim() === "active" })
        // null = el equipo no tiene Wi-Fi o Bluetooth (dice «No disponible»)
        correr("nmcli -t -f TYPE device 2>/dev/null | grep -qx wifi && nmcli radio wifi || echo ninguno", function (s) {
            root.wifi = s.indexOf("enabled") >= 0 ? true : s.indexOf("disabled") >= 0 ? false : null })
        correr("nmcli -t -f ACTIVE,SSID device wifi list --rescan no 2>/dev/null | sed -n 's/^yes://p' | head -1", function (s) {
            root.red = s.trim() })
        correr("timeout 3 bluetoothctl show 2>&1 || true", function (s) {
            root.bluetooth = /Powered: yes/.test(s) ? true : /Powered: no/.test(s) ? false : null })
        // modo avión: todas las radios bloqueadas
        correr("rfkill -n -o SOFT 2>/dev/null", function (s) {
            const l = s.split("\n").filter(x => x.trim() !== "")
            root.avion = l.length > 0 && l.every(x => x.trim() === "blocked") })
        correr("kreadconfig6 --file kdeglobals --group General --key ColorScheme", function (s) {
            const n = s.trim(); root.oscuro = n === "" || n === "MoonOS" || /dark|oscur|night|noche/i.test(n) })
        correr("moonos-brillo", function (s) {
            const p = s.trim().split(" ")
            root.brillo = p.length === 2 && Number(p[1]) > 0 ? Number(p[0]) / Number(p[1]) : -1 })
    }
    onExpandedChanged: () => { if (root.expanded) leerEstado() }

    Timer { id: pausaBrillo; interval: 120; property real valor: -1
            onTriggered: root.correr("moonos-brillo " + valor.toFixed(3)) }

    function hacer(nombre) {
        const abrir = {
            "bloquear": "loginctl lock-session",
            "apagar": "dbus-send --session --dest=org.kde.LogoutPrompt --type=method_call /LogoutPrompt org.kde.LogoutPrompt.promptShutDown",
            "pantallas": "/usr/local/bin/moonos-pantallas",
            "sonido": "kcmshell6 kcm_pulseaudio",
            "procesos": "plasma-systemmonitor",
            "barrajuego": "/usr/local/bin/moonos-barra-juego",
            "clip": "/usr/local/bin/moonos-barra-juego --clip",
            "grabar": "sleep 0.5; /usr/local/bin/moonos-barra-juego --grabar",
            "captura": "sleep 0.5; /usr/local/bin/moonos-barra-juego --captura",
            "turbo": "/usr/local/bin/moonos-turbo",
            "matar": "sleep 0.3; busctl --user call org.kde.KWin /KWin org.kde.KWin killWindow",
            "editar": "systemsettings"
        }
        if (nombre === "anterior") call("Previous")
        else if (nombre === "siguiente") call("Next")
        else if (nombre === "pausa") call("PlayPause")
        else if (nombre === "wifi") {
            if (root.wifi === null) return
            const on = root.wifi !== true; root.wifi = on
            correr("nmcli radio wifi " + (on ? "on" : "off"), function () { leerEstado() })
        } else if (nombre === "bluetooth") {
            if (root.bluetooth === null) return
            const on = root.bluetooth !== true; root.bluetooth = on
            correr((on ? "rfkill unblock bluetooth; " : "") + "bluetoothctl power " + (on ? "on" : "off"), function () { leerEstado() })
        } else if (nombre === "avion") {
            const on = !root.avion; root.avion = on
            if (on) { root.wifi = root.wifi === null ? null : false; root.bluetooth = root.bluetooth === null ? null : false }
            correr(on ? "nmcli radio all off; rfkill block all" : "rfkill unblock all; nmcli radio all on",
                   function () { leerEstado() })
        } else if (nombre === "oscuro") {
            const on = !root.oscuro; root.oscuro = on
            // con el Estilo Noche puesto, el oscuro es el gris y negro de ese estilo
            correr(on ? "if [ -f \"${XDG_CONFIG_HOME:-$HOME/.config}/moonos-estilo-noche\" ]; then plasma-apply-colorscheme MoonOSNoche; else plasma-apply-colorscheme MoonOS; fi"
                      : "plasma-apply-colorscheme BreezeLight")
        } else if (nombre === "modojuego") {
            // GameMode queda pedido mientras viva este servicio (energía al máximo, sin indexar archivos)
            const on = !root.modoJuego, nm = cargaNoMolestar.item; root.modoJuego = on
            correr(on ? "systemd-run --user --collect --quiet -p KillSignal=SIGINT --unit=moonos-modo-juego gamemoded -r" : "systemctl --user stop moonos-modo-juego.service",
                   function () { leerEstado() })
            if (on && nm && !nm.activo) { nm.alternar(); root.callado = true }
            else if (!on && nm && nm.activo && root.callado) { nm.alternar(); root.callado = false }
        } else if (nombre === "nomolestar") {
            if (cargaNoMolestar.item) cargaNoMolestar.item.alternar()
        } else if (abrir[nombre]) {
            root.expanded = false
            correr(abrir[nombre])
        }
    }

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: compactRepresentation
    toolTipMainText: i18n("Centro de control")
    toolTipSubText: i18n("Wi-Fi, Bluetooth, música, brillo y sonido")

    // ---------- en la barra: la memoria y la temperatura (si se piden) y el ícono, dos interruptores ----------
    component Pildora: Rectangle {
        id: p
        property url icono
        property string valor
        property string largo             // el texto más ancho posible: así la barra no se mueve cuando cambia el número
        property real alto: 24
        height: Math.round(alto * 0.8); radius: Math.round(height * 0.36)
        width: Math.round(height * 0.62) + mide.advanceWidth + height * 0.75
        color: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, zp.containsMouse ? 0.22 : 0.12)
        Behavior on color { ColorAnimation { duration: 140 } }
        TextMetrics { id: mide; font: numero.font; text: p.largo }
        Kirigami.Icon {
            anchors.left: parent.left; anchors.leftMargin: Math.round(p.height * 0.28); anchors.verticalCenter: parent.verticalCenter
            width: Math.round(p.height * 0.64); height: width; source: p.icono; isMask: true; color: Kirigami.Theme.textColor
        }
        Text {
            id: numero
            anchors.right: parent.right; anchors.rightMargin: Math.round(p.height * 0.32); anchors.verticalCenter: parent.verticalCenter
            text: p.valor; color: Kirigami.Theme.textColor
            font.pixelSize: Math.max(9, Math.round(p.height * 0.62)); font.weight: Font.Medium; font.features: ({ "tnum": 1 })
        }
        MouseArea { id: zp; anchors.fill: parent; hoverEnabled: true
                    onClicked: { const abre = !root.expanded || root.pestana !== 1; root.pestana = 1; root.expanded = abre } }
    }
    compactRepresentation: RowLayout {
        id: barra
        spacing: Math.round(height * 0.22)
        Pildora {
            visible: root.pildoras && root.sensores !== null && root.sensores.ramUsada > 0
            alto: barra.height; icono: Qt.resolvedUrl("../iconos/memoria.svg"); largo: "88,8 GB"
            valor: visible ? (root.sensores.ramUsada / 1073741824).toLocaleString(Qt.locale(), "f", 1) + " GB" : ""
        }
        Pildora {
            visible: root.pildoras && root.sensores !== null && root.sensores.tempCpu > 0
            alto: barra.height; icono: Qt.resolvedUrl("../iconos/temperatura.svg"); largo: "88 °C"
            valor: visible ? Math.round(root.sensores.tempCpu) + " °C" : ""
        }
        MouseArea {
            id: zona
            Layout.fillHeight: true
            Layout.preferredWidth: Math.round(barra.height * 1.05)
            hoverEnabled: true
            onClicked: { if (!root.expanded) root.pestana = 0; root.expanded = !root.expanded }
            Rectangle {
                anchors.centerIn: parent
                width: Math.round(parent.height * 0.95); height: Math.round(parent.height * 0.8)
                radius: Math.round(height * 0.3)
                color: root.expanded || zona.containsMouse ? Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g,
                                                                      Kirigami.Theme.textColor.b, 0.15) : "transparent"
            }
            Column {
                anchors.centerIn: parent
                spacing: Math.max(2, Math.round(zona.height * 0.09))
                Repeater {
                    model: [true, false]
                    Rectangle {
                        required property bool modelData
                        width: Math.round(zona.height * 0.62); height: Math.max(5, Math.round(zona.height * 0.22))
                        radius: height / 2
                        color: "transparent"
                        border.color: Kirigami.Theme.textColor; border.width: Math.max(1, Math.round(zona.height * 0.05))
                        Rectangle {
                            width: parent.height - 2 * parent.border.width - 2; height: width; radius: width / 2
                            anchors.verticalCenter: parent.verticalCenter
                            x: modelData ? parent.border.width + 1 : parent.width - width - parent.border.width - 1
                            color: Kirigami.Theme.textColor
                        }
                    }
                }
            }
        }
    }

    fullRepresentation: Item {
        id: todo
        readonly property int u: Kirigami.Units.gridUnit
        readonly property int sep: Math.round(u * 0.5)
        readonly property int altoPestanas: Math.round(u * 1.9)
        readonly property color texto: Kirigami.Theme.textColor
        Layout.preferredWidth: panel.implicitWidth
        Layout.preferredHeight: panel.implicitHeight + altoPestanas + sep
        Layout.minimumWidth: Layout.preferredWidth
        Layout.minimumHeight: Layout.preferredHeight
        Layout.maximumWidth: Layout.preferredWidth
        Layout.maximumHeight: Layout.preferredHeight
        // las tres páginas van una al lado de la otra y se deslizan
        property real va: root.pestana
        Behavior on va { SpringAnimation { spring: 4.4; damping: 0.46; epsilon: 0.001 } }

        Rectangle {      // las pestañas, con una pastilla que se desliza
            id: pestanas
            x: todo.sep; y: todo.sep; width: parent.width - 2 * todo.sep; height: todo.altoPestanas
            radius: height / 2; color: Qt.rgba(todo.texto.r, todo.texto.g, todo.texto.b, 0.08)
            readonly property var nombres: [i18n("Controles"), i18n("Monitor"), i18n("Juegos")]
            readonly property real paso: (width - 6) / 3
            Rectangle {
                x: 3 + pestanas.paso * Math.max(-0.02, Math.min(2.02, todo.va)); y: 3; width: pestanas.paso; height: parent.height - 6; radius: height / 2
                color: Qt.rgba(todo.texto.r, todo.texto.g, todo.texto.b, 0.17)
            }
            Repeater {
                model: 3
                MouseArea {
                    required property int index
                    x: 3 + index * pestanas.paso; width: pestanas.paso; height: parent.height
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.pestana = index
                    Text {
                        anchors.centerIn: parent; text: pestanas.nombres[parent.index]; color: todo.texto
                        opacity: root.pestana === parent.index ? 1 : 0.62
                        Behavior on opacity { NumberAnimation { duration: 180 } }
                        font.pixelSize: Math.round(todo.u * 0.68); font.weight: root.pestana === parent.index ? Font.DemiBold : Font.Normal
                    }
                }
            }
        }
        Item {
            id: paginas
            anchors.left: parent.left; anchors.right: parent.right; anchors.top: pestanas.bottom; anchors.bottom: parent.bottom
            clip: true
            WheelHandler {      // con dos dedos hacia el lado también se cambia
                orientation: Qt.Horizontal; property real junta: 0
                onWheel: e => { junta += e.angleDelta.x; if (Math.abs(junta) > 160) { root.pestana = Math.max(0, Math.min(2, root.pestana - Math.sign(junta))); junta = 0 } }
            }
            component Pagina: Item {
                property int cual: 0
                readonly property real d: cual - todo.va
                width: paginas.width; height: paginas.height
                x: d * width; visible: Math.abs(d) < 0.99
                opacity: 1 - Math.min(1, Math.abs(d) * 1.2)
                scale: 1 - 0.05 * Math.min(1, Math.abs(d))
            }
            Pagina {
                cual: 0
                Centro {
                    id: panel
                    anchors.fill: parent
                    wifi: root.wifi; red: root.red; bluetooth: root.bluetooth; avion: root.avion; oscuro: root.oscuro
                    noMolestar: cargaNoMolestar.item ? cargaNoMolestar.item.activo : undefined
                    brillo: root.brillo
                    volumen: cargaVolumen.item ? cargaVolumen.item.nivel : -1
                    mudo: cargaVolumen.item ? cargaVolumen.item.mudo : false
                    salida: cargaVolumen.item ? cargaVolumen.item.salida : ""
                    track: root.player ? (root.player.track || "") : ""
                    artist: root.player ? (root.player.artist || "") : ""
                    art: root.player ? (root.player.artUrl || "") : ""
                    playing: !!root.player && (root.player.playbackStatus === Mpris.PlaybackStatus.Playing || root.player.playbackStatus === 2)
                    onAccion: (nombre) => root.hacer(nombre)
                    onVolumenPedido: (nivel) => { if (cargaVolumen.item) cargaVolumen.item.poner(nivel) }
                    onBrilloPedido: (nivel) => { root.brillo = nivel; pausaBrillo.valor = nivel; pausaBrillo.restart() }
                }
            }
            Pagina {
                cual: 1
                Loader {
                    id: cMonitor
                    anchors.fill: parent; anchors.margins: todo.sep
                    active: root.pestana === 1 || status === Loader.Ready
                    source: "Monitor.qml"
                    Binding { target: cMonitor.item; property: "datos"; value: root.sensores; when: cMonitor.item !== null }
                    Binding { target: cMonitor.item; property: "activo"; value: root.expanded && root.pestana === 1; when: cMonitor.item !== null }
                    Connections { target: cMonitor.item; function onAccion(nombre) { root.hacer(nombre) } }
                }
            }
            Pagina {
                cual: 2
                Loader {
                    id: cJuegos
                    anchors.fill: parent; anchors.margins: todo.sep
                    active: root.pestana === 2 || status === Loader.Ready
                    source: "Juegos.qml"
                    Binding { target: cJuegos.item; property: "datos"; value: root.sensores; when: cJuegos.item !== null }
                    Binding { target: cJuegos.item; property: "activo"; value: root.expanded && root.pestana === 2; when: cJuegos.item !== null }
                    Binding { target: cJuegos.item; property: "modoJuego"; value: root.modoJuego; when: cJuegos.item !== null }
                    Connections { target: cJuegos.item; function onAccion(nombre) { root.hacer(nombre) } }
                }
            }
        }
    }
}
