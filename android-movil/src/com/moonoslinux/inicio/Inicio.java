package com.moonoslinux.inicio;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.*;
import android.graphics.*;
import android.graphics.drawable.*;
import android.os.Build;
import android.os.Bundle;
import android.view.*;
import android.view.inputmethod.InputMethodManager;
import android.widget.FrameLayout;
import android.widget.Toast;
import java.util.*;
import java.util.function.BiConsumer;

/**
 * MoonOS Móvil: MoonOS entero en una sola pantalla de Android. El escritorio, el dock, la isla, los fondos y el centro de control son las mismas piezas
 * del launcher (android/src); aquí están el arranque, el bloqueo, las ventanas y las apps propias. Como nada de esto sale de la app, no hace falta
 * ningún permiso especial ni pelear con la barra, el inicio o los gestos del celular.
 */
public final class Inicio extends Activity implements Casa {
    static final boolean MOVIL = true; interface Abre { void abre(); }
    final ArrayList<Pagina> paginas = new ArrayList<>(); Apps apps; Fondo fondo; Escritorio esc; Cajon cajon; Dock dock; Mesa mesa; Fondos fondos; Centro centro; Fiesta fiesta; Cerrojo cerrojo; Barra barra; Menu menu; Burbuja burbuja; Cuadro cuadro; Linea linea; Arranque arranque; private Techo techo;
    final Abre ajustes = () -> abreApp("ajustes"), guia = ajustes; final boolean ofrece = false, ofrecePanel = false;
    Raiz raiz; float arriba, abajo, teclado; RectF muesca; boolean adelante, restaura; long toque; private boolean corta, sinFoco; private Manda manda; private View video; private Runnable alSalir;
    private final Resorte sube = new Resorte(0, 90, .86f, x -> capas()), cede = new Resorte(0, 260, 1, x -> capas()); private final Runnable regresa = () -> { if (!sinFoco && (manda == null || !manda.ajena)) cede.a(0); }, suelta = () -> { if (adelante && burbuja.abierta) { burbuja.cierra(); cede.a(0); } };
    private final BroadcastReceiver apagada = new BroadcastReceiver() { @Override public void onReceive(Context c, Intent i) { if (U.si("cerrojo", true) && !arranque.anda()) { cierraTodo(); cerrojo.pon(); } } };

    // ---- encender
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b); U.prepara(this); if (Build.VERSION.SDK_INT >= 30) getWindow().setDecorFitsSystemWindows(false); getWindow().setBackgroundDrawable(new ColorDrawable(Pieza.NOCHE));
        apps = new Apps(this, this::cambioApps); apps.delCelular = U.si("celular", false); apps.iconos = apps.delCelular; propias(); fondo = new Fondo(this); esc = new Escritorio(this); cajon = new Cajon(this); dock = new Dock(this); mesa = new Mesa(this); fondos = new Fondos(this); centro = new Centro(this); fiesta = new Fiesta(this); cerrojo = new Cerrojo(this); barra = new Barra(this, this); menu = new Menu(this); burbuja = new Burbuja(this); cuadro = new Cuadro(this); linea = new Linea(this); arranque = new Arranque(this); techo = new Techo(this);
        fondo.cambio = () -> { esc.tinta(); barra.tinta(); repinta(); }; raiz = new Raiz(this); raiz.setClipChildren(false); for (View v : new View[]{fondo, esc, cajon, cajon.busca}) raiz.addView(v, -1, v == cajon.busca ? U.r(46) : -1);
        raiz.addView(dock, new FrameLayout.LayoutParams(-1, U.r(200), Gravity.BOTTOM)); for (View v : new View[]{mesa, fondos, centro, fiesta, cerrojo}) raiz.addView(v, -1, -1); raiz.addView(barra, new FrameLayout.LayoutParams(-1, U.r(170), Gravity.TOP)); for (View v : new View[]{menu, burbuja, cuadro, linea, arranque}) raiz.addView(v, -1, -1);
        raiz.setOnApplyWindowInsetsListener(this::bordes); raiz.setFocusableInTouchMode(true); raiz.setDefaultFocusHighlightEnabled(false); for (int k = 0; k < raiz.getChildCount(); k++) raiz.getChildAt(k).setDefaultFocusHighlightEnabled(false); if (Build.VERSION.SDK_INT >= 29) raiz.setForceDarkAllowed(false); setContentView(raiz); if (Build.VERSION.SDK_INT >= 30) manda = new Manda(this, () -> adelante && hasWindowFocus() && video == null, this::prestada);
        if (Build.VERSION.SDK_INT < 30) raiz.getViewTreeObserver().addOnGlobalLayoutListener(() -> { mideTapado(); ponTeclado(tapado > U.dp(120) ? tapado : 0); });          // antes de Android 11 el teclado no avisa: se mide lo que queda a la vista
        apps.primero(); registerReceiver(apagada, new IntentFilter(Intent.ACTION_SCREEN_OFF)); if (b == null ? U.si("cerrojo", true) : b.getBoolean("cerrojo")) cerrojo.pon(); esc.llega.a(1); capas();
        if (b != null) { arranque.setVisibility(View.GONE); arranque.omite(); encendido(); String q = b.getString("app"); if (q != null) raiz.post(() -> { restaura = true; abreApp(q); restaura = false; }); }          // Android la había cerrado por memoria: se sigue donde estaba, sin arranque ni bloqueo
    }
    @Override protected void onSaveInstanceState(Bundle b) { super.onSaveInstanceState(b); b.putBoolean("cerrojo", cerrojo.abierta); if (mesa.activa != null) b.putString("app", mesa.activa.app.clave.substring(7)); }
    /** Terminó el arranque. */
    void encendido() { if (!cerrojo.abierta) entro(); }
    /** Se entró al escritorio: las letras y el dock llegan a su lugar. */
    void entro() { if (sube.meta == 0) { esc.llega.fija(0); esc.llega.a(1); } sube.a(1); if (!U.si("guiado", false)) raiz.postDelayed(() -> { if (!adelante || cerrojo.abierta || cuadro.abierta || mesa.activa != null || U.si("guiado", false)) return; U.pon("guiado", true); comoSeUsa(); }, 1100); }
    /** Los gestos, explicados una vez al entrar; después, en Ajustes. */
    void comoSeUsa() { cuadro.dice("Cómo moverte en MoonOS", "Ir al inicio: desliza hacia arriba desde la línea de abajo.\n\nVer las apps abiertas: lo mismo, y espera un momento antes de soltar.\n\nVolver a la app anterior: desliza la línea hacia la derecha.\n\nVolver atrás: desliza desde un lado de la pantalla.\n\nSalir a Android: mantén apretado el escritorio."); }

    // ---- las apps de MoonOS
    private void propias() {
        ponApp("archivos", "Archivos", R.drawable.ic_carpeta, 0xFF4FA3FF, 0xFF1C5BD8, null); ponApp("navegador", "Navegador", R.drawable.ic_globo, 0xFF3DD6C4, 0xFF0B7A8C, null); ponApp("notas", "Notas", R.drawable.ic_nota, 0xFFFFC25C, 0xFFE07A1F, null); ponApp("tienda", "Tienda", R.drawable.ic_tienda, 0xFFFF9A76, 0xFFD8416B, null); ponApp("ajustes", "Ajustes", R.drawable.ic_ajustes, 0xFF9E8BFF, 0xFF5238C9, null); ponApp("calculadora", "Calculadora", R.drawable.ic_calculadora, 0xFF6B6880, 0xFF2A2838, null); ponApp("celular", "Celular", R.drawable.ic_celular, 0xFF5BD18B, 0xFF1F7A52, null);
        ponApp("fondos", "Fondos", R.drawable.ic_fondos, 0xFFFF8FB1, 0xFFC03A78, () -> { cajon.cierra(); mesa.casa(); fondos.abre(); });
        for (Pagina p : Pagina.lee()) { paginas.add(p); p.app = apps.propia(p.id(), p.nombre, p.dibujo(this), null); }
    }
    private void ponApp(String id, String n, int ic, int a, int z, Runnable r) { Drawable d = getDrawable(ic).mutate(); d.setTint(-1); int m = U.r(30); apps.propia(id, n, new AdaptiveIconDrawable(new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, new int[]{a, z}), new Margen(d)), r); }
    /** El dibujo al centro de un ícono, a la mitad de su tamaño. */
    private static final class Margen extends DrawableWrapper { Margen(Drawable d) { super(d); } @Override protected void onBoundsChange(Rect b) { int m = Math.round(b.width() * .335f); getDrawable().setBounds(b.left + m, b.top + m, b.right - m, b.bottom - m); } }
    Interna crea(Apps.App a) { try { switch (a.clave) { case "moonos:archivos": return new Archivos(this); case "moonos:navegador": return new Navegador(this); case "moonos:notas": return new Notas(this); case "moonos:calculadora": return new Calculadora(this); case "moonos:ajustes": return new Ajustes(this); case "moonos:tienda": return new Tienda(this); case "moonos:celular": return new Celular(this); default: Pagina p = pagina(a); return p == null ? null : new Navegador(this, p); } } catch (RuntimeException e) { U.nota("no abrió " + a.clave + ": " + e); aviso("No se pudo abrir " + a.nombre); return null; } }

    // ---- las páginas puestas como apps
    Pagina pagina(Apps.App a) { for (Pagina p : paginas) if (p.app == a) return p; return null; }
    /** Pide la dirección y el nombre, y la pone junto a las demás apps. */
    void agregaPagina() { cuadro.escribe("Agregar una página", "", "Seguir", s -> Navegador.esDireccion(s) ? null : "Escribe una dirección, como youtube.com", s -> { String u = Navegador.direccion(s); nombraPagina(u, Pagina.sugiere(u), null); }); cuadro.pista("Dirección, como youtube.com"); }
    void nombraPagina(String url, String nombre, java.util.function.Consumer<Pagina> luego) { cuadro.escribe("¿Con qué nombre?", Pagina.corto(nombre), "Agregar", s -> s.isEmpty() ? "Escribe un nombre" : null, s -> { Pagina p = ponPagina(s, url); if (luego != null) luego.accept(p); aviso(apps.dock.contains(p.app) ? "Ya está en el dock" : "Ya está en «Todas las apps»"); }); cuadro.entero(); }
    Pagina ponPagina(String nombre, String url) { int n = 1; for (Pagina p : paginas) n = Math.max(n, p.n + 1); Pagina p = new Pagina(n, Pagina.corto(nombre), url); p.olvida(this); paginas.add(p); Pagina.guarda(paginas); p.app = apps.propia(p.id(), p.nombre, p.dibujo(this), null); apps.cambianPropias(); if (apps.dock.size() < 6) { apps.dock.add(p.app); apps.guardaDock(); } return p; }
    private void quitaPagina(Pagina p) { Ventana v = mesa.de(p.app); if (v != null) mesa.cierra(v); paginas.remove(p); Pagina.guarda(paginas); p.olvida(this); U.pref.edit().remove(p.id()).apply(); apps.propias.remove(p.app); boolean d = apps.dock.contains(p.app); apps.cambianPropias(); if (d) apps.guardaDock(); }
    private void cambiaNombre(Pagina p) { cuadro.escribe("Cambiar el nombre", p.nombre, "Cambiar", s -> s.isEmpty() ? "Escribe un nombre" : null, s -> { p.nombre = Pagina.corto(s); Pagina.guarda(paginas); Apps.nombra(p.app, p.nombre); if (!p.conIcono(this)) Apps.dibuja(p.app, p.dibujo(this), Math.round(U.dp(76))); cambioApps(); mesa.invalidate(); }); cuadro.entero(); }

    boolean abierta(Apps.App a) { return mesa.de(a) != null; }
    static boolean deMoonOS(Apps.App a) { return a.clave.startsWith("moonos:"); }
    void abreApp(String id) { Apps.App a = apps.busca("moonos:" + id); if (a != null) lanza(a, dock.lugar(apps.dock.indexOf(a) + 1), null, -1); }
    void lanza(Apps.App a, RectF de, Dock d, int i) {
        if (burbuja.abierta || cerrojo.abierta) return; centro.cierra(); if (a.propia != null) { a.propia.run(); return; } if (deMoonOS(a)) { mesa.abre(a, de); return; }
        if (!U.si("avisado", false)) { cuadro.pregunta(a.nombre + " se abre en Android", "Es una app de tu celular, y Android no deja que otra la muestre dentro de su ventana. Mientras la uses, verás la barra y los botones de Android.\n\nPara volver, abre MoonOS desde las apps recientes.", "Abrir", false, () -> { U.pon("avisado", true); lanza(a, de, d, i); }); return; }
        burbuja.sale(a, de, d, i); raiz.removeCallbacks(suelta); if (U.mov()) cede.a(1); if (apps.abre(this, a, raiz, de)) raiz.postDelayed(suelta, 6000); else { burbuja.cierra(); cede.a(0); aviso("No se pudo abrir " + a.nombre); }
    }
    void cambioApps() { if (cajon == null) return; cajon.filtra(); dock.invalidate(); esc.invalidate(); centro.invalidate(); for (Ventana v : mesa.lista) v.que.cambiaron(); }

    // ---- medidas
    @SuppressLint("InternalInsetResource") private WindowInsets bordes(View v, WindowInsets i) {
        float a = Bordes.arriba(this, i), z = Build.VERSION.SDK_INT >= 30 ? i.getInsetsIgnoringVisibility(WindowInsets.Type.navigationBars()).bottom : i.getStableInsetBottom(); z = U.lim(z, U.dp(32), U.dp(36)); RectF antes = muesca; muesca = Bordes.muesca(i, ancho());          // los botones de Android están escondidos: su lugar es nuestro
        corta = Build.VERSION.SDK_INT >= 30 && i.getInsetsIgnoringVisibility(WindowInsets.Type.displayCutout()).top > 0; if (Build.VERSION.SDK_INT >= 30) ponTeclado(i.getInsets(WindowInsets.Type.ime()).bottom);
        if (a != arriba || z != abajo || !Objects.equals(muesca, antes)) { arriba = a; abajo = z; raiz.post(() -> { ((FrameLayout.LayoutParams) dock.getLayoutParams()).height = U.r(140) + (int) abajo; dock.requestLayout(); cajon.mide(); mesa.ajusta(); barra.invalidate(); esc.invalidate(); linea.invalidate(); }); } return i;
    }
    private void ponTeclado(float t) { if (t == teclado) return; teclado = t; if (manda != null) manda.causa(); if (t == 0 && Build.VERSION.SDK_INT < 30) { veces = 0; raiz.removeCallbacks(sinBotones); raiz.postDelayed(sinBotones, 120); } raiz.post(() -> { if (mesa.activa != null) { mesa.activa.acomoda(); if (teclado == 0 && !cuadro.abierta) mesa.activa.que.sinTeclado(); } cuadro.acomoda(); techo.pon(teclado > 0); linea.invalidate(); }); }
    boolean tapaTeclado() { return Build.VERSION.SDK_INT >= 30 && corta; }
    boolean sinTecho(View v) { return v != barra && !(v == fondo && !capasOscuras()); }
    float ancho() { return raiz != null && raiz.getWidth() > 0 ? raiz.getWidth() : getResources().getDisplayMetrics().widthPixels; }
    float alto() { return raiz != null && raiz.getHeight() > 0 ? raiz.getHeight() : getResources().getDisplayMetrics().heightPixels; }
    /** A qué altura del borde va la línea de inicio, y cuánto le dejan libre abajo las apps. */
    float linea() { return U.dp(26); }          // más arriba de los 24 dp donde Android se queda con el dedo para mostrar sus botones
    float pie() { return U.dp(42); }
    float verLinea() { return arranque.anda() || teclado > 0 && !cerrojo.abierta || video != null ? 0 : borde ? 1 : 1 - U.lim(cede.x); }
    String version() { try { return getPackageManager().getPackageInfo(getPackageName(), 0).versionName; } catch (Exception e) { return ""; } }

    /** Cómo se ve lo de atrás según lo que esté abierto encima. */
    @Override public void capas() {
        if (linea == null || arranque == null || raiz == null) return; float k = cajon.a(), f = fondos.a(), c = centro.a(), y = fiesta.a(), m = menu.a(), b = burbuja.a(), l = U.lim(cerrojo.ap.x), w = mesa.cubre(), t = U.lim(mesa.abiertas()), h = 1 - (1 - k) * (1 - f) * (1 - y); boolean q = mesa.tapada() && l < .001f;
        fondo.velo(Math.max(Math.max(k, f), Math.max(Math.max(y * .6f, t), w * .9f)), Math.min(.72f, .30f * k + .34f * f + .22f * c + .16f * m + .18f * b + .34f * t + .22f * w + .10f * l)); fondo.zoom(1.06f - .03f * k + .03f * b + .05f * w);
        float at = Math.max(w * 1.5f, t * 1.5f), z = (1 - .06f * h - .04f * b) * (1 - .10f * Math.max(w, t)); esc.setAlpha(U.lim(1 - Math.max(h * 2.8f, at)) * U.lim(1 - l * 2.2f)); esc.setScaleX(z); esc.setScaleY(z); float d = (1 - .04f * b) * (1 - .06f * w); cajon.setScaleX(d); cajon.setScaleY(d); cajon.setAlpha((1 - .30f * b) * U.lim(1 - w * 1.2f));
        float g = Math.max(Math.max(Math.max(f, y), Math.max(t, l)), Math.max(1 - Math.min(1, sube.x), U.suave(.30f, .92f, w))); dock.setTranslationY(g * U.dp(130) - Math.max(0, sube.x - 1) * U.dp(60)); dock.setAlpha(1 - U.suave(.1f, .8f, g)); ve(dock, g < .97f);
        mesa.setAlpha(1 - U.suave(0, .7f, l)); float n = 1 - .06f * l; mesa.setScaleX(n); mesa.setScaleY(n); float o = mesa.activa == null ? 0 : Math.min(.6f, .34f * c + .20f * m + .6f * f); if (o != mesa.oscuro) { mesa.oscuro = o; mesa.invalidate(); }
        ve(fondo, !q); ve(esc, !q && esc.getAlpha() > .01f); barra.setAlpha(1 - U.lim(cede.x)); barra.invalidate(); linea.invalidate();
    }
    private static void ve(View v, boolean s) { int q = s ? View.VISIBLE : View.INVISIBLE; if (v.getVisibility() != q) v.setVisibility(q); }
    @Override public boolean capasOscuras() { return cerrojo.ap.x < .5f && (cajon.a() > .5f || fondos.a() > .5f || fiesta.a() > .4f || mesa.cubre() > .55f || mesa.abiertas() > .5f); }
    void repinta() { for (View v : new View[]{fondo, esc, dock, barra, cajon, cerrojo, linea}) v.invalidate(); }
    @Override public void minuto() { esc.minuto(); cerrojo.minuto(); long[] f = Barra.falta(); if (f != null && f[4] < 75 && adelante && !fiesta.abierta && !cerrojo.abierta && U.si("cuenta", true)) fiesta.abre(); }

    // ---- volver
    /** Cierra lo que esté abierto encima de las ventanas. */
    boolean cierraCapas() { boolean s = false; if (cuadro.abierta) { cuadro.cierra(); s = true; } if (barra.abierta) { barra.abre(false); s = true; } for (Capa c : new Capa[]{menu, fiesta, centro, fondos}) if (c.abierta) { c.cierra(); s = true; } if (!s && cajon.abierta && mesa.activa == null) { cajon.cierra(); s = true; } return s; }
    private void cierraTodo() { cierraCapas(); if (video != null) saleVideo(); if (cajon.abierta) cajon.cierra(); if (mesa.tareas) mesa.casa(); teclado(false); if (mesa.activa != null) mesa.activa.que.oculta(); }
    boolean hayAtras() { return mesa.activa != null || mesa.tareas || cajon.abierta || menu.abierta || centro.abierta || fiesta.abierta || fondos.abierta || barra.abierta; }
    /** Un paso atrás, venga del botón o del gesto. En el escritorio no hace nada: de MoonOS se sale con «Salir a Android». */
    void atras() {
        if (arranque.anda() || cerrojo.abierta) return; if (video != null) { saleVideo(); return; } if (cuadro.abierta) { cuadro.cierra(); return; } if (barra.abierta) { barra.abre(false); return; } for (Capa c : new Capa[]{menu, centro, fiesta, fondos}) if (c.abierta) { c.cierra(); return; }
        if (mesa.tareas) { mesa.casa(); return; } if (mesa.activa != null) { if (!mesa.activa.que.atras()) mesa.casa(); return; } if (cajon.abierta) { if (cajon.busca.length() > 0) cajon.busca.setText(""); else cajon.cierra(); }
    }
    @SuppressWarnings("deprecation") @Override public void onBackPressed() { atras(); }
    void sale() { aviso("MoonOS sigue como lo dejaste"); moveTaskToBack(true); }

    // ---- la vida de la pantalla
    @Override public void onAttachedToWindow() { super.onAttachedToWindow(); if (manda != null) manda.empieza(); }
    /** Android muestra su barra por su cuenta (deslizaron desde un borde, llegó un aviso, abrieron su panel), o ya la guardó: la nuestra le deja el lugar. */
    private void prestada(boolean s) { raiz.removeCallbacks(regresa); if (s) { barra.abre(false); cede.fija(1); } else raiz.postDelayed(regresa, 700); }
    @Override protected void onStart() { super.onStart(); fondo.vuelve(); barra.empieza(); esc.minuto(); cerrojo.minuto(); if (mesa.activa != null && !cerrojo.abierta) mesa.activa.que.muestra(); }
    @Override protected void onStop() { techo.quita(); barra.termina(); if (mesa.activa != null) mesa.activa.que.oculta(); super.onStop(); }
    @Override protected void onResume() { super.onResume(); adelante = true; if (manda != null) manda.olvida(); toque = android.os.SystemClock.uptimeMillis(); inmersivo(); if (burbuja.abierta) burbuja.cierra(); raiz.removeCallbacks(suelta); raiz.postDelayed(regresa, 450); }
    @Override protected void onPause() { adelante = sinFoco = false; raiz.removeCallbacks(suelta); super.onPause(); }
    @Override protected void onDestroy() { unregisterReceiver(apagada); techo.quita(); for (Ventana v : new ArrayList<>(mesa.lista)) v.que.termina(); apps.cierra(); centro.termina(); fondo.cierra(); super.onDestroy(); }
    @Override public void onTrimMemory(int n) { super.onTrimMemory(n); if (mesa == null || adelante) return; if (n >= TRIM_MEMORY_BACKGROUND) { fondo.suelta(); mesa.aligera(); } }
    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (!f && manda != null && adelante) { sinFoco = true; manda.olvida(); prestada(true); } else if (f && sinFoco) { sinFoco = false; manda.olvida(); prestada(false); } if (f) inmersivo(); }
    /** MoonOS ocupa toda la pantalla. Al deslizar desde un borde, Android muestra sus barras un momento, y se guardan solas. */
    @SuppressWarnings("deprecation") private void inmersivo() {
        if (manda != null) manda.causa();
        Window w = getWindow(); if (Build.VERSION.SDK_INT >= 30) { WindowInsetsController k = w.getInsetsController(); if (k != null) { k.setSystemBarsBehavior(2); k.hide(WindowInsets.Type.systemBars()); } return; }
        w.addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN); w.getDecorView().setSystemUiVisibility(TODA);
    }
    @SuppressWarnings("deprecation") private static final int TODA = (View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    /** Android asomó sus botones (por el teclado, o porque el gesto de inicio empezó justo en el borde): se guardan enseguida, para que el próximo gesto no caiga encima de ellos. Desde el borde de arriba siempre se pueden volver a ver. */
    @SuppressWarnings("deprecation") private void guardaBarras() {
        if (!adelante || teclado > 0) return; if (manda != null) manda.causa(); if (Build.VERSION.SDK_INT >= 30) { WindowInsetsController k = getWindow().getInsetsController(); if (k != null) { k.show(WindowInsets.Type.systemBars()); k.hide(WindowInsets.Type.systemBars()); } return; }
        View d = getWindow().getDecorView(); d.setSystemUiVisibility(TODA & ~View.SYSTEM_UI_FLAG_HIDE_NAVIGATION); d.post(() -> { if (adelante) d.setSystemUiVisibility(TODA); });
    }
    /** Antes de Android 11, al cerrar el teclado sus botones pueden quedarse un rato: se guardan, y se insiste solo si siguen ahí (volver a pedirlo sin mirar los haría asomarse otra vez). */
    private final Runnable sinBotones = new Runnable() { public void run() { if (teclado > 0) return; mideTapado(); if (veces > 0 && tapado < U.dp(20) || veces >= 4) return; veces++; guardaBarras(); raiz.postDelayed(this, 350); } }; private float tapado; private int veces;
    /** Cuánto de abajo tapa Android ahora mismo: su teclado o sus botones. */
    private void mideTapado() { Rect r = new Rect(); raiz.getWindowVisibleDisplayFrame(r); int[] y = new int[2]; raiz.getLocationOnScreen(y); tapado = y[1] + raiz.getHeight() - r.bottom; }
    private final Runnable barrasFuera = this::guardaBarras; private float bajaY; private boolean cedio, borde, lado;
    @Override public boolean dispatchTouchEvent(MotionEvent e) {
        toque = e.getEventTime(); int a = e.getActionMasked(); if (a == MotionEvent.ACTION_DOWN) { if (barra.musica) barra.invalidate(); bajaY = e.getY(); cedio = false; borde = teclado == 0 && video == null && bajaY > alto() - U.dp(25); raiz.removeCallbacks(barrasFuera); if (cede.meta == 1 && bajaY > U.dp(60)) { raiz.removeCallbacks(regresa); raiz.postDelayed(regresa, 700); } }
        else if (borde && a != MotionEvent.ACTION_CANCEL && bajaY - e.getY() > U.dp(25)) { borde = false; cede.a(1); raiz.removeCallbacks(regresa); raiz.postDelayed(regresa, 800); raiz.postDelayed(barrasFuera, 80); }
        else if (!cedio && bajaY <= U.dp(26) && (a == MotionEvent.ACTION_CANCEL || (a == MotionEvent.ACTION_MOVE || a == MotionEvent.ACTION_UP) && e.getY() - bajaY > U.dp(12))) { cedio = true; cede.a(1); raiz.removeCallbacks(regresa); raiz.postDelayed(regresa, 3600); }          // Android muestra su barra encima un momento: la nuestra le deja el lugar para que no se vean las dos juntas
        if (Build.VERSION.SDK_INT >= 29 && a == MotionEvent.ACTION_DOWN) lado = teclado == 0 && video == null && (e.getX() < U.dp(20) || e.getX() > ancho() - U.dp(20)); else if (lado && (a == MotionEvent.ACTION_UP || a == MotionEvent.ACTION_CANCEL)) { lado = false; raiz.postDelayed(barrasFuera, 80); }          // desde los lados también se le pueden asomar a Android
        return super.dispatchTouchEvent(e);
    }

    // ---- lo que la barra necesita saber de su casa
    @Override public float arriba() { return arriba; }
    @Override public RectF muesca() { return muesca; }
    @Override public float claro(RectF r) { return fondo.claridad(r)[0]; }
    @Override public void centro(int pes) { if (cerrojo.abierta || arranque.anda() || video != null) return; teclado(false); if (pes < 0) centro.abre(); else centro.cambia(pes); }
    @Override public void cierraCentro() { centro.cierra(); }
    @Override public void fiesta() { if (!cerrojo.abierta) fiesta.abre(); }
    /** Las notificaciones son del celular: se abre el panel de Android. */
    @Override @SuppressLint("WrongConstant") public void avisos() { if (cerrojo.abierta) return; try { Class.forName("android.app.StatusBarManager").getMethod("expandNotificationsPanel").invoke(getSystemService("statusbar")); } catch (Exception e) { aviso("Desliza desde el borde de arriba para ver tus notificaciones"); } }

    // ---- teclado, avisos y permisos de Android
    void teclado(boolean s) { View v = raiz.findFocus(); if (!s) { ((InputMethodManager) getSystemService(INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(raiz.getWindowToken(), 0); if (v != null && v != raiz) raiz.requestFocus(); } }
    void abreTeclado(View v) { v.requestFocus(); v.postDelayed(() -> { if (v.isAttachedToWindow() && v.hasFocus()) ((InputMethodManager) getSystemService(INPUT_METHOD_SERVICE)).showSoftInput(v, 0); }, 120); }
    void aviso(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }
    private final HashMap<Integer, BiConsumer<Integer, Intent>> espera = new HashMap<>(); private int numero = 10;
    /** Abre una pantalla de Android y avisa cuando vuelve. */
    boolean pide(Intent i, BiConsumer<Integer, Intent> r) { int n = ++numero; espera.put(n, r); try { startActivityForResult(i, n); return true; } catch (Exception e) { espera.remove(n); return false; } }
    @Override protected void onActivityResult(int q, int r, Intent d) { super.onActivityResult(q, r, d); BiConsumer<Integer, Intent> f = espera.remove(q); if (f != null) f.accept(r, d); }
    void pideFoto() { if (!pide(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*"), (r, d) -> { if (r == RESULT_OK && d != null && d.getData() != null) { fondo.foto(d.getData(), () -> aviso("No se pudo leer esa foto")); fondos.cierra(); } })) aviso("Este celular no tiene un selector de fotos"); }
    void pideInicio() { }
    void revisaInicio() { }
    /** Un video a pantalla completa, desde el navegador. */
    void entraVideo(View v, Runnable sal) { if (video != null) saleVideo(); video = v; alSalir = sal; v.setBackgroundColor(0xFF000000); raiz.addView(v, raiz.indexOfChild(arranque), new FrameLayout.LayoutParams(-1, -1)); linea.invalidate(); }
    void saleVideo() { if (video == null) return; View v = video; Runnable r = alSalir; video = null; alSalir = null; raiz.removeView(v); if (r != null) r.run(); linea.invalidate(); inmersivo(); }
    boolean hayVideo() { return video != null; }

    // ---- menús
    void menuEscritorio(float x, float y) { menu.muestra(x, y, null, new Menu.Cosa(R.drawable.ic_fondos, "Cambiar el fondo", -1, () -> fondos.abre()), new Menu.Cosa(R.drawable.ic_tienda, "Tienda", -1, () -> abreApp("tienda")), new Menu.Cosa(R.drawable.ic_mas, "Agregar una página", -1, this::agregaPagina), new Menu.Cosa(R.drawable.ic_mando, "Centro de control", -1, () -> centro.abre()), new Menu.Cosa(R.drawable.ic_ajustes, "Ajustes", -1, ajustes::abre), new Menu.Cosa(R.drawable.ic_candado, "Bloquear", -1, () -> cerrojo.pon()), new Menu.Cosa(R.drawable.ic_salir, "Salir a Android", -1, this::sale)); }
    void menuApp(Apps.App a, float x, float y) {
        ArrayList<Menu.Cosa> l = new ArrayList<>(); int i = apps.dock.indexOf(a); Ventana v = mesa.de(a);
        if (i >= 0) { if (i > 0) l.add(new Menu.Cosa(R.drawable.ic_atras, "Mover a la izquierda", -1, () -> mueve(a, -1))); if (i < apps.dock.size() - 1) l.add(new Menu.Cosa(R.drawable.ic_sigue, "Mover a la derecha", -1, () -> mueve(a, 1))); l.add(new Menu.Cosa(R.drawable.ic_ancla, "Quitar del dock", -1, () -> { apps.dock.remove(a); apps.guardaDock(); })); }
        else l.add(new Menu.Cosa(R.drawable.ic_ancla, "Poner en el dock", -1, () -> { if (apps.dock.size() >= 6) aviso("El dock está lleno: quita una app primero"); else { apps.dock.add(a); apps.guardaDock(); } }));
        Pagina g = pagina(a); if (g != null) { if (v != null) l.add(new Menu.Cosa(R.drawable.ic_recargar, "Recargar", -1, () -> ((Navegador) v.que).deNuevo())); l.add(new Menu.Cosa(R.drawable.ic_lapiz, "Cambiar el nombre", -1, () -> cambiaNombre(g))); }
        if (v != null) l.add(new Menu.Cosa(R.drawable.ic_cerrar, "Cerrar", -1, () -> mesa.cierra(v))); if (g != null) l.add(new Menu.Cosa(R.drawable.ic_quitar, "Quitar de MoonOS", 0xFFFF8A97, () -> cuadro.pregunta("¿Quitar «" + g.nombre + "»?", "Se quita su ícono. Tu cuenta en esa página no cambia.", "Quitar", true, () -> quitaPagina(g))));
        if (!deMoonOS(a)) l.add(new Menu.Cosa(R.drawable.ic_info, "Información", -1, () -> apps.info(a))); menu.muestra(x, y, deMoonOS(a) ? a.nombre : a.nombre + " · se abre en Android", l.toArray(new Menu.Cosa[0]));
    }
    private void mueve(Apps.App a, int d) { int i = apps.dock.indexOf(a); if (i < 0 || i + d < 0 || i + d >= apps.dock.size()) return; apps.dock.remove(i); apps.dock.add(i + d, a); apps.guardaDock(); }
    void diagnostico() { String s = "MoonOS Móvil " + version() + "\n" + Build.MANUFACTURER + " " + Build.MODEL + ", Android " + Build.VERSION.RELEASE + " (" + Build.VERSION.SDK_INT + "), " + Build.DISPLAY + "\npantalla " + Math.round(ancho()) + "x" + Math.round(alto()) + ", arriba " + Math.round(arriba) + ", abajo " + Math.round(abajo) + ", muesca " + muesca + ", corta " + corta + "\n" + mesa.estado() + "\n" + U.gasto() + "\n" + U.notas(); getSystemService(ClipboardManager.class).setPrimaryClip(ClipData.newPlainText("Diagnóstico de MoonOS", s)); aviso("Copiado: pégalo en el chat"); }
    /** Para la prueba. */
    @Override public void dump(String pre, java.io.FileDescriptor fd, java.io.PrintWriter w, String[] a) { w.println(pre + "MoonOS" + mesa.estado() + " cerrojo=" + (cerrojo.abierta ? 1 : 0) + " arranque=" + (arranque.anda() ? 1 : 0) + " cajon=" + (cajon.abierta ? 1 : 0) + " centro=" + (centro.abierta ? 1 : 0) + " fondos=" + (fondos.abierta ? 1 : 0) + " menu=" + (menu.abierta ? 1 : 0) + " cuadro=" + (cuadro.abierta ? 1 : 0) + " teclado=" + Math.round(teclado) + " barra=" + Math.round(barra.getAlpha() * 100) + " video=" + (video != null ? 1 : 0) + " dp=" + Math.round(U.dp(100)) + " lecturas=" + apps.lecturas() + " tapado=" + Math.round(tapado) + " veces=" + veces + lugares()); }
    private String lugares() { StringBuilder b = new StringBuilder(menu.lugares()); for (int i = 0; i <= apps.dock.size(); i++) { RectF r = dock.lugar(i); b.append(" [").append(i == 0 ? "MoonOS" : apps.dock.get(i - 1).nombre).append("]=").append(Math.round(r.centerX())).append(',').append(Math.round(r.centerY())); } return b.append(cajon.lugares()).toString(); }

    /** La base de todo. Se queda con los gestos de los bordes: desde la línea de abajo y, dentro de una app, desde los lados para volver. */
    static final class Raiz extends FrameLayout {
        private final Inicio in; private int modo; private float x0, y0; private final int slop;
        Raiz(Inicio in) { super(in); this.in = in; slop = ViewConfiguration.get(in).getScaledTouchSlop(); }
        /** Los lados son de MoonOS: sin esto, al deslizar desde ahí Android mostraría sus botones (o se iría para atrás él). */
        @Override protected void onLayout(boolean cambia, int a, int b, int c, int d) { super.onLayout(cambia, a, b, c, d); if (cambia && Build.VERSION.SDK_INT >= 29) { int l = U.r(40), w = c - a, h = d - b; setSystemGestureExclusionRects(Arrays.asList(new Rect(0, 0, l, h), new Rect(w - l, 0, w, h))); } }
        /** Las listas y las páginas web piden que nadie les quite el dedo; los gestos de los bordes empiezan antes que ellas. */
        @Override public void requestDisallowInterceptTouchEvent(boolean s) { }
        @Override public boolean onInterceptTouchEvent(MotionEvent e) {
            float x = e.getX(), y = e.getY(); switch (e.getActionMasked()) {
                case MotionEvent.ACTION_DOWN: modo = 0; x0 = x; y0 = y; if (in.arranque.anda() || in.cerrojo.abierta || in.video != null || in.cuadro.abierta) return false;
                    if (in.teclado == 0 && y > getHeight() - (in.mesa.activa != null ? in.pie() : in.abajo + U.dp(1))) { modo = 1; in.mesa.linea(e); return true; }
                    if (in.hayAtras() && (x < U.dp(20) || x > getWidth() - U.dp(20)) && y > in.barra.alto()) modo = 2; return false;
                case MotionEvent.ACTION_MOVE: if (modo == 2) { float d = x0 < getWidth() / 2f ? x - x0 : x0 - x; if (Math.abs(y - y0) > slop * 1.5f && Math.abs(y - y0) > d) modo = 0; else if (d > slop) { modo = 3; return true; } } return false;
                case MotionEvent.ACTION_UP: if (modo != 2) return false; modo = 0; if (!largo(x, y)) return false; in.atras(); return true;          // en un celular lento el dedo puede llegar lejos y soltarse sin ningún aviso en el medio
                default: return false;
            }
        }
        private boolean largo(float x, float y) { float d = x0 < getWidth() / 2f ? x - x0 : x0 - x; return d > U.dp(75) && Math.abs(y - y0) < d; }
        @SuppressLint("ClickableViewAccessibility") @Override public boolean onTouchEvent(MotionEvent e) {
            if (modo == 1) { in.mesa.linea(e); return true; } if (modo != 3) return super.onTouchEvent(e); boolean iz = x0 < getWidth() / 2f; float d = iz ? e.getX() - x0 : x0 - e.getX(), antes = in.linea.tira, q = 1.15f * (1 - (float) Math.exp(-Math.max(0, d) / U.dp(58)));
            switch (e.getActionMasked()) { case MotionEvent.ACTION_MOVE: in.linea.flecha(iz ? -1 : 1, U.lim(y0, in.barra.alto() + U.dp(40), getHeight() - U.dp(80)), q); if (antes < .72f != q < .72f) performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK); break; case MotionEvent.ACTION_UP: boolean s = q >= .72f || in.linea.basta(); in.linea.suelta(); modo = 0; if (s) in.atras(); break; case MotionEvent.ACTION_CANCEL: in.linea.suelta(); modo = 0; break; } return true;
        }
    }
}
