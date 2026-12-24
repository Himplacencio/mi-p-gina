/* Ajustes de la pantalla de bloqueo de MoonOS (Preferencias → Bloqueo de pantalla → Apariencia). */
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Dialogs as Dialogos
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: hoja
    property string cfg_Image
    property alias cfg_mostrarMusica: musica.checked
    property alias cfg_mostrarLetra: letra.checked
    twinFormLayouts: typeof parentLayout !== "undefined" ? parentLayout : []

    QQC2.Button {
        Kirigami.FormData.label: "Fondo:"
        icon.name: "document-open"
        text: "Elegir imagen…"
        onClicked: archivo.open()
        Dialogos.FileDialog { id: archivo; nameFilters: ["Imágenes (*.jpg *.jpeg *.png *.webp *.avif *.jxl)"]; onAccepted: hoja.cfg_Image = selectedFile.toString() }
    }
    QQC2.CheckBox { id: musica; Kirigami.FormData.label: "Música:"; text: "Mostrar la carátula de lo que suena" }
    QQC2.CheckBox { id: letra; enabled: musica.checked; text: "Mostrar la letra (si está activada en la isla)" }
}
