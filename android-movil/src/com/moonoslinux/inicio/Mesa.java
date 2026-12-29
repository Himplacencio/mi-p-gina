package com.moonoslinux.inicio;

import android.graphics.*;
import android.view.*;
import android.widget.FrameLayout;
import java.util.ArrayList;

/** Donde viven las ventanas: abrirlas desde su ícono, volver al inicio, cambiar entre ellas y la lista de abiertas. */
final class Mesa extends FrameLayout {
    private final Inicio in; final ArrayList<Ventana> lista = new ArrayList<>(); Ventana activa; boolean tareas; float oscuro;
    private final Desliza desl = new Desliza(this::corre); private final Resorte ta = new Resorte(0, 190, 1, x -> pasa()); private final Paint nom = U.texto(14.5f, U.semi, -1), bot = U.texto(14, U.semi, -1), nada = U.texto(16, U.media, 0xCCFFFFFF), p = U.pinta(-1); private final RectF todas = new RectF(), t = new RectF(); private final int slop;
    private float x0, y0, ax, dy; private int modo, cual = -1; private boolean enBoton; private VelocityTracker vel;
    // el gesto desde la línea de abajo
    private int gesto; private float gx, gy; private long ultimo; private boolean pausa, vibro; private VelocityTracker gvel; private float px, py; private final Runnable quieto = () -> { pausa = true; if (!vibro) { vibro = true; performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK); } };

    Mesa(Inicio in) { super(in); this.in = in; slop = ViewConfiguration.get(in).getScaledTouchSlop(); for (Paint q : new Paint[]{nom, bot, nada}) q.setTextAlign(Paint.Align.CENTER); setWillNotDraw(false); setClipChildren(false); setDefaultFocusHighlightEnabled(false); }

    // ---- los lugares
    private float W() { return in.ancho(); }
    private float H() { return in.alto(); }
    private float[] llena() { return new float[]{W() / 2, H() / 2, 1, H(), 0, 1}; }
    private float[] icono(RectF r) { return new float[]{r.centerX(), r.centerY(), r.width() / W(), W(), r.width() * .27f, 1}; }
    private float escala() { return Math.min(.66f, U.dp(330) / W()); }
    private float paso() { return W() * escala() + U.dp(16); }
    private float[] carta(int i) { float s = escala() * (1 - .03f * U.lim(Math.abs(i - desl.x / paso()))); return new float[]{W() / 2 - i * paso() + desl.x, H() * .475f, s, H(), U.dp(26), 1}; }
    private float[] lejos(int i) { float[] q = carta(i); q[0] -= W() * .5f; q[5] = 0; return q; }
    /** A dónde vuelve una app: a su ícono del dock o, si no está ahí, al de «Todas las apps». */
    private RectF casita(Ventana v) { return in.dock.lugar(in.apps.dock.indexOf(v.app) + 1); }

    /** Cuánto tapa el escritorio la ventana que está adelante o la que se va (0 a 1). */
    float cubre() { float c = 0; for (Ventana v : lista) if (v.getVisibility() == VISIBLE) c = Math.max(c, U.lim((v.m.x[Marco.S] - .16f) / .84f) * U.lim(v.m.x[Marco.A])); return tareas ? Math.min(c, .8f) : c; }
    private void pasa() { in.capas(); invalidate(); }
    float abiertas() { return ta.x; }
    /** Una app a pantalla completa y quieta: lo de atrás no hace falta dibujarlo. */
    boolean tapada() { return activa != null && !tareas && gesto == 0 && !activa.m.anda && activa.m.x[Marco.S] >= .999f && ta.x < .001f; }
    Ventana de(Apps.App a) { for (Ventana v : lista) if (v.app == a) return v; return null; }

    // ---- abrir, volver y cerrar
    void abre(Apps.App a, RectF de) {
        in.teclado(false); Ventana v = de(a), antes = activa; if (v != null && v == activa && !tareas) { v.que.muestra(); return; }
        if (v == null) { Interna q = in.crea(a); if (q == null) return; v = new Ventana(in, a, q); addView(v, -1, -1); }
        boolean habia = tareas; pone(v); if (v.getVisibility() != VISIBLE) { v.m.fija(icono(de)); v.setVisibility(VISIBLE); } sale(antes, v); if (habia) fuera(v); llega(v);
    }
    private void pone(Ventana v) { lista.remove(v); lista.add(0, v); v.bringToFront(); activa = v; }
    private void sale(Ventana antes, Ventana v) { if (antes != null && antes != v) antes.que.oculta(); }
    private void llega(Ventana v) { v.acomoda(); v.que.muestra(); v.m.a(250, .92f, () -> { if (activa != v) return; for (Ventana o : lista) if (o != v) { o.m.para(); o.setVisibility(INVISIBLE); } if (in.cajon.abierta) { in.cajon.abierta = false; in.cajon.ap.fija(0); } in.capas(); }, llena()); in.capas(); }
    /** De la lista de abiertas a una de ellas: las otras se van hacia los lados. */
    private void fuera(Ventana v) { tareas = false; ta.a(0); desl.para(); for (Ventana o : lista) if (o != v && o.getVisibility() == VISIBLE) { float[] q = o.m.x.clone(); q[Marco.CX] += q[Marco.CX] < v.m.x[Marco.CX] ? -W() * .6f : W() * .6f; q[Marco.A] = 0; o.m.a(220, 1, () -> { if (activa != o) o.setVisibility(INVISIBLE); }, q); } }
    /** Al inicio: cada ventana regresa a su ícono. */
    void casa() {
        in.teclado(false); Ventana v = activa; activa = null; if (v != null) v.que.oculta(); boolean habia = tareas; tareas = false; gesto = 0; ta.a(0); desl.para(); if (in.cajon.abierta) { in.cajon.abierta = false; in.cajon.ap.fija(0); }
        for (Ventana o : lista) { if (o.getVisibility() != VISIBLE) continue; if (o != v && habia) { float[] q = o.m.x.clone(); q[Marco.S] *= .8f; q[Marco.A] = 0; o.m.a(240, 1, () -> esconde(o), q); } else { o.m.a(190, .84f, () -> { esconde(o); int i = in.apps.dock.indexOf(o.app) + 1; in.dock.aterriza(i); }, icono(casita(o))); } } in.capas();
    }
    private void esconde(Ventana o) { if (activa != o && !tareas) { o.setVisibility(INVISIBLE); in.capas(); } }
    void cierra(Ventana v) { if (v == null) return; if (v == activa) { activa = null; v.que.oculta(); } v.m.para(); lista.remove(v); removeView(v); v.que.termina(); in.capas(); invalidate(); in.dock.invalidate(); }
    /** Falta memoria: se cierran las que llevan más tiempo sin usarse. Lo escrito ya está guardado. */
    void aligera() { while (lista.size() > 1) { Ventana v = lista.get(lista.size() - 1); if (v == activa || v.getVisibility() == VISIBLE) return; cierra(v); } }

    // ---- la lista de abiertas
    void muestraTareas() {
        in.teclado(false); if (activa != null) { activa.que.oculta(); } desl.para(); desl.x = 0; boolean ya = tareas; tareas = true; gesto = 0; mide(); if (!ya) ta.a(1);
        for (int i = 0; i < lista.size(); i++) { Ventana v = lista.get(i); if (v.getVisibility() != VISIBLE) { v.m.fija(lejos(i)); v.setVisibility(VISIBLE); } v.m.a(190, .92f, null, carta(i)); } activa = null; in.capas(); invalidate();
    }
    private void mide() { desl.max = Math.max(0, lista.size() - 1) * paso(); }
    private void corre() { if (!tareas) return; for (int i = 0; i < lista.size(); i++) if (!(modo == 2 && i == cual)) lista.get(i).m.meta(carta(i)); invalidate(); }
    private void elige(Ventana v) { pone(v); fuera(v); llega(v); invalidate(); }
    private int carta(float x, float y) { for (int i = 0; i < lista.size(); i++) { float[] q = lista.get(i).m.x; if (Math.abs(x - q[0]) < W() * q[2] / 2 && Math.abs(y - q[1]) < H() * q[2] / 2) return i; } return -1; }

    @Override protected void dispatchDraw(Canvas c) {
        super.dispatchDraw(c); if (oscuro > .003f && !tapa()) c.drawColor(U.alfa(0xFF07060D, oscuro)); float a = U.suave(.4f, 1, ta.x); if (a < .01f) return; float w = getWidth(), h = getHeight();
        for (Ventana v : lista) { float[] q = v.m.x; if (v.getVisibility() != VISIBLE) continue; float s = q[Marco.S] * w, y = q[Marco.CY] - q[Marco.H] * q[Marco.S] / 2 - U.dp(16), e = a * U.lim(q[Marco.A]), l = U.dp(24), an = nom.measureText(v.app.nombre) + l + U.dp(8), x = q[Marco.CX] - an / 2; if (q[Marco.CX] + s / 2 < 0 || q[Marco.CX] - s / 2 > w) continue; if (v.app.color != null) { t.set(x, y - l + U.dp(5), x + l, y + U.dp(5)); p.setColor(-1); p.setAlpha((int) (255 * e)); c.drawBitmap(v.app.color, null, t, p); } nom.setColor(U.alfa(-1, e)); c.drawText(v.app.nombre, x + l + U.dp(8) + nom.measureText(v.app.nombre) / 2, y, nom); }
        if (lista.isEmpty()) { nada.setColor(U.alfa(0xCCFFFFFF, a)); c.drawText("No hay apps abiertas", w / 2, h * .46f, nada); todas.setEmpty(); return; }
        String s = "Cerrar todas"; float an = bot.measureText(s) + U.dp(44), y = Math.min(h * .475f + h * escala() / 2 + U.dp(26), h - in.pie() - U.dp(50)); todas.set((w - an) / 2, y, (w + an) / 2, y + U.dp(44)); in.fondo.vidrio(c, todas, U.dp(22), enBoton ? 0x55FFFFFF : 0x66100F16, a); bot.setColor(U.alfa(-1, a)); c.drawText(s, w / 2, todas.centerY() + U.dp(5), bot);
    }
    private float xq, yq; private long mq;
    private boolean tapa() { return tareas; }
    @Override public boolean onInterceptTouchEvent(MotionEvent e) { return tareas; }
    @Override public boolean onTouchEvent(MotionEvent e) {
        if (!tareas) { if (e.getActionMasked() == MotionEvent.ACTION_DOWN) return false; suelta(); return false; } float x = e.getX(), y = e.getY(); if (vel == null) vel = VelocityTracker.obtain(); vel.addMovement(e);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: x0 = ax = x; y0 = y; dy = 0; modo = Math.abs(desl.v) > U.dp(80) ? 1 : 0; desl.para(); cual = carta(x, y); enBoton = todas.contains(x, y); invalidate(); return true;
            case MotionEvent.ACTION_MOVE: mueve(x, y); if (Math.hypot(x - xq, y - yq) > U.dp(2)) { xq = x; yq = y; mq = e.getEventTime(); } return true;
            case MotionEvent.ACTION_UP: mueve(x, y); vel.computeCurrentVelocity(1000); boolean fijo = e.getEventTime() - mq > 90; float vx = fijo ? 0 : vel.getXVelocity(), vy = fijo ? 0 : vel.getYVelocity();          // si dejó el dedo quieto antes de soltar, ya no hay impulso
                if (modo == 1) desl.ve(U.lim(Math.round((desl.x + vx * .14f) / paso()), 0, Math.max(0, lista.size() - 1)) * paso(), vx);
                else if (modo == 2) { Ventana v = lista.get(cual); int i = cual; modo = 0; if (dy < -H() * .16f || vy < -U.dp(700) && dy < 0) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); float[] q = v.m.x.clone(); q[Marco.CY] = -H() * .4f; q[Marco.A] = 0; lista.remove(i); v.m.a(210, 1, () -> { removeView(v); v.que.termina(); in.capas(); }, q); mide(); if (lista.isEmpty()) postDelayed(() -> { if (tareas && lista.isEmpty()) casa(); }, 260); else { desl.ve(U.lim(Math.min(desl.x, desl.max), 0, desl.max), 0); for (int k = 0; k < lista.size(); k++) lista.get(k).m.a(190, .92f, null, carta(k)); } } else v.m.a(230, .85f, null, carta(i)); }
                else if (enBoton && todas.contains(x, y)) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); cierraTodas(); } else if (cual >= 0) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); elige(lista.get(cual)); } else casa();
                suelta(); return true;
            case MotionEvent.ACTION_CANCEL: if (modo == 1) desl.ve(U.lim(Math.round(desl.x / paso()), 0, Math.max(0, lista.size() - 1)) * paso(), 0); if (modo == 2) lista.get(cual).m.a(230, .85f, null, carta(cual)); suelta(); return true;
        }
        return true;
    }
    private void mueve(float x, float y) {
        if (modo == 0 && Math.hypot(x - x0, y - y0) > slop) { enBoton = false; modo = Math.abs(x - x0) >= Math.abs(y - y0) || cual < 0 ? 1 : 2; if (modo == 1) ax = x0 + Math.copySign(Math.min(slop, Math.abs(x - x0)), x - x0); else y0 += Math.copySign(slop, y - y0); invalidate(); }
        if (modo == 1) { desl.mueve(x - ax); ax = x; } if (modo == 2) { dy = y - y0; if (dy > 0) dy *= .25f; float[] q = carta(cual); q[Marco.CY] += dy; q[Marco.A] = 1 - .5f * U.lim(-dy / (H() * .5f)); lista.get(cual).m.fija(q); invalidate(); }
    }
    private void suelta() { modo = 0; enBoton = false; cual = -1; if (vel != null) { vel.recycle(); vel = null; } invalidate(); }
    private void cierraTodas() { for (Ventana v : new ArrayList<>(lista)) { lista.remove(v); float[] q = v.m.x.clone(); q[Marco.CY] -= H() * .5f; q[Marco.A] = 0; v.m.a(200, 1, () -> { removeView(v); v.que.termina(); in.capas(); }, q); } casa(); }
    @Override protected void onSizeChanged(int w, int h, int a, int b) { super.onSizeChanged(w, h, a, b); post(this::ajusta); }
    /** Giró la pantalla o cambió su tamaño: cada ventana a su nuevo lugar. */
    void ajusta() { mide(); for (int i = 0; i < lista.size(); i++) { Ventana v = lista.get(i); v.acomoda(); if (tareas) v.m.fija(carta(i)); else if (v == activa) { v.m.fija(llena()); } else if (v.getVisibility() == VISIBLE) { v.m.para(); v.setVisibility(INVISIBLE); } } in.capas(); }

    // ---- el gesto desde la línea de abajo: subir va al inicio, subir y esperar muestra las abiertas, y de lado cambia de app
    void linea(MotionEvent e) {
        float x = e.getX(), y = e.getY(); if (gvel == null) gvel = VelocityTracker.obtain(); gvel.addMovement(e);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: gx = px = x; gy = py = y; gesto = 0; pausa = vibro = false; break;
            case MotionEvent.ACTION_MOVE: sube(x, y); break;
            case MotionEvent.ACTION_UP: sube(x, y); removeCallbacks(quieto); gvel.computeCurrentVelocity(1000); acaba(x - gx, y - gy, gvel.getXVelocity(), gvel.getYVelocity()); break;
            case MotionEvent.ACTION_CANCEL: removeCallbacks(quieto); if (gesto == 3) { gesto = 0; fuera2(); } else if (gesto != 0 && activa != null) { gesto = 0; llega(activa); } gesto = 0; finGesto(); break;
        }
    }
    private void finGesto() { if (gvel != null) { gvel.recycle(); gvel = null; } }
    private void sube(float x, float y) {
        if (gesto == 0 && Math.hypot(x - gx, y - gy) > slop) { if (tareas || activa == null) gesto = 4; else if (Math.abs(x - gx) > Math.abs(y - gy) * 1.4f && lista.size() > 1) gesto = 3; else gesto = 1; if (activa != null && !tareas) { in.teclado(false); activa.m.para(); } in.capas(); }
        if (Math.hypot(x - px, y - py) > U.dp(5)) { px = x; py = y; pausa = false; removeCallbacks(quieto); if (gy - y > H() * .10f) postDelayed(quieto, 130); }
        if (activa == null || tareas) return;
        if (gesto == 1) { float q = U.lim((gy - y) / H()), s = 1 - .74f * (1 - (float) Math.exp(-2.3f * q)), r = U.dp(34) * U.suave(0, .06f, q), ab = y + (H() - gy) * s; activa.m.fija(W() / 2 + (x - gx) * .75f, Math.min(H() / 2, ab - H() * s / 2), s, H(), r, 1); }
        if (gesto == 3) { float d = x - gx; Ventana o = lista.get(1); if (d < 0) d *= .28f; float s = 1 - .06f * U.lim(Math.abs(d) / U.dp(60)), r = U.dp(28) * U.lim(Math.abs(d) / U.dp(40)); activa.m.fija(W() / 2 + d, H() / 2, s, H(), r, 1); if (o.getVisibility() != VISIBLE) { o.acomoda(); o.setVisibility(VISIBLE); } o.m.fija(-W() / 2 - U.dp(18) + d, H() / 2, s, H(), r, 1); }
    }
    private void acaba(float dx, float dy, float vx, float vy) {
        int g = gesto; gesto = 0; finGesto(); float q = -dy / H();
        if (g == 0) { in.capas(); return; }
        if (g == 4) { if (q < .03f) return; if (tareas) casa(); else if (in.cierraCapas()) { /* había algo abierto encima: con eso basta */ } else if (pausa) muestraTareas(); else in.cajon.abre(); return; }
        if (g == 3) { Ventana v = activa, o = lista.get(1); if (dx > W() * .32f || vx > U.dp(500) && dx > 0) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); v.que.oculta(); pone(o); llega(o); v.m.a(250, 1, () -> { if (activa != v) v.setVisibility(INVISIBLE); }, W() * 1.5f + U.dp(18), H() / 2, .94f, H(), U.dp(28), 1); } else fuera2(); return; }
        if (pausa && q > .08f) muestraTareas(); else if (vy < -U.dp(260) || q > .13f && vy < U.dp(300)) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); casa(); } else llega(activa);
    }
    /** No alcanzó a cambiar de app: la de al lado se vuelve a ir. */
    private void fuera2() { if (activa == null) return; llega(activa); if (lista.size() > 1) { Ventana o = lista.get(1); o.m.a(250, 1, () -> { if (activa != o) o.setVisibility(INVISIBLE); }, -W() / 2 - U.dp(18), H() / 2, .94f, H(), U.dp(28), 1); } }
    String estado() { return " app=" + (activa == null ? "-" : activa.app.clave.substring(7)) + " tareas=" + (tareas ? 1 : 0) + " abiertas=" + lista.size() + " quieta=" + (activa == null || !activa.m.anda ? 1 : 0); }
}
