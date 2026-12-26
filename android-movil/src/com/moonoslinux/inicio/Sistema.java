package com.moonoslinux.inicio;

/** MoonOS Móvil vive entero en su propia pantalla: no toca el panel de Android ni pide permisos especiales. Esto es lo que las piezas del launcher preguntan. */
final class Sistema {
    static android.view.WindowManager ventanas() { return null; }
    static android.view.WindowManager.LayoutParams techo(int alto) { return null; }
}
