package com.moonoslinux.inicio;

import android.graphics.*;
import android.view.*;

/** Algo que se abre encima del escritorio y se cierra con peso, como un resorte. */
abstract class Capa extends View {
    final Inicio in; final Resorte ap; boolean abierta; final Paint p = U.pinta(-1); final RectF t = new RectF();
    Capa(Inicio in, float k, float z) { super(in); this.in = in; ap = new Resorte(0, k, z, x -> { if (!abierta && x <= .002f) { if (getVisibility() != GONE) { setVisibility(GONE); alCerrar(); } } else if (getVisibility() != VISIBLE) setVisibility(VISIBLE); this.in.capas(); mueve(x); invalidate(); }); setVisibility(GONE); }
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

/** La burbuja: al abrir una app, su ícono se agranda hasta ser la pantalla; al volver, regresa a su lugar. */
final class Burbuja extends Capa {
    private Apps.App app; private final RectF de = new RectF(), r = new RectF(); private Dock dock; private int cual = -1; private final Paint borde = U.pinta(-1); private LinearGradient tono; private boolean yendo;
    Burbuja(Inicio in) { super(in, 175, .90f); borde.setStyle(Paint.Style.STROKE); }
    void sale(Apps.App a, RectF d, Dock dock, int i) { app = a; de.set(d); this.dock = dock; cual = i; tono = new LinearGradient(0, 0, 0, in.alto(), U.mezcla(a.tono, 0xFF0B0A12, .30f), U.mezcla(a.tono, 0xFF0B0A12, .72f), Shader.TileMode.CLAMP); yendo = true; if (!abierta) ap.fija(0); abre(); }
    /** El ícono del dock no se dibuja mientras está convertido en burbuja. */
    boolean tapa(int i, Dock d) { return getVisibility() == VISIBLE && d == dock && i == cual; }
    boolean tapa(Apps.App a) { return getVisibility() == VISIBLE && dock == null && a == app; }
    @Override void cierra() { yendo = false; super.cierra(); }
    @Override void alCerrar() { if (dock != null) { dock.aterriza(cual); dock.invalidate(); } else in.cajon.invalidate(); app = null; dock = null; }
    @Override void mueve(float x) { if (x < .1f) { if (dock != null) dock.invalidate(); else if (in.cajon.getVisibility() == VISIBLE) in.cajon.invalidate(); } }
    @Override protected void onDraw(Canvas c) {
        if (app == null) return; float x = ap.x, W = getWidth(), H = getHeight(), u = U.lim(x, 0, 1.03f), v = U.lim((float) Math.pow(U.lim(x), yendo ? .86f : 1.12f)), l0 = de.width();
        // crece un poco más rápido a lo alto: se siente como una gota y no como una foto que se estira
        r.set(U.mez(de.left, 0, u), U.mez(de.top, 0, v), U.mez(de.right, W, u), U.mez(de.bottom, H, v)); float ra = U.mez(l0 * .30f, U.dp(36), U.suave(0, .5f, x)), f = U.suave(.0f, .20f, x), ic = U.mez(l0, U.dp(92), U.suave(0, .7f, x)), ai = 1 - U.suave(.72f, 1f, x) * .15f;
        p.setShader(tono); p.setAlpha((int) (255 * f)); c.drawRoundRect(r, ra, ra, p); p.setShader(null); float g = U.dp(1.4f); borde.setStrokeWidth(g); borde.setShader(new LinearGradient(r.left, r.top, r.right, r.bottom, new int[]{0xAAFFFFFF, 0x10FFFFFF, 0x55FFFFFF}, null, Shader.TileMode.CLAMP)); borde.setAlpha((int) (255 * f * (1 - U.suave(.75f, 1, x)))); t.set(r); t.inset(g / 2, g / 2); c.drawRoundRect(t, ra, ra, borde);
        float gris = dock != null && U.si("gris", true) ? 1 - U.suave(0, .22f, x) : 0; t.set(r.centerX() - ic / 2, r.centerY() - ic / 2, r.centerX() + ic / 2, r.centerY() + ic / 2); p.setColor(-1); if (app.color == null) return; if (gris > 0) { c.drawBitmap(app.gris, null, t, p); p.setAlpha((int) (255 * (1 - gris))); } else p.setAlpha((int) (255 * ai)); c.drawBitmap(app.color, null, t, p); p.setAlpha(255);
    }
    @Override public boolean onTouchEvent(MotionEvent e) { return abierta; }
}
