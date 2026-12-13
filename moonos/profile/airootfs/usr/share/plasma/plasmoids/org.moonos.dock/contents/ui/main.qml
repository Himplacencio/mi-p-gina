/* Dock de MoonOS: las apps fijadas y abiertas; al pasar el mouse los íconos crecen y se levantan
   (el de debajo del puntero más, los vecinos un poco). Clic: abrir / cambiar / minimizar.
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
    readonly property real zoom: Math.max(1, Math.min(Plasmoid.configuration.zoom, (height * 0.98 - margen) / icono))
    readonly property int margen: Math.round(icono * 0.16)    // lugar para el puntito de abajo
    property real mouseX: -1000          // posición del mouse sobre el dock (-1000 = fuera)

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
            model: tareas

            delegate: Item {
                id: tarea
                required property var model
                required property int index

                width: root.celda
                height: fila.height

                readonly property var indice: tareas.makeModelIndex(index)
                readonly property bool esLanzador: model.IsLauncher === true
                readonly property bool activa: model.IsActive === true
                // cuánto crece: 1 lejos del mouse, «zoom» justo debajo (curva suave hasta 2 celdas)
                readonly property real cercania: {
                    var c = tarea.x + fila.x + width / 2;
                    var d = Math.abs(root.mouseX - c) / (root.celda * 2.2);
                    return d >= 1 ? 0 : (Math.cos(d * Math.PI) + 1) / 2;
                }
                readonly property real escala: 1 + (root.zoom - 1) * cercania

                Kirigami.Icon {
                    id: imagen
                    source: tarea.model.decoration
                    // se dibuja al tamaño grande y se achica en reposo: así no se pixela al crecer
                    width: Math.round(root.icono * root.zoom)
                    height: width
                    anchors.horizontalCenter: parent.horizontalCenter
                    // abajo, dejando lugar para el puntito; sube al crecer
                    y: parent.height - height - root.margen - rebote
                    transformOrigin: Item.Bottom
                    scale: tarea.escala / root.zoom
                    smooth: true
                    active: encima.hovered && tarea.cercania > 0.6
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
                    mainText: tarea.model.AppName || tarea.model.display || ""
                    subText: tarea.model.ChildCount > 1 ? tarea.model.ChildCount + " ventanas" : ""
                    location: Plasmoid.location
                }

                TapHandler {
                    acceptedButtons: Qt.LeftButton
                    onTapped: {
                        if (tarea.esLanzador || tarea.model.IsStartup)
                            tareas.requestActivate(tarea.indice);
                        else if (tarea.activa && tarea.model.ChildCount <= 1)
                            tareas.requestToggleMinimized(tarea.indice);
                        else
                            tareas.requestActivate(tarea.indice);
                    }
                }
                TapHandler {
                    acceptedButtons: Qt.MiddleButton
                    onTapped: tareas.requestNewInstance(tarea.indice)
                }
                TapHandler {
                    acceptedButtons: Qt.RightButton
                    onTapped: menu.openRelative()
                }

                PlasmaExtras.Menu {
                    id: menu
                    visualParent: tarea

                    PlasmaExtras.MenuItem {
                        text: "Nueva ventana"
                        icon: "list-add"
                        onClicked: tareas.requestNewInstance(tarea.indice)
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
                        onClicked: tareas.requestClose(tarea.indice)
                    }
                }
            }
        }
    }
}
