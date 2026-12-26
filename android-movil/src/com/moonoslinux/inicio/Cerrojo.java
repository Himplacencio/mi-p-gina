package com.moonoslinux.inicio;

import android.graphics.*;
import android.text.format.DateFormat;
import android.view.*;
import java.text.SimpleDateFormat;
import java.util.*;

/**
 * La pantalla de bloqueo de MoonOS: se desliza hacia arriba para entrar. Es parte de la experiencia, no un seguro: el PIN, la huella y el patrón son
 * siempre los del celular.
 */
final class Cerrojo extends Capa {
    private final Paint hora = U.texto(80, U.dia, -1), dia = U.texto(17, U.dia, -1), ay = U.texto(13.5f, U.media, -1); private String h = "", d = ""; private float y0, tira, desde; private boolean mueve; private float yq; private long mq; private VelocityTracker vel; private final int slop;
    Cerrojo(Inicio in) { super(in, 150, .95f); slop = ViewConfiguration.get(in).getScaledTouchSlop(); for (Paint q : new Paint[]{hora, dia, ay}) q.setTextAlign(Paint.Align.CENTER); dia.setLetterSpacing(.18f); hora.setLetterSpacing(.04f); }
    void pon() { if (abierta && ap.x >= 1) return; minuto(); abierta = true; setVisibility(VISIBLE); ap.fija(1); in.capas(); }
    void minuto() { Date q = new Date(); Locale es = new Locale("es"); h = DateFormat.getTimeFormat(in).format(q).replaceAll("[^0-9:]", ""); d = new SimpleDateFormat("EEEE d 'de' MMMM", es).format(q).toUpperCase(es); invalidate(); }
    @Override void cierra() { super.cierra(); in.entro(); }
    @Override protected void onDraw(Canvas c) {
        float x = U.lim(ap.x), w = getWidth(), H = getHeight(), a = U.suave(.35f, 1, x), up = (1 - x) * H * .55f; if (w == 0) return; float lado = Math.min(w, U.dp(480)); boolean os = in.fondo.claridad(new RectF(w * .1f, H * .14f, w * .9f, H * .34f))[0] > .55f; int k = os ? 0xFF17151F : -1; hora.setTextSize(100); hora.setTextSize(Math.min(100 * lado * .62f / Math.max(1, hora.measureText(h)), lado * .27f));
        if (os) { hora.clearShadowLayer(); dia.clearShadowLayer(); } else { hora.setShadowLayer(U.dp(16), 0, U.dp(3), 0x66000000); dia.setShadowLayer(U.dp(8), 0, U.dp(2), 0x66000000); }
        dia.setTextSize(lado * .040f); dia.setColor(U.alfa(k, a * .92f)); c.drawText(d, w / 2, H * .165f - up, dia); hora.setColor(U.alfa(k, a)); c.drawText(h, w / 2 + hora.getTextSize() * .02f, H * .165f + hora.getTextSize() * 1.05f - up, hora);
        boolean ob = in.fondo.claridad(new RectF(w * .2f, H * .86f, w * .8f, H * .96f))[0] > .55f; int j = ob ? 0xFF17151F : -1; float y = H - in.pie() - U.dp(34) - up * .6f; ay.setColor(U.alfa(j, a * .85f)); c.drawText("Desliza hacia arriba para entrar", w / 2, y, ay); U.icono(c, in, R.drawable.ic_candado, w / 2, y - U.dp(32), U.dp(22), U.alfa(j, a * .9f));
    }
    @Override public boolean onTouchEvent(MotionEvent e) {
        float y = e.getRawY(); if (vel == null) vel = VelocityTracker.obtain(); vel.addMovement(e);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: if (!abierta) { suelta(); return false; } y0 = y; mueve = false; desde = ap.x; return true;
            case MotionEvent.ACTION_MOVE: va(y); if (Math.abs(y - yq) > U.dp(2)) { yq = y; mq = e.getEventTime(); } return true;
            case MotionEvent.ACTION_UP: va(y); vel.computeCurrentVelocity(1000); float v = e.getEventTime() - mq > 90 ? 0 : vel.getYVelocity(); if (mueve && (ap.x < .72f || v < -U.dp(500))) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); cierra(); } else { if (!mueve) { ap.v = -2.4f; } ap.a(1); } suelta(); return true;
            case MotionEvent.ACTION_CANCEL: ap.a(1); suelta(); return true;
        }
        return true;
    }
    private void va(float y) { if (!mueve && Math.abs(y - y0) > slop) { mueve = true; y0 += Math.copySign(slop, y - y0); } if (mueve) ap.fija(U.lim(desde - (y0 - y) / (getHeight() * .5f), .02f, 1)); }
    private void suelta() { if (vel != null) { vel.recycle(); vel = null; } }
}

/** El arranque: la luna, el nombre y una línea que se llena mientras se lee el fondo y se arman los íconos. */
final class Arranque extends View {
    private final Inicio in; private final Bitmap luna; private final Paint p = U.pinta(-1), n = U.texto(25, U.semi, -1); private final RectF t = new RectF(); private final long nace = android.os.SystemClock.uptimeMillis(); private boolean sale; private final Resorte va = new Resorte(1, 60, 1, x -> { setAlpha(U.lim(x)); if (sale && x <= .002f) setVisibility(GONE); });
    Arranque(Inicio in) { super(in); this.in = in; luna = BitmapFactory.decodeResource(getResources(), R.drawable.luna_icono); n.setTextAlign(Paint.Align.CENTER); setBackgroundColor(Pieza.NOCHE); setContentDescription("MoonOS está encendiendo"); setClickable(true); }
    boolean anda() { return !sale; }
    void omite() { sale = true; }
    @Override protected void onDraw(Canvas c) {
        float s = (android.os.SystemClock.uptimeMillis() - nace) / 1000f, w = getWidth(), h = getHeight(), a = U.suave(.05f, .6f, s), l = U.dp(104) * (.86f + .14f * U.frena(s / .9f)), cy = h * .43f; p.setAlpha((int) (255 * a)); t.set(w / 2 - l / 2, cy - l / 2, w / 2 + l / 2, cy + l / 2); c.drawBitmap(luna, null, t, p); n.setColor(U.alfa(-1, U.suave(.3f, .9f, s))); c.drawText("MoonOS", w / 2, cy + U.dp(96), n);
        boolean listo = in.fondo.listo() && s > 1.35f || s > 5; float q = listo ? 1 : Math.min(.92f, U.suave(.2f, 1.7f, s)), an = U.dp(132), y = h * .78f, e = U.suave(.3f, .8f, s); t.set(w / 2 - an / 2, y, w / 2 + an / 2, y + U.dp(4)); p.setColor(U.alfa(0x26FFFFFF, e)); c.drawRoundRect(t, U.dp(2), U.dp(2), p); t.right = t.left + an * q; p.setColor(U.alfa(-1, e)); c.drawRoundRect(t, U.dp(2), U.dp(2), p); p.setColor(-1);
        if (listo && !sale) { sale = true; setClickable(false); in.encendido(); va.a(0); } else if (!sale) postInvalidateOnAnimation();
    }
}

/** La línea de abajo para volver al inicio y la flecha que sale del borde al deslizar para volver. */
final class Linea extends View {
    private final Inicio in; private final Paint p = U.pinta(-1); private final RectF t = new RectF(); float tira, altura; int lado; private final Resorte sale = new Resorte(0, 380, .8f, x -> { if (lado != 0) { tira = x; invalidate(); } });
    Linea(Inicio in) { super(in); this.in = in; setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO); }
    @Override public boolean hasOverlappingRendering() { return false; }
    void flecha(int lado, float y, float tira) { this.lado = lado; altura = y; sale.fija(tira); }
    void suelta() { sale.a(0); }
    boolean basta() { return tira >= .72f; }
    @Override protected void onDraw(Canvas c) {
        float w = getWidth(), h = getHeight(), an = Math.min(U.dp(134), w * .36f), y = h - in.linea(), a = in.verLinea(); if (a > .01f) { t.set(w / 2 - an / 2, y - U.dp(2.4f), w / 2 + an / 2, y + U.dp(2.4f)); boolean cl = !in.capasOscuras() && in.fondo.claridad(new RectF(w * .3f, h * .96f, w * .7f, h))[0] > .58f; p.setColor(U.alfa(cl ? 0xFF16141F : -1, a * .82f)); c.drawRoundRect(t, U.dp(3), U.dp(3), p); }
        if (tira > .01f) { float r = U.dp(21), x = lado < 0 ? -r + tira * U.dp(38) : w + r - tira * U.dp(38), k = U.suave(.55f, .75f, tira); p.setColor(U.mezcla(0xCC23222E, 0xFF7C68F0, k)); c.drawCircle(x, altura, r, p); c.save(); if (lado > 0) c.rotate(180, x, altura); U.icono(c, in, R.drawable.ic_vuelve, x, altura, U.dp(20), -1); c.restore(); }
    }
    @Override public boolean onTouchEvent(MotionEvent e) { return false; }
}
