// Quita de la bandeja el menú de pantallas de KDE: sus botones confundían izquierda y derecha. En su lugar está el de MoonOS
// (Meta + P, el Centro de control o Bienvenida). Lo corren moonos-estilo al cambiar de barra y, una vez, moonos-user-setup.
// Queda en «Configurar la bandeja del sistema» por si alguien lo quiere de vuelta.
var bandejas = 0;
panels().forEach(function (p) {
    p.widgets('org.kde.plasma.systemtray').forEach(function (w) {
        bandejas++;
        w.currentConfigGroup = [];
        var antes = Number(w.readConfig('SystrayContainmentId', 0));     // hasta Plasma 6.7 la bandeja guardaba sus cosas aparte
        var b = (antes && desktopById(antes)) || w;
        b.currentConfigGroup = ['General'];
        var lista = function (clave) { return String(b.readConfig(clave, '')).split(',').filter(function (x) { return x; }); };
        var puestos = lista('extraItems');
        if (!puestos.length) return;                    // la bandeja todavía no se armó
        if (puestos.indexOf('org.kde.kscreen') >= 0) {
            b.writeConfig('extraItems', puestos.filter(function (x) { return x != 'org.kde.kscreen'; }));
            b.reloadConfig();
        }
        print('bandeja lista');
    });
});
if (panels().length && !bandejas) print('bandeja lista');     // sin bandeja no hay nada que quitar
