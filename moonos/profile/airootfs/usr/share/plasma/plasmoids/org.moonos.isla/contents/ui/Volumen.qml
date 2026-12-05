// Avisa cuando cambia el volumen del parlante principal (módulo de volumen de Plasma).
// Va aparte y se carga con un Loader: si el módulo no está, la isla sigue funcionando sin esto.
import QtQuick
import org.kde.plasma.private.volume

Item {
    signal cambio(real nivel, bool mudo)
    readonly property var sink: PreferredDevice.sink
    property bool listo: false
    Timer { interval: 4000; running: true; onTriggered: parent.listo = true }   // no avisar al iniciar sesión
    Connections {
        target: sink
        ignoreUnknownSignals: true
        function onVolumeChanged() { if (listo) cambio(sink.volume / PulseAudio.NormalVolume, sink.muted) }
        function onMutedChanged() { if (listo) cambio(sink.volume / PulseAudio.NormalVolume, sink.muted) }
    }
}
