/* Nombre de la app activa, en negrita, al lado del logo de la barra de arriba (como en macOS).
   Sin ventanas activas dice «Escritorio». Clic: muestra u oculta las ventanas de esa app. */
import QtQuick
import QtQuick.Layouts
import QtQml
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
    }
    // OJO: no guardar «tareas.activeTask» para leerlo después con tareas.data(): es una referencia que deja
    // de servir en cuanto la lista de ventanas cambia (al cerrar una, por ejemplo), y usarla hacía caer a
    // todo el escritorio (plasmashell, SEGV en TasksModel::data; 23 de diciembre de 2026). Cada ventana lee
    // aquí sus propios datos, que Qt mantiene al día.
    property string nombre: "Escritorio"
    function revisar() {
        for (var i = 0; i < ventanas.count; i++) {
            var v = ventanas.objectAt(i);
            if (v && v.activa) { nombre = v.nombre || "Escritorio"; return }
        }
        nombre = "Escritorio";
    }
    Instantiator {
        id: ventanas
        model: tareas
        delegate: QtObject {
            required property var model
            readonly property bool activa: model ? model.IsActive === true : false
            readonly property string nombre: model ? String(model.AppName || model.display || "") : ""
            onActivaChanged: Qt.callLater(root.revisar)
            onNombreChanged: Qt.callLater(root.revisar)
        }
        onObjectAdded: Qt.callLater(root.revisar)
        onObjectRemoved: Qt.callLater(root.revisar)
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
        onTapped: {
            var ahora = tareas.activeTask;     // se pide en el momento, nunca guardada
            if (ahora && ahora.valid) tareas.requestToggleMinimized(ahora);
        }
    }
}
