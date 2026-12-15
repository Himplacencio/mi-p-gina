// Avisa cuando se conecta o se desconecta el cargador (solo en PCs con batería).
// Va aparte y se carga con un Loader: si falta el módulo, la isla sigue funcionando sin esto.
import QtQuick
import org.kde.plasma.plasma5support as P5Support

Item {
    id: bateria
    // ojo: Timer y DataSource no son ítems; dentro de ellos «parent» sería el Loader, no este Item
    signal cambio(bool cargando, real nivel)
    property bool listo: false
    property var enchufado: undefined
    Timer { interval: 4000; running: true; onTriggered: bateria.listo = true }
    P5Support.DataSource {
        id: energia
        engine: "powermanagement"
        connectedSources: ["Battery", "AC Adapter"]
        onDataChanged: {
            const bat = data["Battery"], ac = data["AC Adapter"]
            if (!bat || !ac || !bat["Has Battery"]) return
            const ahora = !!ac["Plugged in"]
            if (bateria.enchufado !== undefined && ahora !== bateria.enchufado && bateria.listo)
                bateria.cambio(ahora, (bat["Percent"] || 0) / 100)
            bateria.enchufado = ahora
        }
    }
}
