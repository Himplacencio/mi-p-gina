/*
 * Video (MoonOS) — fondo de pantalla con un video tuyo, en bucle y sin sonido.
 * Para gastar poco: se pausa solo cuando una ventana maximizada o a pantalla completa tapa el
 * escritorio (por ejemplo, al jugar), y sigue cuando vuelves a ver el escritorio.
 */
import QtQuick
import QtMultimedia
import org.kde.plasma.plasmoid
import org.kde.taskmanager as TaskManager

WallpaperItem {
    id: root

    readonly property string video: root.configuration.Video || ""
    readonly property bool pausarTapado: root.configuration.PausarTapado !== false

    // ---------- ¿hay una ventana tapando el escritorio? ----------
    TaskManager.VirtualDesktopInfo { id: escritorios }
    TaskManager.ActivityInfo { id: actividades }
    TaskManager.TasksModel {
        id: ventanas
        filterByVirtualDesktop: true
        filterByActivity: true
        groupMode: TaskManager.TasksModel.GroupDisabled
        virtualDesktop: escritorios.currentDesktop
        activity: actividades.currentActivity
    }
    property int tapando: 0
    Instantiator {
        model: ventanas
        delegate: QtObject {
            // las minimizadas no tapan
            readonly property bool tapa: !model.IsMinimized && (model.IsMaximized === true || model.IsFullScreen === true)
            onTapaChanged: root.tapando += tapa ? 1 : -1
            Component.onCompleted: if (tapa) root.tapando += 1
            Component.onDestruction: if (tapa) root.tapando -= 1
        }
    }
    readonly property bool tapado: pausarTapado && tapando > 0

    // ---------- fondo mientras no hay video (o si no se puede abrir) ----------
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#0a0920" }
            GradientStop { position: 1.0; color: "#3a2a7a" }
        }
        Text {
            anchors.centerIn: parent
            visible: root.video === "" || reproductor.error !== MediaPlayer.NoError
            text: root.video === "" ? "Elige tu video en Bienvenida → «Hazlo tuyo» → Fondo de pantalla"
                                    : "No se pudo abrir el video: " + reproductor.errorString
            color: "#c3b1ff"; font.pixelSize: 18
        }
    }

    // ---------- el video ----------
    VideoOutput {
        id: salida
        anchors.fill: parent
        fillMode: VideoOutput.PreserveAspectCrop   // llena la pantalla sin deformarse
        visible: root.video !== "" && reproductor.error === MediaPlayer.NoError
    }
    MediaPlayer {
        id: reproductor
        source: root.video
        videoOutput: salida
        loops: MediaPlayer.Infinite                // en bucle
        // sin AudioOutput: nunca suena
        onSourceChanged: if (source != "") play()
    }
    onTapadoChanged: tapado ? reproductor.pause() : reproductor.play()
    Component.onCompleted: if (video !== "" && !tapado) reproductor.play()
}
