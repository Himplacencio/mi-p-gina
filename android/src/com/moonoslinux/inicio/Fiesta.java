package com.moonoslinux.inicio;

import android.graphics.*;
import android.os.SystemClock;
import android.view.*;
import java.util.ArrayList;
import java.util.Locale;
import java.util.Random;

/** La cuenta regresiva al año nuevo y sus fuegos artificiales. */
final class Fiesta extends Capa {
    private static final class Cohete { float x, y0, y, r; int col, forma; long nace; boolean oido; float[] ang, vel; }
    private final ArrayList<Cohete> cohetes = new ArrayList<>(); private final Random az = new Random(); private long hasta, sigue; private final RectF bot = new RectF(); private boolean en; private float[] lin = new float[4 * 96];
    private final Paint gig = U.texto(80, U.dia, -1), num = U.texto(40, U.dia, -1), sub = U.texto(12, U.semi, 0x99FFFFFF), be = U.texto(15, U.semi, -1), li = U.pinta(-1); private static final int[] COL = {0xFFFFCF7A, 0xFFB79CFF, 0xFF7FB0FF, 0xFFFF7D94, 0xFF7DFFC4, 0xFFFFFFFF};
    Fiesta(Inicio in) { super(in, 95, 1); for (Paint q : new Paint[]{gig, num, sub, be}) q.setTextAlign(Paint.Align.CENTER); gig.setLetterSpacing(.08f); sub.setLetterSpacing(.12f); li.setStyle(Paint.Style.STROKE); li.setStrokeCap(Paint.Cap.ROUND); }
    void fuegos(int seg) { hasta = SystemClock.uptimeMillis() + seg * 1000L; sigue = 0; if (!abierta) abre(); else invalidate(); }
    @Override void alCerrar() { cohetes.clear(); hasta = 0; }
    private void lanza(long n) {
        Cohete o = new Cohete(); o.x = getWidth() * (.14f + .72f * az.nextFloat()); o.y0 = getHeight() * 1.02f; o.y = getHeight() * (.12f + .30f * az.nextFloat()); o.r = U.dp(82 + 62 * az.nextFloat()); o.col = COL[az.nextInt(COL.length)]; o.forma = az.nextInt(3); o.nace = n; int k = 56 + az.nextInt(32); o.ang = new float[k]; o.vel = new float[k];
        for (int i = 0; i < k; i++) { o.ang[i] = (float) (2 * Math.PI * i / k + az.nextFloat() * .12); o.vel[i] = o.forma == 0 ? .92f + .08f * az.nextFloat() : o.forma == 1 ? (i % 2 == 0 ? .95f : .52f) : (float) Math.sqrt(az.nextFloat()); } cohetes.add(o);
    }
    @Override protected void onDraw(Canvas c) {
        float x = U.lim(ap.x), W = getWidth(), H = getHeight(); long n = SystemClock.uptimeMillis(); long[] f = Barra.falta(); c.drawColor(U.alfa(0xFF07060F, .72f * x));
        boolean ya = Barra.feliz(); if (f[4] <= 10 && hasta < n) { hasta = n + (f[4] + 40) * 1000; sigue = n + f[4] * 1000; }                      // al llegar a cero, solos
        if (n < hasta && abierta && n >= sigue && cohetes.size() < 7) { lanza(n); if (az.nextInt(4) == 0) lanza(n + 90); sigue = n + 260 + az.nextInt(430); }
        for (int i = cohetes.size() - 1; i >= 0; i--) { Cohete o = cohetes.get(i); float s = (n - o.nace) / 1000f; if (s > 3.2f) { cohetes.remove(i); continue; } if (s >= 0) dibuja(c, o, s, x); }
        float cy = H * .40f, an = Math.min(W, U.dp(430)), lat = 1 - x;
        if (!ya) {
            sub.setTextSize(U.dp(12.5f)); sub.setColor(U.alfa(0xB3FFFFFF, x)); c.drawText("FALTAN PARA", W / 2, cy - U.dp(98) + lat * U.dp(30), sub); gig.setTextSize(an * .235f); gig.setColor(U.alfa(-1, x)); c.drawText("" + Barra.viene(), W / 2 + gig.getTextSize() * .04f, cy - U.dp(18) + lat * U.dp(24), gig);
            String[] q = {"DÍAS", "HORAS", "MIN", "SEG"}; float g = U.dp(10), w = (an - U.dp(40) - 3 * g) / 4, l = (W - an) / 2 + U.dp(20); for (int i = 0; i < 4; i++) { float v = U.suave(.12f + i * .08f, .85f + i * .05f, ap.x), y = cy + U.dp(14) + (1 - v) * U.dp(40); t.set(l + i * (w + g), y, l + i * (w + g) + w, y + U.dp(94)); num.setTextScaleX(f[i] > 99 ? .8f : 1); in.fondo.vidrio(c, t, U.dp(22), 0x6614121F, v); num.setTextSize(U.dp(33)); num.setColor(U.alfa(i == 3 ? 0xFFFFCF7A : -1, v)); c.drawText(String.format(Locale.ROOT, "%02d", f[i]), t.centerX(), y + U.dp(52), num); sub.setTextSize(U.dp(10.5f)); sub.setColor(U.alfa(0x99FFFFFF, v)); c.drawText(q[i], t.centerX(), y + U.dp(76), sub); }
            sub.setTextSize(U.dp(12)); sub.setColor(U.alfa(0xB3FFFFFF, x)); if (Barra.viene() == 2027) c.drawText("EL AÑO DE MOONOS COMPLETO", W / 2, cy + U.dp(144), sub);
        } else { gig.setTextSize(an * .235f); gig.setColor(U.alfa(-1, x)); c.drawText("" + (Barra.viene() - 1), W / 2 + gig.getTextSize() * .04f, cy + U.dp(10), gig); sub.setTextSize(U.dp(14)); sub.setColor(U.alfa(-1, x)); c.drawText("FELIZ AÑO NUEVO", W / 2, cy - U.dp(92), sub); c.drawText("GRACIAS POR SER PARTE DE MOONOS", W / 2, cy + U.dp(48), sub); }
        String s = n < hasta ? "Feliz año" : "Ver los fuegos artificiales"; float bw = be.measureText(s) + U.dp(48), by = H * .74f; bot.set((W - bw) / 2, by, (W + bw) / 2, by + U.dp(52)); in.fondo.vidrio(c, bot, U.dp(26), en ? 0x66FFFFFF : 0x7714121F, x); be.setColor(U.alfa(-1, x)); c.drawText(s, W / 2, by + U.dp(31.5f), be);
        if (!cohetes.isEmpty() || n < hasta) postInvalidateOnAnimation(); else if (abierta) postInvalidateDelayed(1000 - System.currentTimeMillis() % 1000 + 8);
    }
    private void dibuja(Canvas c, Cohete o, float s, float a) {
        float sube = .62f; if (s < sube) { float u = 1 - (float) Math.pow(1 - s / sube, 2), v = Math.max(0, u - .10f); li.setStrokeWidth(U.dp(2.4f)); li.setColor(U.alfa(o.col, a * (1 - u * .5f))); c.drawLine(o.x, U.mez(o.y0, o.y, v), o.x, U.mez(o.y0, o.y, u), li); return; }
        s -= sube; if (!o.oido) { o.oido = true; if (n(o)) performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK); } float vida = 2.4f, u = s / vida, r = o.r * (1 - (float) Math.exp(-3.6f * s)), cola = o.r * .30f * (float) Math.exp(-2.4f * s), cae = U.dp(46) * s * s * .5f, al = a * (1 - U.suave(.42f, 1, u));
        if (s < .22f) { li.setStyle(Paint.Style.FILL); li.setShader(new RadialGradient(o.x, o.y, o.r * .9f, U.alfa(o.col, .55f * a * (1 - s / .22f)), o.col & 0xFFFFFF, Shader.TileMode.CLAMP)); c.drawCircle(o.x, o.y, o.r * .9f, li); li.setShader(null); li.setStyle(Paint.Style.STROKE); }
        int k = o.ang.length, m = 0; for (int i = 0; i < k; i++) { float co = (float) Math.cos(o.ang[i]), se = (float) Math.sin(o.ang[i]), r1 = r * o.vel[i], r0 = Math.max(0, r1 - cola * o.vel[i] - U.dp(1.5f)); if (u > .5f && ((i * 7 + (int) (s * 22)) % 5) == 0) continue; lin[m++] = o.x + co * r0; lin[m++] = o.y + se * r0 + cae * .86f; lin[m++] = o.x + co * r1; lin[m++] = o.y + se * r1 + cae; }
        li.setStrokeWidth(U.dp(4.4f)); li.setColor(U.alfa(o.col, al * .20f)); c.drawLines(lin, 0, m, li); li.setStrokeWidth(U.dp(1.7f)); li.setColor(U.alfa(U.mezcla(-1, o.col, U.suave(0, .35f, u)), al)); c.drawLines(lin, 0, m, li);
    }
    private boolean n(Cohete o) { return o.r > U.dp(125); }
    @Override public boolean onTouchEvent(MotionEvent e) { float x = e.getX(), y = e.getY(); switch (e.getActionMasked()) { case MotionEvent.ACTION_DOWN: if (!abierta) return false; en = bot.contains(x, y); invalidate(); return true; case MotionEvent.ACTION_UP: if (en && bot.contains(x, y)) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); fuegos(14); } else if (!en) cierra(); en = false; invalidate(); return true; case MotionEvent.ACTION_CANCEL: en = false; invalidate(); } return true; }
}
