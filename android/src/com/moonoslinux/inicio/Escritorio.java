package com.moonoslinux.inicio;

import android.graphics.*;
import android.os.SystemClock;
import android.view.*;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** El escritorio: el día gigante y los gestos. */
final class Escritorio extends View {
    private final Inicio in; private final Paint dia = U.texto(60, U.dia, -1), sub = U.texto(18, U.dia, -1), bot = U.texto(14, U.semi, -1), p = U.pinta(-1); private final RectF zona = new RectF(), aviso = new RectF(), equis = new RectF(); private String s1 = "", s2 = "", s3 = "";
    private final int slop; private float x0, y0; private int modo; private VelocityTracker vel; private final Runnable largo = this::sostiene; final Resorte llega = new Resorte(0, 60, .95f, x -> invalidate());

    Escritorio(Inicio in) { super(in); this.in = in; slop = ViewConfiguration.get(in).getScaledTouchSlop(); dia.setTextAlign(Paint.Align.CENTER); sub.setTextAlign(Paint.Align.CENTER); dia.setLetterSpacing(.13f); sub.setLetterSpacing(.28f); }
    @Override public boolean hasOverlappingRendering() { return false; }
    @Override protected void onSizeChanged(int w, int h, int a, int b) { minuto(); }

    void minuto() {
        Date d = new Date(); Locale es = new Locale("es"); s1 = new SimpleDateFormat("EEEE", es).format(d).toUpperCase(es); s2 = new SimpleDateFormat("d MMM yyyy", es).format(d).replace(".", "").toUpperCase(es); s3 = "- " + new SimpleDateFormat(android.text.format.DateFormat.is24HourFormat(getContext()) ? "HH:mm" : "h:mm", es).format(d) + " -";
        int w = getWidth(), h = getHeight(); if (w == 0) return; dia.setTextSize(100); float t = Math.min(100 * w * .84f / dia.measureText(s1), w * .165f); dia.setTextSize(t); sub.setTextSize(Math.max(U.dp(14), w * .046f)); float y = h * .235f; zona.set(w * .08f, y - t, w * .92f, y + sub.getTextSize() * 4.6f); tinta();
    }
    /** El color de las letras sale de lo que tienen detrás. */
    void tinta() { float[] c = in.fondo.claridad(zona); boolean os = c[0] > .55f; int k = os ? 0xFF17151F : 0xFFFFFFFF; dia.setColor(k); sub.setColor(U.alfa(k, .9f)); float s = os ? 0 : .22f + c[1] * 1.2f; if (os) { dia.clearShadowLayer(); sub.clearShadowLayer(); } else { int n = U.alfa(0xFF000000, U.lim(s, 0, .55f)); dia.setShadowLayer(U.dp(14), 0, U.dp(3), n); sub.setShadowLayer(U.dp(9), 0, U.dp(2), n); } invalidate(); }

    @Override protected void onDraw(Canvas c) {
        int w = getWidth(), h = getHeight(); float e = llega.x;
        if (U.si("dia", true)) {
            float y = h * .235f, a = sub.getTextSize(), k = 1 - U.lim(e); c.save(); c.translate(0, k * U.dp(26)); int d0 = dia.getColor(), s0 = sub.getColor(); dia.setColor(U.alfa(d0, e)); sub.setColor(U.alfa(s0, e)); dia.setLetterSpacing(.13f + .10f * k);
            c.drawText(s1, w / 2f + dia.getTextSize() * .06f, y, dia); c.drawText(s2, w / 2f + a * .14f, y + a * 2.1f, sub); c.drawText(s3, w / 2f + a * .14f, y + a * 4.0f, sub); dia.setColor(d0); sub.setColor(s0); c.restore();
        }
        if (in.ofrece || in.ofrecePanel) {
            String t = in.ofrece ? "Poner MoonOS como tu inicio" : "Activar la barra y el panel de MoonOS"; float tw = bot.measureText(t), al = U.dp(46), an = tw + U.dp(80), y = in.dock.arribaDe() - U.dp(26) - al; aviso.set((w - an) / 2, y, (w + an) / 2, y + al); in.fondo.vidrio(c, aviso, al / 2, U.VIDRIO, e); U.icono(c, getContext(), in.ofrece ? R.drawable.ic_casa : R.drawable.ic_celular, aviso.left + U.dp(25), aviso.centerY(), U.dp(20), U.alfa(U.LILA, e)); bot.setColor(U.alfa(-1, e)); c.drawText(t, aviso.left + U.dp(42), aviso.centerY() + U.dp(5), bot); equis.set(aviso.right - U.dp(38), aviso.top, aviso.right, aviso.bottom); U.icono(c, getContext(), R.drawable.ic_cerrar, equis.centerX() - U.dp(2), equis.centerY(), U.dp(16), U.alfa(0x99FFFFFF, e));
        }
    }

    private void sostiene() { if (modo != 0) return; modo = 9; performHapticFeedback(HapticFeedbackConstants.LONG_PRESS); in.menuEscritorio(x0, y0); }
    @Override public boolean onTouchEvent(MotionEvent e) {
        float x = e.getX(), y = e.getY(); if (vel == null) vel = VelocityTracker.obtain(); vel.addMovement(e);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: x0 = x; y0 = y; modo = 0; postDelayed(largo, 420); break;
            case MotionEvent.ACTION_MOVE: mueve(x, y); break;
            case MotionEvent.ACTION_UP: removeCallbacks(largo); mueve(x, y); vel.computeCurrentVelocity(1000); if (modo == 1) in.cajon.suelta(-vel.getYVelocity() / (getHeight() * .42f)); else if (modo == 0) toca(x, y); fin(); break;
            case MotionEvent.ACTION_CANCEL: removeCallbacks(largo); if (modo == 1) in.cajon.suelta(0); fin(); break;
        }
        return true;
    }
    /** También se llama al levantar el dedo: en un gesto muy rápido, el último tramo llega recién ahí. */
    private void mueve(float x, float y) {
        if (modo == 0 && Math.hypot(x - x0, y - y0) > slop) { removeCallbacks(largo); if (Math.abs(y - y0) > Math.abs(x - x0)) { modo = y < y0 ? 1 : 2; if (modo == 1) { y0 -= slop; in.cajon.toma(); } } else modo = 3; }
        if (modo == 1) in.cajon.arrastra((y0 - y) / (getHeight() * .42f)); if (modo == 2 && y - y0 > U.dp(44)) { modo = 9; if (x0 > getWidth() * .66f) in.centro(-1); else in.avisos(); } if (modo == 3 && Math.abs(x - x0) > U.dp(90)) { modo = 9; in.fondos.abre(); }
    }
    private void fin() { modo = 0; if (vel != null) { vel.recycle(); vel = null; } }
    private void toca(float x, float y) { if ((in.ofrece || in.ofrecePanel) && aviso.contains(x, y)) { if (equis.contains(x, y)) { U.pon(in.ofrece ? "noofrecer" : "nopanel", true); in.revisaInicio(); } else if (in.ofrece) in.pideInicio(); else in.guia.abre(); } else if (U.si("dia", true) && zona.contains(x, y)) Apps.ir(getContext(), android.provider.AlarmClock.ACTION_SHOW_ALARMS); }
}
