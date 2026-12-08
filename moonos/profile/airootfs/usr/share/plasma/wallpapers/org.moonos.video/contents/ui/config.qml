/*
 * Configuración del fondo «Video (MoonOS)»: elegir el video y si se pausa cuando una ventana lo tapa.
 */
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Dialogs
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: raiz
    property string cfg_Video
    property bool cfg_PausarTapado

    RowLayout {
        Kirigami.FormData.label: "Video:"
        QQC2.TextField {
            Layout.minimumWidth: Kirigami.Units.gridUnit * 18
            text: decodeURIComponent(raiz.cfg_Video.replace(/^file:\/\//, ""))
            placeholderText: "Ningún video elegido"
            readOnly: true
        }
        QQC2.Button {
            icon.name: "document-open"
            text: "Elegir video…"
            onClicked: elegir.open()
        }
    }
    QQC2.CheckBox {
        Kirigami.FormData.label: "Ahorro:"
        text: "Pausar el video cuando una ventana tapa la pantalla"
        checked: raiz.cfg_PausarTapado
        onToggled: raiz.cfg_PausarTapado = checked
    }
    QQC2.Label {
        text: "El video se repite en bucle y nunca suena."
        opacity: 0.7
    }

    FileDialog {
        id: elegir
        title: "Elige tu video de fondo"
        nameFilters: ["Videos (*.mp4 *.webm *.mkv *.mov)"]
        onAccepted: raiz.cfg_Video = selectedFile.toString()
    }
}
