package com.moonoslinux.inicio;

import android.accessibilityservice.AccessibilityService;
import android.annotation.SuppressLint;
import android.content.Context;
import android.graphics.*;
import android.os.Build;
import android.os.SystemClock;
import android.provider.Settings;
import android.util.DisplayMetrics;
import android.view.*;

/**
 * Los gestos de MoonOS, para los celulares que quitan los suyos si la pantalla de inicio no es la de la marca (Xiaomi). Desde los lados, volver; desde
 * la línea de abajo, ir al inicio; y si el dedo se queda quieto, las apps recientes. Una franja tapa los tres botones de Android, igual que la tira tapa
 * su barra de arriba: el lugar que ocupan no se puede recuperar. Vienen apagados.
 */
final class Gestos {
    private final Sistema s; private final WindowManager wm; private final Borde izq, der, linea; private final Flecha flecha; private boolean puestos; private int volver, casa, recientes, ancho, alto, botones;
    Gestos(Sistema s) { this.s = s; wm = (WindowManager) s.getSystemService(Context.WINDOW_SERVICE); izq = new Borde(0); der = new Borde(1); linea = new Borde(2); flecha = new Flecha(); }

    /** ¿El celular ya está usando sus propios gestos? */
    static boolean yaTiene(Context c) { return Settings.Secure.getInt(c.getContentResolver(), "navigation_mode", 0) == 2; }
    /** El alto de los tres botones; 0 si están escondidos. */
    @SuppressWarnings("deprecation") private int botones() {
        if (Build.VERSION.SDK_INT >= 30) return wm.getCurrentWindowMetrics().getWindowInsets().getInsets(WindowInsets.Type.navigationBars()).bottom;
        DisplayMetrics u = new DisplayMetrics(); wm.getDefaultDisplay().getMetrics(u); return Math.max(0, alto - u.heightPixels);
    }
    /** Pone, quita o acomoda los tres bordes. Se llama cada vez que algo cambia en la pantalla: si todo sigue igual, no hace nada. */
    @SuppressWarnings("deprecation") void mide() {
        DisplayMetrics m = new DisplayMetrics(); wm.getDefaultDisplay().getRealMetrics(m); boolean si = U.si("gestos", false) && !s.dormido() && !s.llena() && m.heightPixels > m.widthPixels;          // de lado, los botones van al costado: se dejan los de Android
        if (!si) { if (puestos) { puestos = false; flecha.quita(); for (Borde b : new Borde[]{izq, der, linea}) b.quita(); } return; }
        int an = ancho, al = alto, bo = botones; ancho = m.widthPixels; alto = m.heightPixels; botones = botones(); if (botones < U.dp(30)) botones = 0; if (puestos && an == ancho && al == alto && bo == botones) { linea.casa(); return; }
        puestos = true; int l = U.r(14), y = Math.round(alto * .14f), h = Math.round(alto * .48f), f = botones > 0 ? botones : U.r(14); izq.pon(0, y, l, h); der.pon(ancho - l, y, l, h); linea.pon(0, alto - f, ancho, f); linea.casa();          // los lados terminan antes del teclado: si no, taparían la orilla de sus teclas
    }
    void quita() { if (puestos) { puestos = false; flecha.quita(); for (Borde b : new Borde[]{izq, der, linea}) b.quita(); } }
    String estado() { return " gestos=" + (puestos ? 1 : 0) + " franja=" + (puestos ? botones : -1) + " volver=" + volver + " casa=" + casa + " recientes=" + recientes; }

    private WindowManager.LayoutParams ventana(int x, int y, int an, int al, int marcas) { WindowManager.LayoutParams l = Tira.ventana(al, WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | marcas); l.width = an; l.gravity = Gravity.TOP | Gravity.LEFT; l.x = x; l.y = y; return l; }

    /** Un borde que atrapa el dedo: 0 y 1, los lados (no se ven); 2, la franja de abajo con su línea. */
    @SuppressLint("ViewConstructor") private final class Borde extends View {
        private final int cual; private boolean puesto, va, listo, mano; private float x0, y0, uy; private Inicio de; private VelocityTracker vel; private final Paint p = U.pinta(-1); private final RectF t = new RectF(); private final ViewTreeObserver.OnDrawListener espejo = this::invalidate;
        private final Runnable quieto = () -> { if (!mano || listo) return; listo = true; recientes++; vibra(); s.performGlobalAction(AccessibilityService.GLOBAL_ACTION_RECENTS); };
        Borde(int cual) { super(s); this.cual = cual; }
        void pon(int x, int y, int an, int al) { WindowManager.LayoutParams l = ventana(x, y, an, al, WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL); l.setTitle("MoonOS: gesto " + cual); if (puesto) wm.updateViewLayout(this, l); else { wm.addView(this, l); puesto = true; } }
        void quita() { if (!puesto) return; puesto = mano = false; removeCallbacks(quieto); suelta(); try { wm.removeViewImmediate(this); } catch (RuntimeException e) { /* Android ya la había quitado, junto con el permiso */ } }
        /** En el inicio, la franja muestra lo mismo que hay debajo; en las demás apps es negra, como la barra de arriba. */
        void casa() { Inicio q = Sistema.enInicio ? Inicio.visible : null; if (q == de) return; suelta(); de = q; if (q != null) q.raiz.getViewTreeObserver().addOnDrawListener(espejo); invalidate(); }
        private void suelta() { if (de != null) de.raiz.getViewTreeObserver().removeOnDrawListener(espejo); de = null; }
        private void vibra() { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); }
        @Override protected void onDraw(Canvas c) {
            if (cual != 2 || botones == 0) return; int w = getWidth(), h = getHeight(); boolean osc = false; if (de != null && de.raiz.getWidth() > 0) { de.copia(c, alto - h); t.set(w * .3f, alto - h, w * .7f, alto); osc = !de.capasOscuras() && de.claro(t) > .6f; } else c.drawColor(0xFF000000);
            float l = U.dp(54), y = h - U.dp(11); p.setColor(osc ? 0xD9101010 : 0xE6FFFFFF); t.set(w / 2f - l, y - U.dp(2.2f), w / 2f + l, y + U.dp(2.2f)); c.drawRoundRect(t, U.dp(2.2f), U.dp(2.2f), p);
        }
        @SuppressLint("ClickableViewAccessibility") @Override public boolean onTouchEvent(MotionEvent e) {
            float x = e.getRawX(), y = e.getRawY(), d = cual == 0 ? x - x0 : cual == 1 ? x0 - x : y0 - y; int a = e.getActionMasked(); if (vel == null) vel = VelocityTracker.obtain(); if (a == MotionEvent.ACTION_DOWN) vel.clear(); MotionEvent k = MotionEvent.obtain(e); k.offsetLocation(x - e.getX(), y - e.getY()); vel.addMovement(k); k.recycle();
            switch (a) {
                case MotionEvent.ACTION_DOWN: x0 = x; y0 = uy = y; mano = true; va = listo = false; return true;
                case MotionEvent.ACTION_MOVE: if (!mano || listo) return true;
                    if (cual < 2) { boolean l = d > U.dp(34) && d > Math.abs(y - y0); if (l != va) { va = l; vibra(); } flecha.tira(cual, y0, d, va); }
                    else if (Math.abs(y - uy) > U.dp(5)) { uy = y; removeCallbacks(quieto); if (d > U.dp(70)) postDelayed(quieto, 240); }
                    return true;
                case MotionEvent.ACTION_UP: removeCallbacks(quieto); vel.computeCurrentVelocity(1000);
                    if (mano && !listo) { if (cual < 2) { if (va) { volver++; s.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK); } } else if (d > U.dp(60) || d > U.dp(14) && -vel.getYVelocity() > U.dp(420)) alInicio(); }
                case MotionEvent.ACTION_CANCEL: mano = false; removeCallbacks(quieto); flecha.suelta(); return true;
            }
            return true;
        }
        /** Ya en el inicio: cierra lo que esté abierto y, si no hay nada, abre las apps. */
        private void alInicio() { casa++; vibra(); if (Sistema.enInicio && Inicio.visible != null) Inicio.visible.desdeLaLinea(); else s.performGlobalAction(AccessibilityService.GLOBAL_ACTION_HOME); }
    }

    /** La flecha que asoma desde el lado mientras se desliza; morada cuando ya alcanza para volver. No recibe toques. */
    @SuppressLint("ViewConstructor") private final class Flecha extends View {
        private int lado; private float cuanto; private boolean ya, puesta, sigue; private final Paint p = U.pinta(-1); private final Path pico = new Path(); private final Resorte vuelve = new Resorte(0, 320, 1f, q -> { cuanto = q; invalidate(); if (q <= .5f && puesta && !sigue) quita(); });
        Flecha() { super(s); }
        void tira(int lado, float y, float d, boolean ya) {
            if (d < U.dp(4) && !puesta) return; sigue = true; this.ya = ya; cuanto = U.lim(d, 0, U.dp(90)); int l = U.r(64); if (!puesta || this.lado != lado) { this.lado = lado; WindowManager.LayoutParams w = ventana(lado == 0 ? 0 : ancho - l, Math.round(y) - l / 2, l, l, WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE); w.setTitle("MoonOS: flecha"); if (puesta) wm.updateViewLayout(this, w); else { wm.addView(this, w); puesta = true; } } invalidate();
        }
        void suelta() { if (!puesta) return; sigue = false; vuelve.fija(cuanto); vuelve.a(0); }
        void quita() { if (!puesta) return; puesta = sigue = false; try { wm.removeViewImmediate(this); } catch (RuntimeException e) { /* ya no estaba */ } }
        @Override protected void onDraw(Canvas c) {
            float k = U.frena(cuanto / U.dp(90)), r = U.dp(19), x = -r + k * (r * 2 + U.dp(8)), y = getHeight() / 2f; if (lado == 1) x = getWidth() - x; p.setStyle(Paint.Style.FILL); p.setColor(U.alfa(ya ? 0xFF8F7BFF : 0xF0121119, U.lim(k * 1.6f))); c.drawCircle(x, y, r, p);
            float q = U.dp(5); pico.rewind(); pico.moveTo(x + q * .5f, y - q); pico.lineTo(x - q * .5f, y); pico.lineTo(x + q * .5f, y + q); p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(U.dp(2.2f)); p.setStrokeCap(Paint.Cap.ROUND); p.setStrokeJoin(Paint.Join.ROUND); p.setColor(U.alfa(-1, U.lim(k * 1.6f))); c.drawPath(pico, p);
        }
    }
}
