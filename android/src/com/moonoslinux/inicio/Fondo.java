package com.moonoslinux.inicio;

import android.app.WallpaperManager;
import android.content.Context;
import android.graphics.*;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import java.io.*;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** El fondo de pantalla. También guarda su versión desenfocada, que se usa de vidrio en todas las ventanitas. */
final class Fondo extends View {
    static final String[][] LISTA = {{"dunas", "Dunas de plata", "gris"}, {"eclipse", "Eclipse", "azul"}, {"cumbre", "Cumbre con niebla", "gris"}, {"aurora", "Aurora", "verde"}, {"atardecer", "Atardecer", "naranjo"}, {"panal", "Panal", "gris"}, {"bosque", "Bosque", "verde"}, {"rojo", "Dunas rojas", "rojo"}, {"abismo", "Abismo", "azul"}};
    private Bitmap primero, nitido, borroso, nuevo, nuevoBorroso; private int[] luz = new int[0]; private int lw, lh; private int[] luzNueva;
    private final Paint p = U.pinta(-1), pv = U.pinta(-1), pt = U.pinta(0), pb = U.pinta(0), pr = U.pinta(-1); private final Matrix m = new Matrix(); private BitmapShader vidrio;
    private final ExecutorService hilo = Executors.newSingleThreadExecutor(); private final Handler mano = new Handler(Looper.getMainLooper());
    String actual; Runnable cambio; float velo, oscuro; private float zoom = 1.06f; private float rx, ry; private final RectF caja = new RectF(); private final Path corte = new Path();
    private final Resorte revela = new Resorte(0, 34, 1.05f, x -> invalidate());

    Fondo(Context c) { super(c); pb.setStyle(Paint.Style.STROKE); actual = U.pref.getString("fondo", "dunas"); }
    File propia() { return new File(getContext().getFilesDir(), "mi-fondo.jpg"); }

    boolean listo() { return nitido != null; }
    void zoom(float z) { if (z != zoom) { zoom = z; invalidate(); } }
    void velo(float v, float o) { if (v != velo || o != oscuro) { velo = v; oscuro = o; invalidate(); } }

    @Override protected void onSizeChanged(int w, int h, int a, int b) {
        if (w <= 0 || h <= 0) return;
        if (nitido == null && !actual.equals("propio")) try (InputStream i = getContext().getAssets().open("mini/" + actual + ".jpg")) { primero = BitmapFactory.decodeStream(i); } catch (IOException e) { /* se espera al grande */ }   // la miniatura, mientras se lee el fondo grande
        carga(actual, false, 0, 0);
    }

    /** La última pantalla que leyó un fondo: la otra lo usa sin leerlo ni guardarlo dos veces. */
    private static java.lang.ref.WeakReference<Fondo> otro = new java.lang.ref.WeakReference<>(null);
    private boolean comparte(String n) {
        Fondo o = otro.get(); if (o == null || o == this || o.nitido == null || o.borroso == null || o.nuevo != null || !o.actual.equals(n) || !o.actual.equals(U.pref.getString("fondo", "dunas")) || o.nitido.getWidth() != getWidth() || o.nitido.getHeight() != getHeight()) return false;
        nitido = o.nitido; borroso = o.borroso; luz = o.luz; lw = o.lw; lh = o.lh; primero = null; actual = n; vidrio(); invalidate(); if (cambio != null) cambio.run(); return true;
    }
    void cierra() { hilo.shutdown(); }

    /** Atrás de otras apps y con el celular corto de memoria: el fondo grande se suelta, y al volver se lee de nuevo. */
    void suelta() { if (nitido == null || nuevo != null) return; nitido = null; invalidate(); }
    void vuelve() { if (nitido == null && borroso != null && getWidth() > 0) onSizeChanged(getWidth(), getHeight(), 0, 0); }

    void elige(String n, float x, float y) { U.pref.edit().putString("fondo", n).apply(); carga(n, true, x, y); }

    private Bitmap lee(String n) throws IOException {
        BitmapFactory.Options o = new BitmapFactory.Options(); o.inPreferredConfig = Bitmap.Config.ARGB_8888; o.inJustDecodeBounds = true; boolean mio = n.equals("propio");
        try (InputStream i = mio ? new FileInputStream(propia()) : getContext().getAssets().open("fondos/" + n + ".jpg")) { BitmapFactory.decodeStream(i, null, o); }
        o.inSampleSize = 1; while (o.outWidth / (o.inSampleSize * 2) >= getWidth() * 1.05f && o.outHeight / (o.inSampleSize * 2) >= getHeight() * 1.05f) o.inSampleSize *= 2; o.inJustDecodeBounds = false;
        try (InputStream i = mio ? new FileInputStream(propia()) : getContext().getAssets().open("fondos/" + n + ".jpg")) { return BitmapFactory.decodeStream(i, null, o); }
    }

    private void carga(final String n, final boolean anima, final float x, final float y) {
        final int w = getWidth(), h = getHeight(); if (w == 0 || !anima && comparte(n)) return;
        hilo.execute(() -> {
            Bitmap b = null; try { b = lee(n); } catch (IOException | RuntimeException e) { /* foto borrada o dañada: se usa el de siempre */ }
            if (b == null) try { b = lee("dunas"); } catch (IOException e) { return; }
            // recortado justo a la pantalla
            Bitmap r = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888); float s = Math.max(w / (float) b.getWidth(), h / (float) b.getHeight()); Matrix q = new Matrix(); q.setScale(s, s); q.postTranslate((w - b.getWidth() * s) / 2, (h - b.getHeight() * s) / 2); new Canvas(r).drawBitmap(b, q, U.pinta(-1)); b.recycle();
            int cw = Math.max(8, w / 18), ch = Math.max(8, h / 18); Bitmap mini = Bitmap.createScaledBitmap(Bitmap.createScaledBitmap(r, w / 4, h / 4, true), cw, ch, true); int[] px = new int[cw * ch]; mini.getPixels(px, 0, cw, 0, 0, cw, ch); final int[] l = new int[px.length];
            for (int i = 0; i < px.length; i++) l[i] = (Color.red(px[i]) * 54 + Color.green(px[i]) * 183 + Color.blue(px[i]) * 19) >> 8;
            for (int i = 0; i < 3; i++) desenfoca(px, cw, ch, 3); Bitmap chico = Bitmap.createBitmap(px, cw, ch, Bitmap.Config.ARGB_8888); int gw = w / 5, gh = h / 5; Bitmap bo = Bitmap.createScaledBitmap(chico, gw, gh, true).copy(Bitmap.Config.ARGB_8888, true); int[] pg = new int[gw * gh]; bo.getPixels(pg, 0, gw, 0, 0, gw, gh); desenfoca(pg, gw, gh, 5); bo.setPixels(pg, 0, gw, 0, 0, gw, gh);
            Bitmap duro = null; try { duro = r.copy(Bitmap.Config.HARDWARE, false); } catch (RuntimeException | OutOfMemoryError e) { /* se queda la normal */ } final Bitmap fin; if (duro == null) fin = r; else { r.recycle(); fin = duro; }          // si no, quedaba una copia en la memoria y otra en la gráfica
            mano.post(() -> {
                if (getWidth() != w) return; primero = null; actual = n; otro = new java.lang.ref.WeakReference<>(this); rx = x; ry = y; luz = l; lw = cw; lh = ch;
                if (nitido == null || !anima || !U.mov()) { nitido = fin; borroso = bo; nuevo = null; vidrio(); revela.fija(0); }
                else { nuevo = fin; nuevoBorroso = bo; revela.fija(0); revela.fin = () -> { nitido = nuevo; borroso = nuevoBorroso; nuevo = nuevoBorroso = null; vidrio(); revela.fija(0); if (cambio != null) cambio.run(); }; revela.a(1); }
                invalidate(); if (cambio != null) cambio.run();
            });
        });
    }
    private void vidrio() { vidrio = new BitmapShader(borroso, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP); m.setScale(getWidth() / (float) borroso.getWidth(), getHeight() / (float) borroso.getHeight()); vidrio.setLocalMatrix(m); pv.setShader(vidrio); }

    static void desenfoca(int[] p, int w, int h, int r) {
        int[] t = new int[p.length];
        for (int paso = 0; paso < 2; paso++) {                                                         // a lo ancho y a lo alto
            int n = paso == 0 ? w : h, k = paso == 0 ? h : w, sal = paso == 0 ? 1 : w, fil = paso == 0 ? w : 1; int[] de = paso == 0 ? p : t, a = paso == 0 ? t : p;
            for (int f = 0; f < k; f++) { int R = 0, G = 0, B = 0, o = f * fil; for (int i = -r; i <= r; i++) { int c = de[o + Math.min(n - 1, Math.max(0, i)) * sal]; R += c >> 16 & 255; G += c >> 8 & 255; B += c & 255; }
                int d = 2 * r + 1; for (int i = 0; i < n; i++) { a[o + i * sal] = 0xFF000000 | R / d << 16 | G / d << 8 | B / d; int e = de[o + Math.min(n - 1, i + r + 1) * sal], s = de[o + Math.max(0, i - r) * sal]; R += (e >> 16 & 255) - (s >> 16 & 255); G += (e >> 8 & 255) - (s >> 8 & 255); B += (e & 255) - (s & 255); } }
        }
    }

    /** Qué tan claro es el fondo en una zona (0 a 1) y cuánto cambia dentro de ella. */
    float[] claridad(RectF z) {
        if (lw == 0) return new float[]{.3f, 0}; int x0 = (int) U.lim(z.left / getWidth() * lw, 0, lw - 1), x1 = (int) U.lim(z.right / getWidth() * lw, x0 + 1, lw), y0 = (int) U.lim(z.top / getHeight() * lh, 0, lh - 1), y1 = (int) U.lim(z.bottom / getHeight() * lh, y0 + 1, lh); double s = 0, q = 0; int n = 0;
        for (int y = y0; y < y1; y++) for (int x = x0; x < x1; x++) { double v = luz[y * lw + x] / 255.0; s += v; q += v * v; n++; }
        s /= n; return new float[]{(float) s, (float) Math.sqrt(Math.max(0, q / n - s * s))};
    }

    @Override protected void onDraw(Canvas c) {
        int w = getWidth(), h = getHeight(); if (nitido == null) { c.drawColor(0xFF0B0A14); if (primero != null) { float s = zoom * Math.max(w / (float) primero.getWidth(), h / (float) primero.getHeight()), lw2 = primero.getWidth() * s / 2, lh2 = primero.getHeight() * s / 2; caja.set(w / 2f - lw2, h / 2f - lh2, w / 2f + lw2, h / 2f + lh2); c.drawBitmap(primero, null, caja, p); } else if (borroso != null) { caja.set(0, 0, w, h); c.drawBitmap(borroso, null, caja, p); } return; }
        c.save(); c.scale(zoom, zoom, w / 2f, h / 2f); if (velo < .995f) c.drawBitmap(nitido, 0, 0, p); caja.set(0, 0, w, h);
        if (velo > .005f) { pt.setAlpha((int) (255 * U.lim(velo))); c.drawBitmap(borroso, null, caja, pt); }
        if (nuevo != null) {                                                                           // el fondo nuevo entra como una burbuja
            float t = revela.x, r = t * ((float) Math.hypot(Math.max(rx, w - rx), Math.max(ry, h - ry)) + U.dp(40)); corte.rewind(); corte.addCircle(rx, ry, r, Path.Direction.CW); c.save(); c.clipPath(corte); float z = 1.12f - .12f * t; c.scale(z, z, rx, ry); c.drawBitmap(nuevo, 0, 0, p); if (velo > .005f) c.drawBitmap(nuevoBorroso, null, caja, pt); c.restore();
            pr.setStyle(Paint.Style.STROKE); pr.setStrokeWidth(U.dp(10) * (1 - t) + 1); pr.setColor(U.alfa(0x99FFFFFF, 1 - t)); c.drawCircle(rx, ry, r, pr);
        }
        c.restore(); if (oscuro > .003f) c.drawColor(U.alfa(0xFF07060D, oscuro));
    }

    /** Un recuadro de vidrio: el fondo desenfocado, teñido, con un filo de luz. */
    void vidrio(Canvas c, RectF r, float radio, int tinte, float a) {
        if (vidrio != null && a > .02f) { pv.setAlpha((int) (255 * U.lim(a))); c.drawRoundRect(r, radio, radio, pv); }
        pt.setColor(U.alfa(tinte, a)); c.drawRoundRect(r, radio, radio, pt); pt.setColor(-1);
        float g = Math.max(1, U.dp(.7f)); pb.setStrokeWidth(g); pb.setColor(U.alfa(0x24FFFFFF, a)); caja.set(r); caja.inset(g / 2, g / 2); c.drawRoundRect(caja, radio, radio, pb);
    }

    /** Copia la foto elegida a la app (en el tamaño de la pantalla) y la pone de fondo. */
    void foto(final Uri u, final Runnable mal) {
        final int w = getWidth(), h = getHeight();
        hilo.execute(() -> {
            try {
                Bitmap b = ImageDecoderSeguro.lee(getContext(), u, Math.max(w, h)); float s = Math.max(w / (float) b.getWidth(), h / (float) b.getHeight()); Bitmap r = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888); Matrix q = new Matrix(); q.setScale(s, s); q.postTranslate((w - b.getWidth() * s) / 2, (h - b.getHeight() * s) / 2); Canvas k = new Canvas(r); k.drawColor(0xFF0B0A14); k.drawBitmap(b, q, U.pinta(-1));
                try (OutputStream o = new FileOutputStream(propia())) { r.compress(Bitmap.CompressFormat.JPEG, 92, o); } mano.post(() -> elige("propio", w / 2f, h / 2f));
            } catch (Exception | OutOfMemoryError e) { mano.post(mal); }
        });
    }
    /** Pone el mismo fondo en la pantalla de bloqueo del celular. */
    void bloqueo(final Runnable bien, final Runnable mal) { final Bitmap n = nitido; if (n == null) return; hilo.execute(() -> { try { Bitmap b = n.getConfig() == Bitmap.Config.HARDWARE ? n.copy(Bitmap.Config.ARGB_8888, false) : n; WallpaperManager.getInstance(getContext()).setBitmap(b, null, true, WallpaperManager.FLAG_LOCK); mano.post(bien); } catch (Exception e) { mano.post(mal); } }); }
}

final class ImageDecoderSeguro {
    static Bitmap lee(Context c, Uri u, int max) throws IOException {
        BitmapFactory.Options o = new BitmapFactory.Options(); o.inJustDecodeBounds = true; try (InputStream i = c.getContentResolver().openInputStream(u)) { BitmapFactory.decodeStream(i, null, o); } if (o.outWidth <= 0) throw new IOException("no es una imagen");
        o.inSampleSize = 1; while (Math.max(o.outWidth, o.outHeight) / (o.inSampleSize * 2) >= max) o.inSampleSize *= 2; o.inJustDecodeBounds = false; Bitmap b; try (InputStream i = c.getContentResolver().openInputStream(u)) { b = BitmapFactory.decodeStream(i, null, o); } if (b == null) throw new IOException("no se pudo leer");
        int g = 0; try (InputStream i = c.getContentResolver().openInputStream(u)) { int r = new android.media.ExifInterface(i).getAttributeInt("Orientation", 1); g = r == 6 ? 90 : r == 3 ? 180 : r == 8 ? 270 : 0; } catch (Exception e) { /* sin datos de giro */ }
        if (g == 0) return b; Matrix m = new Matrix(); m.setRotate(g); return Bitmap.createBitmap(b, 0, 0, b.getWidth(), b.getHeight(), m, true);
    }
}
