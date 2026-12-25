package com.moonoslinux.inicio;

import android.annotation.SuppressLint;
import android.graphics.Canvas;
import android.graphics.PixelFormat;
import android.view.*;

/**
 * Cuando una pantalla esconde la barra de Android y el celular tiene muesca, el teclado llega hasta arriba y pinta ese pedazo de su propio color
 * (casi blanco en algunos), encima de MoonOS. Mientras se escribe, esta tira va encima del teclado y muestra lo mismo que hay debajo: el fondo y
 * nuestra barra. No recibe toques.
 */
@SuppressLint("ViewConstructor") final class Techo extends View {
    private final Inicio in; private boolean puesto; private final Runnable quita = this::quita; private final ViewTreeObserver.OnDrawListener espejo = this::invalidate;
    Techo(Inicio in) { super(in); this.in = in; }

    /** Se pone al entrar al buscador, antes de que suba el teclado, y se queda un momento al salir, mientras baja. */
    void pon(boolean si) {
        in.raiz.removeCallbacks(quita); if (!si) { if (puesto) in.raiz.postDelayed(quita, 450); return; } if (puesto || !in.tapaTeclado() || in.raiz.getWindowToken() == null) return;
        WindowManager.LayoutParams l = new WindowManager.LayoutParams(-1, (int) Math.ceil(in.barra.alto()), WindowManager.LayoutParams.TYPE_APPLICATION_PANEL, WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN | WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS | WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED, PixelFormat.OPAQUE);
        l.gravity = Gravity.TOP; l.token = in.raiz.getWindowToken(); l.setTitle("MoonOS: techo"); l.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS; l.setFitInsetsTypes(0);
        try { in.getWindowManager().addView(this, l); puesto = true; in.raiz.getViewTreeObserver().addOnDrawListener(espejo); } catch (RuntimeException e) { U.nota("sin techo: " + e); }
    }
    void quita() { in.raiz.removeCallbacks(quita); if (!puesto) return; puesto = false; in.raiz.getViewTreeObserver().removeOnDrawListener(espejo); in.getWindowManager().removeViewImmediate(this); }
    boolean puesto() { return puesto; }

    @Override protected void onDraw(Canvas c) {
        c.drawColor(0xFF0B0A14);
        for (int i = 0; i < in.raiz.getChildCount(); i++) {
            View v = in.raiz.getChildAt(i); float a = v.getAlpha(); if (v == in.esc || v == in.cajon || v == in.cajon.busca || v.getVisibility() != VISIBLE || a < .01f || v.getY() >= getHeight()) continue;
            int s = c.save(); c.translate(v.getLeft(), v.getTop()); c.concat(v.getMatrix()); if (a < .99f) c.saveLayerAlpha(0, 0, v.getWidth(), getHeight(), (int) (255 * a)); v.draw(c); c.restoreToCount(s);
        }
    }
}
