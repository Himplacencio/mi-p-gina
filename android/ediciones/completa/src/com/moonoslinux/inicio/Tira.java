package com.moonoslinux.inicio;

import android.content.Context;
import android.graphics.*;
import android.os.Build;
import android.view.*;
import android.widget.FrameLayout;

/** La barra de MoonOS encima de las demás apps, sobre negro para tapar la de Android. Deslizar hacia abajo desde ella trae el panel. */
final class Tira extends FrameLayout {
    private final Sistema s; private final WindowManager wm; private final Barra barra; private final Paint negro = U.pinta(0xFF000000); private WindowManager.LayoutParams lp; private boolean puesta, anda, llena; float arriba; RectF muesca; private float x0, y0; private boolean tirando; private VelocityTracker vel; private final int slop;
    @SuppressWarnings("deprecation") Tira(Sistema s) {
        super(s); this.s = s; wm = (WindowManager) s.getSystemService(Context.WINDOW_SERVICE); slop = ViewConfiguration.get(s).getScaledTouchSlop(); setWillNotDraw(false); setClipChildren(false); arriba = U.dp(32); barra = new Barra(s, s); addView(barra, new LayoutParams(-1, U.r(170), Gravity.TOP));
        setOnApplyWindowInsetsListener((v, i) -> { arriba = Bordes.arriba(s, i); muesca = Bordes.muesca(i, getWidth() > 0 ? getWidth() : getResources().getDisplayMetrics().widthPixels); if (Build.VERSION.SDK_INT >= 30) llena = !i.isVisible(WindowInsets.Type.statusBars()); post(this::mide); return i; });
        if (Build.VERSION.SDK_INT < 30) setOnSystemUiVisibilityChangeListener(q -> { llena = (q & SYSTEM_UI_FLAG_FULLSCREEN) != 0; mide(); });
    }
    /** Las ventanas de MoonOS que van encima de todo. */
    @SuppressWarnings("deprecation") static WindowManager.LayoutParams ventana(int alto, int marcas) {
        WindowManager.LayoutParams l = new WindowManager.LayoutParams(-1, alto, WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY, marcas | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN | WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS | WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED, PixelFormat.TRANSLUCENT); l.gravity = Gravity.TOP;
        if (Build.VERSION.SDK_INT >= 28) l.layoutInDisplayCutoutMode = Build.VERSION.SDK_INT >= 30 ? WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS : WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES; if (Build.VERSION.SDK_INT >= 30) l.setFitInsetsTypes(0); return l;
    }
    void pon(boolean si) {
        if (si == puesta) return; puesta = si; if (!si) { if (anda) barra.termina(); anda = false; wm.removeViewImmediate(this); return; }
        llena = false; lp = ventana(Math.round(arriba), WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL); lp.setTitle("MoonOS: barra"); wm.addView(this, lp); post(() -> { if (puesta && !anda) { anda = true; barra.empieza(); } });
    }
    String estado() { return "tira=" + (puesta ? 1 : 0) + " escondida=" + (llena ? 1 : 0); }
    /** En pantalla completa (videos, juegos) se esconde: queda solo un borde delgado para traer el panel. Con la isla abierta, crece. */
    void mide() { if (!puesta) return; boolean ab = barra.abierta && !llena; barra.setVisibility(llena ? INVISIBLE : VISIBLE); int h = llena ? U.r(5) : ab ? U.r(170) : Math.round(barra.alto()); if (h != lp.height) { lp.height = h; wm.updateViewLayout(this, lp); } invalidate(); }
    @Override protected void onDraw(Canvas c) { if (!llena) c.drawRect(0, 0, getWidth(), barra.alto(), negro); }
    @Override public boolean onInterceptTouchEvent(MotionEvent e) { if (e.getActionMasked() == MotionEvent.ACTION_DOWN) { x0 = e.getRawX(); y0 = e.getRawY(); tirando = false; } return e.getActionMasked() == MotionEvent.ACTION_MOVE && e.getRawY() - y0 > slop && e.getRawY() - y0 > Math.abs(e.getRawX() - x0); }
    @Override public boolean onTouchEvent(MotionEvent e) {
        float y = e.getRawY(); if (vel == null) vel = VelocityTracker.obtain(); MotionEvent k = MotionEvent.obtain(e); k.offsetLocation(e.getRawX() - e.getX(), y - e.getY()); vel.addMovement(k); k.recycle();
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_MOVE: if (!tirando && y - y0 > slop) { tirando = true; y0 = y; s.panel.toma(); } if (tirando) s.panel.arrastra(y - y0); break;
            case MotionEvent.ACTION_UP: case MotionEvent.ACTION_CANCEL: vel.computeCurrentVelocity(1000); if (tirando) s.panel.suelta(vel.getYVelocity()); else if (barra.abierta) barra.abre(false); tirando = false; vel.recycle(); vel = null;
        }
        return true;
    }
}
