package com.moonoslinux.inicio;

import android.graphics.*;
import android.graphics.drawable.*;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.*;

/** Una página puesta como app: su nombre, su dirección y su ícono. El ícono es el que la misma página ofrece para eso; mientras no se tenga, su inicial. */
final class Pagina {
    static final String CLAVE = "moonos:web-"; private static final int[] TONOS = {0xFF7C68F0, 0xFFE0566B, 0xFF3FA36C, 0xFF4F7BE8, 0xFF12A3B4, 0xFFD9923A, 0xFFC4559E, 0xFF6B6880};
    final int n; final String url; String nombre; Apps.App app; private volatile boolean buscado;
    Pagina(int n, String nombre, String url) { this.n = n; this.nombre = nombre; this.url = url; }
    String id() { return "web-" + n; }

    // ---- la lista guardada
    static ArrayList<Pagina> lee() { ArrayList<Pagina> l = new ArrayList<>(); for (String s : U.pref.getString("paginas", "").split("\n")) { String[] q = s.split("\t"); if (q.length == 3) try { l.add(new Pagina(Integer.parseInt(q[0]), q[1], q[2])); } catch (NumberFormatException e) { /* línea dañada: se salta */ } } return l; }
    static void guarda(List<Pagina> l) { StringBuilder s = new StringBuilder(); for (Pagina p : l) s.append(p.n).append('\t').append(p.nombre).append('\t').append(p.url).append('\n'); U.pref.edit().putString("paginas", s.toString()).apply(); }
    /** El nombre en una sola línea y sin pasarse de largo, para que quepa bajo el ícono. */
    static String corto(String s) { s = String.valueOf(s).replaceAll("\\s+", " ").trim(); return s.length() > 24 ? s.substring(0, 24).trim() : s; }
    /** Un nombre para empezar: «https://m.youtube.com/» da «Youtube». */
    static String sugiere(String url) { String h = casa(url); if (h == null) return ""; if (h.matches("[\\d.]+")) return h; String[] q = h.split("\\."); String s = q[0]; return s.isEmpty() ? h : s.substring(0, 1).toUpperCase(Locale.ROOT) + s.substring(1); }

    // ---- hasta dónde llega
    /** El sitio, sin el «www.» o el «m.» de adelante. */
    static String casa(String u) { if (u == null) return null; String h = Uri.parse(u).getHost(); return h == null ? null : h.toLowerCase(Locale.ROOT).replaceFirst("^(www|m|mobile)\\.(?=.+\\.)", ""); }
    /** Si esa dirección sigue siendo de esta página. Si no lo es (o la conexión no va protegida), la ventana muestra arriba dónde se está: sin eso, otra página podría hacerse pasar por ella. */
    boolean suya(String u) { String a = casa(url), b = u == null ? null : Uri.parse(u).getHost(); if (a == null || b == null) return false; b = b.toLowerCase(Locale.ROOT); return (u.startsWith("https:") || b.equals("localhost") || b.equals("127.0.0.1")) && (b.equals(a) || b.endsWith("." + a)); }

    // ---- el ícono
    private File archivo(Inicio in) { return new File(in.getFilesDir(), "paginas/" + n + ".png"); }
    Drawable dibujo(Inicio in) { Bitmap b = archivo(in).exists() ? BitmapFactory.decodeFile(archivo(in).getPath()) : null; return b != null ? new BitmapDrawable(in.getResources(), b) : letra(); }
    Drawable letra() {
        int c = TONOS[Math.floorMod(String.valueOf(casa(url)).hashCode(), TONOS.length)]; String s = nombre.isEmpty() ? "?" : nombre.substring(0, nombre.offsetByCodePoints(0, 1)).toUpperCase(Locale.ROOT); Paint p = U.texto(20, U.negrita, -1); p.setTextAlign(Paint.Align.CENTER);
        return new AdaptiveIconDrawable(new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, new int[]{c, U.mezcla(c, 0xFF000000, .42f)}), new Drawable() {
            @Override public void draw(Canvas k) { Rect b = getBounds(); p.setTextSize(b.width() * .30f); k.drawText(s, b.exactCenterX(), b.exactCenterY() - (p.ascent() + p.descent()) / 2, p); }
            @Override public void setAlpha(int a) { } @Override public void setColorFilter(ColorFilter f) { } @Override public int getOpacity() { return PixelFormat.TRANSLUCENT; }
        });
    }
    void olvida(Inicio in) { archivo(in).delete(); }
    boolean conIcono(Inicio in) { return archivo(in).exists(); }
    /** La página dijo dónde está su ícono grande: se trae una vez y se guarda. Si algo sale mal, se queda la inicial. */
    void trae(Inicio in, String u, String agente) {
        if (buscado || conIcono(in) || !u.matches("(?i)https?://.+")) return; buscado = true; File f = archivo(in);
        new Thread(() -> {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(u).openConnection(); c.setConnectTimeout(8000); c.setReadTimeout(8000); c.setRequestProperty("User-Agent", agente); ByteArrayOutputStream o = new ByteArrayOutputStream();
                try (InputStream i = c.getInputStream()) { byte[] q = new byte[16384]; for (int k; (k = i.read(q)) > 0; ) { o.write(q, 0, k); if (o.size() > 1 << 20) { buscado = false; return; } } } finally { c.disconnect(); }
                byte[] d = o.toByteArray(); BitmapFactory.Options m = new BitmapFactory.Options(); m.inJustDecodeBounds = true; BitmapFactory.decodeByteArray(d, 0, d.length, m); if (m.outWidth < 48 || m.outHeight < 48) { buscado = false; return; } m.inJustDecodeBounds = false; m.inSampleSize = Math.max(1, Math.min(m.outWidth, m.outHeight) / 192); Bitmap b = BitmapFactory.decodeByteArray(d, 0, d.length, m); if (b == null) { buscado = false; return; }
                new Handler(Looper.getMainLooper()).post(() -> usa(in, b, f));
            } catch (IOException | RuntimeException e) { buscado = false; /* sin ícono por ahora: queda la inicial, y se prueba con el próximo que ofrezca la página */ }
        }, "icono").start();
    }
    /** El ícono chico de la pestaña, solo si no hubo uno mejor y no se va a ver borroso. */
    void reserva(Inicio in, Bitmap b) { if (!conIcono(in) && Math.min(b.getWidth(), b.getHeight()) >= 48) usa(in, b, archivo(in)); }
    private void usa(Inicio in, Bitmap b, File f) { if (!in.paginas.contains(this) || in.isDestroyed()) return; f.getParentFile().mkdirs(); try (OutputStream o = new FileOutputStream(f)) { b.compress(Bitmap.CompressFormat.PNG, 100, o); } catch (IOException e) { f.delete(); } Apps.dibuja(app, new BitmapDrawable(in.getResources(), b), Math.round(U.dp(76))); in.cambioApps(); }
}
