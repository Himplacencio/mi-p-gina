/* Qué está sonando y su letra (no dibuja nada). */
import QtQuick
import org.kde.plasma.private.mpris as Mpris
import org.kde.plasma.plasma5support as P5Support

Item {
    id: m
    property bool conLetra: true
    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    readonly property string cancion: player ? (player.track || "") : ""
    readonly property string artista: player ? (player.artist || "") : ""
    readonly property string arte: player ? (player.artUrl || "") : ""
    readonly property bool suena: !!player && cancion !== "" && (player.playbackStatus === Mpris.PlaybackStatus.Playing || player.playbackStatus === 2)
    property var letra: []
    property int linea: -1

    function cual() {
        if (!letra.length || !player) { linea = -1; return; }
        const t = (player.position || 0) / 1000 + 180;
        let r = -1;
        for (let i = 0; i < letra.length && letra[i][0] <= t; i++) r = i;
        linea = r;
    }
    Timer { interval: 400; repeat: true; running: m.suena && m.letra.length > 0; triggeredOnStart: true; onTriggered: { if (m.player && m.player.updatePosition) m.player.updatePosition(); m.cual(); } }

    function comillas(t) { return "'" + String(t).replace(/'/g, "'\\''") + "'" }
    readonly property string clave: suena && conLetra ? cancion + "|" + artista : ""
    onClaveChanged: { letra = []; linea = -1; if (clave !== "") espera.restart(); }
    Timer {      // el título y el artista no siempre cambian a la vez: se espera un momento
        id: espera; interval: 350
        onTriggered: if (m.player && m.artista !== "") orden.connectSource("moonos-letra --cancion=" + m.comillas(m.cancion) + " --artista=" + m.comillas(m.artista)
            + " --album=" + m.comillas(m.player.album || "") + " --segundos=" + Math.round((m.player.length || 0) / 1000000) + " # " + Date.now())
    }
    P5Support.DataSource {
        id: orden; engine: "executable"
        onNewData: (nombre, d) => {
            disconnectSource(nombre);
            try { const r = JSON.parse(d["stdout"]); if (r.estado === "ok") { m.letra = r.lineas; m.cual(); } } catch (e) {}
        }
    }
}
