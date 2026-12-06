/* Nombre de la app activa, en negrita, al lado del logo de la barra de arriba (como en macOS).
   Sin ventanas activas dice «Escritorio». Clic: muestra u oculta las ventanas de esa app. */
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.components as PlasmaComponents
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    Plasmoid.backgroundHints: "NoBackground"

    TaskManager.VirtualDesktopInfo { id: escritorios }
    TaskManager.ActivityInfo { id: actividades }
    TaskManager.TasksModel {
        id: tareas
        groupMode: TaskManager.TasksModel.GroupDisabled
        filterByVirtualDesktop: true
        filterByActivity: true
        virtualDesktop: escritorios.currentDesktop
        activity: actividades.currentActivity
        onDataChanged: root.cambios++      // el nombre de la app a veces llega un poco después
    }
    property int cambios: 0

    readonly property var activa: tareas.activeTask
    readonly property string nombre: {
        root.cambios;
        if (!activa || !activa.valid) return "Escritorio";
        var n = tareas.data(activa, TaskManager.AbstractTasksModel.AppName)
             || tareas.data(activa, Qt.DisplayRole) || "";
        return n.length > 0 ? n : "Escritorio";
    }

    Layout.minimumWidth: texto.implicitWidth + Kirigami.Units.smallSpacing * 2
    Layout.preferredWidth: Layout.minimumWidth
    Layout.maximumWidth: Kirigami.Units.gridUnit * 14
    Layout.fillHeight: true

    PlasmaComponents.Label {
        id: texto
        anchors.fill: parent
        anchors.leftMargin: Kirigami.Units.smallSpacing
        anchors.rightMargin: Kirigami.Units.smallSpacing
        text: root.nombre
        font.weight: Font.Bold
        elide: Text.ElideRight
        verticalAlignment: Text.AlignVCenter
        textFormat: Text.PlainText
    }
    TapHandler {
        onTapped: if (root.activa && root.activa.valid) tareas.requestToggleMinimized(root.activa)
    }
}
