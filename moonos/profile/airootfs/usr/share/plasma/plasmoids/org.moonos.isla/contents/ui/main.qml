/*
 * Isla de MoonOS — widget para el centro de la barra de arriba (KDE Plasma 6).
 * Una píldora negra que crece para mostrar la canción que suena, el volumen cuando se cambia
 * y la batería cuando se conecta el cargador. Al pasar el puntero crece desde la barra y muestra Panel.qml: la hora y
 * cómo está el PC, la música, las copias en marcha, los últimos avisos, un temporizador, el volumen, Wi-Fi, Bluetooth y
 * accesos. Al irse el puntero se vuelve a cerrar; con un clic (o el alfiler) se queda abierta. La rueda cambia el volumen.
 * La isla abierta es una ventana propia, como la lupa del dock: nunca toma el teclado, así no interrumpe lo que se escribe.
 * El dibujo está en Isla.qml, Panel.qml y Grande.qml (la ventana); el volumen, la batería, los avisos, los sensores y las órdenes en Volumen.qml,
 * Bateria.qml, Avisos.qml, Datos.qml y Ejecutar.qml (cada uno en un Loader: si uno falla, lo demás sigue funcionando).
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
    Timer { interval: root.letraEstado === "ok" ? 400 : 1000; repeat: true; triggeredOnStart: true; running: root.playing && root.abierta; onTriggered: root.call("updatePosition") }

    // ---------- la letra (moonos-letra): solo si la persona la activó, y se busca al abrir el panel ----------
    property string letraEstado: ""
    property var letra: []
    property string letraDe: ""
    function comillas(t) { return "'" + String(t).replace(/'/g, "'\\''") + "'" }
    function buscarLetra() {
        const clave = track + "|" + artist
        if (!abierta || track === "" || artist === "") { if (track === "" || artist === "") letraEstado = ""; return }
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
        id: cargaBateria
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

    // ---------- abrir y cerrar ----------
    property bool abierta: false
    property bool fija: false                       // con un clic se queda abierta aunque el puntero se vaya
    property bool estrenada: false                  // lo de adentro se arma la primera vez que se abre
    property bool encimaPildora: false
    readonly property bool encima: encimaPildora || encimaGrande
    function abrir() { estrenada = true; ubicar(); cerrarPronto.stop(); abierta = true }
    function cerrar() { fija = false; abierta = false }
    function alternar() {                           // clic en la píldora
        if (abierta && fija) cerrar(); else { fija = true; abrir() }
    }
    Plasmoid.onActivated: root.alternar()           // con un atajo de teclado, si la persona le puso uno
    onAbiertaChanged: { if (abierta) { ahora = new Date(); leerEstado(); buscarLetra() } }
    onEncimaChanged: {
        if (encima) { cerrarPronto.stop(); if (!abierta && Plasmoid.configuration.alPasar) abrirPronto.restart() }
        else { abrirPronto.stop(); if (abierta && !fija) cerrarPronto.restart() }
    }
    onFijaChanged: if (!fija && abierta && !encima) cerrarPronto.restart()
    Timer { id: abrirPronto; interval: 180; onTriggered: root.abrir() }      // de pasada hacia otra parte no se abre
    Timer { id: cerrarPronto; interval: 420; onTriggered: root.cerrar() }    // un descuido del puntero no la cierra

    Loader { active: root.fija; source: "PantallaCompleta.qml"; onLoaded: item.tapada.connect(root.cerrar) }

    // ---------- la hora, los sensores y los avisos ----------
    property date ahora: new Date()
    Timer { interval: 1000; repeat: true; running: root.abierta || root.temporizadorFin > 0; onTriggered: { root.ahora = new Date(); root.revisarTemporizador() } }
    Loader { id: cargaDatos; active: root.abierta; source: "Datos.qml" }
    Loader { id: cargaAvisos; source: "Avisos.qml" }
    readonly property var avisosYCopias: cargaAvisos.item
    readonly property var datosItem: cargaDatos.item
    readonly property var volumenItem: cargaVolumen.item
    readonly property var bateriaItem: cargaBateria.item
    readonly property bool copiando: !!avisosYCopias && avisosYCopias.copiando > 0

    // ---------- temporizador ----------
    readonly property real temporizadorFin: Plasmoid.configuration.temporizadorFin
    readonly property real temporizadorDura: Plasmoid.configuration.temporizadorDura
    readonly property real faltaTemp: temporizadorFin > 0 ? Math.max(0, (temporizadorFin - ahora.getTime()) / 1000) : 0
    function reloj(s) {
        s = Math.max(0, Math.ceil(s)); const m = Math.floor(s / 60)
        return m >= 60 ? Math.floor(m / 60) + ":" + String(m % 60).padStart(2, "0") + " h" : m + ":" + String(s % 60).padStart(2, "0")
    }
    function ponerTemporizador(minutos) {
        const c = Plasmoid.configuration; ahora = new Date()
        if (minutos <= 0) { c.temporizadorFin = 0; c.temporizadorDura = 0; return }
        const sigue = c.temporizadorFin > ahora.getTime()
        c.temporizadorDura = (sigue ? c.temporizadorFin - ahora.getTime() : 0) + minutos * 60000
        c.temporizadorFin = ahora.getTime() + c.temporizadorDura
    }
    function revisarTemporizador() {
        if (temporizadorFin <= 0 || ahora.getTime() < temporizadorFin) return
        const tarde = ahora.getTime() - temporizadorFin
        ponerTemporizador(0)
        if (tarde > 600000) return                  // terminó hace rato, con el PC apagado
        avisar("tiempo", 1, i18n("¡Tiempo!"))
        correr("notify-send -a MoonOS -i clock -u critical '¡Tiempo!' 'Terminó el temporizador de la isla.'; pw-play /usr/share/sounds/ocean/stereo/alarm-clock-elapsed.oga")
    }
    function hacer(nombre) {
        const abrir = { "captura": "spectacle -r", "musica": "moonos-musica", "clima": "moonos-clima", "fondos": "moonos-fondos", "eclipse": "moonos-eclipse", "ajustes": "systemsettings",
                        "bloquear": "loginctl lock-session",
                        "apagar": "dbus-send --session --dest=org.kde.LogoutPrompt --type=method_call /LogoutPrompt org.kde.LogoutPrompt.promptShutDown" }
        if (nombre === "anterior") call("Previous")
        else if (nombre === "siguiente") call("Next")
        else if (nombre === "pausa") call("PlayPause")
        else if (nombre === "fijar") { if (root.fija) root.fija = false; else { root.fija = true; root.abrir() } }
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
            root.cerrar()
            correr(nombre === "captura" ? "sleep 0.4; " + abrir[nombre] : abrir[nombre])     // la captura espera a que la isla se cierre
        }
    }

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    // quien no la quiere la esconde en Bienvenida → «Hazlo tuyo» (estilos/isla.js): así no pierde su lugar al centro
    Plasmoid.status: Plasmoid.configuration.mostrar === false ? PlasmaCore.Types.HiddenStatus : PlasmaCore.Types.PassiveStatus
    preferredRepresentation: fullRepresentation
    toolTipMainText: ""
    toolTipSubText: ""

    fullRepresentation: Item {
        id: lugar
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
            extraTexto: root.extraTexto; extraNivel: root.extraNivel; extraColor: root.extraColor
        }
        Component.onCompleted: { root.pildora = isla; root.barra = Qt.binding(() => lugar.Window.window) }
        MouseArea {
            id: zona
            anchors.fill: parent; hoverEnabled: true
            acceptedButtons: Qt.LeftButton | Qt.MiddleButton
            onContainsMouseChanged: root.encimaPildora = containsMouse
            onClicked: (m) => { if (m.button === Qt.MiddleButton) root.call("PlayPause"); else root.alternar() }
            onWheel: (w) => {
                const v = cargaVolumen.item; if (!v || v.nivel < 0) return
                const n = Math.max(0, Math.min(1, v.nivel + (w.angleDelta.y > 0 ? 0.05 : -0.05)))
                v.poner(n); root.avisar("volumen", n, Math.round(n * 100) + " %")
            }
        }
    }

    // lo que está en marcha se ve a la derecha de la píldora: primero las copias, después el temporizador
    readonly property string extraTexto: copiando ? Math.round(extraNivel * 100) + " %" : faltaTemp > 0 ? reloj(faltaTemp) : ""
    readonly property real extraNivel: copiando ? Math.max(0, Math.min(1, avisosYCopias.avance)) : temporizadorDura > 0 ? faltaTemp * 1000 / temporizadorDura : 0
    readonly property color extraColor: copiando ? "#7dd3ff" : "#ffb454"

    // ---------- la isla abierta (Grande.qml): una ventana transparente donde la píldora crece hasta ser el panel ----------
    property var pildora: null
    property var barra: null
    readonly property bool encimaGrande: !!grande.item && grande.item.encima
    function ubicar() { if (grande.item) grande.item.ubicar() }
    Loader { id: grande; source: "Grande.qml"; onLoaded: item.isla = root }
}
