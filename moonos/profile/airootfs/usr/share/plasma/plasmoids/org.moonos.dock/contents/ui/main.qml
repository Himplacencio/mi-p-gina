/* Dock de MoonOS: las apps fijadas y abiertas; al pasar el mouse los íconos crecen y se levantan
   (el de debajo del puntero más, los vecinos un poco), como en macOS. La barra de Plasma recorta lo
   que se sale de ella, así que los íconos grandes se dibujan en una «lupa»: una ventana transparente
   encima del dock. Mientras está abierta, la lupa recibe el mouse y los clics (en Wayland la ventana
   de arriba se queda con el mouse aunque sea transparente) y se cierra cuando el mouse sale del dock.
   Clic: abrir / cambiar / minimizar.
   Clic del medio: otra ventana. Clic derecho: nueva ventana, fijar o quitar del dock, cerrar. */
import QtQuick
import QtQuick.Layouts
import QtQuick.Effects
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.extras as PlasmaExtras
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation

    // el ícono en reposo ocupa casi todo el alto de la barra; al crecer llega justo hasta el borde
    // de arriba (la barra recorta lo que se sale, así que el zoom se limita a lo que cabe)
    readonly property int icono: Math.max(16, Math.round(Math.min(height, Kirigami.Units.gridUnit * 8) * 0.76))
    readonly property int celda: Math.round(icono * 1.12)
    // con la lupa los íconos pueden salir de la barra (como en macOS); sin ella, solo lo que cabe
    readonly property bool conLupa: Plasmoid.configuration.lupa === true && (Plasmoid.location === PlasmaCore.Types.BottomEdge)
    readonly property real zoom: conLupa ? Math.max(1, Plasmoid.configuration.zoom)
                                         : Math.max(1, Math.min(Plasmoid.configuration.zoom, (height * 0.98 - margen) / icono))
    readonly property int margen: Math.round(icono * 0.16)    // lugar para el puntito de abajo
    property real mouseX: -1000          // posición del mouse sobre el dock (-1000 = fuera)

    // El dock NO cambia de tamaño con el mouse: si la barra de Plasma se agranda y se achica según
    // el mouse, al arrancar con el mouse encima entra en un ciclo que traba el escritorio
    Layout.minimumWidth: fila.implicitWidth
    Layout.preferredWidth: fila.implicitWidth
    Layout.maximumWidth: fila.implicitWidth
    Layout.fillHeight: true

    TaskManager.VirtualDesktopInfo { id: escritorios }
    TaskManager.ActivityInfo { id: actividades }

    TaskManager.TasksModel {
        id: tareas
        groupMode: TaskManager.TasksModel.GroupApplications
        groupInline: false
        sortMode: TaskManager.TasksModel.SortManual
        launchInPlace: true
        separateLaunchers: false
        hideActivatedLaunchers: true
        filterByVirtualDesktop: true
        filterByActivity: true
        virtualDesktop: escritorios.currentDesktop
        activity: actividades.currentActivity
        // La lista de apps NO se enlaza con la configuración: enlazadas se avisaban en círculo y,
        // si algo las movía al mismo tiempo (por ejemplo cambiar el tema de íconos al iniciar),
        // Qt cortaba el enlace y el dock quedaba vacío. Se copian a mano en las dos direcciones.
        // Solo se guarda lo que la persona cambió (fijar o quitar una app). Si la lista cambia sola
        // (Plasma recargando las apps al cambiar el tema de íconos, por ejemplo) NO se guarda: antes
        // eso podía guardar una lista vacía y el dock quedaba vacío para siempre.
        Component.onCompleted: root.cargarLanzadores()
        onLauncherListChanged: {
            if (root.copiando) return
            if (root.porUsuario) {
                root.porUsuario = false
                if (JSON.stringify(launcherList) !== JSON.stringify(Plasmoid.configuration.launchers))
                    Plasmoid.configuration.launchers = launcherList
            } else if (launcherList.length < (Plasmoid.configuration.launchers || []).length) {
                reponer.restart()
            }
        }
    }
    Timer { id: reponer; interval: 1500; onTriggered: root.cargarLanzadores() }   // vuelve a lo guardado
    // Revisión: si hay apps guardadas pero el dock no muestra ninguna (pasa a veces cuando se cambia
    // el tema de íconos al iniciar sesión y Plasma recarga la lista de apps), se cargan de nuevo
    Timer {
        interval: 3000; repeat: true; running: true
        onTriggered: {
            const guardados = Plasmoid.configuration.launchers || []
            if (guardados.length > 0 && tareas.count === 0) {
                root.copiando = true
                tareas.launcherList = []
                tareas.launcherList = guardados
                root.copiando = false
            }
        }
    }
    // al cambiar el tema de íconos, Plasma dejaba en el dock los del tema anterior: se piden de nuevo
    property bool renovar: false
    readonly property string temaIconos: Plasmoid.configuration.iconos || ""
    onTemaIconosChanged: { renovar = true; finRenovar.restart() }
    Timer { id: finRenovar; interval: 60; onTriggered: root.renovar = false }
    property bool copiando: false
    property bool porUsuario: false
    function fijarOQuitar(url, fijada) {
        porUsuario = true
        if (fijada) tareas.requestRemoveLauncher(url); else tareas.requestAddLauncher(url)
        finUsuario.restart()     // por si el aviso del cambio llega un poco después
    }
    Timer { id: finUsuario; interval: 1000; onTriggered: root.porUsuario = false }
    function cargarLanzadores() {
        const guardados = Plasmoid.configuration.launchers || []
        if (JSON.stringify(guardados) === JSON.stringify(tareas.launcherList)) return
        copiando = true
        tareas.launcherList = guardados
        copiando = false
    }
    // cuando la configuración cambia desde afuera (Bienvenida, scripts de estilo), se vuelve a copiar
    readonly property var lanzadoresGuardados: Plasmoid.configuration.launchers
    onLanzadoresGuardadosChanged: cargarLanzadores()

    // ---- Apps agregadas con «Añadir al panel» ----
    // El menú de KDE no conoce este dock: deja la app al lado, como un widget suelto que no crece ni
    // toma el estilo de los demás. Aquí se fija en el dock y, solo si quedó fijada, se quita el suelto.
    // Los accesos que no son apps (carpetas, páginas) se dejan como están.
    property var recogidos: []
    function lanzadorDe(url) {
        const u = String(url)
        if (!u.endsWith(".desktop")) return ""
        const m = u.match(/\/share\/applications\/([^\/]+\.desktop)$/)
        return m ? "applications:" + decodeURIComponent(m[1]) : u
    }
    function recogerSueltos() {
        const caja = Plasmoid.containment
        if (!caja || copiando) return
        for (const suelto of Array.from(caja.applets)) {
            if (suelto.pluginName !== "org.kde.plasma.icon" || recogidos.indexOf(suelto.id) >= 0) continue
            const app = lanzadorDe(suelto.url)
            const quitar = suelto.internalAction("remove")
            if (!app || !quitar || !quitar.enabled) continue
            if (tareas.launcherPosition(app) < 0) fijarOQuitar(app, false)
            if (tareas.launcherPosition(app) < 0) continue
            recogidos.push(suelto.id)
            quitar.trigger()
            quitar.trigger()     // la segunda vez lo quita del todo, sin el aviso de «deshacer»
        }
    }
    // un momento después: el widget recién agregado todavía no termina de cargar su app
    Timer { id: recoger; interval: 1200; running: true; onTriggered: root.recogerSueltos() }
    Connections {
        target: Plasmoid.containment
        function onAppletAdded() { recoger.restart() }
    }

    // ---- La lupa ----
    // lugar extra a los lados (los íconos se separan al crecer) y arriba (crecen hacia arriba)
    // cuánto pueden salirse los íconos por cada lado del dock al separarse (sin tapar la papelera)
    readonly property real holgura: celda * 0.35
    readonly property int extraLado: Math.round(celda * (zoom - 1) * 2.5) + 8
    readonly property int extraArriba: Math.round(icono * (zoom - 1)) + Kirigami.Units.gridUnit * 3
    // el mouse está sobre el dock: en la barra o en la franja de abajo de la lupa
    readonly property bool mouseEncima: encima.hovered || enLupa.dentro
    // abierta mientras el mouse está encima, y un poquito más: así el paso del mouse de la barra
    // a la lupa (que queda encima) no la cierra
    readonly property bool lupaAbierta: conLupa && (mouseEncima || cerrando.running)
    // los íconos de la barra se esconden solo cuando la lupa ya se ve (si no, parpadearían)
    property bool lupaLista: false
    onLupaAbiertaChanged: {
        if (lupaAbierta) { ubicarLupa(); mostrarLupa.restart() }
        else { mostrarLupa.stop(); lupaLista = false }
    }
    Timer { id: mostrarLupa; interval: 120; onTriggered: { root.ubicarLupa(); root.lupaLista = true } }
    // al salir el mouse los íconos vuelven a su tamaño en la lupa y después se cierra
    Timer { id: cerrando; interval: 300 }
    onMouseEncimaChanged: {
        if (mouseEncima) cerrando.stop();
        else if (conLupa) { cerrando.restart(); mouseX = -1000 }
    }
    // cuánto se corre a la derecha el ícono «i» porque los de su izquierda crecieron
    function corrido(i) {
        var s = 0;
        for (var j = 0; j < i; j++) { var t = repetidor.itemAt(j); if (t) s += celda * (t.escalaSuave - 1) }
        var yo = repetidor.itemAt(i); if (yo) s += celda * (yo.escalaSuave - 1) / 2;
        return s;
    }
    // el corrimiento justo debajo del mouse: se resta para que el ícono del mouse no se mueva
    function corridoMouse() {
        var s = 0, x = mouseX - fila.x;
        for (var j = 0; j < repetidor.count; j++) {
            var t = repetidor.itemAt(j); if (!t) continue;
            var f = Math.max(0, Math.min(1, (x - t.x) / celda));
            s += celda * (t.escalaSuave - 1) * f;
        }
        return s;
    }
    // La lupa es otra ventana: al pasar el mouse a ella, la barra (que se esconde sola cuando hay una ventana
    // encima) creía que el mouse se había ido y se escondía, y los íconos grandes quedaban flotando. Plasma
    // deja la barra visible mientras se vea una ventana «hija» de ella: por eso la lupa se marca como hija.
    readonly property var ventanaBarra: root.Window.window
    onVentanaBarraChanged: atarLupa()
    // si la barra se va a otra pantalla (o cambia de lugar) con el mouse encima, la lupa va con ella: antes los íconos
    // grandes se quedaban solos en la pantalla de antes hasta mover el mouse
    Connections {
        target: root.ventanaBarra
        function onScreenChanged() { if (root.lupaAbierta) Qt.callLater(root.ubicarLupa) }
        function onXChanged() { if (root.lupaAbierta) Qt.callLater(root.ubicarLupa) }
        function onYChanged() { if (root.lupaAbierta) Qt.callLater(root.ubicarLupa) }
    }
    function atarLupa() {
        try {
            if (ventanaBarra && lupa.transientParent !== ventanaBarra) lupa.transientParent = ventanaBarra;
        } catch (e) { console.log("moonos-dock: no se pudo atar la lupa a la barra:", e) }
    }
    function ubicarLupa() {
        atarLupa();
        var g = fila.mapToGlobal(0, 0);
        lupa.x = Math.round(g.x - extraLado);
        lupa.y = Math.round(g.y + fila.height - lupaCaja.height);
    }

    PlasmaCore.Dialog {
        id: lupa
        type: PlasmaCore.Dialog.OnScreenDisplay
        flags: Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus
        backgroundHints: PlasmaCore.Dialog.NoBackground
        location: PlasmaCore.Types.Floating
        hideOnWindowDeactivate: false
        visible: root.lupaAbierta

        mainItem: Item {
            id: lupaCaja
            width: fila.width + root.extraLado * 2
            height: fila.height + root.extraArriba
            // Los íconos se separan al crecer, pero sin salirse más que «holgura» por cada lado: si no
            // caben, se separan un poco menos («junta» < 1). El ícono del mouse se queda quieto, salvo
            // cerca de las puntas, donde se corre un poco para no tapar el Launchpad ni la papelera.
            readonly property real total: {
                var t = 0;
                for (var j = 0; j < repetidor.count; j++) { var it = repetidor.itemAt(j); if (it) t += root.celda * (it.escalaSuave - 1) }
                return t;
            }
            readonly property real junta: total > 0 ? Math.min(1, 2 * root.holgura / total) : 1
            // el mouse sobre la lupa: solo cuenta la franja del dock (más arriba, la lupa se cierra)
            HoverHandler {
                id: enLupa
                readonly property bool dentro: hovered && point.position.y >= lupaCaja.height - fila.height
                onPointChanged: if (dentro) root.mouseX = point.position.x - root.extraLado + fila.x
            }
            readonly property real centro: {
                var s = root.corridoMouse();
                if (total <= 0) return s;
                var medio = root.holgura / junta;
                var bajo = total - medio, alto = medio;
                return bajo > alto ? (bajo + alto) / 2 : Math.max(bajo, Math.min(alto, s));
            }

            Repeater {
                model: root.conLupa ? tareas : null
                delegate: Item {
                    id: grande
                    required property var model
                    required property int index
                    readonly property var abajo: repetidor.itemAt(index)
                    readonly property real escala: abajo ? abajo.escalaSuave : 1
                    width: root.celda; height: lupaCaja.height
                    x: root.extraLado + (abajo ? abajo.x : 0) + lupaCaja.junta * (root.corrido(index) - lupaCaja.centro)

                    Kirigami.Icon {
                        id: iconoGrande
                        source: root.renovar ? "" : grande.model.decoration
                        width: Math.round(root.icono * root.zoom); height: width
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: parent.height - height - root.margen - (grande.abajo ? grande.abajo.rebote : 0)
                        transformOrigin: Item.Bottom
                        scale: grande.escala / root.zoom
                        smooth: true
                        layer.enabled: Plasmoid.configuration.monocromo === true && GraphicsInfo.api !== GraphicsInfo.Software
                        layer.effect: MultiEffect {
                            saturation: -1.0 + (grande.abajo ? grande.abajo.cercania : 0)
                            brightness: -0.04
                        }
                    }
                    // los clics en la lupa hacen lo mismo que en el dock de abajo
                    TapHandler {
                        acceptedButtons: Qt.LeftButton | Qt.MiddleButton | Qt.RightButton
                        onTapped: (punto, boton) => {
                            if (!grande.abajo) return;
                            if (boton === Qt.MiddleButton) grande.abajo.clicMedio();
                            else if (boton === Qt.RightButton) { root.lupaLista = false; grande.abajo.abrirMenu() }
                            else grande.abajo.clic();
                        }
                    }
                    // el nombre de la app encima del ícono del mouse (como en macOS)
                    Rectangle {
                        readonly property bool ver: grande.abajo && grande.abajo.cercania > 0.85 && root.mouseEncima
                        opacity: ver ? 1 : 0
                        Behavior on opacity { NumberAnimation { duration: 120 } }
                        color: Qt.rgba(0.08, 0.08, 0.1, 0.88)
                        border.color: Qt.rgba(1, 1, 1, 0.12)
                        radius: 7
                        width: nombre.implicitWidth + 20; height: nombre.implicitHeight + 10
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: iconoGrande.y + iconoGrande.height * (1 - iconoGrande.scale) - height - 8
                        Text {
                            id: nombre
                            anchors.centerIn: parent
                            text: grande.model.AppName || grande.model.display || ""
                            color: "white"
                            font.pixelSize: Kirigami.Theme.defaultFont.pixelSize
                        }
                    }
                }
            }
        }
    }

    HoverHandler {
        id: encima
        onPointChanged: root.mouseX = hovered ? point.position.x : -1000
        onHoveredChanged: if (!hovered) root.mouseX = -1000
    }

    Row {
        id: fila
        anchors.centerIn: parent
        height: parent.height

        Repeater {
            id: repetidor
            model: tareas

            delegate: Item {
                id: tarea
                required property var model
                required property int index

                width: root.celda
                height: fila.height

                // se pide en el momento del clic: guardada, deja de servir si la lista cambia y Plasma se cae
                function indice() { return tareas.makeModelIndex(index) }
                readonly property bool esLanzador: model.IsLauncher === true
                readonly property bool activa: model.IsActive === true
                // cuánto crece: 1 lejos del mouse, «zoom» justo debajo (curva suave hasta 2 celdas)
                readonly property real cercania: {
                    var c = tarea.x + fila.x + width / 2;
                    var d = Math.abs(root.mouseX - c) / (root.celda * 2.2);
                    return d >= 1 ? 0 : (Math.cos(d * Math.PI) + 1) / 2;
                }
                readonly property real escala: 1 + (root.zoom - 1) * cercania
                // la misma escala, pero con animación (la usa la lupa)
                property real escalaSuave: escala
                Behavior on escalaSuave { NumberAnimation { duration: 110; easing.type: Easing.OutCubic } }
                property alias rebote: imagen.rebote

                Kirigami.Icon {
                    id: imagen
                    source: root.renovar ? "" : tarea.model.decoration
                    // se dibuja al tamaño grande y se achica en reposo: así no se pixela al crecer
                    width: Math.round(root.icono * root.zoom)
                    height: width
                    anchors.horizontalCenter: parent.horizontalCenter
                    // abajo, dejando lugar para el puntito; sube al crecer
                    y: parent.height - height - root.margen - rebote
                    transformOrigin: Item.Bottom
                    scale: tarea.escala / root.zoom
                    smooth: true
                    // (sin «active»: ese estado de KDE aclaraba el ícono y se veía medio blanco)
                    // con la lupa, los íconos grandes se dibujan allá y estos se esconden
                    opacity: root.lupaLista ? 0 : 1
                    // Estilo Noche: íconos en gris; recuperan el color bajo el mouse
                    // (sin tarjeta de video, «software», el efecto no se dibuja: ahí se dejan a color)
                    layer.enabled: Plasmoid.configuration.monocromo === true && GraphicsInfo.api !== GraphicsInfo.Software
                    layer.effect: MultiEffect {
                        saturation: -1.0 + tarea.cercania
                        brightness: -0.04
                    }
                    property real rebote: 0

                    Behavior on scale { NumberAnimation { duration: 110; easing.type: Easing.OutCubic } }

                    // la app está abriendo: rebota 3 veces como máximo (antes rebotaba hasta que abría)
                    SequentialAnimation on rebote {
                        running: tarea.model.IsStartup === true
                        loops: 3
                        alwaysRunToEnd: true   // si la app abre a mitad de un salto, termina abajo
                        NumberAnimation { from: 0; to: root.icono * 0.3; duration: 260; easing.type: Easing.OutQuad }
                        NumberAnimation { to: 0; duration: 260; easing.type: Easing.InQuad }
                    }
                }

                // puntito de «abierta» (más largo si es la ventana activa)
                Rectangle {
                    visible: !tarea.esLanzador
                    width: tarea.activa ? root.icono * 0.36 : Math.max(4, root.icono * 0.1)
                    height: Math.max(4, root.icono * 0.1)
                    radius: height / 2
                    color: tarea.activa ? Kirigami.Theme.highlightColor : Kirigami.Theme.textColor
                    opacity: tarea.activa ? 1 : 0.7
                    anchors.horizontalCenter: parent.horizontalCenter
                    anchors.bottom: parent.bottom
                    anchors.bottomMargin: Math.round(root.icono * 0.05)
                    Behavior on width { NumberAnimation { duration: 150 } }
                }

                PlasmaCore.ToolTipArea {
                    anchors.fill: parent
                    active: !root.conLupa     // con la lupa el nombre se muestra encima del ícono
                    mainText: tarea.model.AppName || tarea.model.display || ""
                    subText: tarea.model.ChildCount > 1 ? tarea.model.ChildCount + " ventanas" : ""
                    location: Plasmoid.location
                }

                function clic() {
                        if (tarea.esLanzador || tarea.model.IsStartup)
                            tareas.requestActivate(tarea.indice());
                        else if (tarea.activa && tarea.model.ChildCount <= 1)
                            tareas.requestToggleMinimized(tarea.indice());
                        else
                            tareas.requestActivate(tarea.indice());
                }
                function clicMedio() { tareas.requestNewInstance(tarea.indice()) }
                function abrirMenu() { menu.openRelative() }
                TapHandler {
                    acceptedButtons: Qt.LeftButton
                    onTapped: tarea.clic()
                }
                TapHandler {
                    acceptedButtons: Qt.MiddleButton
                    onTapped: tarea.clicMedio()
                }
                TapHandler {
                    acceptedButtons: Qt.RightButton
                    onTapped: tarea.abrirMenu()
                }

                PlasmaExtras.Menu {
                    id: menu
                    visualParent: tarea

                    PlasmaExtras.MenuItem {
                        text: "Nueva ventana"
                        icon: "list-add"
                        onClicked: tareas.requestNewInstance(tarea.indice())
                    }
                    PlasmaExtras.MenuItem {
                        readonly property url url: tarea.model.LauncherUrlWithoutIcon
                        readonly property bool fijada: tareas.launcherPosition(url) >= 0
                        text: fijada ? "Quitar del dock" : "Fijar en el dock"
                        icon: fijada ? "window-unpin" : "window-pin"
                        onClicked: root.fijarOQuitar(url, fijada)
                    }
                    PlasmaExtras.MenuItem {
                        visible: !tarea.esLanzador
                        text: tarea.model.ChildCount > 1 ? "Cerrar todas" : "Cerrar"
                        icon: "window-close"
                        onClicked: tareas.requestClose(tarea.indice())
                    }
                }
            }
        }
    }
}
