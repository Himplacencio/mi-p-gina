// Ejecuta órdenes del sistema para la isla (Wi-Fi, Bluetooth, abrir apps…) y devuelve lo que escriben.
// Va aparte y se carga con un Loader: si falta el módulo, la isla sigue mostrando la música.
import QtQuick
import org.kde.plasma.plasma5support as P5Support

Item {
    property var esperando: ({})
    function correr(orden, alTerminar) {
        if (alTerminar) esperando[orden] = alTerminar
        fuente.connectSource(orden)
    }
    P5Support.DataSource {
        id: fuente
        engine: "executable"
        connectedSources: []
        onNewData: (orden, datos) => {
            const f = parent.esperando[orden]; delete parent.esperando[orden]
            disconnectSource(orden)
            if (f) f(datos["stdout"] || "", datos["exit code"])
        }
    }
}
