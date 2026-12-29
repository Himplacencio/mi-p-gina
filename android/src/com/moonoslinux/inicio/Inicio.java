package com.moonoslinux.inicio;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.ActivityManager;
import android.app.role.RoleManager;
import android.content.*;
import android.content.pm.ResolveInfo;
import android.graphics.*;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.view.*;
import android.widget.FrameLayout;
import android.widget.Toast;
import java.util.ArrayList;

/** MoonOS como pantalla de inicio del celular. */
public final class Inicio extends Activity implements Casa {
    Apps apps; Fondo fondo; Escritorio esc; Cajon cajon; Dock dock; Fondos fondos; Centro centro; Fiesta fiesta; Ajustes ajustes, guia; Ligero ligero; Barra barra; Menu menu; Burbuja burbuja; boolean ofrece, ofrecePanel; float arriba, abajo; RectF muesca; boolean adelante; FrameLayout raiz; private Techo techo; private Manda manda; private boolean corta, suya, escribe, sinFoco; private int tinte = 1; private final Resorte cede = new Resorte(0, 260, 1f, x -> capas()); private final Runnable guarda = this::barra, regresa = () -> { if (!sinFoco && (manda == null || !manda.ajena)) cede.a(0); }, suelta = () -> { if (adelante && burbuja.abierta) { burbuja.cierra(); if (!suya) cede.a(0); } }; private final Resorte sube = new Resorte(0, 90, .86f, x -> capas());

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b); U.prepara(this); if (Build.VERSION.SDK_INT >= 30) getWindow().setDecorFitsSystemWindows(false);
        apps = new Apps(this, this::cambioApps); fondo = new Fondo(this); esc = new Escritorio(this); cajon = new Cajon(this); dock = new Dock(this); fondos = new Fondos(this); centro = new Centro(this); fiesta = new Fiesta(this); ajustes = Ajustes.deMoonOS(this); guia = Sistema.guia(this); ligero = new Ligero(this); barra = new Barra(this, this); menu = new Menu(this); burbuja = new Burbuja(this); techo = new Techo(this); cajon.busca.setOnFocusChangeListener((v, f) -> { if (manda != null) manda.causa(); techo.pon(f); });
        fondo.cambio = () -> { esc.tinta(); barra.tinta(); repinta(); }; raiz = new FrameLayout(this); raiz.setClipChildren(false); for (View v : new View[]{fondo, esc, cajon, cajon.busca}) raiz.addView(v, -1, v == cajon.busca ? U.r(46) : -1);
        raiz.addView(dock, new FrameLayout.LayoutParams(-1, U.r(200), Gravity.BOTTOM)); for (View v : new View[]{fondos, centro, fiesta}) raiz.addView(v, -1, -1); raiz.addView(barra, new FrameLayout.LayoutParams(-1, U.r(170), Gravity.TOP)); for (View v : new View[]{ajustes, guia, ligero, menu, burbuja}) if (v != null) raiz.addView(v, -1, -1);
        raiz.setOnApplyWindowInsetsListener(this::bordes); raiz.setFocusableInTouchMode(true); raiz.setDefaultFocusHighlightEnabled(false); for (int k = 0; k < raiz.getChildCount(); k++) raiz.getChildAt(k).setDefaultFocusHighlightEnabled(false);          // sin esto, Android deja un velo claro encima después de usar el teclado
        if (Build.VERSION.SDK_INT >= 29) raiz.setForceDarkAllowed(false);          // ya es oscura: que ningún celular le invierta los colores
        setContentView(raiz); esc.llega.a(1); capas(); solaUna(); if (Build.VERSION.SDK_INT >= 30) manda = new Manda(this, () -> adelante && hasWindowFocus() && !suya && !Sistema.activo() && !U.si("barra", false), this::prestada);
    }
    /** Si se abrió desde su ícono y después quedó como inicio, Android deja dos pantallas de MoonOS: se queda solo la de inicio. */
    private void solaUna() {
        if (!getIntent().hasCategory(Intent.CATEGORY_HOME)) return; int yo = getTaskId();
        for (ActivityManager.AppTask t : getSystemService(ActivityManager.class).getAppTasks()) try { ActivityManager.RecentTaskInfo i = t.getTaskInfo(); if (i != null && (Build.VERSION.SDK_INT >= 29 ? i.taskId : i.persistentId) != yo) t.finishAndRemoveTask(); } catch (RuntimeException e) { /* ya se había cerrado */ }
    }
    private void pasaAInicio() { if (getIntent().hasCategory(Intent.CATEGORY_HOME) || isFinishing()) return; startActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
    @SuppressLint("InternalInsetResource") private WindowInsets bordes(View v, WindowInsets i) {
        float a = Bordes.arriba(this, i), z; RectF antes = muesca;
        if (Build.VERSION.SDK_INT >= 30) { z = i.getInsetsIgnoringVisibility(WindowInsets.Type.navigationBars()).bottom; } else z = i.getStableInsetBottom();
        if (Build.VERSION.SDK_INT < 28 && z == 0) { android.util.DisplayMetrics t = new android.util.DisplayMetrics(), u = new android.util.DisplayMetrics(); getWindowManager().getDefaultDisplay().getRealMetrics(t); getWindowManager().getDefaultDisplay().getMetrics(u); z = Math.max(0, t.heightPixels - u.heightPixels); }          // Android 8 no siempre avisa del alto de sus botones
        muesca = Bordes.muesca(i, ancho()); corta = Build.VERSION.SDK_INT >= 30 && i.getInsetsIgnoringVisibility(WindowInsets.Type.displayCutout()).top > 0;
        if (Build.VERSION.SDK_INT >= 30 && !manda.probando && i.isVisible(WindowInsets.Type.statusBars()) != suya) deAndroid(!suya); if (Build.VERSION.SDK_INT >= 30 && i.isVisible(WindowInsets.Type.ime()) != escribe) { escribe = !escribe; manda.causa(); }
        if (a != arriba || z != abajo || !java.util.Objects.equals(muesca, antes)) { arriba = a; abajo = z; raiz.post(() -> { ((FrameLayout.LayoutParams) dock.getLayoutParams()).height = U.r(140) + (int) abajo; dock.requestLayout(); cajon.mide(); barra.invalidate(); esc.invalidate(); techo.sigue(); }); } return i;          // solo si algo cambió, y fuera de este aviso: pedir medidas aquí adentro puede perderse
    }
    /** ¿Este celular deja que el teclado pinte encima de nuestra barra? Solo pasa con muesca y con la barra de Android escondida. */
    boolean tapaTeclado() { return Build.VERSION.SDK_INT >= 30 && corta && !U.si("barra", false); }
    /** Lo que nunca llega hasta la barra de arriba: no se copia encima del teclado. */
    boolean sinTecho(View v) { return v == esc || v == cajon || v == cajon.busca; }
    /** MoonOS Móvil (android-movil) usa estas mismas piezas, pero no toca nada del celular. */
    static final boolean MOVIL = false; boolean abierta(Apps.App a) { return false; }
    float ancho() { return raiz != null && raiz.getWidth() > 0 ? raiz.getWidth() : getResources().getDisplayMetrics().widthPixels; }
    float alto() { return raiz != null && raiz.getHeight() > 0 ? raiz.getHeight() : getResources().getDisplayMetrics().heightPixels; }
    String version() { try { return getPackageManager().getPackageInfo(getPackageName(), 0).versionName; } catch (Exception e) { return ""; } }

    /** Cómo se ve lo de atrás según lo que esté abierto encima. */
    @Override public void capas() {
        if (burbuja == null) return; float k = cajon.a(), f = fondos.a(), c = centro.a(), y = fiesta.a(), m = menu.a(), j = Math.max(ligero.a(), guia == null ? ajustes.a() : Math.max(ajustes.a(), guia.a())), b = burbuja.a(), h = 1 - (1 - k) * (1 - f) * (1 - y);
        fondo.velo(Math.max(k, Math.max(f, y * .6f)), Math.min(.72f, .30f * k + .34f * f + .22f * c + .16f * m + .42f * j + .18f * b)); fondo.zoom(1.06f - .03f * k + .03f * b);
        esc.setAlpha(1 - U.lim(h * 2.8f)); float z = 1 - .06f * h - .04f * b; esc.setScaleX(z); esc.setScaleY(z); float d = 1 - .04f * b; cajon.setScaleX(d); cajon.setScaleY(d); cajon.setAlpha(1 - .30f * b);
        float g = Math.max(Math.max(f, y), 1 - Math.min(1, sube.x)); dock.setTranslationY(g * U.dp(130) - Math.max(0, sube.x - 1) * U.dp(60)); dock.setAlpha(1 - U.suave(.1f, .8f, g)); dock.setVisibility(g > .97f ? View.INVISIBLE : View.VISIBLE); barra.setAlpha(1 - U.lim(cede.x)); barra.invalidate(); int q = capasOscuras() ? -1 : barra.tinta; if (q != tinte) { tinte = q; colorAndroid(); }
    }
    @Override public boolean capasOscuras() { return cajon.a() > .5f || fondos.a() > .5f || fiesta.a() > .4f || ajustes.a() > .5f || ligero.a() > .5f || guia != null && guia.a() > .5f; }
    void repinta() { barra(); for (View v : new View[]{fondo, esc, dock, barra, cajon}) v.invalidate(); }
    @Override public void minuto() { esc.minuto(); long[] f = Barra.falta(); if (f != null && f[4] < 75 && adelante && !fiesta.abierta && U.si("cuenta", true)) fiesta.abre(); }
    private void cambioApps() { if (cajon == null) return; cajon.filtra(); dock.invalidate(); esc.invalidate(); if (sube.meta == 0) sube.a(1); centro.invalidate(); ligero.lee(); }

    // ---- abrir y volver
    void lanza(Apps.App a, RectF de, Dock d, int i) { if (burbuja.abierta) return; burbuja.sale(a, de, d, i); raiz.removeCallbacks(suelta); if (U.mov()) cede.a(1); if (apps.abre(this, a, raiz, de)) raiz.postDelayed(suelta, 6000); else { burbuja.cierra(); cede.a(0); aviso("No se pudo abrir " + a.nombre); } }
    private boolean cerrarTodo(boolean uno) { Capa[] l = {menu, guia, ligero, ajustes, fiesta, centro, fondos, cajon}; boolean s = false; if (barra.abierta) { barra.abre(false); s = true; if (uno) return true; } for (Capa c : l) if (c != null && c.abierta) { c.cierra(); s = true; if (uno) return true; } return s; }
    /** La que se está viendo, si es esta app la que está adelante. */
    static Inicio visible;
    /** Subieron el dedo desde la línea de los gestos de MoonOS. */
    void desdeLaLinea() { if (!cerrarTodo(false)) cajon.abre(); }
    /** Dibuja en otra ventana lo mismo que se ve aquí, desde esa altura hacia abajo. */
    void copia(Canvas c, int desde) {
        c.drawColor(0xFF0B0A14); for (int i = 0; i < raiz.getChildCount(); i++) { View v = raiz.getChildAt(i); float a = v.getAlpha(); if (v.getVisibility() != View.VISIBLE || a < .01f || v == cajon.busca) continue; int s = c.save(); c.translate(v.getLeft(), v.getTop() - desde); c.concat(v.getMatrix()); if (a < .99f) c.saveLayerAlpha(0, 0, v.getWidth(), v.getHeight(), (int) (255 * a)); v.draw(c); c.restoreToCount(s); }
    }
    @Override public void onBackPressed() { if (cajon.abierta && cajon.busca.length() > 0 && !menu.abierta) { cajon.busca.setText(""); return; } cerrarTodo(true); }
    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); Sistema.cierra(); if (Intent.ACTION_MAIN.equals(i.getAction())) cerrarTodo(false); revisaInicio(); }
    @Override public void onAttachedToWindow() { super.onAttachedToWindow(); if (manda != null) manda.empieza(); }
    /** Android muestra su barra por su cuenta, con un aviso o con su panel abierto (o ya la guardó): la nuestra se quita de una vez, y vuelve cuando la otra terminó de irse. */
    private void prestada(boolean s) { raiz.removeCallbacks(regresa); if (s) { barra.abre(false); cede.fija(1); } else raiz.postDelayed(regresa, 700); }
    @Override protected void onStart() { super.onStart(); fondo.vuelve(); barra.empieza(); esc.minuto(); }
    @Override protected void onStop() { techo.quita(); barra.termina(); super.onStop(); }
    /** Android avisa cuando le falta memoria: detrás de otra app, el fondo grande no hace falta. */
    @Override public void onTrimMemory(int n) { super.onTrimMemory(n); if (n >= TRIM_MEMORY_BACKGROUND && !adelante) fondo.suelta(); }
    @Override protected void onResume() {
        super.onResume(); adelante = true; if (manda != null) manda.olvida(); visible = this; toque = android.os.SystemClock.uptimeMillis(); Sistema.inicio(true); barra(); techo.tapa(2600); revisaInicio(); if (guia != null) guia.invalidate(); if (burbuja.abierta) { if (cajon.abierta) { cajon.abierta = false; cajon.ap.fija(0); } centro.cierra(); burbuja.cierra(); } if (!suya) raiz.postDelayed(regresa, Sistema.activo() ? 160 : 450);
        java.util.Calendar h = java.util.Calendar.getInstance(); if (Barra.falta() == null && h.get(java.util.Calendar.YEAR) == 2027 && h.get(java.util.Calendar.DAY_OF_YEAR) <= 3 && !U.si("feliz2027", false)) { U.pon("feliz2027", true); fiesta.fuegos(30); }
    }
    @Override protected void onPause() { adelante = sinFoco = false; if (visible == this) visible = null; techo.sigue(); Sistema.inicio(false); raiz.removeCallbacks(suelta); super.onPause(); }
    @Override protected void onDestroy() { techo.quita(); apps.cierra(); centro.termina(); fondo.cierra(); super.onDestroy(); }
    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (!f && manda != null && adelante && !Sistema.activo() && !U.si("barra", false)) { sinFoco = true; manda.olvida(); prestada(true); } else if (f && sinFoco) { sinFoco = false; manda.olvida(); if (!suya) prestada(false); } if (f) barra(); else if (adelante && desdeArriba()) Sistema.robado(); }

    // ---- lo que la barra necesita saber de su casa
    @Override public float arriba() { return arriba; }
    @Override public RectF muesca() { return muesca; }
    @Override public float claro(RectF r) { return fondo.claridad(r)[0]; }
    /** Al deslizar (−1): si está puesto el panel de MoonOS, se abre ese; al tocar la barra, el centro de control de siempre. */
    @Override public void centro(int pes) { if (pes >= 0) centro.cambia(pes); else if (!Sistema.abre()) centro.abre(); }
    @Override public void cierraCentro() { centro.cierra(); }
    @Override public void fiesta() { fiesta.abre(); }

    // ---- una sola barra arriba
    @SuppressWarnings("deprecation") private void barra() {
        boolean ver = U.si("barra", false); Window w = getWindow(); if (manda != null) manda.causa();
        if (Build.VERSION.SDK_INT >= 30) { WindowInsetsController k = w.getInsetsController(); if (k == null) return; k.setSystemBarsBehavior(Sistema.activo() ? 2 : 1); if (ver) k.show(WindowInsets.Type.statusBars()); else k.hide(WindowInsets.Type.statusBars()); }          // 1: al deslizar desde arriba, Android muestra su barra y nos avisa (en el modo «inmersivo» la pone encima sin decir nada). 2: con el panel propio encima, justo eso es lo que sirve
        else { if (ver) w.clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN); else w.addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN); deAndroid(ver); }          // sin esta marca, con el teclado abierto vuelve la barra de Android
        colorAndroid(); techo.sigue();
    }
    /** Mientras se ve la barra de Android, la de MoonOS le deja el lugar; al rato se guarda y vuelve la nuestra. */
    private long ultima; private int seguidas;          // si el celular insiste en mostrar su barra, no se pelea con él sin parar: gastaría batería
    private void deAndroid(boolean s) { suya = s; if (manda != null) manda.olvida(); if (s) { long ya = android.os.SystemClock.uptimeMillis(); seguidas = ya - ultima < 1500 ? seguidas + 1 : 0; ultima = ya; U.CUENTA[3]++; } raiz.removeCallbacks(guarda); raiz.removeCallbacks(regresa); boolean panel = Sistema.activo(); if (s) { barra.abre(false); if (!panel) { cede.fija(1); raiz.postDelayed(borde, 320); } if (!U.si("barra", false)) raiz.postDelayed(guarda, !panel ? 2600 : seguidas > 5 ? 5000 : 40); } else raiz.postDelayed(regresa, 700); }          // se quita de una vez, y vuelve cuando la otra ya se fue (Android la desvanece de a poco): nunca se ven juntas
    /** Los íconos de la barra de Android, claros u oscuros según lo que haya detrás. */
    @SuppressWarnings("deprecation") private void colorAndroid() {
        Window w = getWindow(); boolean osc = !capasOscuras() && barra.tinta != -1;
        if (Build.VERSION.SDK_INT >= 30) { WindowInsetsController k = w.getInsetsController(); if (k != null) k.setSystemBarsAppearance(osc ? WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS : 0, WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS); return; }
        w.getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | (osc ? View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR : 0) | (U.si("barra", false) ? 0 : View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY));
    }
    long toque; private float bajaX, bajaY = -1, bajaIni; private long bajaT; private boolean viejo; private final Runnable borde = this::desdeElBorde;
    /** Si Android se quedó con el gesto (deslizar desde el borde de arriba) y no abrió nada, se abre lo de MoonOS. */
    private void desdeElBorde() { if (bajaY < 0 || bajaY > arriba || android.os.SystemClock.uptimeMillis() - bajaT > 2000 || !adelante || !hasWindowFocus() || centro.abierta) return; bajaY = -1; if (bajaX > ancho() * .6f) centro(-1); else avisos(); }
    /** ¿El último toque empezó recién y en el borde de arriba, donde también manda Android? */
    private boolean desdeArriba() { return bajaT > 0 && bajaIni <= arriba * 1.25f && android.os.SystemClock.uptimeMillis() - bajaT < 2500; }
    /** Antes de Android 11 el celular no avisa cuando baja su barra: se reconoce el mismo gesto (deslizar desde el borde de arriba). */
    @Override public boolean dispatchTouchEvent(MotionEvent e) {
        toque = e.getEventTime();
        if (e.getActionMasked() == MotionEvent.ACTION_DOWN) { if (barra.musica) barra.invalidate(); bajaX = e.getX(); bajaY = bajaIni = e.getY(); bajaT = e.getEventTime(); if (bajaIni <= arriba * 1.25f) { U.dedo = bajaT; techo.tapa(900); } viejo = Build.VERSION.SDK_INT < 30 && bajaY <= arriba && !U.si("barra", false); }
        else if (viejo && e.getY() - bajaY > arriba) { viejo = false; deAndroid(true); }
        if (e.getActionMasked() == MotionEvent.ACTION_MOVE && bajaIni <= arriba * 1.25f && e.getY() - bajaIni > U.dp(2)) techo.tapa();
        if ((e.getActionMasked() == MotionEvent.ACTION_UP || e.getActionMasked() == MotionEvent.ACTION_CANCEL) && e.getY() - bajaY > U.dp(e.getActionMasked() == MotionEvent.ACTION_UP ? 26 : 6) && desdeArriba()) Sistema.robado();
        return super.dispatchTouchEvent(e);
    }
    /** Para la prueba: cuál de las dos barras se ve. */
    @Override public void dump(String pre, java.io.FileDescriptor fd, java.io.PrintWriter w, String[] a) { w.println(pre + "MoonOS barra=" + Math.round(barra.getAlpha() * 100) + " android=" + (suya ? 1 : 0) + " levantado=" + (burbuja.abierta ? 1 : 0) + " centro=" + (centro.abierta ? 1 : 0) + " techo=" + (techo.puesto() ? 1 : 0) + " ajena=" + (manda != null && manda.ajena ? 1 : 0) + ligero.estado() + ajustes.estado() + (guia == null ? "" : guia.estado())); }
    /** Baja el panel de notificaciones de Android. */
    @Override @SuppressLint("WrongConstant") public void avisos() { if (Sistema.abre()) return; try { Class.forName("android.app.StatusBarManager").getMethod("expandNotificationsPanel").invoke(getSystemService("statusbar")); } catch (Exception e) { aviso("Desliza desde el borde de arriba para ver tus notificaciones"); } }
    /** Lo que hace falta para entender una falla en un celular que no tenemos a mano. Solo va al portapapeles, y no lleva nada de la persona. */
    void diagnostico() {
        String s = "MoonOS " + version() + (Sistema.hay() ? " completa" : " normal") + "\n" + Build.MANUFACTURER + " " + Build.MODEL + ", Android " + Build.VERSION.RELEASE + " (" + Build.VERSION.SDK_INT + "), " + Build.DISPLAY + "\npantalla " + Math.round(ancho()) + "x" + Math.round(alto()) + ", arriba " + Math.round(arriba) + ", abajo " + Math.round(abajo) + ", muesca " + muesca + ", corta " + corta + "\ninicio " + esInicio() + ", barra de Android " + suya + "\n" + Sistema.resumen() + "\n" + U.gasto() + "\n" + U.notas();
        getSystemService(ClipboardManager.class).setPrimaryClip(ClipData.newPlainText("Diagnóstico de MoonOS", s)); aviso("Copiado: pégalo en el chat");
    }
    void aviso(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }

    // ---- ser la pantalla de inicio
    boolean esInicio() {
        if (Build.VERSION.SDK_INT >= 29) { RoleManager q = getSystemService(RoleManager.class); if (q != null && q.isRoleAvailable(RoleManager.ROLE_HOME)) return q.isRoleHeld(RoleManager.ROLE_HOME); }
        ResolveInfo r = getPackageManager().resolveActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME), 65536); return r != null && r.activityInfo.packageName.equals(getPackageName()); }
    /** Lo que falta para que MoonOS quede entero: ser la pantalla de inicio y, en la edición completa, el permiso del panel (sin él se sigue viendo todo lo de Android). */
    void revisaInicio() { boolean ya = esInicio(), o = !ya && !U.si("noofrecer", false), q = ya && Sistema.hay() && !Sistema.activo() && !U.si("nopanel", false); if (o != ofrece || q != ofrecePanel) { ofrece = o; ofrecePanel = q; esc.invalidate(); } }
    void pideInicio() {
        if (Build.VERSION.SDK_INT >= 29 && !esInicio()) { RoleManager r = getSystemService(RoleManager.class); if (r != null && r.isRoleAvailable(RoleManager.ROLE_HOME)) try { startActivityForResult(r.createRequestRoleIntent(RoleManager.ROLE_HOME), 2); return; } catch (Exception e) { /* se abre la página de ajustes */ } }
        if (!Apps.ir(this, Settings.ACTION_HOME_SETTINGS, Settings.ACTION_MANAGE_DEFAULT_APPS_SETTINGS)) aviso("Búscalo en Ajustes del celular → Apps → Apps predeterminadas");
    }
    void pideFoto() { try { startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*"), 1); } catch (ActivityNotFoundException e) { aviso("Este celular no tiene un selector de fotos"); } }
    @Override protected void onActivityResult(int q, int r, Intent d) { super.onActivityResult(q, r, d); if (q == 1 && r == RESULT_OK && d != null && d.getData() != null) { fondo.foto(d.getData(), () -> aviso("No se pudo leer esa foto")); fondos.cierra(); } if (q == 2) { revisaInicio(); if (esInicio()) pasaAInicio(); } }

    // ---- menús
    void menuEscritorio(float x, float y) {
        boolean g = U.si("gris", true); menu.muestra(x, y, null, new Menu.Cosa(R.drawable.ic_fondos, "Cambiar el fondo", -1, () -> fondos.abre()), new Menu.Cosa(R.drawable.ic_mando, "Centro de control", -1, () -> centro.abre()), new Menu.Cosa(R.drawable.ic_chispa, "Cuenta regresiva a 2027", -1, () -> fiesta.abre()), new Menu.Cosa(R.drawable.ic_gris, g ? "Dock a color" : "Dock en gris", -1, () -> { U.pon("gris", !g); ajustes.sincroniza(); repinta(); }), new Menu.Cosa(R.drawable.ic_ajustes, "Ajustes de MoonOS", -1, () -> ajustes.abre()));
    }
    void menuApp(Apps.App a, float x, float y) {
        ArrayList<Menu.Cosa> l = new ArrayList<>(); int i = apps.dock.indexOf(a);
        if (i >= 0) { if (i > 0) l.add(new Menu.Cosa(R.drawable.ic_atras, "Mover a la izquierda", -1, () -> mueve(a, -1))); if (i < apps.dock.size() - 1) l.add(new Menu.Cosa(R.drawable.ic_sigue, "Mover a la derecha", -1, () -> mueve(a, 1))); l.add(new Menu.Cosa(R.drawable.ic_ancla, "Quitar del dock", -1, () -> { apps.dock.remove(a); apps.guardaDock(); })); }
        else l.add(new Menu.Cosa(R.drawable.ic_ancla, "Poner en el dock", -1, () -> { if (apps.dock.size() >= 6) aviso("El dock está lleno: quita una app primero"); else { apps.dock.add(a); apps.guardaDock(); } }));
        l.add(new Menu.Cosa(R.drawable.ic_info, "Información", -1, () -> apps.info(a))); l.add(new Menu.Cosa(R.drawable.ic_quitar, "Desinstalar", 0xFFFF8A97, () -> apps.desinstala(a))); menu.muestra(x, y, a.nombre, l.toArray(new Menu.Cosa[0]));
    }
    private void mueve(Apps.App a, int d) { int i = apps.dock.indexOf(a); if (i < 0 || i + d < 0 || i + d >= apps.dock.size()) return; apps.dock.remove(i); apps.dock.add(i + d, a); apps.guardaDock(); }
}
