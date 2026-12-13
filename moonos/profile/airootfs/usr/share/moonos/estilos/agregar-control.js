// Agrega el Centro de control (org.moonos.control) a la barra de arriba, al lado de la hora, en PCs que ya
// tenían MoonOS (moonos-user-setup lo corre una sola vez). Solo toca la barra de MoonOS de siempre: si la
// persona la armó a su gusto, no se cambia nada. Los widgets nuevos quedan al final, así que se saca el reloj,
// se pone el Centro de control y se vuelve a poner el reloj con la misma configuración.
var normales = ['org.kde.plasma.kickoff', 'org.kde.plasma.appmenu', 'org.kde.plasma.panelspacer', 'org.moonos.musica',
                'org.moonos.isla', 'org.moonos.appnombre', 'org.kde.plasma.systemtray', 'org.kde.plasma.digitalclock'];
var claves = ['showDate', 'dateFormat', 'customDateFormat', 'dateDisplayFormat', 'use24hFormat', 'showSeconds'];
panels().forEach(function (p) {
    if (p.location !== 'top' || knownWidgetTypes.indexOf('org.moonos.control') < 0) return;
    if (p.widgets('org.moonos.control').length > 0) return;
    var todos = p.widgets();
    for (var i = 0; i < todos.length; i++)
        if (normales.indexOf(todos[i].type) < 0) return;          // barra personalizada: no tocar
    var relojes = p.widgets('org.kde.plasma.digitalclock');
    if (relojes.length !== 1) return;
    var antes = {};
    try {
        relojes[0].currentConfigGroup = ['Appearance'];
        claves.forEach(function (k) { var v = relojes[0].readConfig(k, null); if (v !== null && v !== undefined) antes[k] = v; });
    } catch (e) {}
    relojes[0].remove();
    p.addWidget('org.moonos.control');
    var reloj = p.addWidget('org.kde.plasma.digitalclock');
    try {
        reloj.currentConfigGroup = ['Appearance'];
        for (var k in antes) reloj.writeConfig(k, antes[k]);
        reloj.reloadConfig();
    } catch (e) {}
});
