// Íconos simples dibujados a mano (blancos), para que la isla y su panel no dependan del tema de íconos.
import QtQuick

Canvas {
    id: ic
    property string nombre: ""
    property color color: "white"
    onNombreChanged: requestPaint()
    onColorChanged: requestPaint()
    antialiasing: true
    onPaint: {
        const c = getContext("2d"), w = width, h = height, cx = w / 2, cy = h / 2
        c.reset(); c.strokeStyle = ic.color; c.fillStyle = ic.color
        c.lineWidth = Math.max(1.5, w * 0.09); c.lineCap = "round"; c.lineJoin = "round"
        const P = Math.PI
        switch (nombre) {
        case "wifi":
            for (let r of [0.42, 0.28, 0.14]) { c.beginPath(); c.arc(cx, h * 0.82, w * r * 1.05, -P * 0.78, -P * 0.22); c.stroke() }
            c.beginPath(); c.arc(cx, h * 0.8, w * 0.06, 0, 2 * P); c.fill(); break
        case "bluetooth":
            c.beginPath(); c.moveTo(w * 0.3, h * 0.3); c.lineTo(w * 0.7, h * 0.66); c.lineTo(cx, h * 0.86); c.lineTo(cx, h * 0.14)
            c.lineTo(w * 0.7, h * 0.34); c.lineTo(w * 0.3, h * 0.7); c.stroke(); break
        case "captura":
            c.beginPath(); c.roundedRect(w * 0.1, h * 0.28, w * 0.8, h * 0.56, w * 0.1, w * 0.1); c.stroke()
            c.beginPath(); c.moveTo(w * 0.36, h * 0.28); c.lineTo(w * 0.42, h * 0.16); c.lineTo(w * 0.58, h * 0.16); c.lineTo(w * 0.64, h * 0.28); c.stroke()
            c.beginPath(); c.arc(cx, h * 0.56, w * 0.15, 0, 2 * P); c.stroke(); break
        case "musica":
            c.beginPath(); c.moveTo(w * 0.38, h * 0.74); c.lineTo(w * 0.38, h * 0.2); c.lineTo(w * 0.8, h * 0.12); c.lineTo(w * 0.8, h * 0.64); c.stroke()
            c.beginPath(); c.arc(w * 0.28, h * 0.74, w * 0.11, 0, 2 * P); c.fill()
            c.beginPath(); c.arc(w * 0.7, h * 0.66, w * 0.11, 0, 2 * P); c.fill(); break
        case "clima":
            c.beginPath(); c.arc(w * 0.38, h * 0.38, w * 0.15, 0, 2 * P); c.stroke()
            for (let k = 0; k < 6; k++) { const a = -P * 0.95 + k * P * 0.22
                c.beginPath(); c.moveTo(w * 0.38 + Math.cos(a) * w * 0.22, h * 0.38 + Math.sin(a) * w * 0.22)
                c.lineTo(w * 0.38 + Math.cos(a) * w * 0.3, h * 0.38 + Math.sin(a) * w * 0.3); c.stroke() }
            c.beginPath(); c.moveTo(w * 0.32, h * 0.8); c.lineTo(w * 0.78, h * 0.8); c.arc(w * 0.74, h * 0.66, w * 0.14, P * 0.5, -P * 0.5, true)
            c.arc(w * 0.56, h * 0.56, w * 0.17, -P * 0.1, -P * 0.95, true); c.arc(w * 0.36, h * 0.68, w * 0.12, -P * 0.6, P * 0.5, true); c.stroke(); break
        case "ajustes":
            for (let k = 0; k < 8; k++) { const a = k * P / 4
                c.beginPath(); c.moveTo(cx + Math.cos(a) * w * 0.26, cy + Math.sin(a) * w * 0.26); c.lineTo(cx + Math.cos(a) * w * 0.38, cy + Math.sin(a) * w * 0.38); c.stroke() }
            c.beginPath(); c.arc(cx, cy, w * 0.25, 0, 2 * P); c.stroke()
            c.beginPath(); c.arc(cx, cy, w * 0.09, 0, 2 * P); c.stroke(); break
        case "fondos":
            c.beginPath(); c.roundedRect(w * 0.1, h * 0.2, w * 0.8, h * 0.6, w * 0.1, w * 0.1); c.stroke()
            c.beginPath(); c.arc(w * 0.33, h * 0.4, w * 0.07, 0, 2 * P); c.fill()
            c.beginPath(); c.moveTo(w * 0.14, h * 0.72); c.lineTo(w * 0.4, h * 0.54); c.lineTo(w * 0.52, h * 0.64); c.lineTo(w * 0.68, h * 0.46); c.lineTo(w * 0.87, h * 0.66); c.stroke(); break
        case "eclipse":
            c.beginPath(); c.arc(cx, cy, w * 0.36, 0, 2 * P); c.stroke()
            c.beginPath(); c.arc(cx + w * 0.07, cy - h * 0.05, w * 0.25, 0, 2 * P); c.fill(); break
        case "reloj":
            c.beginPath(); c.arc(cx, cy, w * 0.36, 0, 2 * P); c.stroke()
            c.beginPath(); c.moveTo(cx, h * 0.3); c.lineTo(cx, cy); c.lineTo(w * 0.64, h * 0.58); c.stroke(); break
        case "copia":
            c.beginPath(); c.moveTo(cx, h * 0.14); c.lineTo(cx, h * 0.6); c.moveTo(w * 0.32, h * 0.42); c.lineTo(cx, h * 0.6); c.lineTo(w * 0.68, h * 0.42)
            c.moveTo(w * 0.18, h * 0.66); c.lineTo(w * 0.18, h * 0.84); c.lineTo(w * 0.82, h * 0.84); c.lineTo(w * 0.82, h * 0.66); c.stroke(); break
        case "fijar": case "fijada":
            c.translate(cx, cy); c.rotate(P / 5); c.translate(-cx, -cy)
            c.beginPath(); c.moveTo(w * 0.34, h * 0.14); c.lineTo(w * 0.66, h * 0.14); c.moveTo(w * 0.4, h * 0.14); c.lineTo(w * 0.4, h * 0.42); c.lineTo(w * 0.26, h * 0.58)
            c.lineTo(w * 0.74, h * 0.58); c.lineTo(w * 0.6, h * 0.42); c.lineTo(w * 0.6, h * 0.14); if (nombre === "fijada") c.fill(); c.stroke()
            c.beginPath(); c.moveTo(cx, h * 0.58); c.lineTo(cx, h * 0.88); c.stroke(); break
        case "cerrar":
            c.beginPath(); c.moveTo(w * 0.24, h * 0.24); c.lineTo(w * 0.76, h * 0.76); c.moveTo(w * 0.76, h * 0.24); c.lineTo(w * 0.24, h * 0.76); c.stroke(); break
        case "bloquear":
            c.beginPath(); c.roundedRect(w * 0.2, h * 0.44, w * 0.6, h * 0.42, w * 0.08, w * 0.08); c.fill()
            c.beginPath(); c.arc(cx, h * 0.42, w * 0.19, P, 0); c.lineTo(w * 0.69, h * 0.46); c.moveTo(w * 0.31, h * 0.46); c.lineTo(w * 0.31, h * 0.42); c.stroke(); break
        case "apagar":
            c.beginPath(); c.arc(cx, cy + h * 0.04, w * 0.34, -P / 2 + 0.7, -P / 2 - 0.7 + 2 * P); c.stroke()
            c.beginPath(); c.moveTo(cx, h * 0.1); c.lineTo(cx, cy); c.stroke(); break
        case "volumen": case "mudo":
            c.beginPath(); c.moveTo(w * 0.08, h * 0.38); c.lineTo(w * 0.28, h * 0.38); c.lineTo(w * 0.52, h * 0.16)
            c.lineTo(w * 0.52, h * 0.84); c.lineTo(w * 0.28, h * 0.62); c.lineTo(w * 0.08, h * 0.62); c.closePath(); c.fill()
            if (nombre === "mudo") { c.beginPath(); c.moveTo(w * 0.66, h * 0.36); c.lineTo(w * 0.92, h * 0.64); c.moveTo(w * 0.92, h * 0.36); c.lineTo(w * 0.66, h * 0.64); c.stroke() }
            else { c.beginPath(); c.arc(w * 0.5, cy, w * 0.22, -0.8, 0.8); c.stroke(); c.beginPath(); c.arc(w * 0.5, cy, w * 0.4, -0.8, 0.8); c.stroke() }
            break
        case "anterior": case "siguiente":
            if (nombre === "anterior") { c.translate(w, 0); c.scale(-1, 1) }
            c.beginPath(); c.moveTo(w * 0.14, h * 0.24); c.lineTo(w * 0.5, cy); c.lineTo(w * 0.14, h * 0.76); c.fill()
            c.beginPath(); c.moveTo(w * 0.48, h * 0.24); c.lineTo(w * 0.84, cy); c.lineTo(w * 0.48, h * 0.76); c.fill(); break
        case "play":
            c.beginPath(); c.moveTo(w * 0.28, h * 0.16); c.lineTo(w * 0.84, cy); c.lineTo(w * 0.28, h * 0.84); c.fill(); break
        case "pausa":
            c.fillRect(w * 0.24, h * 0.18, w * 0.18, h * 0.64); c.fillRect(w * 0.58, h * 0.18, w * 0.18, h * 0.64); break
        }
    }
}
