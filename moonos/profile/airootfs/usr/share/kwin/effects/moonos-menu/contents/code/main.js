/*
 * MoonOS: el menú de inicio (tecla Windows) y las ventanitas de la barra (calendario, volumen, red…)
 * aparecen creciendo suave desde un poco más chicas, con un fundido, y se van igual al cerrarse.
 * Reemplaza al efecto «Ventanas emergentes deslizantes» de KDE (en /etc/xdg/kwinrc se apaga).
 * Solo toca las ventanitas de plasmashell: las ventanas de las apps siguen con su animación normal.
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
