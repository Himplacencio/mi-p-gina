package com.moonoslinux.inicio;

import android.accessibilityservice.AccessibilityService;
import android.app.KeyguardManager;
import android.content.*;
import android.content.res.Resources;
import android.graphics.RectF;
import android.net.Uri;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.provider.Settings;
import android.view.WindowManager;
import android.view.accessibility.AccessibilityEvent;

/** El panel y la barra de MoonOS encima de todas las apps. Es un servicio de accesibilidad porque es la única forma que da Android; no puede leer la pantalla (ver res/xml/sistema.xml). */
public final class Sistema extends AccessibilityService implements Casa {
    static Sistema yo; static boolean enInicio;
    Panel panel; Asoma cartel; private Gestos gestos; private Tira tira; private String sombra = "", rapidos = ""; private KeyguardManager bloqueo; private PowerManager energia;
    private final BroadcastReceiver pantalla = new BroadcastReceiver() { @Override public void onReceive(Context c, Intent i) { if (Intent.ACTION_SCREEN_OFF.equals(i.getAction())) { panel.saca(); cartel.saca(); Bloqueo.pon(Sistema.this); } if (Intent.ACTION_SCREEN_ON.equals(i.getAction())) Bloqueo.enciende(Sistema.this); if (Intent.ACTION_USER_PRESENT.equals(i.getAction())) Bloqueo.abierto(); if (Intent.ACTION_CLOSE_SYSTEM_DIALOGS.equals(i.getAction())) { if (i.hasExtra("reason")) panel.cierra(); return; } acomoda(); } };          // con «reason»: tocaron inicio o recientes

    // ---- lo que usa el resto de la app
    static boolean hay() { return true; }
    static final boolean TIENDA = false;
    static boolean activo() { return yo != null; }
    /** Abre el panel; falso si todavía no le dieron el permiso. */
    static boolean abre() { if (yo == null || yo.bloqueado()) return false; yo.panel.abre(); return true; }
    static void inicio(boolean s) { if (yo != null && s && !enInicio) yo.panel.otraVentana("se volvió al inicio"); enInicio = s; if (yo != null) { yo.tira.inicio(); yo.acomoda(); } }
    /** ¿Lo que hay debajo esconde la barra de Android? */
    static boolean sinBarra() { return enInicio || yo != null && yo.tira.llena(); }
    static void cierra() { if (yo != null) yo.panel.cierra(); }
    /**
     * Llegó un aviso de los que se asoman arriba. En los celulares con Android casi puro queda a la vista también la barra de Android, y sus íconos se
     * mezclarían con los nuestros. En Android 8 y en otras marcas el aviso puede ir encima de la barra: taparla escondería un pedazo del aviso.
     */
    private static final boolean ASOMA = Build.VERSION.SDK_INT >= 28 && java.util.Arrays.asList("google", "unknown", "motorola", "nokia", "hmd global", "sony", "nothing", "fairphone").contains(Build.MANUFACTURER.toLowerCase(java.util.Locale.ROOT));
    static void seAsoma(long ms) { if (ASOMA && yo != null && enInicio && Techo.actual != null) Techo.actual.tapa(ms); }
    static void seFue() { if (ASOMA && Techo.actual != null) Techo.actual.suelta(1500); }
    /** Para la tira que tapa la barra de Android en el inicio (ver Techo). */
    static WindowManager ventanas() { return yo == null || yo.bloqueado() ? null : (WindowManager) yo.getSystemService(WINDOW_SERVICE); }
    static WindowManager.LayoutParams techo(int alto) { WindowManager.LayoutParams l = Tira.ventana(alto, WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE); l.setTitle("MoonOS: techo"); return l; }
    /** En el inicio, el dedo bajó desde el borde de arriba: algunos celulares abren también lo suyo, y no siempre avisan. Se guarda lo de ellos y queda lo nuestro. */
    static void robado() { if (yo != null && !yo.recienAbierto()) yo.enVezDelDeAndroid(!yo.panel.recienCerrado(), 2); }
    static String resumen() { return yo == null ? "panel: falta activarlo en Accesibilidad" : "panel puesto, " + yo.panel.estado() + " " + yo.tira.estado() + "\navisos arriba:" + yo.cartel.estado() + ", silencio " + Avisos.callado() + "\nnavegación " + Settings.Secure.getInt(yo.getContentResolver(), "navigation_mode", -1) + yo.gestos.estado() + "\navisos " + (Avisos.yo != null) + " (" + Avisos.lista.size() + ")" + ", ajustes " + Settings.System.canWrite(yo) + "\nbusca «" + yo.sombra + "» o «" + yo.rapidos + "»"; }
    static Ajustes guia(Inicio in) {
        Ajustes a = new Ajustes(in, "Panel de MoonOS", "En todo el celular. No puede leer tu pantalla"); Uri yoMismo = Uri.fromParts("package", in.getPackageName(), null); java.util.function.BooleanSupplier no = () -> yo == null; a.falta = no; a.pide = "Apagado: toca «Activar» en «Panel y barra»";
        Ajustes.Fila t = a.pal(R.drawable.ic_celular, "Barra en todas las apps", "La de MoonOS tapa la de Android", "tira", true); t.luego = () -> { if (yo != null) yo.acomoda(); };
        return a.con(a.paso(R.drawable.ic_luna, "Panel y barra", "Elige MoonOS en la lista", Sistema::activo, () -> Apps.ir(in, Settings.ACTION_ACCESSIBILITY_SETTINGS)),
            a.paso(R.drawable.ic_campana, "Tus avisos", "Para mostrarlos en nuestro panel", () -> Avisos.yo != null, () -> Apps.ir(in, "android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS")),
            a.paso(R.drawable.ic_sol, "Brillo y giro", "Para cambiarlos desde el panel", () -> Settings.System.canWrite(in), () -> in.startActivity(new Intent(Settings.ACTION_MANAGE_WRITE_SETTINGS, yoMismo))), Ajustes.tras(t, no), Ajustes.tras(a.pal(R.drawable.ic_campana, "Avisos arriba", "Si Android no los asoma, los asoma MoonOS", "asoma", true), no),
            Ajustes.tras(a.pal(R.drawable.ic_candado, "Pantalla de bloqueo", "Reloj, música y avisos antes de tu clave", "bloqueo", true), no), Ajustes.tras(a.pal(R.drawable.ic_charla, "Leer avisos bloqueado", "Muestra lo que dicen sin poner la clave", "bloqueodice", false), no),
            a.acc(R.drawable.ic_fondos, "Tu fondo donde va la clave", "En la pantalla del PIN, que es de Android", () -> in.fondo.bloqueo(() -> in.aviso("Listo: también está en la pantalla de tu clave"), () -> in.aviso("Este celular no dejó cambiar ese fondo"))),
            a.acc(R.drawable.ic_luna, "¿No aparece el bloqueo?", "Permisos → Pantalla de bloqueo", () -> in.startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, yoMismo))),
            a.acc(R.drawable.ic_info, "¿Dice «Ajuste restringido»?", "Toca aquí → ⋮ → Permitir ajustes restringidos", () -> in.startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, yoMismo))));
    }

    @Override protected void onServiceConnected() {
        U.prepara(this); yo = this; bloqueo = (KeyguardManager) getSystemService(KEYGUARD_SERVICE); energia = (PowerManager) getSystemService(POWER_SERVICE); panel = new Panel(this); gestos = new Gestos(this); tira = new Tira(this); cartel = new Asoma(this);
        IntentFilter f = new IntentFilter(Intent.ACTION_SCREEN_OFF); f.addAction(Intent.ACTION_SCREEN_ON); f.addAction(Intent.ACTION_USER_PRESENT); f.addAction(Intent.ACTION_CLOSE_SYSTEM_DIALOGS); registerReceiver(pantalla, f);
        try { Resources r = getPackageManager().getResourcesForApplication("com.android.systemui"); sombra = texto(r, "accessibility_desc_notification_shade"); rapidos = texto(r, "accessibility_desc_quick_settings"); } catch (Exception e) { /* sin eso, no se reconoce el panel de Android y se deja */ }
        acomoda();
    }
    /** Cómo le dicen a su panel los celulares que le cambiaron el nombre. */
    private static final java.util.regex.Pattern PANEL = java.util.regex.Pattern.compile("\\[?\\s*(panel de notificaciones|notificaciones|panel de control|centro de control|(panel de )?(ajustes|configuración) rápid[oa]s?|notification (shade|panel|center)|control (center|panel)|quick settings)\\s*\\.?\\s*\\]?", java.util.regex.Pattern.CASE_INSENSITIVE | java.util.regex.Pattern.UNICODE_CASE);
    private static String texto(Resources r, String n) { int id = r.getIdentifier(n, "string", "com.android.systemui"); return id == 0 ? "" : r.getString(id); }
    @Override public boolean onUnbind(Intent i) { suelta(); return super.onUnbind(i); }
    @Override public void onDestroy() { suelta(); super.onDestroy(); }
    private void suelta() { if (yo != this) return; yo = null; if (Techo.actual != null) Techo.actual.quita(); try { unregisterReceiver(pantalla); } catch (IllegalArgumentException e) { /* ya estaba suelto */ } tira.pon(false); gestos.quita(); panel.saca(); panel.termina(); cartel.saca(); }
    @Override public void onInterrupt() { }

    boolean ahorra() { return energia.isPowerSaveMode(); }
    boolean bloqueado() { return bloqueo.isKeyguardLocked(); }
    /** Al abrirse, el bloqueo de Android avisa igual que si hubieran bajado su panel: por un momento no se le hace caso. */
    private boolean recienAbierto() { return Bloqueo.yo != null || SystemClock.uptimeMillis() - abierto < 1500; }
    private boolean cerrado; private long abierto;
    /** Con la pantalla apagada o bloqueada no va ni la barra ni el panel: solo la pantalla de bloqueo, que Android deja ir encima de la suya sin saltarse la clave. */
    private void acomoda() { boolean b = bloqueado(); if (cerrado && !b) abierto = SystemClock.uptimeMillis(); cerrado = b; if (b) cartel.saca(); tira.pon(energia.isInteractive() && !b); tira.mide(); gestos.mide(); }
    /** Con la pantalla apagada o bloqueada no hay nada nuestro encima. */
    boolean dormido() { return !energia.isInteractive() || bloqueado(); }
    /** La tira se dio cuenta de que una app entró o salió de pantalla completa. */
    void cambioPantalla() { if (gestos != null) gestos.mide(); }
    /** El interruptor de los gestos, en los ajustes de MoonOS. */
    static Ajustes.Fila gestos(Inicio in, Ajustes a) {
        Ajustes.Fila f = Ajustes.tras(a.pal(R.drawable.ic_gesto, "Gestos de MoonOS", "En vez de los tres botones", "gestos", false), () -> yo == null);
        f.luego = () -> { if (yo != null) yo.gestos.mide(); if (U.si("gestos", false)) in.aviso(Gestos.yaTiene(in) ? "Tu celular ya tiene sus gestos: si chocan, apaga estos" : "Lados: volver. Línea de abajo: inicio, y si dejas el dedo quieto, recientes"); }; return f;
    }
    @SuppressWarnings("deprecation") @Override public void onAccessibilityEvent(AccessibilityEvent e) {
        if (yo != this || e.getEventType() != AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) return; acomoda(); tira.despierta(); String p = String.valueOf(e.getPackageName()), t = String.valueOf(e.getText());
        if (p.equals("com.android.systemui")) {          // se abrió el panel de Android por otro camino: se guarda y sale el nuestro
            boolean es = !sombra.isEmpty() && t.contains(sombra) || !rapidos.isEmpty() && t.contains(rapidos) || PANEL.matcher(t).matches(); U.nota("ventana de Android: " + e.getClassName() + ", " + t.length() + " letras, " + (es ? "es su panel" : "otra cosa") + ", " + e.getContentChangeTypes()); boolean seVa = (e.getContentChangeTypes() & 0x20) != 0; if (es || cartel.espera(t)) { if (seVa) guardado = SystemClock.uptimeMillis(); else asomado = SystemClock.uptimeMillis(); }          // 0x20: esa ventana se está yendo
            if (!es || seVa) return; mano.removeCallbacks(suPanel); mano.postDelayed(suPanel, tocaron() ? 100 : 250);
        } else if (!p.equals(getPackageName()) && !String.valueOf(e.getClassName()).startsWith("android.inputmethodservice")) {          // ni la app que ya estaba debajo ni el cartel «pantalla completa» de Android cierran el panel
            if (p.equals("android") && String.valueOf(e.getClassName()).startsWith("android.widget.")) return; if (enInicio || !p.equals(debajo)) panel.otraVentana(p.equals("android") ? "cartel de Android, " + e.getClassName() : enInicio ? "se abrió algo desde el inicio" : "se abrió otra app"); debajo = p;
        }
    }
    private String debajo = "";
    // ---- lo que el cartel necesita saber (ver Asoma)
    private long asomado = -99999, guardado = -99999;
    String debajo() { return debajo; }
    float bajoLaBarra() { return tira.abajo(); }
    boolean llena() { return !enInicio && tira.llena(); }
    /** Con el celular bloqueado, la pantalla apagada o el panel abierto no se asoma nada: ya se ve en otra parte. */
    boolean noAsoma() { return bloqueado() || !energia.isInteractive() || panel.abierto; }
    /** ¿Android tiene ahora un aviso asomado? */
    boolean asomando() { return asomado > guardado && SystemClock.uptimeMillis() - asomado < 8000; }
    /** ¿Asomó el que llegó en ese momento? */
    boolean loAsomo(long cuando) { return asomado > guardado && (asomado > cuando - 500 || asomando()); }
    /** Hace un momento tocaron el borde de arriba: el panel de Android se abrió porque la persona lo quiso. */
    private static boolean tocaron() { return SystemClock.uptimeMillis() - U.dedo < 3000; }
    /**
     * Cuando un aviso se asoma arriba, Android dice lo mismo que al abrir su panel, porque los dos van en la misma ventana. Si acaba de llegar un aviso (o no
     * se sabe, por no tener ese permiso), es solo eso: ni se abre el nuestro ni se esconde el aviso. Aunque hayan tocado el borde hace poco: el dedo que
     * baja desde ahí ya lo ve la tira. Antes no se miraba, y el aviso que llegaba justo después de tocar arriba desaparecía.
     */
    private final Runnable suPanel = () -> {
        if (yo != this || bloqueado() || recienAbierto()) return; long hace = SystemClock.uptimeMillis() - Avisos.llego; if (tocaron() ? hace < 2500 : Avisos.yo == null || hace < 4000) { U.nota("es solo un aviso que se asoma"); return; }
        enVezDelDeAndroid(!panel.recienCerrado(), 0);
    };
    /**
     * Guarda el panel de Android y saca el nuestro. Mientras el dedo mueve el de Android, el sistema no hace caso, y no hay cómo saber cuándo lo
     * suelta: por eso se insiste un rato. Si el panel ya está guardado, no pasa nada. A veces Android 14 olvida ofrecer la orden de guardarlo (responde
     * que no aunque esté abierto): entonces se le pide por el otro camino, el de antes.
     */
    void enVezDelDeAndroid(boolean abre, int desde) { if (bloqueado()) return; veces = desde; serie = SystemClock.uptimeMillis(); mano.removeCallbacks(quita); quita.run(); if (abre) panel.abre(); }
    private final Handler mano = new Handler(Looper.getMainLooper()); private int veces; private long serie;
    @SuppressWarnings("deprecation") private final Runnable quita = new Runnable() { public void run() {
        if (bloqueado()) return; if (Avisos.llego > serie && !panel.abierto) { U.nota("llegó un aviso: se deja de guardar lo de Android"); return; } if (asomando()) guardado = SystemClock.uptimeMillis(); boolean b = true; if (Build.VERSION.SDK_INT >= 31) b = performGlobalAction(GLOBAL_ACTION_DISMISS_NOTIFICATION_SHADE); if (Build.VERSION.SDK_INT >= 31 ? !b : veces < 4) sendBroadcast(new Intent(Intent.ACTION_CLOSE_SYSTEM_DIALOGS)); U.nota("guarda el de Android, vez " + veces + ": " + b); if (++veces < 6) mano.postDelayed(this, 200 + 150 * veces);
    } };
    void va(String... accion) { panel.cierra(); Apps.ir(this, accion); }

    /** Para la prueba: cómo está todo y dónde está cada cosa. */
    @Override protected void dump(java.io.FileDescriptor fd, java.io.PrintWriter w, String[] a) { w.println("MoonOS " + panel.estado() + " " + tira.estado() + cartel.estado() + gestos.estado() + " leidos=" + U.CUENTA[2] + " avisos=" + (Avisos.yo == null ? -1 : Avisos.lista.size()) + Bloqueo.estado()); }

    // ---- la casa de la barra cuando va en la tira
    @Override public float arriba() { return tira.arriba; }
    @Override public RectF muesca() { return tira.muesca; }
    @Override public boolean capasOscuras() { return true; }
    @Override public float claro(RectF r) { return 0; }
    @Override public void capas() { if (tira != null) tira.mide(); }
    @Override public void minuto() { }
    @Override public void centro(int pes) { panel.abre(); }
    @Override public void cierraCentro() { }
    @Override public void fiesta() { }
    @Override public void avisos() { panel.abre(); }
}
