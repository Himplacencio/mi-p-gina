package com.moonoslinux.inicio;

import android.content.Intent;
import android.graphics.*;
import android.os.*;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.time.Duration;
import java.util.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.*;
import org.robolectric.annotation.*;

/** Usa MoonOS Móvil con dedos de mentira, revisa que haga lo que debe y guarda cómo se ve. */
@RunWith(RobolectricTestRunner.class) @Config(sdk = 34) @GraphicsMode(GraphicsMode.Mode.NATIVE) @LooperMode(LooperMode.Mode.PAUSED)
public class Mira {
    static final int W = Integer.getInteger("w"), H = Integer.getInteger("h"), DPI = Integer.getInteger("dpi"); Inicio in; int n; ArrayList<String> mal = new ArrayList<>(); org.robolectric.android.controller.ActivityController<Inicio> ac; long antes;
    void lazo() { Shadows.shadowOf(Looper.getMainLooper()).idle(); }
    void mide() { View v = in.raiz; for (int i = 0; i < 3 && (v.getWidth() != W || v.isLayoutRequested() || i == 0); i++) { v.measure(View.MeasureSpec.makeMeasureSpec(W, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(H, View.MeasureSpec.EXACTLY)); v.layout(0, 0, W, H); lazo(); } }
    void sigue(double s) throws Exception { for (int i = 0; i < Math.round(s * 60); i++) { Reloj.paso(1 / 60.0); Shadows.shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(17)); mide(); if (in.arranque.getVisibility() == View.VISIBLE || i % 14 == 0) pinta(null); } Thread.sleep(30); lazo(); }
    void pinta(String s) throws Exception { Bitmap b = Bitmap.createBitmap(W, H, Bitmap.Config.ARGB_8888); in.raiz.draw(new Canvas(b)); if (s != null) try (OutputStream o = new FileOutputStream(new File(System.getProperty("sal"), String.format(Locale.ROOT, "%02d-%s.png", ++n, s)))) { b.compress(Bitmap.CompressFormat.PNG, 100, o); } b.recycle(); }
    void foto(String s) throws Exception { mide(); pinta(s); }
    long bajo; void toque(int a, float x, float y) { if (a == 0) bajo = Reloj.ms(); MotionEvent e = MotionEvent.obtain(bajo, Reloj.ms(), a, x, y, 0); in.dispatchTouchEvent(e); e.recycle(); }
    void toca(float x, float y) throws Exception { toque(0, x, y); sigue(.06); toque(1, x, y); sigue(.1); }
    void desliza(float x0, float y0, float x1, float y1, double seg, double espera) throws Exception { toque(0, x0, y0); int k = (int) Math.max(3, seg * 60); for (int i = 1; i <= k; i++) { sigue(1 / 60.0); toque(2, x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k); } if (espera > 0) sigue(espera); toque(1, x1, y1); sigue(1 / 60.0); }
    void debe(boolean s, String q) { System.out.println((s ? "bien  " : "MAL   ") + q); if (!s) mal.add(q); }
    View busca(View v, String s) { if (v.getVisibility() != View.VISIBLE) return null; if (v instanceof TextView && s.contentEquals(((TextView) v).getText()) || s.contentEquals(String.valueOf(v.getContentDescription()))) return v; if (v instanceof ViewGroup) for (int i = ((ViewGroup) v).getChildCount() - 1; i >= 0; i--) { View r = busca(((ViewGroup) v).getChildAt(i), s); if (r != null) return r; } return null; }
    void pulsa(String s) throws Exception { View v = busca(in.raiz, s); if (v == null) { debe(false, "no está «" + s + "»"); return; } int[] q = new int[2]; float[] p = {v.getWidth() / 2f, v.getHeight() / 2f}; View c = v; while (c != in.raiz) { c.getMatrix().mapPoints(p); p[0] += c.getLeft(); p[1] += c.getTop(); c = (View) c.getParent(); p[0] -= c.getScrollX(); p[1] -= c.getScrollY(); } toca(p[0], p[1]); sigue(.2); }
    void opcion(String s) throws Exception { java.util.regex.Matcher m = java.util.regex.Pattern.compile("«" + s + "»=(\\d+),(\\d+)").matcher(in.menu.lugares()); if (!m.find()) { debe(false, "el menú no tiene «" + s + "»"); return; } toca(Integer.parseInt(m.group(1)), Integer.parseInt(m.group(2))); }
    void dock(int i) throws Exception { RectF r = in.dock.lugar(i); toca(r.centerX(), r.centerY()); }
    String app() { return in.mesa.activa == null ? "-" : in.mesa.activa.app.clave.substring(7); }

    @Test public void mira() throws Exception {
        Locale.setDefault(new Locale("es", "CL")); RuntimeEnvironment.setQualifiers("es-rCL-w" + Math.round(W * 160f / DPI) + "dp-h" + Math.round(H * 160f / DPI) + "dp-port-" + DPI + "dpi"); Reloj.base = System.currentTimeMillis();
        ac = Robolectric.buildActivity(Inicio.class, new Intent(Intent.ACTION_MAIN)); ac.create().start().resume().visible(); in = ac.get(); in.raiz.setOnApplyWindowInsetsListener((v, i) -> i); in.arriba = d * 34; in.abajo = d * 32; float m = d * 26; in.muesca = new RectF(W / 2f - m / 2, d * 6, W / 2f + m / 2, d * 6 + m); mide(); ((FrameLayout.LayoutParams) in.dock.getLayoutParams()).height = U.r(140) + (int) in.abajo; in.dock.requestLayout(); mide(); in.cajon.mide(); in.mesa.ajusta();
        sigue(.8); if (n == 0) foto("arranque"); for (int i = 0; i < 300 && in.arranque.anda(); i++) sigue(.05); sigue(1.2); debe(!in.arranque.anda(), "el arranque termina"); debe(in.cerrojo.abierta, "queda bloqueado"); foto("bloqueo"); toca(W * .5f, H * .5f); sigue(.6); debe(in.cerrojo.abierta, "un toque no desbloquea");
        desliza(W * .5f, H * .8f, W * .5f, H * .70f, .2, .3); sigue(.7); debe(in.cerrojo.abierta, "deslizar poquito no desbloquea"); desliza(W * .5f, H * .85f, W * .5f, H * .4f, .16, 0); sigue(.12); foto("entrando"); sigue(1.6); debe(!in.cerrojo.abierta, "se desbloquea al deslizar"); foto("inicio"); debe(in.apps.dock.size() == 5, "el dock trae 5 apps");
        if (!"2".equals(System.getProperty("parte"))) { uno(); acaba(); } else { n = 50; dos(); acaba(); }
    }
    float d = DPI / 160f;
    /** Las apps, las ventanas y sus gestos. */
    void uno() throws Exception {
        dock(1); sigue(.05); foto("abriendo"); sigue(1.2); debe(app().equals("archivos"), "abre Archivos"); debe(in.mesa.tapada(), "la app tapa todo"); debe(in.fondo.getVisibility() != View.VISIBLE, "lo de atrás no se dibuja"); foto("archivos"); pulsa("Documentos"); sigue(.4); foto("archivos-vacia"); in.atras(); sigue(.3); debe(app().equals("archivos"), "atrás sale de la carpeta, no de la app"); in.atras(); sigue(1.2); debe(app().equals("-"), "atrás otra vez va al inicio"); foto("de-vuelta");
        dock(3); sigue(1.2); debe(app().equals("notas"), "abre Notas"); foto("notas-vacias"); pulsa("Nota nueva"); sigue(.4); ((EditText) busca(in.raiz, "Texto de la nota")).setText("Lista para MoonOS\nProbar las ventanas\nMandar el video\nDescansar"); sigue(.8); foto("nota"); in.atras(); sigue(.5); debe(busca(in.raiz, "Lista para MoonOS") != null, "la nota queda guardada"); foto("notas");
        dock(4); // la app tapa el dock: no pasa nada
        sigue(.5); debe(app().equals("notas"), "con una app abierta no se toca el dock"); desliza(W * .5f, H - d * 14, W * .5f, H * .55f, .16, 0); sigue(.1); foto("volviendo"); sigue(1.3); debe(app().equals("-"), "subir desde la línea va al inicio"); dock(4); sigue(1.2); debe(app().equals("calculadora"), "abre Calculadora"); for (String k : "7 8 × 1 2 ,".split(" ")) pulsa(k.equals("×") ? "Por" : k); pulsa("5"); foto("calculadora"); pulsa("Igual"); debe(((Calculadora) in.mesa.activa.que).resultado().equals("975"), "78 × 12,5 = 975 y dio " + ((Calculadora) in.mesa.activa.que).resultado());
        desliza(W * .3f, H - d * 14, W * .85f, H - d * 16, .14, 0); sigue(1.2); debe(app().equals("notas"), "de lado en la línea cambia de app"); dockApp("ajustes"); sigue(1.3); debe(app().equals("ajustes"), "abre Ajustes desde otra app"); foto("ajustes"); pulsa("Día gigante"); debe(!U.si("dia", true), "el interruptor cambia"); pulsa("Día gigante"); debe(U.si("dia", true), "y vuelve");
        desliza(1, H * .5f, W * .4f, H * .5f, .12, 0); sigue(1.2); debe(app().equals("-"), "deslizar desde el lado vuelve"); dockApp("navegador"); sigue(1.3); foto("navegador"); debe(app().equals("navegador"), "abre Navegador");
        // las abiertas
        toque(0, W * .5f, H - d * 14); for (int i = 1; i <= 20; i++) { sigue(1 / 60.0); toque(2, W * .5f, H - d * 14 - H * .30f * i / 20); } sigue(.3); foto("esperando"); toque(1, W * .5f, H - d * 14 - H * .30f); sigue(1.2); debe(in.mesa.tareas, "subir y esperar muestra las abiertas"); foto("abiertas"); desliza(W * .3f, H * .45f, W * .85f, H * .45f, .15, 0); sigue(1.3); foto("abiertas-2"); int k = in.mesa.lista.size(); desliza(W * .5f, H * .5f, W * .5f, H * .12f, .12, 0); sigue(1); debe(in.mesa.lista.size() == k - 1, "deslizar una tarjeta hacia arriba la cierra"); foto("abiertas-3"); toca(W * .5f, H * .45f); sigue(1.3); debe(in.mesa.activa != null && !in.mesa.tareas, "tocar una tarjeta la abre: " + app()); in.mesa.muestraTareas(); sigue(1); pulsaTodas(); sigue(1.3); debe(in.mesa.lista.isEmpty() && !in.mesa.tareas, "cerrar todas"); foto("inicio-otra-vez");
    }
    void sueltas() throws Exception {
        String[][] w = {{"moonoslinux.com", "https://moonoslinux.com"}, {" https://a.b/c ", "https://a.b/c"}, {"es.wikipedia.org/wiki/Luna", "https://es.wikipedia.org/wiki/Luna"}, {"qué es la luna", "https://duckduckgo.com/?q=qu%C3%A9+es+la+luna"}, {"linux", "https://duckduckgo.com/?q=linux"}, {"http://127.0.0.1:809http://a", "https://duckduckgo.com/?q=http%3A%2F%2F127.0.0.1%3A809http%3A%2F%2Fa"}, {"192.168.1.1", "http://192.168.1.1"}, {"localhost:8080/x", "http://localhost:8080/x"}, {"3.14", "https://duckduckgo.com/?q=3.14"}, {"javascript:alert(1)", "https://duckduckgo.com/?q=javascript%3Aalert%281%29"}, {"file:///data/x", "https://duckduckgo.com/?q=file%3A%2F%2F%2Fdata%2Fx"}, {"niño.cl", "https://niño.cl"}, {"", null}}; for (String[] x : w) { String r = Navegador.direccion(x[0]); if (!Objects.equals(r, x[1])) debe(false, "dirección «" + x[0] + "» da " + r); }
        String[][] a = {{"../../x.txt", "_.._x.txt"}, {"a/b", "a_b"}, {".oculto", "oculto"}, {"", "archivo"}, {"..", "archivo"}, {"foto 1.png", "foto 1.png"}}; for (String[] x : a) debe(Archivos.limpio(x[0]).equals(x[1]), "nombre «" + x[0] + "» queda «" + Archivos.limpio(x[0]) + "»"); debe(Archivos.limpio("x".repeat(300) + ".jpeg").length() == 120 && Archivos.limpio("x".repeat(300) + ".jpeg").endsWith(".jpeg"), "un nombre larguísimo se corta y guarda su terminación");
        File b = Entrega.base(in), f = new File(b, "Documentos/hola ñ.txt"); f.getParentFile().mkdirs(); Notas.escribe(f, "hola"); debe(Archivos.libre(f.getParentFile(), "hola ñ.txt").getName().equals("hola ñ (2).txt"), "si ya existe, le pone un número"); Entrega e = new Entrega(); e.attachInfo(in, null); android.net.Uri u = Entrega.de(in, f); try (ParcelFileDescriptor p = e.openFile(u, "r")) { debe(p != null, "presta un archivo: " + u); } android.database.Cursor c = e.query(u, null, null, null, null); debe(c != null && c.moveToFirst() && c.getString(0).equals("hola ñ.txt") && c.getLong(1) == 4, "con su nombre y tamaño"); File sec = new File(in.getFilesDir(), "notas/x.txt"); sec.getParentFile().mkdirs(); Notas.escribe(sec, "privado"); try { Entrega.de(in, sec); debe(false, "prestó una nota"); } catch (IOException x) { debe(true, "no presta nada de afuera de Archivos"); }
        for (String q : new String[]{"../../../files/notas/x.txt", "Documentos/../../../x", "/etc/hosts"}) try { e.openFile(new android.net.Uri.Builder().scheme("content").authority("x").path(q).build(), "r"); debe(false, "dejó leer " + q); } catch (FileNotFoundException x) { debe(true, "no deja leer " + q); } try { e.openFile(u, "rw"); debe(false, "dejó escribir"); } catch (SecurityException x) { debe(true, "no deja escribir"); }
    }
    void teclado(float t) throws Exception { in.teclado = t; if (in.mesa.activa != null) in.mesa.activa.acomoda(); in.cuadro.acomoda(); sigue(.3); }
    /** Lo que viene del launcher, y muchos toques al azar. */
    void dos() throws Exception {
        sueltas(); in.abreApp("archivos"); sigue(1); pulsa("Documentos"); sigue(.3); foto("archivos-con"); pulsa("Opciones de hola ñ.txt"); sigue(.6); foto("archivos-menu"); in.atras(); sigue(.5); pulsa("hola ñ.txt"); Thread.sleep(200); sigue(.4); debe(busca(in.raiz, "hola") != null, "lee un archivo de texto"); in.atras(); sigue(.3); pulsa("Agregar"); sigue(.6); opcion("Carpeta nueva"); sigue(.6); teclado(H * .38f); foto("carpeta-nueva"); View cr = busca(in.raiz, "Crear"); debe(cr != null, "está el botón Crear"); in.cuadro.cierra(); teclado(0); in.atras(); in.atras(); sigue(1); in.abreApp("notas"); sigue(1); pulsa("Nota nueva"); ((EditText) busca(in.raiz, "Texto de la nota")).setText("Con teclado"); teclado(H * .38f); foto("nota-con-teclado"); teclado(0); in.atras(); in.atras(); sigue(1);
        desliza(W * .5f, H * .6f, W * .5f, H * .3f, .15, 0); sigue(1.3); debe(in.cajon.abierta, "se abren todas las apps"); foto("todas"); in.atras(); sigue(1); desliza(W * .5f, H - d * 14, W * .5f, H * .6f, .15, 0); sigue(1.2); debe(in.cajon.abierta, "también desde la línea"); desliza(W * .5f, H - d * 14, W * .5f, H * .6f, .15, 0); sigue(1.2); debe(!in.cajon.abierta, "y la línea las cierra"); toca(W * .9f, d * 16); sigue(1.2); debe(in.centro.abierta, "centro de control"); foto("centro"); in.atras(); sigue(.8);
        toque(0, W * .3f, H * .55f); sigue(.6); toque(1, W * .3f, H * .55f); sigue(.8); debe(in.menu.abierta, "menú del escritorio"); foto("menu"); in.atras(); sigue(.6); in.fondos.abre(); sigue(1.4); foto("fondos"); in.atras(); sigue(1); in.cuadro.pregunta("¿Borrar esta nota?", "No se puede recuperar.", "Borrar", true, () -> { }); sigue(.8); foto("pregunta"); in.atras(); sigue(.6); debe(!in.cuadro.abierta, "atrás cierra la pregunta");
        // interrumpir animaciones a medio camino, muchas veces
        Random z = new Random(3); for (int i = 0; i < 70; i++) { int q = z.nextInt(6); if (q == 0) dock(1 + z.nextInt(5)); else if (q == 1) desliza(W * .5f, H - d * 14, W * (.3f + .5f * z.nextFloat()), H * (.4f + .5f * z.nextFloat()), .05 + .2 * z.nextFloat(), z.nextInt(3) == 0 ? .25 : 0); else if (q == 2) in.atras(); else if (q == 3) desliza(W * .3f, H - d * 14, W * .8f, H - d * 14, .1, 0); else if (q == 4) desliza(1, H * .4f, W * .5f, H * .4f, .1, 0); else toca(W * z.nextFloat(), H * (.1f + .8f * z.nextFloat())); sigue(.02 + .3 * z.nextFloat()); }
        for (int i = 0; i < 8; i++) { in.atras(); sigue(.8); } sigue(1); debe(in.mesa.activa == null && !in.mesa.tareas && !in.cajon.abierta, "después de 70 toques al azar, atrás siempre termina en el inicio (" + in.mesa.estado() + ")"); for (Ventana v : in.mesa.lista) if (v.getVisibility() == View.VISIBLE) debe(false, "quedó una ventana a la vista: " + v.app.nombre); foto("final"); debe(in.dock.getAlpha() > .99f && in.esc.getAlpha() > .99f && in.barra.getAlpha() > .99f, "el escritorio quedó entero");
    }
    void acaba() throws Exception {
        ac.pause().stop().destroy(); System.out.println(mal.isEmpty() ? "TODO BIEN" : "MAL: " + mal); if (!mal.isEmpty()) throw new AssertionError(mal.toString());
    }
    void dockApp(String s) { in.abreApp(s); }
    void pulsaTodas() throws Exception { RectF r = (RectF) campo(in.mesa, "todas"); toca(r.centerX(), r.centerY()); }
    static Object campo(Object o, String n) throws Exception { java.lang.reflect.Field f = o.getClass().getDeclaredField(n); f.setAccessible(true); return f.get(o); }
}
