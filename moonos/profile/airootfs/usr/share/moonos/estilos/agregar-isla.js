// Agrega la Isla de MoonOS al centro de la barra de arriba, en PCs que ya tenían MoonOS
// (moonos-user-setup lo corre una sola vez). Solo toca la barra si es la de MoonOS de siempre
// (menú, menú de la app, espaciadores, música, bandeja y reloj): si la persona la armó a su gusto,
// no se cambia nada. Cambia la música por la isla y vuelve a poner bandeja y reloj al final
// (los widgets nuevos siempre quedan al final de la barra).
var normales = ['org.kde.plasma.kickoff', 'org.kde.plasma.appmenu', 'org.kde.plasma.panelspacer',
                'org.moonos.musica', 'org.kde.plasma.systemtray', 'org.kde.plasma.digitalclock'];
panels().forEach(function (p) {
    if (p.location !== 'top' || knownWidgetTypes.indexOf('org.moonos.isla') < 0) return;
    if (p.widgets('org.moonos.isla').length > 0) return;
    var todos = p.widgets();
    for (var i = 0; i < todos.length; i++)
        if (normales.indexOf(todos[i].type) < 0) return;          // barra personalizada: no tocar
    if (p.widgets('org.kde.plasma.panelspacer').length === 0) return;
    p.widgets('org.moonos.musica').forEach(function (w) { w.remove(); });
    p.widgets('org.kde.plasma.systemtray').forEach(function (w) { w.remove(); });
    p.widgets('org.kde.plasma.digitalclock').forEach(function (w) { w.remove(); });
    p.addWidget('org.moonos.isla');
    p.addWidget('org.kde.plasma.panelspacer');
    p.addWidget('org.kde.plasma.systemtray');
    var reloj = p.addWidget('org.kde.plasma.digitalclock');
    try {
        reloj.currentConfigGroup = ['Appearance'];
        reloj.writeConfig('showDate', true);
        reloj.writeConfig('dateFormat', 'custom');
        reloj.writeConfig('customDateFormat', 'ddd d MMM');
        reloj.writeConfig('dateDisplayFormat', 1);
        reloj.reloadConfig();
    } catch (e) {}
});
