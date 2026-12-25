package com.moonoslinux.inicio;

import android.content.Intent;
import android.graphics.*;
import android.graphics.drawable.*;
import android.os.Looper;
import android.view.*;
import android.widget.FrameLayout;
import java.io.*;
import java.lang.reflect.Field;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.*;
import org.robolectric.annotation.*;

/** Dibuja la app de verdad (el mismo código) cuadro por cuadro, con dedos de mentira y el reloj controlado. Solo para el video. */
@RunWith(RobolectricTestRunner.class) @Config(sdk = 34) @GraphicsMode(GraphicsMode.Mode.NATIVE) @LooperMode(LooperMode.Mode.PAUSED)
public class Graba {
    static String P(String k, String de) { return System.getProperty(k, de); }
    static final int W = Integer.parseInt(P("w", "1080")), H = Integer.parseInt(P("h", "2400")), DPI = Integer.parseInt(P("dpi", "480")), FPS = Integer.parseInt(P("fps", "60"));
    Inicio in; Process ff; OutputStream sal; Bitmap b; Canvas lz; ByteBuffer bf; int cuadro; float ex, ey, ez; int ow, oh; double t; boolean graba; File dir;

    static Object ve(Object o, String n) throws Exception { Class<?> k = o.getClass(); while (k != null) { try { Field f = k.getDeclaredField(n); f.setAccessible(true); return f.get(o); } catch (NoSuchFieldException e) { k = k.getSuperclass(); } } throw new NoSuchFieldException(n); }
    static void pon(Object o, String n, Object v) throws Exception { Class<?> k = o.getClass(); while (k != null) { try { Field f = k.getDeclaredField(n); f.setAccessible(true); f.set(o, v); return; } catch (NoSuchFieldException e) { k = k.getSuperclass(); } } throw new NoSuchFieldException(n); }
    void lazo() { Shadows.shadowOf(Looper.getMainLooper()).idle(); }
    interface Si { boolean ya() throws Exception; }
    void espera(Si s) throws Exception { for (int i = 0; i < 600 && !s.ya(); i++) { Thread.sleep(10); lazo(); } if (!s.ya()) throw new IllegalStateException("no llegó"); }
    void mide() { View v = in.raiz; if (v.getWidth() != W || v.getHeight() != H || v.isLayoutRequested() || in.dock.isLayoutRequested() || in.cajon.busca.isLayoutRequested()) { v.forceLayout(); v.measure(View.MeasureSpec.makeMeasureSpec(W, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(H, View.MeasureSpec.EXACTLY)); v.layout(0, 0, W, H); } }

    void prende(String fondo) throws Exception {
        Locale.setDefault(new Locale("es", "US")); TimeZone.setDefault(TimeZone.getTimeZone("UTC")); String[] h = P("hora", "2026-12-25T10:24:31").split("[-T:]"); Calendar c = new GregorianCalendar(TimeZone.getTimeZone("UTC")); c.set(Integer.parseInt(h[0]), Integer.parseInt(h[1]) - 1, Integer.parseInt(h[2]), Integer.parseInt(h[3]), Integer.parseInt(h[4]), Integer.parseInt(h[5])); c.set(Calendar.MILLISECOND, 0); Reloj.base = c.getTimeInMillis();
        RuntimeEnvironment.setQualifiers("es-rUS-w" + Math.round(W * 160f / DPI) + "dp-h" + Math.round(H * 160f / DPI) + "dp-port-" + DPI + "dpi"); android.provider.Settings.System.putString(RuntimeEnvironment.getApplication().getContentResolver(), "time_12_24", "24");
        U.prepara(RuntimeEnvironment.getApplication()); U.pref.edit().putBoolean("noofrecer", true).putString("fondo", fondo).commit();
        org.robolectric.android.controller.ActivityController<Inicio> ac = Robolectric.buildActivity(Inicio.class, new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME)); ac.create().start().resume().visible(); in = ac.get(); lazo(); android.app.ActivityManager.MemoryInfo mi = new android.app.ActivityManager.MemoryInfo(); mi.totalMem = (long) (2.9 * (1L << 30)); mi.availMem = (long) (1.5 * (1L << 30)); org.robolectric.shadow.api.Shadow.<org.robolectric.shadows.ShadowActivityManager>extract(in.getSystemService(android.app.ActivityManager.class)).setMemoryInfo(mi); org.robolectric.shadows.ShadowStatFs.registerStats(android.os.Environment.getDataDirectory().getPath(), 2000000, 1300000, 1300000); android.media.AudioManager au = in.getSystemService(android.media.AudioManager.class); au.setStreamVolume(android.media.AudioManager.STREAM_MUSIC, Math.round(au.getStreamMaxVolume(android.media.AudioManager.STREAM_MUSIC) * .55f), 0);
        in.raiz.setOnApplyWindowInsetsListener((v, i) -> i); float d = DPI / 160f; in.arriba = d * Float.parseFloat(P("arriba", "38")); in.abajo = d * 20; float m = d * Float.parseFloat(P("camara", "26")); in.muesca = P("muesca", "si").equals("si") ? new RectF(W / 2f - m / 2, 0, W / 2f + m / 2, d * 34) : null; ((FrameLayout.LayoutParams) in.dock.getLayoutParams()).height = U.r(140) + (int) in.abajo; in.raiz.requestLayout(); mide(); lazo(); mide();
        espera(() -> ve(in.fondo, "nitido") != null); apps(); Object red = ve(in.barra, "red"); pon(red, "wifi", 3); pon(red, "barras", 4); pon(red, "sinChip", false); in.barra.bateria = 82; in.barra.carga = false; in.barra.grados = 31.4f; in.minuto(); in.cajon.mide(); in.fondo.cambio.run(); lazo(); mide();
    }
    static Bitmap lee(File f) { return BitmapFactory.decodeFile(f.getPath()); }
    void apps() throws Exception {
        espera(() -> { lazo(); return ((java.util.concurrent.ExecutorService) ve(in.apps, "hilo")) != null; }); Thread.sleep(150); lazo(); File d = new File(P("iconos", "")); in.apps.todas.clear(); in.apps.dock.clear(); HashMap<String, Apps.App> de = new HashMap<>(); int lado = Integer.parseInt(P("ladoicono", "" + Math.round(U.dp(76)))); Paint med = U.texto(12, U.media, -1);
        for (String l : Files.readAllLines(new File(d, "lista.tsv").toPath())) { String[] q = l.split("\t"); if (q.length < 4 || q[1].contains("stk") || q[3].contains("oice") || q[3].contains("voz") || q[1].contains("moonos")) continue;
            Apps.App a = new Apps.App(); a.nombre = q[3]; a.busca = Apps.limpio(q[3]); a.comp = new android.content.ComponentName(q[1], q[2]); a.clave = a.comp.flattenToString(); a.corto = android.text.TextUtils.ellipsize(a.nombre, new android.text.TextPaint(med), U.dp(80), android.text.TextUtils.TruncateAt.END).toString(); a.cortoAncho = med.measureText(a.corto); File fo = new File(d, q[0] + "-fondo.png"), di = new File(d, q[0] + "-dibujo.png"), en = new File(d, q[0] + "-entero.png");
            Drawable i = en.exists() ? new BitmapDrawable(in.getResources(), lee(en)) : new AdaptiveIconDrawable(fo.exists() ? new BitmapDrawable(in.getResources(), lee(fo)) : new ColorDrawable(-1), di.exists() ? new BitmapDrawable(in.getResources(), lee(di)) : null); Apps.dibuja(a, i, lado); in.apps.todas.add(a); de.put(q[1], a); }
        java.text.Collator o = java.text.Collator.getInstance(new Locale("es")); o.setStrength(java.text.Collator.PRIMARY); Collections.sort(in.apps.todas, (x, y) -> o.compare(x.nombre, y.nombre)); for (String s : P("dock", "com.google.android.dialer,com.google.android.apps.messaging,com.android.chrome,com.android.camera2,com.google.android.apps.photos").split(",")) if (de.get(s) != null) in.apps.dock.add(de.get(s)); in.cajon.filtra(); Resorte su = (Resorte) ve(in, "sube"); if (su.meta == 0) su.a(1);
    }

    // ---- grabar
    void abreClip(String n) throws Exception {
        String[] r = P("region", "0,0,1,1").split(","); float rx = Float.parseFloat(r[0]) * W, ry = Float.parseFloat(r[1]) * H, rw = Float.parseFloat(r[2]) * W, rh = Float.parseFloat(r[3]) * H; ez = Float.parseFloat(P("escala", "1")); ow = Math.round(rw * ez) / 2 * 2; oh = Math.round(rh * ez) / 2 * 2; ex = rx; ey = ry; b = Bitmap.createBitmap(ow, oh, Bitmap.Config.ARGB_8888); lz = new Canvas(b); bf = ByteBuffer.allocate(ow * oh * 4); dir = new File(P("sal", "/tmp/graba")); dir.mkdirs(); cuadro = 0; graba = true;
        if (P("fotos", "").isEmpty()) { ff = new ProcessBuilder("ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", ow + "x" + oh, "-r", "" + FPS, "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", P("crf", "9"), "-pix_fmt", "yuv444p", new File(dir, n + ".mp4").getPath()).redirectError(ProcessBuilder.Redirect.INHERIT).redirectOutput(ProcessBuilder.Redirect.INHERIT).start(); sal = ff.getOutputStream(); } nombre = n;
    }
    String nombre;
    void dibuja() throws Exception { mide(); lz.save(); lz.scale(ez, ez); lz.translate(-ex, -ey); lz.drawColor(0xFF000000); in.raiz.draw(lz); Paint g = U.pinta(in.capasOscuras() || in.fondo.claridad(new RectF(W * .3f, H * .97f, W * .7f, H))[0] < .6f ? 0xF2FFFFFF : 0xE6101010); float gy = H - U.dp(8.5f); lz.drawRoundRect(new RectF(W / 2f - U.dp(56), gy - U.dp(2), W / 2f + U.dp(56), gy + U.dp(2)), U.dp(2), U.dp(2), g); lz.restore(); }
    void guarda() throws Exception { if (ff != null) { bf.rewind(); b.copyPixelsToBuffer(bf); sal.write(bf.array()); } else { String f = P("fotos", ""); if (("," + f + ",").contains("," + cuadro + ",") || f.equals("todas")) foto(String.format(Locale.ROOT, "%s-%04d", nombre, cuadro)); } cuadro++; }
    void foto(String n) throws Exception { try (OutputStream o = new FileOutputStream(new File(dir, n + ".png"))) { b.compress(Bitmap.CompressFormat.PNG, 100, o); } }
    void paso() throws Exception { double dt = 1.0 / FPS; t += dt; Reloj.paso(dt); long ya = Reloj.ms(); Shadows.shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(Math.max(0, ya - antes))); antes = ya; dedos(); }
    long antes = 100_000;
    void sigue(double seg) throws Exception { int n = (int) Math.round(seg * FPS); for (int i = 0; i < n; i++) { paso(); if (graba) { dibuja(); guarda(); } } }
    void calla(double seg) throws Exception { boolean g = graba; graba = false; sigue(seg); graba = g; }
    void cierraClip() throws Exception { if (sal != null) { sal.close(); ff.waitFor(); } System.out.println(nombre + ": " + cuadro + " cuadros " + ow + "x" + oh); }

    // ---- un dedo que sigue un camino (en proporción de la pantalla)
    double[][] cam; double camT; boolean baja; long bajo;
    void dedo(double[]... c) { cam = c; camT = t; baja = false; }
    static double suave(double u) { u = Math.max(0, Math.min(1, u)); return u * u * u * (u * (u * 6 - 15) + 10); }
    void toque(int a, float x, float y) { MotionEvent e = MotionEvent.obtain(bajo, Reloj.ms(), a, x, y, 0); in.dispatchTouchEvent(e); e.recycle(); }
    float dx, dy;
    void dedos() { if (cam == null) return; double s = t - camT; int n = cam.length; if (s < cam[0][0]) return; int i = 0; while (i < n - 1 && s >= cam[i + 1][0]) i++; double[] a = cam[i], z = cam[Math.min(n - 1, i + 1)]; double u = z[0] > a[0] ? (s - a[0]) / (z[0] - a[0]) : 1; if (z.length < 4) u = suave(u); dx = (float) ((a[1] + (z[1] - a[1]) * u) * W); dy = (float) ((a[2] + (z[2] - a[2]) * u) * H);
        if (!baja) { baja = true; bajo = Reloj.ms(); toque(MotionEvent.ACTION_DOWN, dx, dy); } else if (i == n - 1) { toque(MotionEvent.ACTION_UP, dx, dy); cam = null; } else toque(MotionEvent.ACTION_MOVE, dx, dy); }
    static double[] p(double t, double x, double y) { return new double[]{t, x, y}; }
    /** Tramo parejo, sin frenar al final (para soltar con impulso). */
    static double[] q(double t, double x, double y) { return new double[]{t, x, y, 1}; }
    void toca(double x, double y) { dedo(p(0, x, y), p(.09, x, y)); }
    void pide(String f) throws Exception { in.fondo.elige(f, W / 2f, H * .44f); espera(() -> ve(in.fondo, "nuevo") != null || in.fondo.actual.equals(f)); }

    void cambia(String f) throws Exception { if (!in.fondo.actual.equals(f)) { in.fondo.elige(f, W / 2f, H * .4f); espera(() -> in.fondo.actual.equals(f)); } calla(2.5); }
    /** Minutos desde el comienzo del mes (con el día 0 como base), según el reloj de la grabación. */
    long minutos() { Calendar c = new GregorianCalendar(TimeZone.getTimeZone("UTC")); c.setTimeInMillis(Reloj.ahora()); return (c.get(Calendar.DAY_OF_MONTH) * 24L + c.get(Calendar.HOUR_OF_DAY)) * 60 + c.get(Calendar.MINUTE) > 0 ? ((c.get(Calendar.DAY_OF_MONTH) * 24L + c.get(Calendar.HOUR_OF_DAY)) * 60 + c.get(Calendar.MINUTE)) * 60_000L : 0; }

    @Test public void graba() throws Exception {
        for (String clip : P("clip", "inicio").split(",")) {
            t = 0; prende(P("fondo", "dunas"));
            switch (clip) {
                case "inicio": abreClip(clip); sigue(2.4); break;
                case "quieto": calla(3); abreClip(clip); sigue(1.0 / FPS); break;
                case "dock": { calla(3); abreClip(clip); double y = .925; dedo(p(0.15, .16, y), p(1.05, .84, y), p(1.25, .84, y), p(2.0, .33, y), p(2.45, .60, y), p(2.7, .60, y - .2)); sigue(3.3); break; }
                case "apps": calla(3); abreClip(clip); dedo(q(.12, .5, .80), q(.20, .5, .74), q(.32, .5, .56), q(.36, .5, .50)); sigue(1.6); break;
                case "buscar": { calla(3); in.cajon.abre(); calla(2); abreClip(clip); String s = "ca"; sigue(.35); for (int i = 1; i <= s.length(); i++) { in.cajon.busca.setText(s.substring(0, i)); in.cajon.busca.setSelection(i); sigue(.32); } sigue(.6); break; }
                case "fondos": calla(3); abreClip(clip); in.fondos.abre(); espera(() -> ((Map<?, ?>) ve(in.fondos, "mini")).size() >= 9); sigue(.75); dedo(q(0, .80, .44), q(.10, .62, .44), q(.16, .42, .44)); sigue(.75); dedo(q(0, .80, .44), q(.10, .62, .44), q(.16, .42, .44)); sigue(.75); dedo(q(0, .80, .44), q(.10, .62, .44), q(.16, .42, .44)); sigue(.85); toca(.5, .44); sigue(.12); espera(() -> ve(in.fondo, "nuevo") != null || !in.fondos.abierta); sigue(1.6); break;
                case "centro": calla(3); abreClip(clip); in.centro(0); sigue(1.0); toca(.5, .092); sigue(1.1); toca(.80, .092); sigue(1.1); break;
                case "isla": calla(3); abreClip(clip); sigue(.2); toca(.5, .016); sigue(2.6); toca(.5, .4); sigue(.9); break;
                case "cuenta": calla(3); in.fiesta.abre(); ((Random) ve(in.fiesta, "az")).setSeed(5); calla(.4); in.fiesta.fuegos(14); abreClip(clip); sigue(3.2); break;
                case "ajustes": calla(3); in.ajustes.abre(); abreClip(clip); sigue(1.4); break;
                // los siete días de una semana, cada uno con su fondo y su hora: para la escena del cielo que anochece
                case "dias": calla(3); for (String f : P("dias", "lunes 21T18:41 bosque,martes 22T19:16 atardecer,miercoles 23T19:52 dunas,jueves 24T20:27 rojo,viernes 25T21:03 aurora,sabado 26T22:12 panal,domingo 27T23:46 abismo").split(",")) { String[] q = f.split("[ T:]"); cambia(q[4]); Reloj.base += ((Integer.parseInt(q[1]) * 24L + Integer.parseInt(q[2])) * 60 + Integer.parseInt(q[3])) * 60_000L - minutos(); in.barra.bateria = 57 + (Integer.parseInt(q[1]) * 37) % 41; in.minuto(); java.lang.reflect.Method me = in.barra.getClass().getDeclaredMethod("reloj"); me.setAccessible(true); me.invoke(in.barra); calla(1); if (b == null) { abreClip("dias"); graba = false; } dibuja(); foto("dia-" + q[0]); } break;
                // de un fondo al siguiente, con el círculo que se abre: cada par dura 0,9 s
                case "cambios": calla(3); abreClip(clip); for (int i = 0; i < Fondo.LISTA.length; i++) { String f = Fondo.LISTA[i][0], g = i + 1 < Fondo.LISTA.length ? Fondo.LISTA[i + 1][0] : null; if (i % 2 == 0) { graba = false; cambia(f); graba = true; sigue(.10); if (g != null) { in.fondo.elige(g, W / 2f, H * .44f); espera(() -> in.fondo.actual.equals(g)); } sigue(.80 + 1.0 * (g == null ? 1 : 0)); graba = false; } else { /* ya se puso */ } } graba = true; break;
                // acercamientos: los mismos gestos, con los tiempos de la música
                case "cerca-centro": calla(3); abreClip(clip); in.centro(0); sigue(.60); toca(.5, .092); sigue(1.6); break;
                case "cerca-dock": { calla(3); abreClip(clip); double y = .925; dedo(p(0.02, .13, y), p(.62, .87, y), p(.68, .87, y), p(1.12, .40, y), p(1.25, .40, y)); sigue(1.25); break; }
                case "cerca-buscar": { calla(3); in.cajon.abre(); calla(2); abreClip(clip); String x = P("texto", "maps"); sigue(.14); for (int i = 1; i <= x.length(); i++) { in.cajon.busca.setText(x.substring(0, i)); in.cajon.busca.setSelection(i); sigue(.2419); } sigue(.5); break; }
                case "cerca-isla": calla(3); abreClip(clip); sigue(.22); toca(.5, .016); sigue(2.1); break;
                case "limpia": U.pref.edit().putBoolean("dia", false).commit(); in.minuto(); in.esc.minuto(); calla(3); cambia(P("fondo", "eclipse")); abreClip(clip); graba = false; dibuja(); foto("casa-limpia"); break;
                // cada ícono suelto, y la lista sin íconos
                case "iconos": calla(3); in.cajon.abre(); calla(2); abreClip(clip); graba = false; dibuja(); foto("lista-llena"); for (Apps.App a : in.apps.todas) { for (Field f : Apps.App.class.getDeclaredFields()) if (f.getType() == Bitmap.class) { f.setAccessible(true); Bitmap i = (Bitmap) f.get(a); if (i != null) try (OutputStream o = new FileOutputStream(new File(dir, String.format(Locale.ROOT, "icono-%02d-%s.png", in.apps.todas.indexOf(a), f.getName())))) { i.compress(Bitmap.CompressFormat.PNG, 100, o); } } } in.apps.todas.clear(); in.cajon.filtra(); calla(1); dibuja(); foto("lista-vacia"); break;
                case "casas": calla(3); for (String[] f : Fondo.LISTA) { cambia(f[0]); if (b == null) { abreClip("casas"); graba = false; } dibuja(); foto("casa-" + f[0]); } break;
            }
            cierraClip(); sal = null; ff = null; nombre = null; b = null;
        }
    }
}
