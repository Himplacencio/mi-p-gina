// Memoria y temperatura para la isla abierta, con el servicio de sensores de Plasma. Va en un Loader: solo existe mientras
// la isla está abierta, así no gasta nada cerrada.
import QtQuick
import org.kde.ksysguard.sensors as Sensors

Item {
    // -1 = no hay dato
    readonly property real ram: num(usada) >= 0 && num(total) > 0 ? num(usada) / num(total) : -1
    readonly property real ramUsada: num(usada)
    readonly property real cpu: num(uso) >= 0 ? num(uso) / 100 : -1
    readonly property real temp: num(media) > 0 ? num(media) : num(maxima) > 0 ? num(maxima) : -1
    function num(x) { return x.value !== undefined && x.value !== null && x.value !== "" && !isNaN(Number(x.value)) ? Number(x.value) : -1 }
    component Lee: Sensors.Sensor { updateRateLimit: 2000 }
    Lee { id: usada; sensorId: "memory/physical/used" }
    Lee { id: total; sensorId: "memory/physical/total" }
    Lee { id: uso; sensorId: "cpu/all/usage" }
    Lee { id: media; sensorId: "cpu/all/averageTemperature" }
    Lee { id: maxima; sensorId: "cpu/all/maximumTemperature" }
}
