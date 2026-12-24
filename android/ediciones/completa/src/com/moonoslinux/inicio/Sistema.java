package com.moonoslinux.inicio;

import android.accessibilityservice.AccessibilityService;
import android.app.KeyguardManager;
import android.content.*;
import android.content.res.Resources;
import android.graphics.RectF;
import android.net.Uri;
import android.os.Build;
import android.os.PowerManager;
import android.provider.Settings;
import android.view.accessibility.AccessibilityEvent;

/** El panel y la barra de MoonOS encima de todas las apps. Es un servicio de accesibilidad porque es la única forma que da Android; no puede leer la pantalla (ver res/xml/sistema.xml). */
public final class Sistema extends AccessibilityService implements Casa {
    static Sistema yo; static boolean enInicio;
    Panel panel; private Tira tira; private String sombra = "", rapidos = ""; private KeyguardManager bloqueo; private PowerManager energia;
    private final BroadcastReceiver pantalla = new BroadcastReceiver() { @Override public void onReceive(Context c, Intent i) { if (Intent.ACTION_SCREEN_OFF.equals(i.getAction())) panel.saca(); acomoda(); } };

    // ---- lo que usa el resto de la app
    static boolean hay() { return true; }
    static boolean activo() { return yo != null; }
    /** Abre el panel; falso si todavía no le dieron el permiso. */
    static boolean abre() { if (yo == null || yo.bloqueado()) return false; yo.panel.abre(); return true; }
    static void inicio(boolean s) { if (yo != null && s && !enInicio) yo.panel.otraVentana(); enInicio = s; if (yo != null) { yo.acomoda(); yo.tira.inicio(); } }
    /** ¿Lo que hay debajo esconde la barra de Android? */
    static boolean sinBarra() { return enInicio || yo != null && yo.tira.llena(); }
    static void cierra() { if (yo != null) yo.panel.cierra(); }
    static Ajustes guia(Inicio in) {
        Ajustes a = new Ajustes(in, "Panel de MoonOS", "Reemplaza el panel y la barra de Android en todo el celular"); Uri yoMismo = Uri.fromParts("package", in.getPackageName(), null);
        Ajustes.Fila t = a.pal(R.drawable.ic_celular, "Barra en todas las apps", "La de MoonOS tapa la de Android", "tira", true); t.luego = () -> { if (yo != null) yo.acomoda(); };
        return a.con(a.paso(R.drawable.ic_luna, "Panel y barra", "Accesibilidad → MoonOS. No lee tu pantalla", Sistema::activo, () -> Apps.ir(in, Settings.ACTION_ACCESSIBILITY_SETTINGS)),
            a.paso(R.drawable.ic_campana, "Tus avisos", "Para mostrarlos en nuestro panel", () -> Avisos.yo != null, () -> Apps.ir(in, "android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS")),
            a.paso(R.drawable.ic_sol, "Brillo y giro", "Para cambiarlos desde el panel", () -> Settings.System.canWrite(in), () -> in.startActivity(new Intent(Settings.ACTION_MANAGE_WRITE_SETTINGS, yoMismo))), t,
            a.acc(R.drawable.ic_info, "¿Dice «Ajuste restringido»?", "Toca aquí → ⋮ → Permitir ajustes restringidos", () -> in.startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, yoMismo))));
    }

    @Override protected void onServiceConnected() {
        U.prepara(this); yo = this; bloqueo = (KeyguardManager) getSystemService(KEYGUARD_SERVICE); energia = (PowerManager) getSystemService(POWER_SERVICE); panel = new Panel(this); tira = new Tira(this);
        IntentFilter f = new IntentFilter(Intent.ACTION_SCREEN_OFF); f.addAction(Intent.ACTION_SCREEN_ON); f.addAction(Intent.ACTION_USER_PRESENT); registerReceiver(pantalla, f);
        try { Resources r = getPackageManager().getResourcesForApplication("com.android.systemui"); sombra = texto(r, "accessibility_desc_notification_shade"); rapidos = texto(r, "accessibility_desc_quick_settings"); } catch (Exception e) { /* sin eso, no se reconoce el panel de Android y se deja */ }
        acomoda();
    }
    private static String texto(Resources r, String n) { int id = r.getIdentifier(n, "string", "com.android.systemui"); return id == 0 ? "" : r.getString(id); }
    @Override public boolean onUnbind(Intent i) { suelta(); return super.onUnbind(i); }
    @Override public void onDestroy() { suelta(); super.onDestroy(); }
    private void suelta() { if (yo != this) return; yo = null; try { unregisterReceiver(pantalla); } catch (IllegalArgumentException e) { /* ya estaba suelto */ } tira.pon(false); panel.saca(); panel.termina(); }
    @Override public void onInterrupt() { }

    boolean bloqueado() { return bloqueo.isKeyguardLocked(); }
    /** Con la pantalla apagada o bloqueada no va nada nuestro encima. */
    private void acomoda() { tira.pon(energia.isInteractive() && !bloqueado()); tira.mide(); }
    @SuppressWarnings("deprecation") @Override public void onAccessibilityEvent(AccessibilityEvent e) {
        if (yo != this || e.getEventType() != AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) return; acomoda(); tira.mira(); String p = String.valueOf(e.getPackageName()), t = String.valueOf(e.getText());
        if (p.equals("com.android.systemui")) {          // se abrió el panel de Android por otro camino: se guarda y sale el nuestro
            if (!bloqueado() && (!sombra.isEmpty() && t.contains(sombra) || !rapidos.isEmpty() && t.contains(rapidos))) { if (Build.VERSION.SDK_INT >= 31) performGlobalAction(GLOBAL_ACTION_DISMISS_NOTIFICATION_SHADE); else sendBroadcast(new Intent(Intent.ACTION_CLOSE_SYSTEM_DIALOGS)); panel.abre(); }
        } else if (!p.equals(getPackageName()) && !String.valueOf(e.getClassName()).startsWith("android.inputmethodservice")) panel.otraVentana();
    }
    void va(String... accion) { panel.cierra(); Apps.ir(this, accion); }

    /** Para la prueba: cómo está todo y dónde está cada cosa. */
    @Override protected void dump(java.io.FileDescriptor fd, java.io.PrintWriter w, String[] a) { w.println("MoonOS " + panel.estado() + " " + tira.estado() + " avisos=" + (Avisos.yo == null ? -1 : Avisos.lista.size())); }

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
