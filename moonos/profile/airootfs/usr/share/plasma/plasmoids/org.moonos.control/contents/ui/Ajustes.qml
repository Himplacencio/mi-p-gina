import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_pildoras: pildoras.checked
    Kirigami.FormLayout {
        QQC2.CheckBox { id: pildoras; text: "Mostrar la memoria y la temperatura en la barra" }
    }
}
