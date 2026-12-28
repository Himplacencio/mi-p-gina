// Lo que se elige de la isla en Bienvenida → Hazlo tuyo. Bienvenida escribe antes una de estas dos, con true o false:
//   «var MOSTRAR = …;» la pone o la quita de la barra;  «var PASAR = …;» se abre al pasar el puntero o solo con un clic.
// La isla no se borra, se esconde: los widgets nuevos quedan siempre al final de la barra y ya no volvería al centro.
// Las barras sin isla (la clásica, o donde se borró a mano) usan el widget de música de siempre.
panels().forEach(function (p) {
    var islas = p.widgets('org.moonos.isla'), musicas = p.widgets('org.moonos.musica');
    islas.forEach(function (w) {
        w.currentConfigGroup = ['General'];
        if (typeof MOSTRAR !== 'undefined') w.writeConfig('mostrar', MOSTRAR);
        if (typeof PASAR !== 'undefined') w.writeConfig('alPasar', PASAR);
        w.reloadConfig();
    });
    if (typeof MOSTRAR === 'undefined') return;
    if (!MOSTRAR) musicas.forEach(function (w) { w.remove(); });
    else if (!islas.length && !musicas.length && (p.location === 'top' || p.widgets('org.kde.plasma.systemtray').length)) p.addWidget('org.moonos.musica');
});
