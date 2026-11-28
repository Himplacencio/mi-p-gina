// Quita los widgets de vidrio del escritorio
desktops().forEach(function (d) {
    ['org.moonos.reloj', 'org.moonos.luna', 'org.moonos.calendario', 'org.moonos.musica'].forEach(function (t) {
        d.widgets(t).forEach(function (w) { w.remove(); });
    });
});
