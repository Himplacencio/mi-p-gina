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
public final class Inicio extends Activity {
    Apps apps; Fondo fondo; Escritorio esc; Cajon cajon; Dock dock; Fondos fondos; Centro centro; Fiesta fiesta; Ajustes ajustes; Barra barra; Menu menu; Burbuja burbuja; boolean ofrece; float arriba, abajo; RectF muesca; private FrameLayout raiz; private boolean adelante; private final Resorte sube = new Resorte(0, 90, .86f, x -> capas());

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b); U.prepara(this); if (Build.VERSION.SDK_INT >= 30) getWindow().setDecorFitsSystemWindows(false);
        apps = new Apps(this, this::cambioApps); fondo = new Fondo(this); esc = new Escritorio(this); cajon = new Cajon(this); dock = new Dock(this); fondos = new Fondos(this); centro = new Centro(this); fiesta = new Fiesta(this); ajustes = new Ajustes(this); barra = new Barra(this); menu = new Menu(this); burbuja = new Burbuja(this);
        fondo.cambio = () -> { esc.tinta(); barra.tinta(); repinta(); }; raiz = new FrameLayout(this); raiz.setClipChildren(false); for (View v : new View[]{fondo, esc, cajon, cajon.busca}) raiz.addView(v, -1, v == cajon.busca ? U.r(46) : -1);
        raiz.addView(dock, new FrameLayout.LayoutParams(-1, U.r(200), Gravity.BOTTOM)); for (View v : new View[]{fondos, centro, fiesta}) raiz.addView(v, -1, -1); raiz.addView(barra, new FrameLayout.LayoutParams(-1, U.r(170), Gravity.TOP)); for (View v : new View[]{ajustes, menu, burbuja}) raiz.addView(v, -1, -1);
        raiz.setOnApplyWindowInsetsListener(this::bordes); raiz.setFocusableInTouchMode(true); for (View v : new View[]{raiz, cajon.busca}) v.setDefaultFocusHighlightEnabled(false);          // sin esto, Android deja un velo claro encima después de usar el teclado
        setContentView(raiz); esc.llega.a(1); capas(); solaUna();
    }
    /** Si se abrió desde su ícono y después quedó como inicio, Android deja dos pantallas de MoonOS: se queda solo la de inicio. */
    private void solaUna() {
        if (!getIntent().hasCategory(Intent.CATEGORY_HOME)) return; int yo = getTaskId();
        for (ActivityManager.AppTask t : getSystemService(ActivityManager.class).getAppTasks()) try { ActivityManager.RecentTaskInfo i = t.getTaskInfo(); if (i != null && (Build.VERSION.SDK_INT >= 29 ? i.taskId : i.persistentId) != yo) t.finishAndRemoveTask(); } catch (RuntimeException e) { /* ya se había cerrado */ }
    }
    private void pasaAInicio() { if (getIntent().hasCategory(Intent.CATEGORY_HOME) || isFinishing()) return; startActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
    @SuppressLint("InternalInsetResource") private WindowInsets bordes(View v, WindowInsets i) {
        int id = getResources().getIdentifier("status_bar_height", "dimen", "android"); float s = id > 0 ? getResources().getDimensionPixelSize(id) : U.dp(24), a = s, z; muesca = null;
        if (Build.VERSION.SDK_INT >= 30) { a = Math.max(s, i.getInsetsIgnoringVisibility(WindowInsets.Type.statusBars() | WindowInsets.Type.displayCutout()).top); z = i.getInsetsIgnoringVisibility(WindowInsets.Type.navigationBars()).bottom; } else z = i.getStableInsetBottom();
        if (Build.VERSION.SDK_INT < 28 && z == 0) { android.util.DisplayMetrics t = new android.util.DisplayMetrics(), u = new android.util.DisplayMetrics(); getWindowManager().getDefaultDisplay().getRealMetrics(t); getWindowManager().getDefaultDisplay().getMetrics(u); z = Math.max(0, t.heightPixels - u.heightPixels); }          // Android 8 no siempre avisa del alto de sus botones
        if (Build.VERSION.SDK_INT >= 28 && i.getDisplayCutout() != null) for (Rect r : i.getDisplayCutout().getBoundingRects()) if (r.top <= U.dp(4) && r.centerX() > ancho() * .3f && r.centerX() < ancho() * .7f && r.width() < ancho() * .5f) muesca = new RectF(r);
        arriba = a; abajo = z; ((FrameLayout.LayoutParams) dock.getLayoutParams()).height = U.r(140) + (int) abajo; dock.requestLayout(); cajon.mide(); barra.invalidate(); esc.invalidate(); return i;
    }
    float ancho() { return raiz != null && raiz.getWidth() > 0 ? raiz.getWidth() : getResources().getDisplayMetrics().widthPixels; }
    float alto() { return raiz != null && raiz.getHeight() > 0 ? raiz.getHeight() : getResources().getDisplayMetrics().heightPixels; }
    String version() { try { return getPackageManager().getPackageInfo(getPackageName(), 0).versionName; } catch (Exception e) { return ""; } }

    /** Cómo se ve lo de atrás según lo que esté abierto encima. */
    void capas() {
        if (burbuja == null) return; float k = cajon.a(), f = fondos.a(), c = centro.a(), y = fiesta.a(), m = menu.a(), j = ajustes.a(), b = burbuja.a(), h = 1 - (1 - k) * (1 - f) * (1 - y);
        fondo.velo(Math.max(k, Math.max(f, y * .6f)), Math.min(.72f, .30f * k + .34f * f + .22f * c + .16f * m + .42f * j + .5f * b)); fondo.zoom(1.06f - .03f * k + .05f * b);
        esc.setAlpha(1 - U.lim(h * 2.8f)); float z = 1 - .06f * h - .07f * b; esc.setScaleX(z); esc.setScaleY(z); float d = 1 - .10f * b; cajon.setScaleX(d); cajon.setScaleY(d); cajon.setAlpha(1 - U.suave(.05f, .6f, b));
        float g = Math.max(Math.max(f, y), 1 - Math.min(1, sube.x)); dock.setTranslationY(g * U.dp(130) + b * U.dp(20) - Math.max(0, sube.x - 1) * U.dp(60)); dock.setAlpha(1 - U.suave(.1f, .8f, g)); dock.setVisibility(g > .97f ? View.INVISIBLE : View.VISIBLE); barra.setAlpha(1 - U.suave(.35f, .9f, b)); barra.invalidate();
    }
    boolean capasOscuras() { return cajon.a() > .5f || fondos.a() > .5f || fiesta.a() > .4f || ajustes.a() > .5f; }
    void repinta() { barra(); for (View v : new View[]{fondo, esc, dock, barra, cajon}) v.invalidate(); }
    void minuto() { esc.minuto(); long[] f = Barra.falta(); if (f != null && f[4] < 75 && adelante && !fiesta.abierta && U.si("cuenta", true)) fiesta.abre(); }
    private void cambioApps() { if (cajon == null) return; cajon.filtra(); dock.invalidate(); esc.invalidate(); if (sube.meta == 0) sube.a(1); centro.invalidate(); }

    // ---- abrir y volver
    void lanza(Apps.App a, RectF de, Dock d, int i) { if (burbuja.abierta) return; burbuja.sale(a, de, d, i); raiz.postDelayed(() -> { if (!apps.abre(this, a)) { burbuja.cierra(); aviso("No se pudo abrir " + a.nombre); } }, U.mov() ? 60 : 0); }
    private boolean cerrarTodo(boolean uno) { Capa[] l = {menu, ajustes, fiesta, centro, fondos, cajon}; boolean s = false; if (barra.abierta) { barra.abre(false); s = true; if (uno) return true; } for (Capa c : l) if (c.abierta) { c.cierra(); s = true; if (uno) return true; } return s; }
    @Override public void onBackPressed() { if (cajon.abierta && cajon.busca.length() > 0 && !menu.abierta) { cajon.busca.setText(""); return; } cerrarTodo(true); }
    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); if (Intent.ACTION_MAIN.equals(i.getAction())) cerrarTodo(false); revisaInicio(); }
    @Override protected void onStart() { super.onStart(); barra.empieza(); esc.minuto(); }
    @Override protected void onStop() { barra.termina(); super.onStop(); }
    @Override protected void onResume() {
        super.onResume(); adelante = true; barra(); revisaInicio(); if (burbuja.abierta) { if (cajon.abierta) { cajon.abierta = false; cajon.ap.fija(0); } centro.cierra(); burbuja.cierra(); }
        java.util.Calendar h = java.util.Calendar.getInstance(); if (Barra.falta() == null && h.get(java.util.Calendar.YEAR) == 2027 && h.get(java.util.Calendar.DAY_OF_YEAR) <= 3 && !U.si("feliz2027", false)) { U.pon("feliz2027", true); fiesta.fuegos(30); }
    }
    @Override protected void onPause() { adelante = false; super.onPause(); }
    @Override protected void onDestroy() { apps.cierra(); super.onDestroy(); }
    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) barra(); }

    @SuppressWarnings("deprecation") private void barra() {
        boolean ver = U.si("barra", false); Window w = getWindow(); int f = View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION; if (!ver) f |= View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY; w.getDecorView().setSystemUiVisibility(f);
        if (Build.VERSION.SDK_INT < 30) { if (ver) w.clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN); else w.addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN); }          // si no, con el teclado abierto vuelve la barra de Android
        if (Build.VERSION.SDK_INT >= 30 && w.getInsetsController() != null) { WindowInsetsController k = w.getInsetsController(); k.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); if (ver) k.show(WindowInsets.Type.statusBars()); else k.hide(WindowInsets.Type.statusBars()); }
        barra.setTranslationY(ver ? arriba : 0);
    }
    /** Baja el panel de notificaciones de Android. */
    @SuppressLint("WrongConstant") void avisos() { try { Class.forName("android.app.StatusBarManager").getMethod("expandNotificationsPanel").invoke(getSystemService("statusbar")); } catch (Exception e) { aviso("Desliza desde el borde de arriba para ver tus notificaciones"); } }
    void aviso(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }

    // ---- ser la pantalla de inicio
    boolean esInicio() {
        if (Build.VERSION.SDK_INT >= 29) { RoleManager q = getSystemService(RoleManager.class); if (q != null && q.isRoleAvailable(RoleManager.ROLE_HOME)) return q.isRoleHeld(RoleManager.ROLE_HOME); }
        ResolveInfo r = getPackageManager().resolveActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME), 65536); return r != null && r.activityInfo.packageName.equals(getPackageName()); }
    void revisaInicio() { boolean o = !esInicio() && !U.si("noofrecer", false); if (o != ofrece) { ofrece = o; esc.invalidate(); } }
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
