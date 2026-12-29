// Avisa cuando se conecta o se desconecta el cargador (solo en PCs con batería).
// Va aparte y se carga con un Loader: si falta el módulo, la isla sigue funcionando sin esto.
import QtQuick
import org.kde.plasma.plasma5support as P5Support

Item {
    signal cambio(bool cargando, real nivel)
    property bool listo: false
    property var enchufado: undefined
    property bool hay: false             // el equipo tiene batería
    property real nivel: 0               // 0..1
    Timer { interval: 4000; running: true; onTriggered: parent.listo = true }
    P5Support.DataSource {
        id: energia
        engine: "powermanagement"
        connectedSources: ["Battery", "AC Adapter"]
        onDataChanged: {
            const bat = data["Battery"], ac = data["AC Adapter"]
            if (!bat || !ac || !bat["Has Battery"]) return
            parent.hay = true; parent.nivel = (bat["Percent"] || 0) / 100
            const ahora = !!ac["Plugged in"]
            if (parent.enchufado !== undefined && ahora !== parent.enchufado && parent.listo)
                parent.cambio(ahora, (bat["Percent"] || 0) / 100)
            parent.enchufado = ahora
        }
    }
}
