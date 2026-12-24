/*
 * Pantalla de bloqueo de MoonOS. Es un «fondo» para el bloqueo de Plasma: dibuja la hora grande y la fecha y, si suena
 * música, la carátula, el fondo con los colores del álbum y la letra. La contraseña, los botones y la seguridad son
 * los de Plasma, sin tocar: si algo de aquí falla, el bloqueo sigue funcionando igual.
 */
import QtQuick
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root
    property date ahora: new Date()
    Timer {      // despierta solo al cambiar el minuto
        interval: 60000 - (Date.now() % 60000) + 40; running: true; repeat: true
        onTriggered: { root.ahora = new Date(); interval = 60000 - (Date.now() % 60000) + 40; }
    }
    FontLoader { id: fuente; source: "file:///usr/share/fonts/moonos/MoonOSDia.ttf" }

    // en un Loader: si la parte de música fallara, quedan el fondo y la hora
    readonly property var m: cargaMusica.item
    readonly property bool conMusica: root.configuration.mostrarMusica !== false && !!m && m.suena
    property real paso: conMusica ? 1 : 0        // 0 = solo la hora, 1 = con la música
    Behavior on paso { NumberAnimation { duration: 900; easing.type: Easing.InOutCubic } }
    Loader { id: cargaMusica; active: root.configuration.mostrarMusica !== false; source: "Musica.qml"; onLoaded: item.conLetra = Qt.binding(() => root.configuration.mostrarLetra !== false) }

    Rectangle { anchors.fill: parent; color: "#0b0b0f" }
    Image {
        id: fondo
        anchors.fill: parent; fillMode: Image.PreserveAspectCrop; asynchronous: true
        source: root.configuration.Image || "file:///usr/share/wallpapers/MoonOS-Marea/contents/images/2560x1440.jpg"
        sourceSize: Qt.size(root.width, 0)
        opacity: status === Image.Ready ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 500 } }
    }
    Loader {
        anchors.fill: parent; active: root.paso > 0 && !!root.m; opacity: root.paso
        sourceComponent: FondoAlbum { arte: root.m ? root.m.arte : "" }
    }
    Rectangle {      // se oscurece un poco arriba para que la hora se lea sobre cualquier foto
        width: parent.width; height: parent.height * .62
        gradient: Gradient { GradientStop { position: 0; color: "#80000000" } GradientStop { position: .5; color: "#38000000" } GradientStop { position: 1; color: "#00000000" } }
    }

    readonly property real u: Math.min(height / 1080, width / 1500)
    Column {
        id: reloj
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.height * .13 - root.paso * root.height * .065
        scale: 1 - root.paso * .42; transformOrigin: Item.Top
        spacing: 14 * root.u
        opacity: 0
        Component.onCompleted: entra.start()
        NumberAnimation { id: entra; target: reloj; property: "opacity"; to: 1; duration: 700; easing.type: Easing.OutCubic }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: { const t = Qt.locale().toString(root.ahora, "dddd d 'de' MMMM"); return Qt.locale().name.startsWith("es") || Qt.locale().name.startsWith("pt") ? t.charAt(0).toUpperCase() + t.slice(1) : Qt.locale().toString(root.ahora, "dddd, d MMMM"); }
            color: "white"; opacity: .92; font.pixelSize: 30 * root.u; font.weight: Font.DemiBold
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatTime(root.ahora, "hh:mm")
            color: "white"; font.family: fuente.name; font.pixelSize: 190 * root.u
            renderType: Text.CurveRendering
        }
    }

    Loader {
        anchors.fill: parent; active: root.paso > 0 && !!root.m; opacity: root.paso
        sourceComponent: Cancion { musica: root.m; u: root.u; paso: root.paso }
    }
}
