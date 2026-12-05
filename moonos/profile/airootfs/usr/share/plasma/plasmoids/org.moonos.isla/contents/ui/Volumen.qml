// Volumen del parlante principal (módulo de volumen de Plasma): avisa cuando cambia y deja cambiarlo
// desde el panel de la isla. Va aparte y se carga con un Loader: si el módulo no está, la isla
// sigue funcionando sin esto.
import QtQuick
import org.kde.plasma.private.volume

Item {
    // Con un modelo de parlantes abierto, Plasma conecta con el sonido al iniciar y PreferredDevice
    // ya tiene el parlante cuando se abre el panel (sin esto quedaba vacío hasta tocar el volumen)
    SinkModel { id: parlantes }
    signal cambio(real nivel, bool mudo)
    readonly property var sink: PreferredDevice.sink
    readonly property real nivel: sink ? sink.volume / PulseAudio.NormalVolume : -1
    readonly property bool mudo: sink ? sink.muted : false
    property bool listo: false
    property bool desdePanel: false      // los cambios hechos en el panel no muestran el aviso
    function poner(v) {
        if (!sink) return
        desdePanel = true; sink.muted = false
        sink.volume = Math.round(Math.max(0, Math.min(1, v)) * PulseAudio.NormalVolume)
        soltar.restart()
    }
    function alternarMudo() { if (sink) { desdePanel = true; sink.muted = !sink.muted; soltar.restart() } }
    Timer { id: soltar; interval: 400; onTriggered: parent.desdePanel = false }
    Timer { interval: 4000; running: true; onTriggered: parent.listo = true }   // no avisar al iniciar sesión
    Connections {
        target: sink
        ignoreUnknownSignals: true
        function onVolumeChanged() { if (listo && !desdePanel) cambio(nivel, mudo) }
        function onMutedChanged() { if (listo && !desdePanel) cambio(nivel, mudo) }
    }
}
