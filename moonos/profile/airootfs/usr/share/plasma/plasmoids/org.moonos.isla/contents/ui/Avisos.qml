// Los últimos avisos y las copias de archivos en marcha, con el módulo de avisos de Plasma. Va en un Loader: si el módulo
// falta, la isla sigue funcionando sin esto. No guarda nada: solo mira la misma lista que ya tiene Plasma.
import QtQuick
import org.kde.notificationmanager as NM

Item {
    id: a
    property alias lista: recientes
    property alias copias: trabajos
    readonly property int copiando: trabajos.activeJobsCount
    readonly property real avance: trabajos.jobsPercentage / 100
    NM.Notifications {
        id: recientes
        showNotifications: true; showJobs: false; showExpired: true; showDismissed: true
        sortMode: NM.Notifications.SortByDate; sortOrder: Qt.DescendingOrder; groupMode: NM.Notifications.GroupDisabled
        limit: 2
    }
    NM.Notifications {
        id: trabajos
        showNotifications: false; showJobs: true; showExpired: false; showDismissed: true
        groupMode: NM.Notifications.GroupDisabled
        limit: 2
    }
    function abrir(i) { recientes.invokeDefaultAction(recientes.index(i, 0), NM.Notifications.None) }
    function quitar(i) { recientes.close(recientes.index(i, 0)) }
}
