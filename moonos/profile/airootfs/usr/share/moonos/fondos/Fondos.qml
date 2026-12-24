/* MoonOS · Fondos: carrusel de tarjetas inclinadas.
 * ← → o la rueda: moverse · ↑ ↓ o Tab: filtrar por color · Enter o clic: poner el fondo · Esc: salir. */
import QtQuick
import QtQuick.Window
import org.kde.layershell as Capa

Window {
    id: v
    required property var datos
    visible: true
    color: "transparent"
    title: "Fondos de MoonOS"
    Capa.Window.scope: "moonos-fondos"
    Capa.Window.layer: Capa.Window.LayerOverlay
    Capa.Window.anchors: Capa.Window.AnchorTop | Capa.Window.AnchorBottom | Capa.Window.AnchorLeft | Capa.Window.AnchorRight
    Capa.Window.keyboardInteractivity: Capa.Window.KeyboardInteractivityExclusive
    Capa.Window.exclusionZone: -1

    readonly property var colores: ({ gris: "#b9bcc4", azul: "#27b7c9", verde: "#3fcf7f", morado: "#8b6bff", rojo: "#e0303c", naranja: "#ff8f3f" })
    property string filtro: ""
    property var lista: []
    property int elegido: 0            // puede pasarse del final: el carrusel da la vuelta
    property real pos: elegido
    property real entrada: 0
    property bool movido: false        // mientras no se toque nada, parte en el fondo de ahora
    property bool saliendo: false
    property bool ocupado: false       // creciendo la tarjeta elegida

    readonly property real alto: Math.round(height * .46)
    readonly property real ancho: Math.round(height * .245)       // las de los lados
    readonly property real anchoGrande: Math.round(height * .40)  // la del centro
    readonly property real corte: .27                             // inclinación
    readonly property int n: lista.length
    // si hay pocos fondos se repiten para llenar el ancho (como una cinta sin fin)
    readonly property int casillas: n === 0 ? 0 : n * Math.max(1, Math.ceil((Math.ceil(width / Math.max(1, ancho)) + 5) / n))
    readonly property var actual: n ? lista[((elegido % n) + n) % n] : null

    Behavior on pos { enabled: v.movido; SpringAnimation { spring: 4.2; damping: .42; epsilon: .0008 } }

    function rehacer(ruta) {
        const l = [];
        for (const f of datos.fondos) if (!filtro || f.grupo === filtro) l.push(f);
        lista = l;
        const i = l.findIndex(f => f.ruta === ruta);
        elegido = Math.max(0, i);
    }
    function grupos() {
        const g = [];
        for (const k in colores) if (datos.fondos.some(f => f.grupo === k)) g.push(k);
        return g;
    }
    function filtrar(g) {
        if (g === filtro || ocupado) return;
        const antes = actual ? actual.ruta : "";
        filtro = g;
        cinta.opacity = 0; cinta.empuje = 60;
        const m = movido; movido = false;       // el salto a otra lista no se anima: aparece de nuevo
        rehacer(antes);
        movido = m;
        aparece.restart();
    }
    function otroFiltro(paso) {
        const g = [""].concat(grupos());
        filtrar(g[(g.indexOf(filtro) + paso + g.length) % g.length]);
    }
    function mover(p) { if (!ocupado && n) { movido = true; elegido += p; } }
    function salir() { if (!saliendo) { saliendo = true; sale.start(); } }
    function poner() {
        if (ocupado || !actual) return;
        ocupado = true;
        grande.source = actual.imagen;
        datos.poner(actual);
        crece.start();
    }

    Connections {
        target: v.datos
        function onCambio() { v.rehacer(!v.movido || !v.actual ? v.datos.actual : v.actual.ruta); }
        function onCerrar() { v.salir(); }
    }
    Component.onCompleted: { rehacer(datos.actual); entra.start(); }

    NumberAnimation { id: entra; target: v; property: "entrada"; to: 1; duration: 620; easing.type: Easing.OutExpo }
    SequentialAnimation {
        id: sale
        NumberAnimation { target: v; property: "entrada"; to: 0; duration: 240; easing.type: Easing.InCubic }
        ScriptAction { script: Qt.quit() }
    }
    ParallelAnimation {
        id: aparece
        NumberAnimation { target: cinta; property: "opacity"; to: 1; duration: 260; easing.type: Easing.OutCubic }
        NumberAnimation { target: cinta; property: "empuje"; to: 0; duration: 460; easing.type: Easing.OutExpo }
    }
    // la tarjeta elegida se endereza y crece hasta llenar la pantalla, y después se funde con el escritorio
    SequentialAnimation {
        id: crece
        NumberAnimation { target: v; property: "abre"; to: 1; duration: 640; easing.type: Easing.InOutQuart }
        PauseAnimation { duration: 460 }
        NumberAnimation { target: raiz; property: "opacity"; to: 0; duration: 380; easing.type: Easing.InOutQuad }
        ScriptAction { script: Qt.quit() }
    }
    property real abre: 0

    Item {
        id: raiz
        anchors.fill: parent
        focus: true
        Keys.onPressed: e => {
            e.accepted = true;
            switch (e.key) {
            case Qt.Key_Left: case Qt.Key_A: v.mover(-1); break;
            case Qt.Key_Right: case Qt.Key_D: v.mover(1); break;
            case Qt.Key_Down: case Qt.Key_Tab: v.otroFiltro(1); break;
            case Qt.Key_Up: case Qt.Key_Backtab: v.otroFiltro(-1); break;
            case Qt.Key_Return: case Qt.Key_Enter: case Qt.Key_Space: v.poner(); break;
            case Qt.Key_Escape: v.salir(); break;
            default: e.accepted = false;
            }
        }

        Rectangle { anchors.fill: parent; color: "#000000"; opacity: .34 * v.entrada * (1 - v.abre) }
        MouseArea {
            anchors.fill: parent
            onClicked: v.salir()
            property real junta: 0
            onWheel: w => {
                junta += (w.angleDelta.y || w.angleDelta.x);
                while (junta >= 120) { junta -= 120; v.mover(-1); }
                while (junta <= -120) { junta += 120; v.mover(1); }
            }
        }

        // ---- la cinta de tarjetas ----
        Item {
            id: cinta
            property real empuje: 0
            anchors.verticalCenter: parent.verticalCenter
            width: parent.width; height: v.alto
            Repeater {
                model: v.casillas
                delegate: Item {
                    id: t
                    required property int index
                    readonly property var f: v.lista[index % v.n] ?? ({})
                    // distancia al centro, dando la vuelta por el lado más corto
                    readonly property real d: {
                        const m = v.casillas;
                        let k = (index - v.pos) % m;
                        if (k < -m / 2) k += m; else if (k >= m / 2) k -= m;
                        return k;
                    }
                    readonly property real lejos: Math.abs(d)
                    readonly property real c: Math.max(0, 1 - lejos)          // 1 en el centro
                    readonly property real sep: 5
                    readonly property real retraso: Math.max(0, Math.min(1, v.entrada * 1.9 - Math.min(lejos, 7) * .13))
                    width: v.ancho + (v.anchoGrande - v.ancho) * c
                    height: v.alto * (1 + .09 * c)
                    x: {
                        const uno = (v.anchoGrande + v.ancho) / 2 + sep;
                        const s = d < 0 ? -1 : 1;
                        const lado = lejos <= 1 ? lejos * uno : uno + (lejos - 1) * (v.ancho + sep);
                        return cinta.width / 2 + s * lado - width / 2 + (s * Math.min(lejos, 7) * .16 + .10) * v.width * (1 - retraso) + cinta.empuje
                               + s * v.abre * v.width * (lejos < .5 ? 0 : .55);
                    }
                    y: (cinta.height - height) / 2 + (1 - retraso) * 40
                    z: 10 - lejos
                    visible: x > -width * 2 && x < cinta.width + width && !(v.ocupado && lejos < .5)
                    opacity: retraso * (1 - v.abre * (lejos < .5 ? 0 : 1))

                    Item {
                        anchors.fill: parent
                        clip: true
                        transform: Matrix4x4 { matrix: Qt.matrix4x4(1, -v.corte, 0, v.corte * t.height / 2, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
                        Image {
                            x: -v.corte * t.height / 2; width: t.width + v.corte * t.height; height: t.height
                            transform: Matrix4x4 { matrix: Qt.matrix4x4(1, v.corte, 0, -v.corte * t.height / 2 + 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
                            source: t.f.mini ?? ""
                            fillMode: Image.PreserveAspectCrop
                            asynchronous: true; smooth: true; mipmap: true
                            // el dibujo se corre un poco al pasar: da profundidad
                            horizontalAlignment: Image.AlignHCenter
                        }
                        Rectangle { anchors.fill: parent; color: "#000000"; opacity: .30 * (1 - t.c) * (zona.containsMouse ? .35 : 1); Behavior on opacity { NumberAnimation { duration: 160 } } }
                    }
                    Rectangle {   // borde fino (más claro en la elegida)
                        anchors.fill: parent; color: "transparent"; antialiasing: true
                        border.width: 1 + 1.5 * t.c
                        border.color: Qt.rgba(1, 1, 1, .20 + .62 * t.c)
                        transform: Matrix4x4 { matrix: Qt.matrix4x4(1, -v.corte, 0, v.corte * t.height / 2, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
                    }
                    MouseArea {
                        id: zona
                        anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                        transform: Matrix4x4 { matrix: Qt.matrix4x4(1, -v.corte, 0, v.corte * t.height / 2, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
                        onClicked: t.lejos < .5 ? v.poner() : v.mover(Math.round(t.d))
                    }
                }
            }
        }

        // ---- la elegida, creciendo ----
        Item {
            visible: v.ocupado
            readonly property real k: v.abre
            width: v.anchoGrande + (v.width - v.anchoGrande) * k
            height: v.alto * 1.09 + (v.height - v.alto * 1.09) * k
            anchors.centerIn: parent
            clip: true
            id: caja
            readonly property real s: v.corte * (1 - k)
            transform: Matrix4x4 { matrix: Qt.matrix4x4(1, -caja.s, 0, caja.s * caja.height / 2, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
            Item {
                x: -caja.s * caja.height / 2; width: caja.width + caja.s * caja.height; height: caja.height
                transform: Matrix4x4 { matrix: Qt.matrix4x4(1, caja.s, 0, -caja.s * caja.height / 2, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
                Image { anchors.fill: parent; source: v.actual ? v.actual.mini : ""; fillMode: Image.PreserveAspectCrop; mipmap: true }
                Image {
                    id: grande
                    anchors.fill: parent; fillMode: Image.PreserveAspectCrop; asynchronous: true; mipmap: true
                    sourceSize.height: v.height
                    opacity: status === Image.Ready ? 1 : 0
                    Behavior on opacity { NumberAnimation { duration: 200 } }
                }
            }
        }

        // ---- filtro por color ----
        Rectangle {
            id: puntos
            anchors.horizontalCenter: parent.horizontalCenter
            y: cinta.y - height - v.alto * .13 - 20 * (1 - v.entrada)
            opacity: v.entrada * (1 - v.abre * 2)
            width: filaPuntos.width + 28; height: 46; radius: 23
            color: "#cc101014"; border.width: 1; border.color: "#26ffffff"
            Row {
                id: filaPuntos
                anchors.centerIn: parent; spacing: 6
                Repeater {
                    model: [""].concat(v.datos.fondos.length ? v.grupos() : [])
                    delegate: Item {
                        required property string modelData
                        readonly property bool aqui: v.filtro === modelData
                        width: 30; height: 30
                        Rectangle {
                            anchors.centerIn: parent
                            width: parent.aqui ? 24 : raton.containsMouse ? 22 : 18; height: width; radius: width / 2
                            color: modelData ? v.colores[modelData] : "transparent"
                            border.width: parent.aqui ? 2.5 : 0; border.color: "#ffffff"; antialiasing: true
                            Behavior on width { SpringAnimation { spring: 5; damping: .34; epsilon: .05 } }
                            Grid {   // «todos»: cuatro cuadritos
                                visible: !modelData; anchors.centerIn: parent; columns: 2; spacing: 2.5
                                Repeater { model: 4; Rectangle { width: 5.5; height: 5.5; radius: 1.6; color: "#e8e8ee" } }
                            }
                        }
                        MouseArea { id: raton; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: v.filtrar(modelData) }
                    }
                }
            }
        }

        // ---- nombre y botones ----
        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            y: cinta.y + cinta.height + v.alto * .10 + 20 * (1 - v.entrada)
            opacity: v.entrada * (1 - v.abre * 2)
            spacing: 14
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: v.actual ? v.actual.nombre : ""
                color: "white"; font.pixelSize: 24; font.weight: Font.DemiBold; font.letterSpacing: .3
                style: Text.Raised; styleColor: "#66000000"
            }
            Row {
                anchors.horizontalCenter: parent.horizontalCenter; spacing: 10
                Boton {
                    texto: "Colores según el fondo"; encendido: v.datos.colores; interruptor: true
                    onTocado: v.datos.ponerColores(!v.datos.colores, v.actual ? v.actual.acento : "#8b7bff")
                }
                Boton { texto: "Agregar mis imágenes…"; onTocado: { v.datos.agregar(); v.salir(); } }
            }
        }
    }

    component Boton: Rectangle {
        id: b
        property string texto
        property bool encendido: false
        property bool interruptor: false
        signal tocado
        width: fila.width + 32; height: 40; radius: 20
        color: zb.containsMouse ? "#e0202027" : "#cc101014"; border.width: 1; border.color: "#26ffffff"
        Behavior on color { ColorAnimation { duration: 140 } }
        scale: zb.pressed ? .96 : 1
        Behavior on scale { SpringAnimation { spring: 5; damping: .3; epsilon: .002 } }
        Row {
            id: fila; anchors.centerIn: parent; spacing: 10
            Rectangle {
                visible: b.interruptor; anchors.verticalCenter: parent.verticalCenter
                width: 34; height: 20; radius: 10
                color: b.encendido ? (v.actual ? v.actual.acento : "#8b7bff") : "#3a3a44"
                Behavior on color { ColorAnimation { duration: 200 } }
                Rectangle {
                    y: 3; width: 14; height: 14; radius: 7; color: "white"
                    x: b.encendido ? 17 : 3
                    Behavior on x { SpringAnimation { spring: 5; damping: .36; epsilon: .05 } }
                }
            }
            Text { text: b.texto; color: "#f2f2f6"; font.pixelSize: 14; anchors.verticalCenter: parent.verticalCenter }
        }
        MouseArea { id: zb; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: b.tocado() }
    }
}
