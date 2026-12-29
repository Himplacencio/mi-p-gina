package com.moonoslinux.inicio;

/** La edición básica no toca el panel de Android: no pide ningún permiso especial. */
final class Sistema {
    static boolean hay() { return false; }
    /** La de la Play Store es esta misma; «construir.sh» cambia el valor. */
    static final boolean TIENDA = false;
    static boolean activo() { return false; }
    static boolean abre() { return false; }
    static void inicio(boolean s) { }
    static void cierra() { }
    static void robado() { }
    static android.view.WindowManager ventanas() { return null; }
    static android.view.WindowManager.LayoutParams techo(int alto) { return null; }
    static String resumen() { return "sin panel propio"; }
    static Ajustes guia(Inicio in) { return null; }
    static Ajustes.Fila gestos(Inicio in, Ajustes a) { return null; }
}
