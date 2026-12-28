// La ventana de la isla abierta: transparente, sobre la barra, donde la píldora crece hasta ser el panel.
// Es una superficie «layer shell», como la barra misma: Plasma empuja las suyas debajo de la barra y no podría nacer de la
// píldora. Va en la capa de la barra (un juego a pantalla completa la tapa) y nunca pide el teclado.
import QtQuick
import QtQuick.Effects
import org.kde.layershell as LayerShell

Window {
    id: v
    property var isla: null                        // main.qml: de ahí salen los datos y ahí van las órdenes
    readonly property bool encima: raton.hovered
    readonly property int margen: 26               // lugar para la sombra y para el rebote al abrirse
    property real sitioX: 0
    property real sitioY: 0

    // debajo de la píldora, en la misma pantalla que la barra
    function ubicar() {
        const p = isla ? isla.pildora : null, b = isla ? isla.barra : null
        if (!p || !b) return
        if (!visible && b.screen && screen !== b.screen) screen = b.screen
        const g = p.mapToGlobal(p.width / 2, 0), s = b.screen
        sitioX = Math.max(0, Math.round(g.x - (s ? s.virtualX : 0) - width / 2)); sitioY = Math.max(0, Math.round(g.y - (s ? s.virtualY : 0)))
    }
    onWidthChanged: ubicar()

    LayerShell.Window.scope: "dock"                // KWin la cuenta como barra: los efectos de los menús (moonos-menu) no la tocan
    LayerShell.Window.layer: LayerShell.Window.LayerTop
    LayerShell.Window.anchors: LayerShell.Window.AnchorTop | LayerShell.Window.AnchorLeft
    LayerShell.Window.margins.left: sitioX
    LayerShell.Window.margins.top: sitioY
    LayerShell.Window.exclusionZone: -1            // encima de la barra, no debajo
    LayerShell.Window.keyboardInteractivity: LayerShell.Window.KeyboardInteractivityNone

    color: "transparent"
    width: caja.anchoPanel + margen * 2
    height: caja.altoPanel + margen
    visible: !!isla && (isla.abierta || caja.paso > 0.004)

    Item {
        id: caja
        anchors.fill: parent
        readonly property real altoPanel: adentro.item ? adentro.item.implicitHeight : 420
        readonly property real anchoPanel: adentro.item ? adentro.item.implicitWidth : 432
        readonly property real anchoPildora: v.isla && v.isla.pildora ? v.isla.pildora.width : 90
        readonly property real altoPildora: v.isla && v.isla.pildora ? v.isla.pildora.height : 24
        // 0 = la píldora de la barra; 1 = abierta
        readonly property bool abierta: !!v.isla && v.isla.abierta
        property real paso: abierta ? 1 : 0
        Behavior on paso {
            NumberAnimation { duration: caja.abierta ? 460 : 300; easing.type: caja.abierta ? Easing.OutBack : Easing.InOutCubic; easing.overshoot: 0.7 }
        }

        RectangularShadow {
            anchors.fill: forma; radius: forma.radius
            blur: 24; offset.y: 6; color: "#8c000000"
            opacity: Math.max(0, Math.min(1, caja.paso))
        }
        Rectangle {
            id: forma
            anchors.horizontalCenter: parent.horizontalCenter
            width: caja.anchoPildora + (caja.anchoPanel - caja.anchoPildora) * caja.paso
            height: caja.altoPildora + (caja.altoPanel - caja.altoPildora) * caja.paso
            radius: Math.min(height / 2, 30)
            color: "#000000"
            border.width: 1; border.color: "#1fffffff"
            HoverHandler { id: raton }
            Item {
                anchors.fill: parent; anchors.margins: 1
                clip: true
                Loader {
                    id: adentro
                    active: !!v.isla && v.isla.estrenada
                    // crece junto con la forma, desde arriba; lo de adentro aparece cuando ya hay lugar
                    anchors { top: parent.top; horizontalCenter: parent.horizontalCenter }
                    transformOrigin: Item.Top
                    scale: Math.max(0.4, Math.min(1, forma.width / caja.anchoPanel))
                    opacity: Math.max(0, Math.min(1, (caja.paso - 0.3) / 0.6))
                    sourceComponent: Panel {
                        width: implicitWidth; height: implicitHeight
                        conFondo: false
                        enabled: v.isla.abierta
                        track: v.isla.track; artist: v.isla.artist; art: v.isla.art; playing: v.isla.playing
                        progreso: v.isla.lengthUs > 0 ? v.isla.positionUs / v.isla.lengthUs : 0
                        tiempo: v.isla.lengthUs > 0 ? v.isla.fmt(v.isla.positionUs) : ""
                        falta: v.isla.lengthUs > 0 ? "-" + v.isla.fmt(v.isla.lengthUs - v.isla.positionUs) : ""
                        msAhora: v.isla.positionUs / 1000; abierto: v.isla.abierta
                        letraEstado: v.isla.letraEstado; letra: v.isla.letra
                        onIrA: (parte) => { if (v.isla.player && v.isla.lengthUs > 0) { v.isla.player.position = Math.round(parte * v.isla.lengthUs); v.isla.call("updatePosition") } }
                        onPedirLetra: v.isla.correr("moonos-letra --activar", function () { v.isla.buscarLetra() })
                        volumen: v.isla.volumenItem ? v.isla.volumenItem.nivel : -1
                        mudo: v.isla.volumenItem ? v.isla.volumenItem.mudo : false
                        wifi: v.isla.wifi; bluetooth: v.isla.bluetooth
                        altoMax: v.screen ? v.screen.height - 60 : 1000
                        ahora: v.isla.ahora; fija: v.isla.fija
                        bateria: v.isla.bateriaItem && v.isla.bateriaItem.hay ? v.isla.bateriaItem.nivel : -1
                        cargando: !!v.isla.bateriaItem && v.isla.bateriaItem.enchufado === true
                        ram: v.isla.datosItem ? v.isla.datosItem.ram : -1
                        temp: v.isla.datosItem ? v.isla.datosItem.temp : -1
                        faltaTemp: v.isla.faltaTemp; duraTemp: v.isla.temporizadorDura / 1000
                        onTemporizador: (minutos) => v.isla.ponerTemporizador(minutos)
                        avisos: v.isla.avisosYCopias ? v.isla.avisosYCopias.lista : null
                        copias: v.isla.avisosYCopias ? v.isla.avisosYCopias.copias : null
                        onAbrirAviso: (cual) => { v.isla.avisosYCopias.abrir(cual); v.isla.cerrar() }
                        onQuitarAviso: (cual) => v.isla.avisosYCopias.quitar(cual)
                        onAccion: (nombre) => v.isla.hacer(nombre)
                        onVolumenPedido: (nivel) => { if (v.isla.volumenItem) v.isla.volumenItem.poner(nivel) }
                    }
                }
            }
        }
    }
}
