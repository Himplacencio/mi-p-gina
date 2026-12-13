// «No molestar» (como Concentración en macOS): calla los avisos hasta mañana a las 8 o hasta que se vuelva a tocar.
// Usa el módulo de avisos de Plasma; va en un Loader: si falta, el botón dice «No disponible».
import QtQuick
import org.kde.notificationmanager as NotificationManager

Item {
    NotificationManager.Settings { id: ajustes }
    readonly property bool activo: {
        const hasta = ajustes.notificationsInhibitedUntil
        return !!hasta && !isNaN(hasta.getTime()) && hasta.getTime() > Date.now()
    }
    function alternar() {
        if (activo) {
            ajustes.notificationsInhibitedUntil = new Date(NaN)
        } else {
            const d = new Date(); d.setDate(d.getDate() + 1); d.setHours(8, 0, 0, 0)
            ajustes.notificationsInhibitedUntil = d
        }
        ajustes.save()
    }
}
