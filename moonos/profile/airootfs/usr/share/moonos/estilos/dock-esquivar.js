// Arreglo para quien ya tenía MoonOS: el dock de abajo (centrado y del tamaño de sus apps) pasa a
// «esquivar ventanas», como en macOS. Así las ventanas maximizadas usan toda la pantalla en vez de
// dejar una franja con el escritorio a los lados del dock. Las barras que ocupan todo el ancho no se tocan.
panels().forEach(function (p) {
    if (p.location !== 'bottom' || p.lengthMode !== 'fit') return;
    var tieneDock = p.widgets().some(function (w) {
        return w.type === 'org.moonos.dock' || w.type === 'org.kde.plasma.icontasks';
    });
    if (tieneDock && p.hiding === 'none') p.hiding = 'dodgewindows';
});
