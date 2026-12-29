package com.moonoslinux.inicio;

import android.animation.ValueAnimator;
import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.*;
import android.graphics.drawable.Drawable;
import android.os.Build;
import android.view.Choreographer;
import java.util.HashMap;

/** Cosas que usan todas las partes: medidas, letras, colores y curvas. */
final class U {
    static float d = 3;                                    // píxeles por dp
    static Typeface normal, media, semi, negrita, dia;
    static final int LILA = 0xFFA996FF, VERDE = 0xFF7DFFA8, ROJO = 0xFFE4485B, VIDRIO = 0xC414131A, CLARO = 0x1AFFFFFF;
    private static final HashMap<Integer, Drawable> IC = new HashMap<>();
    static SharedPreferences pref;

    static void prepara(Context c) {
        d = c.getResources().getDisplayMetrics().density;
        if (normal != null) return;
        normal = letra(c, "inter-regular.otf"); media = letra(c, "inter-medium.otf"); semi = letra(c, "inter-semibold.otf"); negrita = letra(c, "inter-bold.otf"); dia = letra(c, "dia.ttf");
        pref = c.getSharedPreferences("moonos", Context.MODE_PRIVATE);
    }
    private static Typeface letra(Context c, String n) { try { return Typeface.createFromAsset(c.getAssets(), "letra/" + n); } catch (RuntimeException e) { return Typeface.DEFAULT; } }

    /** Registro corto para entender una falla (se copia desde los ajustes). No lleva nada de la persona: ni textos, ni nombres de sus apps. */
    private static final java.util.ArrayDeque<String> NOTAS = new java.util.ArrayDeque<>(); private static final java.util.ArrayDeque<Long> CUANDO = new java.util.ArrayDeque<>();
    /** Cuánto trabajó la app, para el diagnóstico: dibujos de la barra afuera y en el inicio, lecturas de los avisos y veces que apareció la barra de Android. */
    static final int[] CUENTA = new int[4]; static long dedo = -99999;          // cuándo tocaron por última vez el borde de arriba
    static String gasto() { long v = android.os.SystemClock.elapsedRealtime() - android.os.Process.getStartElapsedRealtime(), p = android.os.Process.getElapsedCpuTime(); return "procesador " + p / 1000 + " s en " + v / 60000 + " min (" + Math.round(p * 1000f / Math.max(1, v)) / 10f + " %), dibujos " + CUENTA[0] + " y " + CUENTA[1] + ", avisos leídos " + CUENTA[2] + ", barra de Android " + CUENTA[3]; }
    static void nota(String q) { android.util.Log.i("MoonOS", q); synchronized (NOTAS) { NOTAS.add(q); CUANDO.add(android.os.SystemClock.uptimeMillis()); if (NOTAS.size() > 60) { NOTAS.remove(); CUANDO.remove(); } } }
    static String notas() { StringBuilder s = new StringBuilder(); synchronized (NOTAS) { long ya = android.os.SystemClock.uptimeMillis(); java.util.Iterator<Long> t = CUANDO.iterator(); for (String q : NOTAS) s.append("-").append((ya - t.next()) / 100 / 10f).append(" s  ").append(q).append("\n"); } return s.toString(); }

    static float dp(float x) { return x * d; }
    static int r(float x) { return Math.round(x * d); }
    static float lim(float x, float a, float b) { return Math.max(a, Math.min(b, x)); }
    static float lim(float x) { return lim(x, 0, 1); }
    static float mez(float a, float b, float u) { return a + (b - a) * u; }
    static float suave(float a, float b, float x) { float s = lim((x - a) / (b - a)); return s * s * (3 - 2 * s); }
    static float frena(float s) { s = lim(s); return s >= 1 ? 1 : 1 - (float) Math.pow(2, -10 * s); }
    static int alfa(int color, float a) { return (color & 0xFFFFFF) | ((int) (((color >>> 24)) * lim(a)) << 24); }
    static int mezcla(int a, int b, float u) {
        u = lim(u); int r = 0;
        for (int s = 0; s < 32; s += 8) { int x = (a >>> s) & 255, y = (b >>> s) & 255; r |= ((int) (x + (y - x) * u) & 255) << s; }
        return r;
    }

    static Paint texto(float dp, Typeface t, int color) { Paint p = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.SUBPIXEL_TEXT_FLAG); p.setTextSize(dp(dp)); p.setTypeface(t); p.setColor(color); return p; }
    /** Escribe en el espacio que hay: si no cabe, achica un poco la letra y, si aun así no cabe, corta con «…». */
    static void cabe(Canvas c, String s, float x, float y, float an, Paint p) {
        float z = p.getTextSize(), w = p.measureText(s); if (w > an) { p.setTextSize(z * Math.max(.88f, an / w)); if (p.measureText(s) > an) s = android.text.TextUtils.ellipsize(s, new android.text.TextPaint(p), Math.max(0, an), android.text.TextUtils.TruncateAt.END).toString(); }
        c.drawText(s, x, y, p); p.setTextSize(z);
    }
    static Paint pinta(int color) { Paint p = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG); p.setColor(color); return p; }

    /** Dibuja un ícono propio, centrado. */
    static void icono(Canvas c, Context x, int id, float cx, float cy, float lado, int color) {
        Drawable i = IC.get(id); if (i == null) { i = x.getDrawable(id).mutate(); IC.put(id, i); }
        int m = Math.round(lado / 2); i.setTint(color); i.setBounds(Math.round(cx) - m, Math.round(cy) - m, Math.round(cx) + m, Math.round(cy) + m); i.draw(c);
    }

    static boolean mov() { return Build.VERSION.SDK_INT < 26 || ValueAnimator.areAnimatorsEnabled(); }
    static boolean si(String k, boolean de) { return pref.getBoolean(k, de); }
    /** Íconos pequeños: más apps por página y el dock más bajo. */
    static boolean chicos() { return si("chicos", false); }
    static void pon(String k, boolean v) { pref.edit().putBoolean(k, v).apply(); }

    /** El cuadrado de esquinas suaves de los íconos de MoonOS. */
    static Path cuadro(float x, float y, float l) {
        Path p = new Path(); float r = l / 2, cx = x + r, cy = y + r;
        for (int i = 0; i <= 72; i++) {
            double a = Math.PI * 2 * i / 72, co = Math.cos(a), se = Math.sin(a), n = 2 / 4.6;
            float px = cx + r * (float) (Math.signum(co) * Math.pow(Math.abs(co), n)), py = cy + r * (float) (Math.signum(se) * Math.pow(Math.abs(se), n));
            if (i == 0) p.moveTo(px, py); else p.lineTo(px, py);
        }
        p.close(); return p;
    }
}

/** Un resorte: lleva un número hasta su meta con peso, y se puede interrumpir en cualquier momento sin saltos. */
final class Resorte implements Choreographer.FrameCallback {
    interface Va { void va(float x); }
    float x, v, meta; private final float k, z; private final Va al; private long antes; boolean anda; Runnable fin;

    /** k: fuerza (más alto, más rápido). z: 1 llega sin rebote; menos de 1, rebota un poco. */
    Resorte(float x0, float k, float z, Va al) { x = meta = x0; this.k = k; this.z = z; this.al = al; }
    void a(float m) { a(m, v); }
    void a(float m, float v0) {
        meta = m; v = v0; if (!U.mov()) { fija(m); acaba(); return; }
        if (!anda) { anda = true; antes = 0; Choreographer.getInstance().postFrameCallback(this); }
    }
    void fija(float m) { x = meta = m; v = 0; anda = false; Choreographer.getInstance().removeFrameCallback(this); al.va(x); }
    private void acaba() { Runnable f = fin; fin = null; if (f != null) f.run(); }
    @Override public void doFrame(long t) {
        if (!anda) return;
        float dt = antes == 0 ? 1 / 90f : Math.min((t - antes) / 1e9f, 1 / 24f), h = dt / 6, c = 2 * z * (float) Math.sqrt(k); antes = t;
        for (int i = 0; i < 6; i++) { v += (-k * (x - meta) - c * v) * h; x += v * h; }
        if (Math.abs(x - meta) < .0006f && Math.abs(v) < .01f) { x = meta; v = 0; anda = false; al.va(x); acaba(); return; }
        al.va(x); if (anda) Choreographer.getInstance().postFrameCallback(this);
    }
}

/** Desplazar con inercia; en los bordes vuelve como un resorte. */
final class Desliza implements Choreographer.FrameCallback {
    float x, v, max; private final Runnable al; private long antes; private boolean anda; float iman = -1;   // iman: hasta dónde ir y quedarse
    Desliza(Runnable al) { this.al = al; }
    void para() { anda = false; v = 0; iman = -1; Choreographer.getInstance().removeFrameCallback(this); }
    void mueve(float dx) { if (x < 0 && dx < 0 || x > max && dx > 0) dx *= .42f; x += dx; al.run(); }
    void suelta(float v0) { v = v0; iman = -1; if (!anda) { anda = true; antes = 0; Choreographer.getInstance().postFrameCallback(this); } }
    void ve(float m, float v0) { suelta(v0); iman = m; }
    @Override public void doFrame(long t) {
        if (!anda) return;
        float dt = antes == 0 ? 1 / 90f : Math.min((t - antes) / 1e9f, 1 / 24f); antes = t;
        float m = iman >= 0 ? iman : x < 0 ? 0 : x > max ? max : Float.NaN;
        if (!Float.isNaN(m)) { float k = iman >= 0 ? 150 : 190, c = 2 * (float) Math.sqrt(k) * (iman >= 0 ? .92f : 1); for (int i = 0; i < 6; i++) { v += (-k * (x - m) - c * v) * dt / 6; x += v * dt / 6; } if (Math.abs(x - m) < .4f && Math.abs(v) < 6) { x = m; anda = false; } }
        else { v *= (float) Math.exp(-dt * 2.1f); x += v * dt; if (Math.abs(v) < 14) anda = false; }
        al.run(); if (anda) Choreographer.getInstance().postFrameCallback(this);
    }
}
