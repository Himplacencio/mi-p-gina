/*
 * MoonOS: las ventanas se abren como una burbuja que crece desde el centro (y se cierran encogiéndose igual).
 * El dibujo del círculo está en contents/shaders/burbuja*.frag. Solo toca las ventanas de las apps: los menús,
 * los avisos y la barra tienen su propia animación. Reemplaza a «Escala» de KDE (son del mismo grupo: va una sola).
 */
"use strict";

class Burbuja {
    constructor() {
        this.dibujo = effect.addFragmentShader(Effect.MapTexture, "burbuja.frag");
        effect.configChanged.connect(this.leer.bind(this));
        effects.windowAdded.connect(this.abre.bind(this));
        effects.windowClosed.connect(this.cierra.bind(this));
        effects.windowDataChanged.connect(this.otroLaAnima.bind(this));
        this.leer();
    }
    leer() {
        this.abrir = animationTime(effect.readConfig("Abrir", 460) || 460);
        this.cerrar = animationTime(effect.readConfig("Cerrar", 260) || 260);
    }
    static sirve(w) {
        const clase = String(w.windowClass);
        if (clase.indexOf("plasmashell") === 0) return w.hasDecoration;
        if (/^(ksmserver|ksplash|spectacle)/.test(clase)) return false;
        // lo que se dibuja encima de toda la pantalla y ya trae su propia animación
        if (/moonos-fondos|moonos-luna-rapida|moonos-brillo|barra/.test(clase)) return false;
        if (w.popupWindow || w.lockScreen || w.outline || !w.managed) return false;
        return w.hasDecoration || w.normalWindow || w.dialog;
    }
    animar(w, desde, hasta, ms, curva) {
        return animate({
            window: w, duration: ms, curve: curva,
            animations: [{ type: Effect.ShaderUniform, fragmentShader: this.dibujo, uniform: "progreso", from: desde, to: hasta }]
        });
    }
    abre(w) {
        if (effects.hasActiveFullScreenEffect || !Burbuja.sirve(w) || !w.visible) return;
        if (effect.isGrabbed(w, Effect.WindowAddedGrabRole)) return;
        w.burbujaAbre = this.animar(w, 0.0, 1.0, this.abrir, QEasingCurve.OutCubic);
    }
    cierra(w) {
        if (effects.hasActiveFullScreenEffect || !Burbuja.sirve(w) || !w.visible || w.skipsCloseAnimation) return;
        if (effect.isGrabbed(w, Effect.WindowClosedGrabRole)) return;
        if (w.burbujaAbre) { cancel(w.burbujaAbre); delete w.burbujaAbre; }
        w.burbujaCierra = this.animar(w, 1.0, 0.0, this.cerrar, QEasingCurve.InCubic);
    }
    otroLaAnima(w, que) {
        if (que === Effect.WindowAddedGrabRole && w.burbujaAbre && effect.isGrabbed(w, que)) { cancel(w.burbujaAbre); delete w.burbujaAbre; }
        else if (que === Effect.WindowClosedGrabRole && w.burbujaCierra && effect.isGrabbed(w, que)) { cancel(w.burbujaCierra); delete w.burbujaCierra; }
    }
}

new Burbuja();
