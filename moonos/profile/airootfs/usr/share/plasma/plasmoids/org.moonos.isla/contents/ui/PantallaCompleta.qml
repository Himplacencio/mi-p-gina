// Avisa cuando la ventana en uso pasa a pantalla completa (un juego, un video): la isla fijada se cierra, porque ahí no se ve
// y su disco seguiría girando detrás del juego. Solo existe mientras la isla está fijada.
// No guarda referencias a las ventanas (eso cerraba el escritorio): cada una avisa por su cuenta.
import QtQuick
import org.kde.taskmanager as TaskManager

Item {
    id: p
    signal tapada()
    TaskManager.TasksModel { id: ventanas; groupMode: TaskManager.TasksModel.GroupDisabled }
    Repeater {
        model: ventanas
        delegate: Item {
            required property var model
            readonly property bool llena: model.IsActive === true && model.IsFullScreen === true
            onLlenaChanged: if (llena) p.tapada()
            Component.onCompleted: if (llena) p.tapada()
        }
    }
}
