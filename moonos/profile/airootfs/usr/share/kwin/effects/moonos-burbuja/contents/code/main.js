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
        effect.animationEnded.connect(this.termino.bind(this));
        this.leer();
    }
    leer() {
        this.abrir = animationTime(effect.readConfig("Abrir", 460) || 460);
        this.espera = Math.max(1, animationTime(70));
        this.cerrar = animationTime(effect.readConfig("Cerrar", 260) || 260);
    }
    static sirve(w) {
        const clase = String(w.windowClass);
        if (clase.indexOf("plasmashell") === 0) return w.hasDecoration;
        if (/^(ksmserver|ksplash|spectacle)/.test(clase)) return false;
        // lo que se dibuja encima de toda la pantalla y ya trae su propia animación
        if (/moonos-fondos|moonos-luna-brillo|barra/.test(clase)) return false;
        if (w.popupWindow || w.lockScreen || w.outline || !w.managed) return false;
        return w.hasDecoration || w.normalWindow || w.dialog;
    }
    animar(w, desde, hasta, ms, curva) {
        return animate({
            window: w, duration: ms, curve: curva,
            animations: [{ type: Effect.ShaderUniform, fragmentShader: this.dibujo, uniform: "progreso", from: desde, to: hasta }]
        });
    }
    /*
     * Va en dos pasos. Mientras se usa un dibujo propio, KWin no vuelve a pintar la barra de título: si la app cambia
     * de tamaño justo al aparecer (Konsole, Steam…), la barra salía rota hasta el final. Por eso la ventana espera
     * invisible un instante, se pinta entera y recién ahí empieza la burbuja.
     */
    abre(w) {
        if (effects.hasActiveFullScreenEffect || !Burbuja.sirve(w) || !w.visible) return;
        if (effect.isGrabbed(w, Effect.WindowAddedGrabRole)) return;
        // «tapa» dura un poco más que «espera», para que no se alcance a ver la ventana entera entre un paso y otro. Las dos
        // terminan solas (nunca «set», que es para siempre): si algo fallara, la ventana aparece igual.
        w.burbujaTapa = animate({ window: w, duration: this.espera * 1.7, animations: [{ type: Effect.Opacity, from: 0.0, to: 0.0 }] });
        w.burbujaEspera = animate({ window: w, duration: this.espera, animations: [{ type: Effect.Opacity, from: 1.0, to: 1.0 }] });
        w.burbujaCambio = (v, antes) => {      // si cambia de tamaño a mitad de camino, se muestra de una vez
            if (w.burbujaAbre && antes && (Math.abs(antes.width - w.width) > 1 || Math.abs(antes.height - w.height) > 1)) this.soltar(w);
        };
        w.windowFrameGeometryChanged.connect(w.burbujaCambio);
    }
    termino(w) {      // lo primero que termina es la espera
        if (!w || !w.burbujaEspera) return;
        delete w.burbujaEspera;
        if (!w.deleted) w.burbujaAbre = this.animar(w, 0.0, 1.0, this.abrir, QEasingCurve.OutCubic);
    }
    soltar(w) {      // deja la ventana normal
        for (const n of ["burbujaTapa", "burbujaEspera", "burbujaAbre"]) if (w[n]) { const id = w[n]; delete w[n]; cancel(id); }
        if (w.burbujaCambio) { w.windowFrameGeometryChanged.disconnect(w.burbujaCambio); delete w.burbujaCambio; }
    }
    cierra(w) {
        if (effects.hasActiveFullScreenEffect || !Burbuja.sirve(w) || !w.visible || w.skipsCloseAnimation) return;
        if (effect.isGrabbed(w, Effect.WindowClosedGrabRole)) return;
        this.soltar(w);
        w.burbujaCierra = this.animar(w, 1.0, 0.0, this.cerrar, QEasingCurve.InCubic);
    }
    otroLaAnima(w, que) {
        if (que === Effect.WindowAddedGrabRole && (w.burbujaAbre || w.burbujaEspera) && effect.isGrabbed(w, que)) this.soltar(w);
        else if (que === Effect.WindowClosedGrabRole && w.burbujaCierra && effect.isGrabbed(w, que)) { cancel(w.burbujaCierra); delete w.burbujaCierra; }
    }
}

new Burbuja();
