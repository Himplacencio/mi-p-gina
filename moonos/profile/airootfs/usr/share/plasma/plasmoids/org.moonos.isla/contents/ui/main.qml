/*
 * Isla de MoonOS — widget para el centro de la barra de arriba (KDE Plasma 6).
 * Una píldora negra que crece para mostrar la canción que suena, el volumen cuando se cambia
 * y la batería cuando se conecta el cargador. Con un clic abre un panel (Panel.qml) con la música,
 * el volumen, Wi-Fi, Bluetooth y accesos rápidos (captura, Música, Clima, Ajustes, bloquear y apagar).
 * El dibujo está en Isla.qml y Panel.qml; el volumen, la batería y las órdenes en Volumen.qml,
 * Bateria.qml y Ejecutar.qml (cada uno en un Loader: si uno falla, lo demás sigue funcionando).
 */
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root

    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    readonly property string track: player ? (player.track || "") : ""
    readonly property string artist: player ? (player.artist || "") : ""
    readonly property string art: player ? (player.artUrl || "") : ""
    readonly property real lengthUs: player ? (player.length || 0) : 0
    readonly property real positionUs: player ? (player.position || 0) : 0
    readonly property bool playing: !!player && (player.playbackStatus === Mpris.PlaybackStatus.Playing
                                                 || player.playbackStatus === 2)
    function fmt(us) {
        const s = Math.max(0, Math.round(us / 1000000))
        return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0")
    }
    function call(name) { if (player && typeof player[name] === "function") player[name]() }
    Timer { interval: root.letraEstado === "ok" ? 400 : 1000; repeat: true; triggeredOnStart: true; running: root.playing && root.expanded; onTriggered: root.call("updatePosition") }

    // ---------- la letra (moonos-letra): solo si la persona la activó, y se busca al abrir el panel ----------
    property string letraEstado: ""
    property var letra: []
    property string letraDe: ""
    function comillas(t) { return "'" + String(t).replace(/'/g, "'\\''") + "'" }
    function buscarLetra() {
        const clave = track + "|" + artist
        if (!expanded || track === "" || artist === "") { if (track === "" || artist === "") letraEstado = ""; return }
        if (clave === letraDe && letraEstado !== "apagada" && letraEstado !== "sin-internet") return
        letraDe = clave; letra = []; letraEstado = "buscando"
        correr("moonos-letra --cancion=" + comillas(track) + " --artista=" + comillas(artist) + " --album=" + comillas(player.album || "")
               + " --segundos=" + Math.round(lengthUs / 1000000), function (s) {
            if (root.letraDe !== clave) return
            let d = { estado: "", lineas: [] }
            try { d = JSON.parse(s) } catch (e) {}
            root.letra = d.lineas || []; root.letraEstado = d.estado || "" })
    }
    onTrackChanged: esperaLetra.restart()
    onArtistChanged: esperaLetra.restart()
    Timer { id: esperaLetra; interval: 300; onTriggered: root.buscarLetra() }      // el título y el artista no siempre cambian a la vez

    // ---------- avisos (duran 2,2 s) ----------
    property string avisoTipo: ""
    property real avisoNivel: 0
    property string avisoTexto: ""
    function avisar(tipo, nivel, texto) {
        avisoTipo = tipo; avisoNivel = nivel; avisoTexto = texto; finAviso.restart()
    }
    Timer { id: finAviso; interval: 2200; onTriggered: root.avisoTipo = "" }
    Loader {
        id: cargaVolumen
        source: "Volumen.qml"
        onLoaded: item.cambio.connect(function (nivel, mudo) {
            root.avisar(mudo ? "mudo" : "volumen", nivel, mudo ? i18n("Silencio") : Math.round(nivel * 100) + " %")
        })
    }
    Loader {
        source: "Bateria.qml"
        onLoaded: item.cambio.connect(function (cargando, nivel) {
            root.avisar(cargando ? "cargando" : "bateria", nivel,
                        (cargando ? i18n("Cargando") : i18n("Batería")) + " · " + Math.round(nivel * 100) + " %")
        })
    }

    Loader { id: ejecutar; source: "Ejecutar.qml" }
    function correr(orden, alTerminar) { if (ejecutar.item) ejecutar.item.correr(orden, alTerminar) }

    // ---------- Wi-Fi y Bluetooth: se leen al abrir el panel ----------
    property var wifi: undefined
    property var bluetooth: undefined
    function leerEstado() {
        // null = el equipo no tiene Wi-Fi o Bluetooth (el panel dice «No disponible»)
        correr("nmcli -t -f TYPE device 2>/dev/null | grep -qx wifi && nmcli radio wifi || echo ninguno", function (salida) {
            root.wifi = salida.indexOf("enabled") >= 0 ? true : salida.indexOf("disabled") >= 0 ? false : null })
        correr("timeout 3 bluetoothctl show 2>&1 || true", function (salida) {
            root.bluetooth = /Powered: yes/.test(salida) ? true : /Powered: no/.test(salida) ? false : null })
    }
    onExpandedChanged: () => { if (root.expanded) { leerEstado(); buscarLetra() } }
    function hacer(nombre) {
        const abrir = { "captura": "spectacle -r", "musica": "moonos-musica", "clima": "moonos-clima", "ajustes": "systemsettings",
                        "bloquear": "loginctl lock-session",
                        "apagar": "dbus-send --session --dest=org.kde.LogoutPrompt --type=method_call /LogoutPrompt org.kde.LogoutPrompt.promptShutDown" }
        if (nombre === "anterior") call("Previous")
        else if (nombre === "siguiente") call("Next")
        else if (nombre === "pausa") call("PlayPause")
        else if (nombre === "mudo") { if (cargaVolumen.item) cargaVolumen.item.alternarMudo() }
        else if (nombre === "wifi") {
            if (root.wifi === null) return
            const on = root.wifi !== true; root.wifi = on
            correr("nmcli radio wifi " + (on ? "on" : "off"), function () { leerEstado() })
        } else if (nombre === "bluetooth") {
            if (root.bluetooth === null) return
            const on = root.bluetooth !== true; root.bluetooth = on
            correr((on ? "rfkill unblock bluetooth; " : "") + "bluetoothctl power " + (on ? "on" : "off"), function () { leerEstado() })
        } else if (abrir[nombre]) {
            root.expanded = false
            correr(abrir[nombre])
        }
    }

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    // quien no la quiere la esconde en Bienvenida → «Hazlo tuyo» (estilos/isla.js): así no pierde su lugar al centro
    Plasmoid.status: Plasmoid.configuration.mostrar === false ? PlasmaCore.Types.HiddenStatus : PlasmaCore.Types.PassiveStatus
    preferredRepresentation: compactRepresentation
    toolTipMainText: track !== "" ? track : i18n("Isla de MoonOS")
    toolTipSubText: track !== "" ? artist : i18n("Muestra la música, el volumen y la batería")

    compactRepresentation: Item {
        Layout.minimumWidth: isla.width + 4
        Layout.preferredWidth: isla.width + 4
        Layout.maximumWidth: isla.width + 4
        Layout.fillHeight: true
        Isla {
            id: isla
            anchors.centerIn: parent
            altura: parent.height
            track: root.track; artist: root.artist; art: root.art; playing: root.playing
            avisoTipo: root.avisoTipo; avisoNivel: root.avisoNivel; avisoTexto: root.avisoTexto
            encima: zona.containsMouse
        }
        MouseArea {
            id: zona
            anchors.fill: parent; hoverEnabled: true
            acceptedButtons: Qt.LeftButton | Qt.MiddleButton
            onClicked: (m) => { if (m.button === Qt.MiddleButton) root.call("PlayPause"); else root.expanded = !root.expanded }
        }
    }

    // ---------- al hacer clic: el panel con la música, el volumen, Wi-Fi, Bluetooth y accesos ----------
    fullRepresentation: Item {
        Layout.preferredWidth: panel.implicitWidth
        Layout.preferredHeight: panel.implicitHeight
        Layout.minimumWidth: panel.implicitWidth
        Layout.minimumHeight: panel.implicitHeight
        Layout.maximumWidth: panel.implicitWidth
        Layout.maximumHeight: panel.implicitHeight
        Panel {
            id: panel
            anchors.fill: parent
            conFondo: false
            track: root.track; artist: root.artist; art: root.art; playing: root.playing
            progreso: root.lengthUs > 0 ? root.positionUs / root.lengthUs : 0
            tiempo: root.lengthUs > 0 ? root.fmt(root.positionUs) : ""
            falta: root.lengthUs > 0 ? "-" + root.fmt(root.lengthUs - root.positionUs) : ""
            msAhora: root.positionUs / 1000; abierto: root.expanded
            letraEstado: root.letraEstado; letra: root.letra
            onIrA: (parte) => { if (root.player && root.lengthUs > 0) { root.player.position = Math.round(parte * root.lengthUs); root.call("updatePosition") } }
            onPedirLetra: root.correr("moonos-letra --activar", function () { root.buscarLetra() })
            volumen: cargaVolumen.item ? cargaVolumen.item.nivel : -1
            mudo: cargaVolumen.item ? cargaVolumen.item.mudo : false
            wifi: root.wifi; bluetooth: root.bluetooth
            onAccion: (nombre) => root.hacer(nombre)
            onVolumenPedido: (nivel) => { if (cargaVolumen.item) cargaVolumen.item.poner(nivel) }
        }
    }
}
