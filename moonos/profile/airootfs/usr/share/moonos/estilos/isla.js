// Pone o quita la isla de la barra de arriba (Bienvenida → Hazlo tuyo). Bienvenida escribe antes «var MOSTRAR = true;» o false.
// La isla no se borra, se esconde: los widgets nuevos quedan siempre al final de la barra y ya no volvería al centro.
// Las barras sin isla (la clásica, o donde se borró a mano) usan el widget de música de siempre.
panels().forEach(function (p) {
    var islas = p.widgets('org.moonos.isla'), musicas = p.widgets('org.moonos.musica');
    islas.forEach(function (w) {
        w.currentConfigGroup = ['General'];
        w.writeConfig('mostrar', MOSTRAR);
        w.reloadConfig();
    });
    if (!MOSTRAR) musicas.forEach(function (w) { w.remove(); });
    else if (!islas.length && !musicas.length && (p.location === 'top' || p.widgets('org.kde.plasma.systemtray').length)) p.addWidget('org.moonos.musica');
});
