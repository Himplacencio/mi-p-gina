package com.moonoslinux.inicio;

import android.annotation.SuppressLint;
import android.graphics.Canvas;
import android.graphics.PixelFormat;
import android.os.SystemClock;
import android.view.*;

/**
 * Cuando una pantalla esconde la barra de Android y el celular tiene muesca, el teclado llega hasta arriba y pinta ese pedazo de su propio color
 * (casi blanco en algunos), encima de MoonOS. Mientras se escribe, esta tira va encima del teclado y muestra lo mismo que hay debajo: el fondo y
 * nuestra barra. No recibe toques.
 *
 * Con el panel propio (edición completa) queda puesta siempre en el inicio, vacía, y además se dibuja al volver de otra app, al deslizar desde arriba y
 * al llegar un aviso: ahí se ve un rato la barra de Android (mientras se va, antes de que baje nuestro panel o junto con el aviso), y no hay cómo
 * pedirle que no lo haga.
 */
@SuppressLint("ViewConstructor") final class Techo extends View {
    static Techo actual; private final Inicio in; private boolean puesto, fijo, escribe, tapa, ve; private int cuadros; private long hasta, pintado; private WindowManager wm; private final Runnable quita = this::quita, baja = () -> { escribe = false; cambia(); }, destapa = () -> { tapa = false; cambia(); }; private final ViewTreeObserver.OnDrawListener espejo = this::invalidate;
    Techo(Inicio in) { super(in); this.in = in; }

    /** Se pone al entrar al buscador, antes de que suba el teclado, y se queda un momento al salir, mientras baja. */
    void pon(boolean si) {
        if (fijo) { in.raiz.removeCallbacks(baja); if (si) { escribe = true; cambia(); } else in.raiz.postDelayed(baja, 450); return; }
        in.raiz.removeCallbacks(quita); if (!si) { if (puesto) in.raiz.postDelayed(quita, 450); return; } if (puesto || !in.tapaTeclado() || in.raiz.getWindowToken() == null) return;
        WindowManager.LayoutParams l = new WindowManager.LayoutParams(-1, (int) Math.ceil(in.barra.alto()), WindowManager.LayoutParams.TYPE_APPLICATION_PANEL, WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN | WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS | WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED, PixelFormat.OPAQUE);
        l.gravity = Gravity.TOP; l.token = in.raiz.getWindowToken(); l.setTitle("MoonOS: techo"); l.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS; l.setFitInsetsTypes(0);
        try { wm = in.getWindowManager(); wm.addView(this, l); puesto = true; in.raiz.getViewTreeObserver().addOnDrawListener(espejo); } catch (RuntimeException e) { U.nota("sin techo: " + e); }
    }
    /** Con el panel propio: se deja puesta mientras se ve el inicio. */
    void sigue() {
        WindowManager s = in.adelante && !U.si("barra", false) ? Sistema.ventanas() : null; if (s == null) { if (fijo) quita(); return; } int al = (int) Math.ceil(in.barra.alto());
        if (fijo) { WindowManager.LayoutParams l = (WindowManager.LayoutParams) getLayoutParams(); if (l.height != al) { l.height = al; wm.updateViewLayout(this, l); } return; }
        if (puesto) quita(); try { s.addView(this, Sistema.techo(al)); wm = s; puesto = fijo = true; actual = this; } catch (RuntimeException e) { U.nota("sin techo: " + e); }
    }
    /** Se vuelve de otra app, el dedo baja desde el borde de arriba o llega un aviso que se va a asomar: se tapa la barra de Android, que ya viene, hasta que se vuelva a guardar. */
    void tapa() { tapa(3500); }
    /** Por lo menos ese rato: si ya iba a quedar más, no se acorta. */
    void tapa(long ms) { if (!fijo) return; if (!tapa || SystemClock.uptimeMillis() + ms > hasta) suelta(ms); if (!tapa) { tapa = true; cambia(); } }
    /** Se quita después de ese rato, aunque fuera a quedar más. */
    void suelta(long ms) { hasta = SystemClock.uptimeMillis() + ms; in.raiz.removeCallbacks(destapa); in.raiz.postDelayed(destapa, ms); }
    /**
     * ¿Ya se ve la copia en la pantalla? Dibujarla no alcanza: esta ventana se acaba de agregar y su primer cuadro espera turno detrás del primero del inicio,
     * que es pesado. Android no avisa cuándo se ve: se espera a que haya dibujado tres cuadros y un poco más.
     */
    boolean listo() { return ve && cuadros >= 3 && SystemClock.uptimeMillis() - pintado > 300; }
    private void cambia() { boolean v = fijo && (escribe || tapa); if (v == ve) return; ve = v; cuadros = 0; if (v) in.raiz.getViewTreeObserver().addOnDrawListener(espejo); else in.raiz.getViewTreeObserver().removeOnDrawListener(espejo); invalidate(); }
    void quita() {
        for (Runnable r : new Runnable[]{quita, baja, destapa}) in.raiz.removeCallbacks(r); if (!puesto) return; escribe = tapa = false; if (fijo) { cambia(); fijo = false; if (actual == this) actual = null; } else in.raiz.getViewTreeObserver().removeOnDrawListener(espejo); puesto = false;
        try { wm.removeViewImmediate(this); } catch (RuntimeException e) { /* Android ya la había quitado, junto con el permiso */ }
    }
    boolean puesto() { return fijo ? ve : puesto; }

    @Override protected void onDraw(Canvas c) {
        if (fijo && !ve || in.raiz.getWidth() == 0) return; c.drawColor(0xFF0B0A14); if (cuadros < 3) { pintado = SystemClock.uptimeMillis(); if (++cuadros < 3) postInvalidateOnAnimation(); }
        for (int i = 0; i < in.raiz.getChildCount(); i++) {
            View v = in.raiz.getChildAt(i); float a = v.getAlpha(); if (v == in.esc || v == in.cajon || v == in.cajon.busca || v.getVisibility() != VISIBLE || a < .01f || v.getY() >= getHeight()) continue;
            int s = c.save(); c.translate(v.getLeft(), v.getTop()); c.concat(v.getMatrix()); if (a < .99f) c.saveLayerAlpha(0, 0, v.getWidth(), getHeight(), (int) (255 * a)); v.draw(c); c.restoreToCount(s);
        }
    }
}
