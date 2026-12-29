package com.moonoslinux.inicio;

import android.content.Context;
import android.graphics.*;
import android.os.Build;
import android.os.SystemClock;
import android.view.*;
import android.widget.FrameLayout;

/**
 * La barra de MoonOS encima de las demás apps, sobre negro para tapar la de Android. Deslizar hacia abajo desde ella trae el panel.
 * En la pantalla de inicio (que ya tiene su barra) y en pantalla completa queda solo un borde delgado que atrapa ese gesto.
 */
final class Tira extends FrameLayout {
    private final Sistema s; private final WindowManager wm; private final Barra barra; private final Paint negro = U.pinta(0xFF000000); private WindowManager.LayoutParams lp; private boolean puesta, anda, llena, cruda, duda, asoma, queda; private final Runnable guarda = () -> { asoma = false; mide(); }; private long llego; private int modo; private float pinto; float arriba; RectF muesca; private float x0, y0; private boolean tirando; private VelocityTracker vel; private final int slop;
    @SuppressWarnings("deprecation") Tira(Sistema s) {
        super(s); this.s = s; wm = (WindowManager) s.getSystemService(Context.WINDOW_SERVICE); slop = ViewConfiguration.get(s).getScaledTouchSlop(); setWillNotDraw(false); setClipChildren(false); arriba = U.dp(32); barra = new Barra(s, s); addView(barra, new LayoutParams(-1, U.r(170), Gravity.TOP));
        if (Build.VERSION.SDK_INT < 30) { setOnApplyWindowInsetsListener((v, i) -> { arriba = Bordes.arriba(s, i); muesca = Bordes.muesca(i, ancho()); post(this::mide); return i; }); setOnSystemUiVisibilityChangeListener(q -> { cruda = (q & SYSTEM_UI_FLAG_FULLSCREEN) != 0; mira(); }); }
    }
    private float ancho() { return getWidth() > 0 ? getWidth() : getResources().getDisplayMetrics().widthPixels; }
    /** Las ventanas de MoonOS que van encima de todo. */
    @SuppressWarnings("deprecation") static WindowManager.LayoutParams ventana(int alto, int marcas) {
        WindowManager.LayoutParams l = new WindowManager.LayoutParams(-1, alto, WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY, marcas | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN | WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS | WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED, PixelFormat.TRANSLUCENT); l.gravity = Gravity.TOP;
        if (Build.VERSION.SDK_INT >= 28) l.layoutInDisplayCutoutMode = Build.VERSION.SDK_INT >= 30 ? WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS : WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES; if (Build.VERSION.SDK_INT >= 30) l.setFitInsetsTypes(0); return l;
    }
    void pon(boolean si) {
        if (si == puesta) return; puesta = si; asoma = queda = false; removeCallbacks(guarda); removeCallbacks(suelta); removeCallbacks(cadaRato); if (!si) { if (anda) barra.termina(); anda = false; modo = 0; wm.removeViewImmediate(this); return; }
        llena = duda = false; lp = ventana(U.r(5), WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL); lp.setTitle("MoonOS: barra"); wm.addView(this, lp); if (Build.VERSION.SDK_INT >= 30) getWindowInsetsController().setSystemBarsBehavior(2); else if (Sistema.enInicio && !U.si("barra", false)) cruda = true; mira(); postDelayed(cadaRato, 600);
    }
    /** Android no les cuenta a las ventanas que van encima de su barra si esa barra se ve: hay que mirar cada tanto. */
    private final Runnable cadaRato = new Runnable() { public void run() { if (!Sistema.enInicio) mira(); if (puesta) postDelayed(this, SystemClock.uptimeMillis() - viva < 6000 ? 600 : s.ahorra() ? 3000 : 1200); } }, mira = this::mira;
    private boolean oculta() { if (Build.VERSION.SDK_INT < 30) return cruda; return !wm.getCurrentWindowMetrics().getWindowInsets().isVisible(WindowInsets.Type.statusBars()); }
    private long viva;
    /** Algo cambió en la pantalla: por un rato se mira más seguido. */
    void despierta() { viva = SystemClock.uptimeMillis(); if (!puesta) return; removeCallbacks(cadaRato); postDelayed(cadaRato, 600); mira(); }
    @Override protected void onConfigurationChanged(android.content.res.Configuration c) { super.onConfigurationChanged(c); despierta(); }
    void mira() {
        if (!puesta) return; if (Build.VERSION.SDK_INT >= 30) { WindowInsets i = wm.getCurrentWindowMetrics().getWindowInsets(); arriba = Bordes.arriba(s, i); muesca = Bordes.muesca(i, ancho()); }
        boolean q = oculta(); long va = SystemClock.uptimeMillis() - salio;
        // recién salidos del inicio (que la tiene escondida) Android sigue diciendo «escondida» mientras la app termina de abrir: todavía no se le cree
        if (q && !llena && va < ABRIENDO) { duda = false; removeCallbacks(mira); postDelayed(mira, ABRIENDO - va + 20); mide(); return; }
        if (llena && !q && va < 2500) { apuros++; U.nota("la barra se fue antes de tiempo al abrir una app, a los " + va + " ms"); }
        if (q && !llena && !duda) { duda = true; postDelayed(mira, 220); } else { llena = q; duda = false; } s.cambioPantalla(); mide();          // se esconde recién a la segunda, por si es solo el cambio de una app a otra
    }
    /** Al volver al inicio se queda hasta que él ponga su copia encima (ver Techo): si no, se ve la barra de Android, que recién se está yendo. */
    private final Runnable suelta = new Runnable() { public void run() { if (queda && (Techo.actual == null || !Techo.actual.listo()) && SystemClock.uptimeMillis() - llego < 3000) { postDelayed(this, 50); return; } queda = false; mide(); } };
    /** Se entra o se sale de la pantalla de inicio de MoonOS. */
    void inicio() { removeCallbacks(suelta); queda = Sistema.enInicio && modo == 1 && !U.si("barra", false); if (queda) { llego = SystemClock.uptimeMillis(); postDelayed(suelta, 250); } llena = duda = false; if (!Sistema.enInicio) salio = SystemClock.uptimeMillis(); mide(); if (!Sistema.enInicio) postDelayed(mira, 700); }
    private static final int ABRIENDO = 1200; private long salio;
    boolean llena() { return llena; }
    /** Dónde termina la barra (con la isla cerrada). */
    float abajo() { return Math.max(arriba, U.dp(32)); }
    /** Cuántas veces se fue antes de tiempo, al volver al inicio o al abrir una app: ahí se asoma la barra de Android. Lo mira la prueba, porque dura 2 décimas y una captura se lo puede perder. */
    private int apuros;
    String estado() { return "tira=" + modo + " apuros=" + apuros + " oculta=" + (oculta() ? 1 : 0); }
    /** Modo 1: la barra entera (más alta con la isla abierta); 2: solo el borde; 3: sin dibujar nada, si la persona prefiere ver la de Android. */
    void mide() {
        if (!puesta) return; boolean otro = pinto != barra.alto(); pinto = barra.alto(); int q = queda ? 1 : Sistema.enInicio || llena && !asoma ? 2 : U.si("tira", true) ? 1 : 3;          // «queda» manda: el inicio también es pantalla completa, y con eso se iba antes de tiempo
        if (modo == 1 && q == 2 && Sistema.enInicio && !U.si("barra", false) && (Techo.actual == null || !Techo.actual.listo())) { apuros++; U.nota("la barra se fue antes de tiempo al volver al inicio, a los " + (SystemClock.uptimeMillis() - llego) + " ms"); }
        if (q != modo) { otro = true; modo = q; barra.setVisibility(q == 1 ? VISIBLE : INVISIBLE); if ((q == 1) != anda) { anda = !anda; if (anda) barra.empieza(); else barra.termina(); } if (q != 1 && barra.abierta) barra.abre(false); }
        int h = q == 2 ? U.r(5) : q == 1 && barra.abierta ? U.r(170) : Math.round(barra.alto()); if (h != lp.height) { otro = true; lp.height = h; wm.updateViewLayout(this, lp); } if (otro) { invalidate(); barra.invalidate(); }          // solo se vuelve a dibujar si algo cambió
    }
    @Override protected void onDraw(Canvas c) { if (modo == 1) c.drawRect(0, 0, getWidth(), barra.alto(), negro); }
    /**
     * Desde Android 12, si se desliza rápido desde arriba, el sistema nos quita el dedo y se lo pasa a su propia barra, salvo que la ventana con
     * el foco sepa mostrar las barras «de paso». Por eso la tira toma el foco solo mientras la tocan (sin cerrar el teclado). En pantalla completa no hace falta.
     */
    private void foco(boolean si) {
        if (Build.VERSION.SDK_INT < 31 || !puesta || si && modo == 2) return; int no = WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE, sinTeclado = WindowManager.LayoutParams.FLAG_ALT_FOCUSABLE_IM, f = si ? lp.flags & ~no | sinTeclado : lp.flags & ~sinTeclado | no;
        if (f != lp.flags) { lp.flags = f; wm.updateViewLayout(this, lp); }
    }
    @Override public boolean dispatchTouchEvent(MotionEvent e) {
        int a = e.getActionMasked(); float y = e.getRawY(); U.dedo = SystemClock.uptimeMillis(); if (a == MotionEvent.ACTION_DOWN) { x0 = e.getRawX(); y0 = y; tirando = false; if (vel == null) vel = VelocityTracker.obtain(); vel.clear(); foco(true); Avisos.mira(); if (Sistema.enInicio && Techo.actual != null) Techo.actual.tapa(900); }
        if (vel != null) { MotionEvent k = MotionEvent.obtain(e); k.offsetLocation(e.getRawX() - e.getX(), y - e.getY()); vel.addMovement(k); k.recycle(); }
        if (a == MotionEvent.ACTION_MOVE && y - y0 > U.dp(2) && modo != 1 && U.si("tira", true)) asoma();
        boolean r = super.dispatchTouchEvent(e); if (a == MotionEvent.ACTION_CANCEL && (tirando || y - y0 > slop / 2f)) { tirando = false; U.nota("Android se llevó el dedo"); s.enVezDelDeAndroid(true, 0); }          // igual se lo llevó
        if (a == MotionEvent.ACTION_UP || a == MotionEvent.ACTION_CANCEL) { foco(false); if (vel != null) vel.recycle(); vel = null; } return r;
    }
    /** Con su barra escondida, Android la asoma un instante al deslizar desde arriba: se tapa con la nuestra (en el inicio, con la copia de lo que hay debajo). */
    private void asoma() { if (Sistema.enInicio) { if (Techo.actual != null) Techo.actual.tapa(); return; } if (!llena) return; asoma = true; removeCallbacks(guarda); postDelayed(guarda, 3200); mide(); }
    @Override public boolean onInterceptTouchEvent(MotionEvent e) { return e.getActionMasked() == MotionEvent.ACTION_MOVE && e.getRawY() - y0 > slop && e.getRawY() - y0 > Math.abs(e.getRawX() - x0); }
    @Override public boolean onTouchEvent(MotionEvent e) {
        int a = e.getActionMasked(); float y = e.getRawY(); if (a == MotionEvent.ACTION_CANCEL) return true;
        if (!tirando && y - y0 > slop) { tirando = true; y0 += slop; s.panel.toma(); } if (tirando) s.panel.arrastra(y - y0);
        if (a == MotionEvent.ACTION_UP) { if (tirando && vel != null) { vel.computeCurrentVelocity(1000); s.panel.suelta(vel.getYVelocity()); s.enVezDelDeAndroid(false, 3); } else if (barra.abierta) barra.abre(false); tirando = false; }
        return true;
    }
}
