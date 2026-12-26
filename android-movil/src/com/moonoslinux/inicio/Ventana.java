package com.moonoslinux.inicio;

import android.graphics.*;
import android.view.*;
import android.widget.FrameLayout;

/** Seis resortes que se mueven juntos: el lugar, el tamaño y la forma de una ventana. Se pueden interrumpir en cualquier momento. */
final class Marco implements Choreographer.FrameCallback {
    /** Centro (x, y), escala, alto visible (sin escalar), radio de las esquinas en la pantalla y opacidad. */
    static final int CX = 0, CY = 1, S = 2, H = 3, R = 4, A = 5; private static final float[] FIN = {.4f, .4f, .0008f, .6f, .4f, .004f};
    final float[] x = new float[6], v = new float[6], m = new float[6]; private float k, z; boolean anda; private long antes; private final Runnable al; Runnable fin;
    Marco(Runnable al) { this.al = al; }
    void fija(float... q) { para(); System.arraycopy(q, 0, x, 0, 6); System.arraycopy(q, 0, m, 0, 6); java.util.Arrays.fill(v, 0); al.run(); }
    /** «fin» corre al llegar; si la persona apagó las animaciones, de inmediato. */
    void a(float k, float z, Runnable fin, float... q) { this.fin = fin; this.k = k; this.z = z; System.arraycopy(q, 0, m, 0, 6); if (!U.mov()) { System.arraycopy(q, 0, x, 0, 6); java.util.Arrays.fill(v, 0); al.run(); acaba(); return; } if (!anda) { anda = true; antes = 0; Choreographer.getInstance().postFrameCallback(this); } }
    /** Cambia la meta sin cambiar cómo se mueve (la lista de abiertas se desliza mientras las tarjetas todavía llegan). */
    void meta(float... q) { if (anda) System.arraycopy(q, 0, m, 0, 6); else fija(q); }
    void para() { anda = false; fin = null; Choreographer.getInstance().removeFrameCallback(this); }
    private void acaba() { Runnable f = fin; fin = null; if (f != null) f.run(); }
    @Override public void doFrame(long t) {
        if (!anda) return; float dt = antes == 0 ? 1 / 90f : Math.min((t - antes) / 1e9f, 1 / 24f), h = dt / 6, c = 2 * z * (float) Math.sqrt(k); antes = t; boolean ya = true;
        for (int i = 0; i < 6; i++) { for (int j = 0; j < 6; j++) { v[i] += (-k * (x[i] - m[i]) - c * v[i]) * h; x[i] += v[i] * h; } if (Math.abs(x[i] - m[i]) > FIN[i] || Math.abs(v[i]) > FIN[i] * 40) ya = false; }
        if (ya) { System.arraycopy(m, 0, x, 0, 6); java.util.Arrays.fill(v, 0); anda = false; al.run(); acaba(); return; }
        al.run(); if (anda) Choreographer.getInstance().postFrameCallback(this);
    }
}

/** La ventana de una app de MoonOS. Es una vista de verdad que se achica, se mueve y se redondea; cerca del tamaño de un ícono, se funde con su ícono. */
final class Ventana extends FrameLayout {
    final Inicio in; final Apps.App app; final Interna que; final Marco m; private final Paint p = U.pinta(-1); private final RectF t = new RectF(); private float funde;
    Ventana(Inicio in, Apps.App app, Interna que) {
        super(in); this.in = in; this.app = app; this.que = que; m = new Marco(this::pon); setBackgroundColor(Pieza.NOCHE); setPivotX(0); setPivotY(0); setVisibility(INVISIBLE); setFocusableInTouchMode(true); setDefaultFocusHighlightEnabled(false);
        setOutlineProvider(new ViewOutlineProvider() { @Override public void getOutline(View v, Outline o) { float s = Math.max(.01f, m.x[Marco.S]); o.setRoundRect(0, 0, v.getWidth(), Math.max(1, Math.round(m.x[Marco.H])), Math.max(0, m.x[Marco.R] / s)); } }); setClipToOutline(true);
        addView(que.raiz, -1, -1); acomoda();
    }
    /** El contenido va debajo de la barra de MoonOS y arriba de la línea de inicio, o del teclado si está abierto. */
    void acomoda() { que.bordes(Math.round(in.barra.alto() + U.dp(4)), Math.round(Math.max(in.pie(), in.teclado))); }
    private void pon() {
        float s = Math.max(.01f, m.x[Marco.S]), h = m.x[Marco.H]; int w = in.raiz.getWidth(); setScaleX(s); setScaleY(s); setTranslationX(m.x[Marco.CX] - w * s / 2); setTranslationY(m.x[Marco.CY] - h * s / 2); setAlpha(U.lim(m.x[Marco.A]));
        float f = app.color == null ? 0 : 1 - U.suave(.16f, .34f, s); if (f != funde) { funde = f; invalidate(); } invalidateOutline(); in.capas();
    }
    @Override protected void dispatchDraw(Canvas c) {
        super.dispatchDraw(c); if (funde <= .003f) return; float h = m.x[Marco.H], w = getWidth(), l = Math.max(w, h); t.set((w - l) / 2, (h - l) / 2, (w + l) / 2, (h + l) / 2);
        p.setColor(U.alfa(U.mezcla(app.tono, 0xFF000000, .25f) | 0xFF000000, funde)); c.drawRect(0, 0, w, h, p); p.setColor(-1); p.setAlpha((int) (255 * funde)); c.drawBitmap(app.color, null, t, p); p.setAlpha(255);
    }
    /** Mientras se mueve o está en la lista de abiertas, no se toca lo de adentro. */
    @Override public boolean onInterceptTouchEvent(MotionEvent e) { return in.mesa.tareas || in.mesa.activa != this; }
    @Override public boolean onTouchEvent(MotionEvent e) { return in.mesa.activa == this; }
}
