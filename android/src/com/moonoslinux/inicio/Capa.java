package com.moonoslinux.inicio;

import android.graphics.*;
import android.view.*;

/** Algo que se abre encima del escritorio y se cierra con peso, como un resorte. Cerrada queda INVISIBLE y no GONE: así siempre está medida y abre al instante. */
abstract class Capa extends View {
    final Inicio in; final Resorte ap; boolean abierta; final Paint p = U.pinta(-1); final RectF t = new RectF();
    Capa(Inicio in, float k, float z) { super(in); this.in = in; ap = new Resorte(0, k, z, x -> { if (!abierta && x <= .002f) { if (getVisibility() != INVISIBLE) { setVisibility(INVISIBLE); alCerrar(); } } else if (getVisibility() != VISIBLE) setVisibility(VISIBLE); this.in.capas(); mueve(x); invalidate(); }); setVisibility(INVISIBLE); }
    @Override public boolean hasOverlappingRendering() { return false; }
    void abre() { abierta = true; setVisibility(VISIBLE); ap.a(1); }
    void cierra() { abierta = false; ap.a(0); }
    void mueve(float x) { }
    void alCerrar() { }
    float a() { return U.lim(ap.x); }
}

/** El menú que crece desde el dedo. */
final class Menu extends Capa {
    static final class Cosa { final int ic; final String s; final Runnable r; final int color; Cosa(int ic, String s, int color, Runnable r) { this.ic = ic; this.s = s; this.color = color; this.r = r; } }
    private Cosa[] cosas = {}; private String cab; private float ox, oy; private final RectF fin = new RectF(), caja = new RectF(); private final Paint tx = U.texto(15, U.media, -1), ca = U.texto(12.5f, U.semi, 0x99FFFFFF); private int en = -1; private final Path corte = new Path(); private Runnable luego;
    Menu(Inicio in) { super(in, 250, .74f); }
    void muestra(float x, float y, String cab, Cosa... c) {
        cosas = c; this.cab = cab; ox = x; oy = y; en = -1; luego = null; float an = U.dp(150); for (Cosa k : c) an = Math.max(an, tx.measureText(k.s) + U.dp(76)); if (cab != null) an = Math.max(an, Math.min(U.dp(280), ca.measureText(cab) + U.dp(40)));
        float al = U.dp(47) * c.length + U.dp(12) + (cab != null ? U.dp(30) : 0), l = U.lim(x - an * .3f, U.dp(12), in.ancho() - an - U.dp(12)), s = y + al + U.dp(16) > in.alto() - in.abajo ? y - al - U.dp(14) : y + U.dp(8); s = Math.max(in.arriba + U.dp(14), s); fin.set(l, s, l + an, s + al); if (!abierta) ap.fija(0); abre();
    }
    @Override void alCerrar() { Runnable r = luego; luego = null; if (r != null) r.run(); }
    /** Para las pruebas: dónde quedó cada opción. */
    String lugares() { StringBuilder b = new StringBuilder(); if (abierta) for (int i = 0; i < cosas.length; i++) b.append(" «").append(cosas[i].s).append("»=").append(Math.round(fin.centerX())).append(',').append(Math.round(filaY(i) + U.dp(23))); return b.toString(); }
    private float filaY(int i) { return fin.top + U.dp(6) + (cab != null ? U.dp(30) : 0) + i * U.dp(47); }
    @Override protected void onDraw(Canvas c) {
        float x = ap.x, r = U.dp(22), a = U.suave(0, .35f, x), k = Math.max(0, x); caja.set(U.mez(ox - U.dp(10), fin.left, k), U.mez(oy - U.dp(10), fin.top, k), U.mez(ox + U.dp(10), fin.right, k), U.mez(oy + U.dp(10), fin.bottom, k));
        in.fondo.vidrio(c, caja, Math.min(r, caja.height() / 2), 0xD616151D, a); corte.rewind(); corte.addRoundRect(caja, r, r, Path.Direction.CW); c.save(); c.clipPath(corte); float e = U.suave(.30f, .95f, x), z = .86f + .14f * U.lim(x); c.translate(caja.left - fin.left * z, caja.top - fin.top * z); c.scale(z, z);
        if (cab != null) { ca.setColor(U.alfa(0x99FFFFFF, e)); c.drawText(android.text.TextUtils.ellipsize(cab, new android.text.TextPaint(ca), fin.width() - U.dp(36), android.text.TextUtils.TruncateAt.END).toString(), fin.left + U.dp(20), fin.top + U.dp(26), ca); }
        for (int i = 0; i < cosas.length; i++) { float y = filaY(i), v = U.suave(.18f + i * .07f, .75f + i * .05f, x), d = (1 - v) * U.dp(14); if (i == en) { t.set(fin.left + U.dp(6), y, fin.right - U.dp(6), y + U.dp(47)); p.setColor(0x22FFFFFF); c.drawRoundRect(t, U.dp(16), U.dp(16), p); } U.icono(c, getContext(), cosas[i].ic, fin.left + U.dp(29), y + U.dp(23.5f) + d, U.dp(21), U.alfa(cosas[i].color, v)); tx.setColor(U.alfa(cosas[i].color, v)); c.drawText(cosas[i].s, fin.left + U.dp(52), y + U.dp(28.8f) + d, tx); }
        c.restore();
    }
    @Override public boolean onTouchEvent(MotionEvent e) {
        int i = -1; if (fin.contains(e.getX(), e.getY())) for (int k = 0; k < cosas.length; k++) if (e.getY() >= filaY(k) && e.getY() < filaY(k) + U.dp(47)) i = k;
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: if (!abierta) return false; if (!fin.contains(e.getX(), e.getY())) { cierra(); return true; }
            case MotionEvent.ACTION_MOVE: if (i != en) { if (i >= 0 && e.getActionMasked() == MotionEvent.ACTION_MOVE) performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK); en = i; invalidate(); } return true;
            case MotionEvent.ACTION_UP: if (abierta && i >= 0) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); luego = cosas[i].r; cierra(); } en = -1; invalidate(); return true;
            case MotionEvent.ACTION_CANCEL: en = -1; invalidate(); return true;
        }
        return true;
    }
    @Override void cierra() { super.cierra(); if (luego != null) { Runnable r = luego; luego = null; r.run(); } }
}

/** Al abrir una app, su ícono se levanta y la ventana crece desde ahí; al volver, el ícono regresa a su lugar. Nada tapa la pantalla: si la app se demora, se sigue viendo el escritorio. */
final class Burbuja extends Capa {
    private Apps.App app; private final RectF de = new RectF(); private Dock dock; private int cual = -1; private boolean yendo; private long desde; private RadialGradient luz;
    Burbuja(Inicio in) { super(in, 330, .72f); }
    void sale(Apps.App a, RectF d, Dock dock, int i) { app = a; de.set(d); this.dock = dock; cual = i; desde = android.os.SystemClock.uptimeMillis(); luz = new RadialGradient(0, 0, 1, new int[]{U.alfa(U.mezcla(a.tono, -1, .25f), .55f), U.alfa(U.mezcla(a.tono, -1, .25f), 0)}, null, Shader.TileMode.CLAMP); yendo = true; if (!abierta) ap.fija(0); abre(); }
    /** El ícono no se dibuja en su lugar mientras está levantado. */
    boolean tapa(int i, Dock d) { return getVisibility() == VISIBLE && d == dock && i == cual; }
    boolean tapa(Apps.App a) { return getVisibility() == VISIBLE && dock == null && a == app; }
    @Override void cierra() { yendo = false; super.cierra(); }
    @Override void alCerrar() { if (dock != null) { dock.aterriza(cual); dock.invalidate(); } else in.cajon.invalidate(); app = null; dock = null; }
    @Override void mueve(float x) { if (x < .1f) { if (dock != null) dock.invalidate(); else if (in.cajon.getVisibility() == VISIBLE) in.cajon.invalidate(); } }
    @Override protected void onDraw(Canvas c) {
        if (app == null || app.color == null) return; float x = Math.max(0, ap.x), s = (android.os.SystemClock.uptimeMillis() - desde) / 1000f, late = yendo && U.mov() ? .035f * (float) Math.sin((s - .4f) * 5.2f) * U.suave(.4f, .9f, s) : 0, l = de.width() * (1 + .20f * x + late), cx = de.centerX(), cy = de.centerY() - U.dp(9) * x;
        c.save(); c.translate(cx, cy); c.scale(l * .95f, l * .95f); p.setShader(luz); p.setAlpha((int) (255 * U.lim(x))); c.drawCircle(0, 0, 1, p); p.setShader(null); c.restore();
        float gris = dock != null && U.si("gris", true) ? 1 - U.suave(0, .5f, x) : 0; t.set(cx - l / 2, cy - l / 2, cx + l / 2, cy + l / 2); p.setAlpha(255); if (gris > 0) { p.setColorFilter(Apps.GRIS); c.drawBitmap(app.color, null, t, p); p.setColorFilter(null); p.setAlpha((int) (255 * (1 - gris))); } c.drawBitmap(app.color, null, t, p); p.setAlpha(255);
        if (yendo && in.adelante && U.mov()) postInvalidateOnAnimation();          // si la app se demora, el ícono respira: se nota que está abriendo
    }
    @Override public boolean onTouchEvent(MotionEvent e) { return abierta; }
}
