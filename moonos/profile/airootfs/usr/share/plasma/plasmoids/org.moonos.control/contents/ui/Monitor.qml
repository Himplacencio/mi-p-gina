/*
 * Pestaña «Monitor» del Centro de control: procesador, memoria, gráfica y temperatura en anillos, la curva del
 * último minuto, y la red y el disco. Los números vienen de Sensores.qml (los pone main.qml en «datos»).
 */
import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
import org.kde.kirigami as Kirigami

Item {
    id: mon
    property var datos: null
    property bool activo: false
    signal accion(string nombre)

    readonly property color texto: Kirigami.Theme.textColor
    readonly property color tenue: Qt.rgba(texto.r, texto.g, texto.b, 0.6)
    readonly property color tarjeta: Qt.rgba(texto.r, texto.g, texto.b, 0.08)
    readonly property color borde: Qt.rgba(texto.r, texto.g, texto.b, 0.10)
    readonly property int u: Kirigami.Units.gridUnit
    readonly property int sep: Math.round(u * 0.5)
    readonly property color cCpu: "#8b7bff"
    readonly property color cRam: "#2bc4d8"
    readonly property color cGpu: "#4fd18b"

    function gb(b, dec) { return b < 0 ? "—" : (b / 1073741824).toLocaleString(Qt.locale(), "f", dec === undefined ? 1 : dec) }
    function red(b) { return b < 0 ? "—" : b < 1048576 ? Math.round(b / 1024) + " KB/s" : (b / 1048576).toLocaleString(Qt.locale(), "f", 1) + " MB/s" }
    function calor(t) { return t < 0 ? tenue : t < 65 ? "#2bc4d8" : t < 80 ? "#ffb347" : "#ff5a5f" }

    // ---- la curva del último minuto ----
    property var histCpu: []
    property var histRam: []
    readonly property int puntos: 41
    Timer {
        interval: 1500; repeat: true; triggeredOnStart: true
        running: mon.activo && mon.visible && mon.datos !== null
        onTriggered: {
            const c = mon.histCpu.slice(-(mon.puntos - 1)), r = mon.histRam.slice(-(mon.puntos - 1));
            c.push(Math.max(0, mon.datos.cpu)); r.push(Math.max(0, mon.datos.ram));
            mon.histCpu = c; mon.histRam = r;
        }
    }
    function curva(h, w, alto, cerrar) {
        if (h.length < 2) return "";
        const paso = w / (puntos - 1), x0 = w - (h.length - 1) * paso, y = v => alto - 2 - v * (alto - 4);
        let p = "M " + x0 + " " + y(h[0]);
        for (let i = 1; i < h.length; i++) {      // curva suave: cada tramo pasa por el punto medio
            const xa = x0 + (i - 1) * paso, xb = x0 + i * paso, m = (xa + xb) / 2;
            p += " C " + m + " " + y(h[i - 1]) + " " + m + " " + y(h[i]) + " " + xb + " " + y(h[i]);
        }
        return cerrar ? p + " L " + w + " " + alto + " L " + x0 + " " + alto + " Z" : p;
    }

    component Tarjeta: Rectangle { radius: Math.round(mon.u * 0.9); color: mon.tarjeta; border.color: mon.borde; border.width: 1 }

    component Anillo: Tarjeta {
        id: a
        property string nombre
        property string detalle
        property string valor
        property string unidad
        property real parte: -1             // 0..1, o -1 sin dato
        property color tono: mon.cCpu
        property real va: Math.max(0, Math.min(1, parte)) * (mon.activo ? 1 : 0)
        Behavior on va { NumberAnimation { duration: 900; easing.type: Easing.OutCubic } }
        Layout.fillWidth: true; Layout.fillHeight: true
        Layout.preferredWidth: 1; Layout.preferredHeight: 1
        RowLayout {
            anchors.fill: parent; anchors.margins: Math.round(mon.u * 0.4); spacing: Math.round(mon.u * 0.4)
            Item {
                id: cuadro
                Layout.fillHeight: true; Layout.preferredWidth: height
                readonly property real lado: Math.min(width, height)
                readonly property real gordo: Math.max(5, lado * .095)
                Shape {
                    width: cuadro.lado; height: width; anchors.centerIn: parent
                    preferredRendererType: Shape.CurveRenderer
                    ShapePath {
                        strokeColor: Qt.rgba(mon.texto.r, mon.texto.g, mon.texto.b, .11); strokeWidth: cuadro.gordo; fillColor: "transparent"; capStyle: ShapePath.RoundCap
                        PathAngleArc { centerX: cuadro.lado / 2; centerY: centerX; radiusX: centerX - cuadro.gordo / 2 - 1; radiusY: radiusX; startAngle: 135; sweepAngle: 270 }
                    }
                    ShapePath {
                        strokeColor: a.va > .004 ? a.tono : "transparent"; strokeWidth: cuadro.gordo; fillColor: "transparent"; capStyle: ShapePath.RoundCap
                        PathAngleArc { centerX: cuadro.lado / 2; centerY: centerX; radiusX: centerX - cuadro.gordo / 2 - 1; radiusY: radiusX; startAngle: 135; sweepAngle: 270 * a.va }
                    }
                }
                Text { anchors.centerIn: parent; anchors.verticalCenterOffset: a.unidad ? -cuadro.lado * .06 : 0; text: a.valor; color: mon.texto; font.pixelSize: Math.round(cuadro.lado * .29); font.weight: Font.Bold; font.features: ({ "tnum": 1 }) }
                Text { anchors.horizontalCenter: parent.horizontalCenter; y: cuadro.height / 2 + cuadro.lado * .13; text: a.unidad; color: mon.tenue; font.pixelSize: Math.round(cuadro.lado * .155) }
            }
            ColumnLayout {
                spacing: 1; Layout.fillWidth: true
                Text { Layout.fillWidth: true; text: a.nombre; color: mon.texto; font.pixelSize: Math.round(mon.u * .64); font.weight: Font.DemiBold; fontSizeMode: Text.HorizontalFit; minimumPixelSize: 8 }
                Text { Layout.fillWidth: true; text: a.detalle; color: mon.tenue; font.pixelSize: Math.round(mon.u * .56); visible: text !== ""; fontSizeMode: Text.HorizontalFit; minimumPixelSize: 8 }
            }
        }
    }

    readonly property bool hay: datos !== null
    ColumnLayout {
        anchors.fill: parent; spacing: mon.sep
        GridLayout {
            columns: 2; columnSpacing: mon.sep; rowSpacing: mon.sep
            Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredHeight: 56
            Anillo {
                nombre: i18n("Procesador"); tono: mon.cCpu; parte: mon.hay ? mon.datos.cpu : -1
                valor: parte < 0 ? "—" : Math.round(parte * 100); unidad: parte < 0 ? "" : "%"
                detalle: mon.hay && mon.datos.tempCpu > 0 ? Math.round(mon.datos.tempCpu) + " °C" : ""
            }
            Anillo {
                nombre: i18n("Memoria"); tono: mon.cRam; parte: mon.hay ? mon.datos.ram : -1
                valor: mon.hay ? mon.gb(mon.datos.ramUsada) : "—"; unidad: "GB"
                detalle: mon.hay && mon.datos.ramTotal > 0 ? i18n("de %1 GB", mon.gb(mon.datos.ramTotal, 0)) : ""
            }
            Anillo {
                nombre: i18n("Gráfica"); tono: mon.cGpu; parte: mon.hay ? mon.datos.gpu : -1
                valor: parte < 0 ? "—" : Math.round(parte * 100); unidad: parte < 0 ? "" : "%"
                detalle: !mon.hay ? "" : mon.datos.vramTotal > 0 && mon.datos.vramUsada >= 0 ? i18n("%1 de %2 GB", mon.gb(mon.datos.vramUsada), mon.gb(mon.datos.vramTotal, 0))
                         : parte < 0 ? i18n("Sin datos") : ""
            }
            Anillo {
                readonly property real t: !mon.hay ? -1 : Math.max(mon.datos.tempCpu, mon.datos.tempGpu)
                nombre: i18n("Temperatura"); tono: mon.calor(t); parte: t < 0 ? -1 : t / 100
                valor: t < 0 ? "—" : Math.round(t); unidad: t < 0 ? "" : "°C"
                detalle: t < 0 ? i18n("Sin sensor") : mon.datos.tempGpu > mon.datos.tempCpu ? i18n("la gráfica") : i18n("el procesador")
            }
        }
        Tarjeta {
            Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredHeight: 26
            ColumnLayout {
                anchors.fill: parent; anchors.margins: Math.round(mon.u * .5); spacing: Math.round(mon.u * .25)
                RowLayout {
                    spacing: Math.round(mon.u * .3)
                    Text { text: i18n("Último minuto"); color: mon.texto; font.pixelSize: Math.round(mon.u * .66); font.weight: Font.DemiBold; Layout.fillWidth: true }
                    Rectangle { width: 8; height: 8; radius: 4; color: mon.cCpu }
                    Text { text: i18n("Procesador"); color: mon.tenue; font.pixelSize: Math.round(mon.u * .56) }
                    Rectangle { width: 8; height: 8; radius: 4; color: mon.cRam }
                    Text { text: i18n("Memoria"); color: mon.tenue; font.pixelSize: Math.round(mon.u * .56) }
                }
                Item {
                    id: grafico
                    Layout.fillWidth: true; Layout.fillHeight: true
                    Repeater { model: 3; Rectangle { required property int index; y: Math.round(grafico.height * index / 2); width: grafico.width; height: 1; color: Qt.rgba(mon.texto.r, mon.texto.g, mon.texto.b, .07) } }
                    Shape {
                        anchors.fill: parent; preferredRendererType: Shape.CurveRenderer
                        ShapePath { strokeColor: "transparent"; fillColor: Qt.alpha(mon.cRam, .13); PathSvg { path: mon.curva(mon.histRam, grafico.width, grafico.height, true) } }
                        ShapePath { strokeColor: "transparent"; fillColor: Qt.alpha(mon.cCpu, .20); PathSvg { path: mon.curva(mon.histCpu, grafico.width, grafico.height, true) } }
                        ShapePath { strokeColor: mon.cRam; strokeWidth: 2; fillColor: "transparent"; PathSvg { path: mon.curva(mon.histRam, grafico.width, grafico.height, false) } }
                        ShapePath { strokeColor: mon.cCpu; strokeWidth: 2; fillColor: "transparent"; PathSvg { path: mon.curva(mon.histCpu, grafico.width, grafico.height, false) } }
                    }
                }
            }
        }
        RowLayout {
            spacing: mon.sep
            Repeater {
                model: [["↓", i18n("Bajada"), mon.hay ? mon.red(mon.datos.baja) : "—"], ["↑", i18n("Subida"), mon.hay ? mon.red(mon.datos.sube) : "—"],
                        ["◔", i18n("Disco libre"), mon.hay && mon.datos.discoLibre >= 0 ? mon.gb(mon.datos.discoLibre, 0) + " GB" : "—"]]
                Tarjeta {
                    required property var modelData
                    Layout.fillWidth: true; Layout.preferredWidth: 1; implicitHeight: Math.round(mon.u * 2.3)
                    Column {
                        anchors.centerIn: parent; spacing: 1
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData[2]; color: mon.texto; font.pixelSize: Math.round(mon.u * .66); font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData[0] + " " + modelData[1]; color: mon.tenue; font.pixelSize: Math.round(mon.u * .54) }
                    }
                }
            }
        }
        Rectangle {
            Layout.alignment: Qt.AlignHCenter
            implicitWidth: ver.implicitWidth + mon.u * 1.2; implicitHeight: Math.round(mon.u * 1.3); radius: height / 2
            color: zv.containsMouse ? Qt.rgba(mon.texto.r, mon.texto.g, mon.texto.b, .16) : mon.tarjeta; border.color: mon.borde
            Text { id: ver; anchors.centerIn: parent; text: i18n("Ver qué app gasta más"); color: mon.texto; font.pixelSize: Math.round(mon.u * .62) }
            MouseArea { id: zv; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: mon.accion("procesos") }
        }
    }
}
