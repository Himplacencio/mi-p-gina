import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_letrasOscuras: oscuras.checked
    property alias cfg_mostrarHora: hora.checked
    property alias cfg_mostrarFecha: fecha.checked
    Kirigami.FormLayout {
        QQC2.CheckBox { id: oscuras; text: "Letras oscuras (para fondos claros)" }
        QQC2.CheckBox { id: fecha; text: "Mostrar la fecha" }
        QQC2.CheckBox { id: hora; text: "Mostrar la hora" }
    }
}
