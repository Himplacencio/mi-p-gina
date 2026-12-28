// Estilo «MoonOS Dock» (tipo macOS): barra superior fina, dock de vidrio centrado y escritorio limpio.
// Se ejecuta con el intérprete de scripts de Plasma (evaluateScript).
// Las barras se crean desde cero: modificar la barra original de Plasma la dejaba invisible.
var APPS = ['preferred://filemanager', 'preferred://browser', 'applications:steam.desktop',
            'applications:moonos-tienda.desktop', 'applications:moonos-luna.desktop', 'applications:org.kde.konsole.desktop'];
// al pasar de un estilo al otro (moonos-estilo barra) se quedan las apps que la persona ya tenía fijadas
if (typeof CONSERVAR !== 'undefined' && CONSERVAR) panels().forEach(function (p) {
    ['org.moonos.dock', 'org.kde.plasma.icontasks'].forEach(function (t) { p.widgets(t).forEach(function (w) {
        w.currentConfigGroup = ['General'];
        var fijadas = String(w.readConfig('launchers', '')).split(',').filter(function (x) { return x.length > 0; });
        if (fijadas.length > 0) APPS = fijadas;
    }); });
});

function lanzadores(tareas) {
    try {
        tareas.currentConfigGroup = ['General'];
        tareas.writeConfig('launchers', APPS);
        tareas.reloadConfig();
    } catch (e) {}
}

panels().forEach(function (p) { p.remove(); });

// 1) Barra superior fina (estilo macOS): luna y menú de la app a la izquierda;
//    la isla al centro; bandeja y fecha + hora en una línea a la derecha
var top = new Panel;
top.location = 'top';
top.height = Math.round(gridUnit * 1.35);
try { top.floating = false; top.opacity = 'translucent'; } catch (e) {}
var menu = top.addWidget('org.kde.plasma.kickoff');
try { menu.currentConfigGroup = ['General']; menu.writeConfig('icon', '/usr/share/pixmaps/moonos.png'); } catch (e) {}
// como en macOS: el nombre de la app que estás usando, en negrita, y después su menú
if (knownWidgetTypes.indexOf('org.moonos.appnombre') >= 0) top.addWidget('org.moonos.appnombre');
top.addWidget('org.kde.plasma.appmenu');
top.addWidget('org.kde.plasma.panelspacer');
// al centro, la Isla de MoonOS (música, volumen y batería); si no está, la música de siempre
if (knownWidgetTypes.indexOf('org.moonos.isla') >= 0) {
    top.addWidget('org.moonos.isla');
    top.addWidget('org.kde.plasma.panelspacer');
} else {
    top.addWidget('org.moonos.musica');
}
top.addWidget('org.kde.plasma.systemtray');
// el Centro de control (Wi-Fi, Bluetooth, música, brillo y sonido), al lado de la hora, como en macOS
if (knownWidgetTypes.indexOf('org.moonos.control') >= 0) top.addWidget('org.moonos.control');
var reloj = top.addWidget('org.kde.plasma.digitalclock');
try {
    reloj.currentConfigGroup = ['Appearance'];
    reloj.writeConfig('showDate', true);
    reloj.writeConfig('dateFormat', 'custom');
    reloj.writeConfig('customDateFormat', 'ddd d MMM');
    reloj.writeConfig('dateDisplayFormat', 1);      // la fecha al lado de la hora, en una línea
    reloj.reloadConfig();
} catch (e) {}

// 2) Dock abajo: solo las apps, centrado, flotante y de vidrio. Usa el dock de MoonOS
//    (los íconos crecen y se levantan con el mouse); si no está, el de Plasma.
var dock = new Panel;
dock.location = 'bottom';
dock.height = Math.round(gridUnit * 3.9);   // ~70 px con la letra normal (probado en un notebook)
// a la izquierda, el «Launchpad»: todas las apps en una cuadrícula a pantalla completa
if (knownWidgetTypes.indexOf('org.kde.plasma.kickerdash') >= 0) {
    var plataforma = dock.addWidget('org.kde.plasma.kickerdash');
    try { plataforma.currentConfigGroup = ['General']; plataforma.writeConfig('icon', 'moonos-launchpad');
        // como en macOS: se abre directo con todas las apps, en orden alfabético, sin «recientes»
        plataforma.writeConfig('showRecentApps', false); plataforma.writeConfig('showRecentDocs', false);
        plataforma.writeConfig('alphaSort', true);
        plataforma.reloadConfig(); } catch (e) {}
    try { plataforma.globalShortcut = 'Meta+A'; } catch (e) {}   // también con Meta + A
}
var tareas = null;
if (knownWidgetTypes.indexOf('org.moonos.dock') >= 0) tareas = dock.addWidget('org.moonos.dock');
if (!tareas) tareas = dock.addWidget('org.kde.plasma.icontasks');
lanzadores(tareas);
// a la derecha, una rayita y la papelera (se le pueden soltar archivos encima)
if (knownWidgetTypes.indexOf('org.kde.plasma.trash') >= 0) {
    if (knownWidgetTypes.indexOf('org.kde.plasma.marginsseparator') >= 0) dock.addWidget('org.kde.plasma.marginsseparator');
    dock.addWidget('org.kde.plasma.trash');
}
try { dock.lengthMode = 'fit'; dock.alignment = 'center'; dock.floating = true; dock.opacity = 'translucent'; } catch (e) {}
// Como en macOS: las ventanas maximizadas usan toda la pantalla y el dock se esconde cuando una
// ventana lo tapa (vuelve al llevar el mouse abajo). Si no, Plasma reservaba toda la franja de abajo
// y a los lados del dock se veía el escritorio.
try { dock.hiding = 'dodgewindows'; } catch (e) {}

// 3) Escritorio limpio: los widgets de vidrio (reloj, luna, calendario, música) se
//    activan en Bienvenida → Hazlo tuyo (scripts widgets.js y sin-widgets.js)
desktops().forEach(function (d) {
    ['org.moonos.reloj', 'org.moonos.luna', 'org.moonos.calendario', 'org.moonos.musica'].forEach(function (t) {
        d.widgets(t).forEach(function (w) { w.remove(); });
    });
});
