package com.moonoslinux.inicio;

import android.graphics.*;
import android.view.*;

/** El dock de MoonOS: los íconos crecen siguiendo el dedo, y al soltar se abre el que está debajo. */
final class Dock extends View {
    private final Inicio in; private final RectF caja = new RectF(), t = new RectF(); private final Paint p = U.pinta(-1), nom = U.texto(13, U.semi, -1); private final Path forma = new Path(); private final Bitmap luna;
    private float lado, sep, base; private float[] cx = new float[0], cw = new float[0]; private int elegido = -1, salta = -1, antes = -1; private float x0, y0; private boolean movio, sube, sostuvo; private long desde; private final int slop; private VelocityTracker vel;
    private final Resorte fuerza = new Resorte(0, 230, .82f, x -> invalidate()), dedo = new Resorte(0, 1100, 1, x -> invalidate()), brinco = new Resorte(0, 330, .42f, x -> invalidate()), rotulo = new Resorte(0, 260, .9f, x -> invalidate());
    private final Runnable largo = this::sostiene;

    Dock(Inicio in) { super(in); this.in = in; slop = ViewConfiguration.get(in).getScaledTouchSlop(); luna = BitmapFactory.decodeResource(getResources(), R.drawable.luna_icono); nom.setTextAlign(Paint.Align.CENTER); }
    @Override public boolean hasOverlappingRendering() { return false; }
    int n() { return in.apps.dock.size() + 1; }
    static float alto(Inicio in) { return U.dp(150) + in.abajo; }
    /** Dónde empieza el dock, medido en la pantalla. */
    @Override protected void onLayout(boolean cambia, int a, int b, int c, int d) { if (in.esc != null) in.esc.invalidate(); }          // el aviso del escritorio se ubica sobre el dock
    float arribaDe() { mide(); return getTop() + base - lado - U.dp(9); }

    private void mide() {
        int w = getWidth(), n = n(); sep = U.dp(8); lado = Math.min(U.dp(52), (w - U.dp(44) - sep * (n - 1)) / n) * (U.chicos() ? .85f : 1); base = getHeight() - in.abajo - U.dp(in.abajo > U.dp(8) ? 14 : 20) - U.dp(2); if (cx.length != n) { cx = new float[n]; cw = new float[n]; }
        float tot = lado * n + sep * (n - 1), ini = (w - tot) / 2, f = Math.max(0, fuerza.x), sum = 0, sig = lado * 1.12f, tope = (w - U.dp(26)) / tot; float[] e = new float[n]; for (int i = 0; i < n; i++) { float d = dedo.x - (ini + i * (lado + sep) + lado / 2); e[i] = .50f * f * (float) Math.exp(-d * d / (2 * sig * sig)); sum += lado * (1 + e[i]); }
        sum += sep * (n - 1); float k = Math.min(1, tope * tot / sum), x = (w - sum * k) / 2; for (int i = 0; i < n; i++) { cw[i] = lado * (1 + e[i]) * k; cx[i] = x + cw[i] / 2; x += cw[i] + sep * k; }
        caja.set(cx[0] - cw[0] / 2 - U.dp(9), base - lado - U.dp(9), cx[n - 1] + cw[n - 1] / 2 + U.dp(9), base + U.dp(9));
    }
    /** El lugar de un ícono en la pantalla (para que la burbuja salga de ahí). */
    RectF lugar(int i) { mide(); float l = lado; return new RectF(cx[i] - l / 2, getTop() + base - l, cx[i] + l / 2, getTop() + base); }

    @Override protected void onDraw(Canvas c) {
        if (getWidth() == 0) return; mide(); float r = lado * .30f + U.dp(9); c.save(); c.translate(0, -getTop()); t.set(caja); t.offset(0, getTop()); in.fondo.vidrio(c, t, r, U.si("gris", true) ? 0xCC0E0D13 : 0x8C16141F, 1); c.restore();
        boolean gris = U.si("gris", true);
        for (int i = 0; i < n(); i++) {
            float l = cw[i], y = base - Math.max(0, i == salta ? brinco.x : 0) * lado, x = cx[i]; t.set(x - l / 2, y - l, x + l / 2, y); if (in.burbuja.tapa(i, this)) continue;
            if (i == 0) { p.setShader(new LinearGradient(0, t.top, 0, t.bottom, 0xFF2C3552, 0xFF10131F, Shader.TileMode.CLAMP)); forma.set(U.cuadro(t.left + l * .045f, t.top + l * .045f, l * .91f)); c.drawPath(forma, p); p.setShader(null); c.save(); c.clipPath(forma); t.inset(-l * .22f, -l * .22f); c.drawBitmap(luna, null, t, p); c.restore(); continue; }
            Apps.App a = in.apps.dock.get(i - 1); if (in.abierta(a)) { p.setColor(0xCCFFFFFF); c.drawCircle(x, base + U.dp(4.6f), U.dp(1.7f), p); p.setColor(-1); } if (a.color == null) { p.setColor(0x33FFFFFF); c.drawPath(U.cuadro(t.left, t.top, l), p); p.setColor(-1); continue; }
            float g = gris ? U.suave(.10f, .42f, l / lado - 1) : 1; if (g < 1) { p.setColorFilter(Apps.GRIS); c.drawBitmap(a.color, null, t, p); p.setColorFilter(null); } if (g > 0) { p.setAlpha((int) (255 * g)); c.drawBitmap(a.color, null, t, p); p.setAlpha(255); }
        }
        float q = rotulo.x; int i = elegido >= 0 ? elegido : antes;
        if (q > .02f && i >= 0 && i < n()) { String s = i == 0 ? "Todas las apps" : in.apps.dock.get(i - 1).nombre; float a = nom.measureText(s) + U.dp(26), h = U.dp(32), x = U.lim(cx[i], a / 2 + U.dp(8), getWidth() - a / 2 - U.dp(8)), y = base - cw[i] - U.dp(16) - (1 - q) * -U.dp(8); c.save(); c.translate(0, -getTop()); c.scale(.86f + .14f * q, .86f + .14f * q, x, getTop() + y); t.set(x - a / 2, getTop() + y - h, x + a / 2, getTop() + y); in.fondo.vidrio(c, t, h / 2, 0xDD121118, U.lim(q)); nom.setColor(U.alfa(-1, q)); c.drawText(s, x, t.centerY() + U.dp(4.6f), nom); c.restore(); }
    }

    private int cual(float x) { mide(); for (int i = 0; i < n(); i++) if (x < cx[i] + cw[i] / 2 + sep / 2) return i; return n() - 1; }
    private void sostiene() { if (elegido <= 0 || movio) return; sostuvo = true; performHapticFeedback(HapticFeedbackConstants.LONG_PRESS); int i = elegido; RectF l = lugar(i); in.menuApp(in.apps.dock.get(i - 1), l.centerX(), l.top); suelta(); }
    private void suelta() { removeCallbacks(largo); antes = elegido; elegido = -1; fuerza.a(0); rotulo.a(0); }

    @Override public boolean onTouchEvent(MotionEvent e) {
        float x = e.getX(), y = e.getY(); if (vel == null) vel = VelocityTracker.obtain(); vel.addMovement(e);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: mide(); if (y < caja.top - U.dp(4) || x < caja.left - U.dp(6) || x > caja.right + U.dp(6)) return false; x0 = x; y0 = y; movio = sube = sostuvo = false; desde = e.getEventTime(); if (fuerza.x < .05f) dedo.fija(x); else dedo.a(x); elegido = cual(x); fuerza.a(1); postDelayed(largo, 460); return true;
            case MotionEvent.ACTION_MOVE: if (sostuvo) return true;
                if (!movio && !sube && Math.hypot(x - x0, y - y0) > slop) { removeCallbacks(largo); if (y0 - y > Math.abs(x - x0) * 1.2f && !in.cajon.abierta) { sube = true; y0 = y; suelta(); in.cajon.toma(); } else { movio = true; rotulo.a(1); } }
                if (sube) in.cajon.arrastra((y0 - y) / (in.alto() * .42f)); else { dedo.a(x); int i = cual(x); if (i != elegido) { elegido = i; if (movio) performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK); } if (movio) { boolean fuera = y < caja.top - U.dp(90); fuerza.a(fuera ? 0 : 1); rotulo.a(fuera ? 0 : 1); } } return true;
            case MotionEvent.ACTION_UP: vel.computeCurrentVelocity(1000); if (sube) in.cajon.suelta(-vel.getYVelocity() / (in.alto() * .42f)); else if (!sostuvo && elegido >= 0) { int i = elegido; boolean fuera = y < caja.top - U.dp(90); suelta(); if (!fuera) abre(i); } fin(); return true;
            case MotionEvent.ACTION_CANCEL: if (sube) in.cajon.suelta(0); suelta(); fin(); return true;
        }
        return true;
    }
    private void fin() { if (vel != null) { vel.recycle(); vel = null; } sube = false; }
    private void abre(int i) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); if (i == 0) { salta = 0; brinco.v = 5.2f; brinco.a(0); if (in.cajon.abierta) in.cajon.cierra(); else in.cajon.abre(); } else in.lanza(in.apps.dock.get(i - 1), lugar(i), this, i); }
    /** Al volver de una app, su ícono aterriza en el dock. */
    void aterriza(int i) { salta = i; brinco.v = 2.6f; brinco.a(0); }
}
