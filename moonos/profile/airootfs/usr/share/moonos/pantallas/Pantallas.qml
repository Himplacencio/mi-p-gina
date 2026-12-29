/* MoonOS · Pantallas: qué hacer con el otro monitor. Cada opción muestra cómo van a quedar de verdad.
 * ← → : moverse · ↑ ↓ : cambiar la principal · Enter o clic: elegir · Esc o clic afuera: dejar todo como está. */
import QtQuick
import QtQuick.Effects
import org.kde.layershell as Capa

Window {
    id: v
    required property var datos
    property bool abierta: false
    readonly property var d: datos.d
    readonly property bool una: d.cuantas < 2
    readonly property bool varias: d.cuantas > 2
    readonly property string laPrincipal: d.principal && d.principal.propia ? "tu notebook" : "la principal"
    readonly property var opciones: una ? [] : varias
        ? [{ id: "todas", texto: "Usar todas", detalle: "Todas encendidas, una al lado de la otra" },
           { id: "principal", texto: "Solo una", detalle: "Solo " + d.principal.nombre + "; las demás se apagan" }]
        : [{ id: "principal", texto: d.principal.propia ? "Solo el notebook" : "Solo la principal", detalle: "Se ve en " + d.principal.nombre + " y la otra se apaga" },
           { id: "duplicar", texto: "Duplicar", detalle: "Las dos muestran lo mismo" },
           { id: "izquierda", texto: "A la izquierda", detalle: d.otra.nombre + " queda a la izquierda de " + laPrincipal },
           { id: "derecha", texto: "A la derecha", detalle: d.otra.nombre + " queda a la derecha de " + laPrincipal },
           { id: "otra", texto: "Solo la otra", detalle: "Se ve en " + d.otra.nombre + " y " + (d.principal.propia ? "la del notebook" : "la principal") + " se apaga" }]
    property int elegida: 0
    property string saliendo: ""
    property point puntero: Qt.point(-1, -1)          // el menú puede abrirse justo debajo del puntero: eso solo no elige nada

    visible: false
    color: "transparent"
    title: "Pantallas"
    Capa.Window.scope: "moonos-pantallas"
    Capa.Window.layer: Capa.Window.LayerOverlay
    Capa.Window.anchors: Capa.Window.AnchorTop | Capa.Window.AnchorBottom | Capa.Window.AnchorLeft | Capa.Window.AnchorRight
    Capa.Window.keyboardInteractivity: Capa.Window.KeyboardInteractivityExclusive
    Capa.Window.exclusionZone: -1

    onAbiertaChanged: () => {
        if (!abierta) return
        saliendo = ""; puntero = Qt.point(-1, -1)
        elegida = Math.max(0, opciones.findIndex(o => o.id === d.ahora))
        foco.forceActiveFocus()
    }
    function mover(p) { if (opciones.length) elegida = (elegida + p + opciones.length) % opciones.length }
    function apuntar(area, m, i) {
        const g = area.mapToItem(foco, m.x, m.y), antes = puntero
        if (antes.x < 0) { puntero = g; return }
        if (Math.abs(g.x - antes.x) + Math.abs(g.y - antes.y) > 6) { puntero = g; elegida = i }
    }
    // la otra pasa a ser la principal: los monitores no se mueven, y el dibujo cuenta lo mismo visto desde ella
    function otraPrincipal() {
        if (una || varias) return
        const antes = opciones[elegida].id
        datos.cambiarPrincipal()
        const vuelta = { izquierda: "derecha", derecha: "izquierda", principal: "otra", otra: "principal" }
        elegida = Math.max(0, opciones.findIndex(o => o.id === (vuelta[antes] || antes)))
    }
    function salir(que) { if (abierta) { saliendo = que || ""; abierta = false; if (caja.paso === 0) datos.elegir(saliendo) } }
    Connections { target: v.datos; function onOtraVez() { v.mover(1) } }

    Rectangle { anchors.fill: parent; color: "#000000"; opacity: caja.paso * .38 }
    MouseArea { anchors.fill: parent; onClicked: v.salir("") }

    Item {
        id: foco
        anchors.fill: parent
        focus: true
        Keys.onLeftPressed: v.mover(-1)
        Keys.onRightPressed: v.mover(1)
        Keys.onTabPressed: v.mover(1)
        Keys.onBacktabPressed: v.mover(-1)
        Keys.onUpPressed: v.otraPrincipal()
        Keys.onDownPressed: v.otraPrincipal()
        Keys.onEscapePressed: v.salir("")
        Keys.onReturnPressed: v.salir(v.opciones.length ? v.opciones[v.elegida].id : "ajustes")
        Keys.onEnterPressed: v.salir(v.opciones.length ? v.opciones[v.elegida].id : "ajustes")
    }

    Item {
        id: caja
        property real paso: v.abierta ? 1 : 0          // 0 = escondido; 1 = abierto
        Behavior on paso { NumberAnimation { duration: v.abierta ? 260 : 150; easing.type: Easing.OutCubic; onRunningChanged: if (!running && !v.abierta && v.visible) v.datos.elegir(v.saliendo) } }
        anchors.centerIn: parent
        width: Math.min(v.width - 40, columna.implicitWidth + 52)
        height: columna.implicitHeight + 46
        opacity: paso
        scale: .94 + .06 * paso

        RectangularShadow { anchors.fill: fondo; radius: fondo.radius; blur: 44; offset.y: 14; color: "#a0000000" }
        Rectangle { id: fondo; anchors.fill: parent; radius: 30; color: "#f20b0c10"; border.color: "#26ffffff"; border.width: 1 }
        MouseArea { anchors.fill: parent }

        Column {
            id: columna
            anchors.centerIn: parent
            spacing: 18

            Item {
                width: parent.width; height: 34
                Text { anchors.verticalCenter: parent.verticalCenter; text: "Pantallas"; color: "#ffffff"; font { pixelSize: 22; weight: Font.DemiBold } }
                Rectangle {
                    anchors { right: parent.right; verticalCenter: parent.verticalCenter }
                    width: mas.implicitWidth + 28; height: 32; radius: 16; color: sobreMas.containsMouse ? "#33ffffff" : "#1cffffff"
                    Text { id: mas; anchors.centerIn: parent; text: "Más ajustes"; color: "#ffffff"; font.pixelSize: 13 }
                    MouseArea { id: sobreMas; anchors.fill: parent; hoverEnabled: true; onClicked: v.salir("ajustes") }
                }
            }

            Text {
                visible: v.una
                width: 380; wrapMode: Text.WordWrap; color: "#b9bcc4"; font.pixelSize: 15
                text: "Hay una sola pantalla conectada. Cuando conectes otra, aquí eliges cómo usarlas."
            }

            Row {
                visible: !v.una
                spacing: 12
                Repeater {
                    model: v.opciones
                    delegate: Rectangle {
                        id: t
                        required property var modelData
                        required property int index
                        readonly property bool actual: index === v.elegida
                        width: 156; height: 156; radius: 20
                        color: actual ? "#2b3f7cff" : "#12ffffff"
                        border { width: actual ? 2 : 1; color: actual ? "#7fa3ff" : "#1fffffff" }
                        Behavior on color { ColorAnimation { duration: 120 } }

                        Dibujo {
                            anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 14 }
                            width: 128; height: 82
                            que: t.modelData.id; principal: v.d.principal; otra: v.d.otra
                        }
                        Text {
                            anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: t.modelData.id === v.d.ahora ? 27 : 20 }
                            text: t.modelData.texto; color: "#ffffff"; font { pixelSize: 14; weight: Font.Medium }
                        }
                        Text {
                            visible: t.modelData.id === v.d.ahora
                            anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 10 }
                            text: "así está ahora"; color: "#8fa0c6"; font.pixelSize: 11
                        }
                        MouseArea { anchors.fill: parent; hoverEnabled: true; onPositionChanged: m => v.apuntar(this, m, t.index); onClicked: v.salir(t.modelData.id) }
                    }
                }
            }

            Text {
                visible: !v.una
                anchors.horizontalCenter: parent.horizontalCenter
                text: v.opciones.length ? v.opciones[Math.min(v.elegida, v.opciones.length - 1)].detalle : ""
                color: "#c9cdd8"; font.pixelSize: 15
            }

            // cuál es la principal: la que lleva la barra, el dock y los avisos
            Rectangle { visible: !v.una && !v.varias; width: parent.width; height: 1; color: "#1fffffff" }
            Item {
                visible: !v.una && !v.varias
                width: parent.width; height: 36
                Row {
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 9
                    Image { width: 18; height: 18; anchors.verticalCenter: parent.verticalCenter; sourceSize: Qt.size(36, 36); source: Qt.resolvedUrl("luna.svg") }
                    Text { anchors.verticalCenter: parent.verticalCenter; text: "Pantalla principal, con la barra y el dock"; color: "#ffffff"; font.pixelSize: 14 }
                }
                Rectangle {
                    anchors { right: parent.right; verticalCenter: parent.verticalCenter }
                    width: cuales.implicitWidth + 6; height: 36; radius: 18; color: "#1cffffff"
                    Row {
                        id: cuales
                        anchors.centerIn: parent
                        Repeater {
                            // siempre en el mismo orden: al tocar una no se cambian de lugar
                            model: v.d.nombres
                            delegate: Rectangle {
                                id: b
                                required property var modelData
                                readonly property bool puesta: modelData.principal
                                width: Math.min(230, letra.implicitWidth + 32); height: 30; radius: 15
                                color: puesta ? "#5b86ff" : sobre.containsMouse ? "#22ffffff" : "transparent"
                                Text {
                                    id: letra
                                    anchors.centerIn: parent; width: Math.min(implicitWidth, 206); elide: Text.ElideRight
                                    text: b.modelData.nombre; color: "#ffffff"; font { pixelSize: 13; weight: b.puesta ? Font.DemiBold : Font.Normal }
                                }
                                MouseArea { id: sobre; anchors.fill: parent; hoverEnabled: true; onClicked: if (!b.puesta) v.otraPrincipal() }
                            }
                        }
                    }
                }
            }
        }
    }
}
