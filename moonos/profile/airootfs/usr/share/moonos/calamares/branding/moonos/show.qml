/* Presentación que se muestra mientras se instala MoonOS */
import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation

    Timer {
        interval: 9000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    // fondo oscuro detrás de las diapositivas (sin esto queda un borde blanco alrededor)
    Rectangle { anchors.fill: parent; color: "#14122b"; z: -1 }

    function onActivate() { presentation.currentSlide = 0; }
    function onLeave() { }

    component MoonSlide: Slide {
        property string heading
        property string body
        Rectangle { anchors.fill: parent; color: "#14122b" }
        Image {
            source: "logo.png"
            width: 140; height: 140
            fillMode: Image.PreserveAspectFit
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: parent.top; anchors.topMargin: 40
        }
        Text {
            text: heading
            color: "#ece6ff"; font.pixelSize: 30; font.bold: true
            anchors.horizontalCenter: parent.horizontalCenter
            y: 200
        }
        Text {
            text: body
            color: "#c8c2e8"; font.pixelSize: 17
            wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter
            width: parent.width * 0.75
            anchors.horizontalCenter: parent.horizontalCenter
            y: 260
        }
    }

    MoonSlide {
        heading: "Bienvenido a MoonOS"
        body: "Un sistema basado en Arch Linux, pensado para jugar y para el día a día."
    }
    MoonSlide {
        heading: "Listo para jugar"
        body: "Steam, GameMode y MangoHud vienen preinstalados. Lutris y Gamescope son opcionales."
    }
    MoonSlide {
        heading: "Drivers automáticos"
        body: "MoonOS detecta tu tarjeta gráfica (NVIDIA, AMD o Intel) e instala los drivers adecuados."
    }
    MoonSlide {
        heading: "Kernel zen"
        body: "El kernel linux-zen de Arch está afinado para el escritorio y los juegos: responde antes y con menos tirones."
    }
}
