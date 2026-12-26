package com.moonoslinux.inicio;

import android.app.ActivityOptions;
import android.content.*;
import android.content.pm.*;
import android.graphics.*;
import android.graphics.drawable.*;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.os.UserHandle;
import android.provider.MediaStore;
import android.provider.Settings;
import android.provider.Telephony;
import android.text.TextUtils;
import java.text.Collator;
import java.text.Normalizer;
import java.util.*;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Las apps del celular, con su ícono al estilo de MoonOS. */
final class Apps {
    static final class App {
        String nombre, busca, clave; ComponentName comp; boolean juego; Bitmap color; int tono = 0xFF2A2640;
        String corto; float cortoAncho; Runnable propia;          // propia: una app de MoonOS Móvil, que se abre adentro
    }
    /** El ícono en gris. Se aplica al dibujar: guardar otra copia de cada ícono gastaba el doble de memoria. */
    static final ColorFilter GRIS; static { ColorMatrix m = new ColorMatrix(); m.setSaturation(0); m.postConcat(new ColorMatrix(new float[]{.86f, 0, 0, 0, 0, 0, .86f, 0, 0, 0, 0, 0, .88f, 0, 0, 0, 0, 0, 1, 0})); GRIS = new ColorMatrixColorFilter(m); }
    /** Las apps de MoonOS Móvil, que van primero (en el launcher no hay), y si también se muestran las del celular. */
    final ArrayList<App> propias = new ArrayList<>(); boolean delCelular = true;
    /** Las del celular, se muestren o no con las demás. Sus íconos gastan memoria: si no se muestran, se leen recién cuando hacen falta. */
    final ArrayList<App> celular = new ArrayList<>(); volatile boolean iconos = true;
    final ArrayList<App> todas = new ArrayList<>(); final ArrayList<App> dock = new ArrayList<>();
    private final Context c; private final Runnable cambio; private final ExecutorService hilo = Executors.newSingleThreadExecutor(); private final Handler mano = new Handler(Looper.getMainLooper());
    private final LauncherApps la; private final LauncherApps.Callback oye; private int vuelta; private boolean cerrada; private final Runnable lee = this::carga;

    Apps(Context c, Runnable cambio) {
        this.c = c; this.cambio = cambio; la = (LauncherApps) c.getSystemService(Context.LAUNCHER_APPS_SERVICE);
        oye = new LauncherApps.Callback() {
            public void onPackageRemoved(String p, UserHandle u) { pronto(); } public void onPackageAdded(String p, UserHandle u) { pronto(); } public void onPackageChanged(String p, UserHandle u) { pronto(); }
            public void onPackagesAvailable(String[] p, UserHandle u, boolean r) { pronto(); } public void onPackagesUnavailable(String[] p, UserHandle u, boolean r) { pronto(); }
        };
        la.registerCallback(oye, mano); carga();
    }
    /** Un aviso de Android ya en camino puede llegar después de cerrar la pantalla: desde aquí no se carga ni se muestra nada más. */
    void cierra() { cerrada = true; vuelta++; la.unregisterCallback(oye); mano.removeCallbacksAndMessages(null); hilo.shutdown(); }

    App propia(String clave, String nombre, Drawable i, Runnable r) { App a = new App(); a.clave = "moonos:" + clave; a.propia = r; nombra(a, nombre); dibuja(a, i, Math.round(U.dp(76))); propias.add(a); return a; }
    static void nombra(App a, String s) { android.text.TextPaint med = new android.text.TextPaint(U.texto(12, U.media, -1)); a.nombre = s; a.busca = limpio(s); a.corto = TextUtils.ellipsize(s, med, U.dp(80), TextUtils.TruncateAt.END).toString(); a.cortoAncho = med.measureText(a.corto); }
    /** Se agregó o se quitó una propia: la lista se rehace sin volver a leer las del celular. */
    void cambianPropias() { pone(new ArrayList<>(celular)); }
    /** Las propias aparecen de una vez, sin esperar a que se lean las del celular. */
    void primero() { if (todas.isEmpty()) pone(new ArrayList<>()); }
    static String limpio(String s) { return Normalizer.normalize(s, Normalizer.Form.NFD).replaceAll("\\p{M}", "").toLowerCase(Locale.ROOT); }

    /** Android avisa una vez por cada app que se actualiza, a veces decenas seguidas: se leen todas juntas cuando se calma. */
    private void pronto() { mano.removeCallbacks(lee); mano.postDelayed(lee, 400); }
    /** Si no cambió nada, no se toca nada: así nadie se vuelve a dibujar por gusto. */
    private boolean iguales(ArrayList<App> n) { if (n.size() != celular.size() || todas.isEmpty()) return false; for (int i = 0; i < n.size(); i++) { App a = n.get(i), b = celular.get(i); if (!a.clave.equals(b.clave) || !a.nombre.equals(b.nombre) || a.color != b.color || a.juego != b.juego) return false; } return true; }
    int lecturas() { return vuelta; }

    void carga() {
        if (cerrada) return; final int esta = ++vuelta; final int lado = Math.round(U.dp(76)); final HashMap<String, App> antes = new HashMap<>(); for (App a : todas) antes.put(a.clave, a); for (App a : celular) antes.put(a.clave, a); final Set<String> puestas = new HashSet<>(Arrays.asList(U.pref.getString("dock", "").split("\n")));
        hilo.execute(() -> {
            PackageManager pm = c.getPackageManager(); Intent i = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER); ArrayList<App> n = new ArrayList<>(); Paint med = U.texto(12, U.media, -1); float cabe = U.dp(80);
            for (ResolveInfo r : pm.queryIntentActivities(i, 0)) {
                if (r.activityInfo.packageName.equals(c.getPackageName())) continue;
                App a = new App(); a.comp = new ComponentName(r.activityInfo.packageName, r.activityInfo.name); a.clave = a.comp.flattenToString(); a.nombre = String.valueOf(r.loadLabel(pm)).trim(); a.busca = limpio(a.nombre);
                a.juego = r.activityInfo.applicationInfo.category == ApplicationInfo.CATEGORY_GAME || (r.activityInfo.applicationInfo.flags & ApplicationInfo.FLAG_IS_GAME) != 0;
                a.corto = TextUtils.ellipsize(a.nombre, new android.text.TextPaint(med), cabe, TextUtils.TruncateAt.END).toString(); a.cortoAncho = med.measureText(a.corto);
                n.add(a);
            }
            Collator o = Collator.getInstance(); o.setStrength(Collator.PRIMARY); Collections.sort(n, (a, b) -> o.compare(a.nombre, b.nombre));
            // primero la lista (con los íconos que ya estaban); después, los que faltan
            for (App a : n) { App v = antes.get(a.clave); if (v != null && v.color != null) { a.color = v.color; a.tono = v.tono; } }
            if (!antes.isEmpty()) mano.post(() -> { if (esta == vuelta && !iguales(n)) pone(n); });
            for (App a : n) { if (a.color != null && antes.isEmpty() || !iconos && !puestas.contains(a.clave)) continue; try { dibuja(a, pm.getActivityIcon(a.comp), lado); } catch (Exception e) { dibuja(a, pm.getDefaultActivityIcon(), lado); } App v = antes.get(a.clave); if (v != null && v.color != null && v.color.sameAs(a.color)) a.color = v.color; }
            mano.post(() -> { if (esta == vuelta && !iguales(n)) pone(n); });
        });
    }

    private void pone(ArrayList<App> n) { celular.clear(); celular.addAll(n); todas.clear(); todas.addAll(propias); if (delCelular) todas.addAll(n); armaDock(); cambio.run(); }

    /** El ícono completo: cuadrado de esquinas suaves, a color, con el tono que usa la burbuja al abrir. */
    static void dibuja(App a, Drawable i, int lado) {
        Bitmap b = Bitmap.createBitmap(lado, lado, Bitmap.Config.ARGB_8888); Canvas k = new Canvas(b); Paint p = U.pinta(-1); float m = lado * .045f; Path forma = U.cuadro(m, m, lado - 2 * m); Bitmap den = Bitmap.createBitmap(lado, lado, Bitmap.Config.ARGB_8888); Canvas q = new Canvas(den);
        if (i instanceof AdaptiveIconDrawable) {
            AdaptiveIconDrawable d = (AdaptiveIconDrawable) i; int e = Math.round(lado * .235f);                  // el dibujo mide 108 y se ven 72
            for (Drawable x : new Drawable[]{d.getBackground(), d.getForeground()}) if (x != null) { x.setBounds(-e + Math.round(m), -e + Math.round(m), lado + e - Math.round(m), lado + e - Math.round(m)); x.draw(q); }
        } else {
            Bitmap s = Bitmap.createBitmap(lado, lado, Bitmap.Config.ARGB_8888); Canvas t = new Canvas(s); i.setBounds(0, 0, lado, lado); i.draw(t); int[] borde = {s.getPixel(lado / 2, 2), s.getPixel(2, lado / 2), s.getPixel(lado - 3, lado / 2), s.getPixel(lado / 2, lado - 3)}; boolean lleno = true; for (int x : borde) lleno &= (x >>> 24) > 240;
            if (lleno) q.drawBitmap(s, 0, 0, p); else { p.setShader(new LinearGradient(0, 0, 0, lado, 0xFFFFFFFF, 0xFFE9E7F2, Shader.TileMode.CLAMP)); q.drawRect(0, 0, lado, lado, p); p.setShader(null); float f = lado * .15f; q.drawBitmap(s, null, new RectF(f, f, lado - f, lado - f), p); } s.recycle();
        }
        p.setShader(new BitmapShader(den, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP)); k.drawPath(forma, p); p.setShader(null);
        // filo de luz arriba, como en los íconos de MoonOS
        p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(Math.max(1, lado / 90f)); p.setShader(new LinearGradient(0, 0, 0, lado, 0x66FFFFFF, 0x10FFFFFF, Shader.TileMode.CLAMP)); k.drawPath(forma, p);
        a.color = b;
        den.recycle();
        // el tono: el color promedio, dándole más peso a los colores vivos
        Bitmap ch = Bitmap.createScaledBitmap(b, 12, 12, true); double r = 0, v = 0, z = 0, w = 0; float[] hsv = new float[3];
        for (int y = 0; y < 12; y++) for (int x = 0; x < 12; x++) { int o = ch.getPixel(x, y); if ((o >>> 24) < 200) continue; Color.colorToHSV(o, hsv); double e = .04 + hsv[1] * hsv[2]; r += Color.red(o) * e; v += Color.green(o) * e; z += Color.blue(o) * e; w += e; }
        if (w > 0) { Color.RGBToHSV((int) (r / w), (int) (v / w), (int) (z / w), hsv); hsv[2] = Math.min(hsv[2], .62f); a.tono = Color.HSVToColor(hsv); }
    }

    App busca(String clave) { for (App a : conCelular()) if (a.clave.equals(clave)) return a; return null; }
    /** Todas, también las del celular que no se muestran: para buscar y para el dock. */
    List<App> conCelular() { if (delCelular) return todas; ArrayList<App> l = new ArrayList<>(todas); l.addAll(celular); return l; }
    void conIconos() { if (!iconos) { iconos = true; carga(); } }
    private App delPaquete(String p) { if (p != null) for (App a : todas) if (a.comp != null && a.comp.getPackageName().equals(p)) return a; return null; }
    private String quien(Intent i) { ResolveInfo r = c.getPackageManager().resolveActivity(i, PackageManager.MATCH_DEFAULT_ONLY); return r == null || r.activityInfo == null ? null : r.activityInfo.packageName; }

    private void armaDock() {
        dock.clear(); String g = U.pref.getString("dock", null);
        if (g != null) { for (String s : g.split("\n")) { App a = busca(s); if (a != null) dock.add(a); } return; }
        if (!propias.isEmpty()) { dock.addAll(propias.subList(0, Math.min(5, propias.size()))); return; }
        // la primera vez: teléfono, mensajes, navegador, cámara y fotos
        String[] p = {quien(new Intent(Intent.ACTION_DIAL)), delPaquete("com.whatsapp") != null ? "com.whatsapp" : sms(), quien(new Intent(Intent.ACTION_VIEW, Uri.parse("https://moonoslinux.com"))), quien(new Intent(MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA)), delPaquete("com.google.android.apps.photos") != null ? "com.google.android.apps.photos" : "com.vivo.gallery"};
        for (String s : p) { App a = delPaquete(s); if (a != null && !dock.contains(a)) dock.add(a); }
        for (App a : todas) { if (dock.size() >= 5) break; if (!dock.contains(a)) dock.add(a); }
    }
    private String sms() { try { return Telephony.Sms.getDefaultSmsPackage(c); } catch (Exception e) { return null; } }
    void guardaDock() { StringBuilder s = new StringBuilder(); for (App a : dock) s.append(s.length() > 0 ? "\n" : "").append(a.clave); U.pref.edit().putString("dock", s.toString()).apply(); cambio.run(); }

    List<App> juegos() { conIconos(); ArrayList<App> l = new ArrayList<>(); for (App a : conCelular()) if (a.juego) l.add(a); return l; }

    boolean abre(android.app.Activity ac, App a, android.view.View v, RectF de) {
        Intent i = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER).setComponent(a.comp).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED);
        ActivityOptions o = U.mov() ? ActivityOptions.makeClipRevealAnimation(v, Math.round(de.left), Math.round(de.top), Math.round(de.width()), Math.round(de.height())) : ActivityOptions.makeBasic();
        if (android.os.Build.VERSION.SDK_INT >= 33) o.setSplashScreenStyle(android.window.SplashScreen.SPLASH_SCREEN_STYLE_ICON);
        try { ac.startActivity(i, o.toBundle()); return true; } catch (Exception e) { return false; }
    }
    void info(App a) { la.startAppDetailsActivity(a.comp, android.os.Process.myUserHandle(), null, null); }
    void desinstala(App a) { try { c.startActivity(new Intent(Intent.ACTION_DELETE, Uri.fromParts("package", a.comp.getPackageName(), null)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Exception e) { info(a); } }
    static boolean ir(Context c, String... accion) { for (String s : accion) try { c.startActivity(new Intent(s).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return true; } catch (Exception e) { /* este celular no la tiene: se prueba la que sigue */ } return false; }
}
