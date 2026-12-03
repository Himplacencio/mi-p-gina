import QtQuick
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root
    readonly property real cycle: 29.530588853
    readonly property real reference: Date.UTC(2000, 0, 6, 18, 14)
    property real age: 0
    readonly property real fraction: (1 - Math.cos(2 * Math.PI * age / cycle)) / 2
    function updatePhase() {
        const days = (Date.now() - reference) / 86400000
        age = ((days % cycle) + cycle) % cycle
        moon.requestPaint()
    }
    Timer { interval: 3600000; repeat: true; running: true; triggeredOnStart: true; onTriggered: root.updatePhase() }

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0; color: "#0a0920" }
            GradientStop { position: 1; color: "#312654" }
        }
    }
    Repeater {
        model: 90
        Rectangle {
            required property int index
            function hash(n) { const v = Math.sin(n * 12.9898 + 78.233) * 43758.5453; return v - Math.floor(v) }
            x: hash(index * 3 + 1) * root.width
            y: hash(index * 3 + 2) * root.height * 0.9
            width: 1 + 2 * hash(index * 3 + 3)
            height: width
            radius: width / 2
            color: "#fff8ec"
            opacity: 0.25 + 0.55 * hash(index * 3 + 4)
        }
    }
    Canvas {
        id: moon
        width: Math.min(root.width, root.height) * 0.46
        height: width
        x: root.width * 0.65 - width / 2
        y: root.height * 0.43 - height / 2
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        onPaint: {
            const c = getContext("2d")
            c.reset()
            const cx = width / 2, cy = height / 2, r = Math.min(cx, cy) - 2
            if (r <= 0) return
            c.fillStyle = "#221f39"
            c.beginPath(); c.arc(cx, cy, r, 0, Math.PI * 2); c.fill()
            const direction = root.age < root.cycle / 2 ? 1 : -1
            const k = Math.cos(2 * Math.PI * root.age / root.cycle)
            const steps = 120
            c.fillStyle = "#f4ecd0"
            c.beginPath(); c.moveTo(cx, cy - r)
            for (let i = 0; i <= steps; i++) {
                const y = -r + 2 * r * i / steps
                c.lineTo(cx + direction * Math.sqrt(Math.max(0, r*r-y*y)), cy+y)
            }
            for (let i = steps; i >= 0; i--) {
                const y = -r + 2 * r * i / steps
                c.lineTo(cx + direction * k * Math.sqrt(Math.max(0, r*r-y*y)), cy+y)
            }
            c.closePath(); c.fill()
        }
    }
}
