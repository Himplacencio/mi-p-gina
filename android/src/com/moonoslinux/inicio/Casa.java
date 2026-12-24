package com.moonoslinux.inicio;

import android.graphics.RectF;

/** Donde vive la barra: la pantalla de inicio o, en la edición completa, la tira que va encima de las demás apps. */
interface Casa {
    float arriba();
    RectF muesca();
    boolean capasOscuras();
    float claro(RectF r);
    void capas();
    void minuto();
    /** Abre el centro de control; pes: en qué pestaña (−1: la última). */
    void centro(int pes);
    void cierraCentro();
    void fiesta();
    void avisos();
}
