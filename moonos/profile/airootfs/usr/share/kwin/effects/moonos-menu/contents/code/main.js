/*
 * MoonOS: el menú de inicio (tecla Windows) y las ventanitas de la barra (calendario, volumen, red…)
 * aparecen creciendo suave desde un poco más chicas, con un fundido, y se van igual al cerrarse.
 * Reemplaza al efecto «Ventanas emergentes deslizantes» de KDE (en /etc/xdg/kwinrc se apaga).
 * Solo toca las ventanitas de plasmashell: las ventanas de las apps siguen con su animación normal.
 * Más abajo, la animación del dock al esconderse y volver, que en KDE también hacía ese efecto.
 */
"use strict";

var menuMoonOS = {
    abrir: 380,     // milisegundos
    cerrar: 180,
    desde: 0.86,    // tamaño al empezar a aparecer
    baja: 28,       // píxeles que baja mientras aparece (viene desde la barra de arriba)

    esMenu: function (w) {
        if (!w || w.deleted && w.skipsCloseAnimation) return false;
        if (String(w.windowClass).indexOf("plasmashell") !== 0) return false;
        if (w.dock || w.desktopWindow || w.tooltip || w.notification || w.criticalNotification
            || w.onScreenDisplay || w.splash || w.outline) return false;
        return true;
    },
    abierta: function (w) {
        if (effects.hasActiveFullScreenEffect || !menuMoonOS.esMenu(w) || !w.visible) return;
        // «true»: le quita el turno a «Ventanas emergentes que se desvanecen» de KDE. Sin esto ese efecto ganaba y
        // el menú solo se fundía, sin crecer (se descubrió el 24 de diciembre de 2026).
        if (!effect.grab(w, Effect.WindowAddedGrabRole, true)) return;
        w.setData(Effect.WindowForceBlurRole, true);
        w.setData(Effect.WindowForceBackgroundContrastRole, true);
        w.moonosEntrada = animate({
            window: w,
            curve: QEasingCurve.OutBack,
            duration: animationTime(menuMoonOS.abrir),
            animations: [
                { type: Effect.Scale, from: menuMoonOS.desde, to: 1.0 },
                { type: Effect.Translation, from: { value1: 0, value2: -menuMoonOS.baja }, to: { value1: 0, value2: 0 } },
                { type: Effect.Opacity, from: 0.0, to: 1.0, curve: QEasingCurve.OutCubic }
            ]
        });
    },
    cerrada: function (w) {
        if (effects.hasActiveFullScreenEffect || !menuMoonOS.esMenu(w) || !w.visible) return;
        if (!effect.grab(w, Effect.WindowClosedGrabRole, true)) return;
        if (w.moonosEntrada) { cancel(w.moonosEntrada); delete w.moonosEntrada; }
        w.setData(Effect.WindowForceBlurRole, true);
        w.setData(Effect.WindowForceBackgroundContrastRole, true);
        animate({
            window: w,
            curve: QEasingCurve.InCubic,
            duration: animationTime(menuMoonOS.cerrar),
            animations: [
                { type: Effect.Scale, to: 0.94 },
                { type: Effect.Translation, to: { value1: 0, value2: -12 } },
                { type: Effect.Opacity, to: 0.0 }
            ]
        });
    },
    init: function () {
        effects.windowAdded.connect(menuMoonOS.abierta);
        effects.windowClosed.connect(menuMoonOS.cerrada);
    }
};

menuMoonOS.init();

/*
 * El dock (y cualquier barra que se esconda sola): baja suave hacia su borde mientras se desvanece, y vuelve igual.
 * En KDE lo hace el mismo efecto que este reemplaza: al apagarlo, el dock aparecía y desaparecía de golpe.
 */
var barraMoonOS = {
    irse: 460,
    venir: 380,

    // cuánto hay que correrla para que salga de la pantalla por el borde que tiene más cerca
    salida: function (w) {
        const p = w.screen.geometry, b = w.geometry;
        const lados = [
            { d: p.y + p.height - (b.y + b.height), x: 0, y: p.y + p.height - b.y },
            { d: b.y - p.y, x: 0, y: p.y - (b.y + b.height) },
            { d: b.x - p.x, x: p.x - (b.x + b.width), y: 0 },
            { d: p.x + p.width - (b.x + b.width), x: p.x + p.width - b.x, y: 0 }
        ].filter((l) => l.x === 0 ? b.width >= b.height : b.height > b.width);
        return lados.reduce((a, l) => l.d < a.d ? l : a);
    },
    mover: function (w, seVa) {
        const s = barraMoonOS.salida(w), fuera = { value1: s.x, value2: s.y }, sitio = { value1: 0, value2: 0 };
        return animate({
            window: w,
            duration: animationTime(seVa ? barraMoonOS.irse : barraMoonOS.venir),
            curve: seVa ? QEasingCurve.InOutCubic : QEasingCurve.OutCubic,
            animations: [
                { type: Effect.Translation, from: seVa ? sitio : fuera, to: seVa ? fuera : sitio },
                { type: Effect.Opacity, from: seVa ? 1.0 : 0.0, to: seVa ? 0.0 : 1.0, curve: seVa ? QEasingCurve.InCubic : QEasingCurve.OutQuad }
            ]
        });
    },
    cambio: function (w) {
        if (effects.hasActiveFullScreenEffect) return;
        const seVa = !w.visible;
        // si cambia de idea a mitad de camino, vuelve desde donde está y no desde el principio
        if (w.moonosBarra && redirect(w.moonosBarra, w.moonosSeIba === seVa ? Effect.Forward : Effect.Backward)) return;
        w.setData(Effect.WindowForceBlurRole, true);
        w.moonosSeIba = seVa;
        w.moonosBarra = barraMoonOS.mover(w, seVa);
        w.moonosDesde = Date.now();
    },
    // Los íconos agrandados del dock van en su propia ventana: si aparece mientras la barra todavía viene subiendo, sube con
    // ella lo que le falte (con estas curvas, lo que falta de la animación es la misma animación más corta y desde más cerca).
    acompanar: function (w) {
        if (!w.dock || String(w.windowClass).indexOf("plasmashell") !== 0) return;     // KWin también la cuenta como barra
        const b = w.geometry;
        effects.stackingOrder.forEach(function (d) {
            if (d === w || !d.moonosBarra || d.moonosSeIba) return;
            const g = d.geometry, todo = animationTime(barraMoonOS.venir), falta = 1 - (Date.now() - d.moonosDesde) / todo;
            if (falta <= 0.05 || falta > 1 || b.x >= g.x + g.width || b.x + b.width <= g.x || b.y >= g.y + g.height || b.y + b.height <= g.y) return;
            const s = barraMoonOS.salida(d), parte = Math.pow(falta, 3);
            animate({
                window: w,
                duration: Math.round(todo * falta),
                curve: QEasingCurve.OutCubic,
                animations: [
                    { type: Effect.Translation, from: { value1: s.x * parte, value2: s.y * parte }, to: { value1: 0, value2: 0 } },
                    { type: Effect.Opacity, from: 1 - falta * falta, to: 1.0, curve: QEasingCurve.OutQuad }
                ]
            });
        });
    },
    vigilar: function (w) {
        if (w.dock && String(w.windowClass).indexOf("plasmashell") === 0) w.windowHiddenChanged.connect(barraMoonOS.cambio);
    },
    init: function () {
        effects.windowAdded.connect(barraMoonOS.vigilar);
        effects.windowAdded.connect(barraMoonOS.acompanar);
        effects.stackingOrder.forEach(barraMoonOS.vigilar);
        effect.animationEnded.connect(function (w) { if (w) delete w.moonosBarra; });
    }
};

barraMoonOS.init();
