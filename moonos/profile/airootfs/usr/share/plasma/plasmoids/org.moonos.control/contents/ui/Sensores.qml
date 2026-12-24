// Lo que miden los sensores del PC (procesador, memoria, gráfica, temperaturas, red y disco), con el servicio de Plasma.
// Va aparte y se carga con un Loader: solo existe mientras alguien lo mira, así no gasta nada con el panel cerrado.
import QtQuick
import org.kde.ksysguard.sensors as Sensors

Item {
    id: s
    property int cada: 1500                       // milisegundos entre lecturas
    property bool todo: true                      // false = solo memoria y temperatura (para la barra de arriba)
    // -1 = no hay dato
    readonly property real cpu: num(sCpu) >= 0 ? num(sCpu) / 100 : -1
    readonly property real ramUsada: num(sRam)
    readonly property real ramTotal: num(sRamTotal)
    readonly property real ram: ramTotal > 0 && ramUsada >= 0 ? ramUsada / ramTotal : -1
    readonly property real tempCpu: num(sTemp) > 0 ? num(sTemp) : num(sTempMax) > 0 ? num(sTempMax) : -1
    readonly property real gpu: mayor("usage") >= 0 ? mayor("usage") / 100 : -1
    readonly property real tempGpu: mayor("temperature") > 0 ? mayor("temperature") : -1
    readonly property real vramUsada: mayor("usedVram")
    readonly property real vramTotal: mayor("totalVram")
    readonly property real baja: num(sBaja)
    readonly property real sube: num(sSube)
    readonly property real discoLibre: num(sDisco)

    function num(x) { return x && x.enabled && x.value !== undefined && x.value !== null && x.value !== "" && !isNaN(Number(x.value)) ? Number(x.value) : -1 }
    // si hay dos gráficas (la integrada y la del juego), manda la que más marca
    function mayor(que) {
        let m = -1;
        for (let i = 0; i < graficas.count; i++) { const g = graficas.objectAt(i); if (g) m = Math.max(m, num(g[que])); }
        return m;
    }
    component Lee: Sensors.Sensor { updateRateLimit: s.cada }
    Lee { id: sCpu; sensorId: "cpu/all/usage"; enabled: s.todo }
    Lee { id: sRam; sensorId: "memory/physical/used" }
    Lee { id: sRamTotal; sensorId: "memory/physical/total" }
    Lee { id: sTemp; sensorId: "cpu/all/averageTemperature" }
    Lee { id: sTempMax; sensorId: "cpu/all/maximumTemperature" }
    Lee { id: sBaja; sensorId: "network/all/download"; enabled: s.todo }
    Lee { id: sSube; sensorId: "network/all/upload"; enabled: s.todo }
    Lee { id: sDisco; sensorId: "disk/all/free"; enabled: s.todo }
    Instantiator {
        id: graficas
        model: s.todo ? 3 : 0
        delegate: QtObject {
            required property int index
            readonly property var usage: Lee { sensorId: "gpu/gpu" + index + "/usage" }
            readonly property var temperature: Lee { sensorId: "gpu/gpu" + index + "/temperature" }
            readonly property var usedVram: Lee { sensorId: "gpu/gpu" + index + "/usedVram" }
            readonly property var totalVram: Lee { sensorId: "gpu/gpu" + index + "/totalVram" }
        }
    }
}
