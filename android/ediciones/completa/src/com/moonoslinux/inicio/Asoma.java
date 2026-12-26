package com.moonoslinux.inicio;

import android.annotation.SuppressLint;
import android.app.Notification;
import android.app.NotificationManager;
import android.graphics.*;
import android.os.*;
import android.service.notification.*;
import android.text.*;
import android.view.*;
import java.util.*;

/**
 * El aviso que se asoma arriba, para cuando Android no lo hace. Android solo asoma los que cada app marcó como urgentes, y muchas marcas lo traen apagado:
 * el aviso llega, suena, y arriba no se ve nada. Se espera un momento a ver si Android lo muestra (lo cuenta igual que si abriera su panel); si no, sale
 * este. No sale en silencio, con el celular bloqueado, con el panel abierto ni con los avisos que Android guarda sin sonido.
 */
@SuppressLint("ViewConstructor") final class Asoma extends View {
    private static final int ESPERA = 650; private static final Set<String> NO = new HashSet<>(Arrays.asList(Notification.CATEGORY_TRANSPORT, Notification.CATEGORY_SERVICE, Notification.CATEGORY_SYSTEM, Notification.CATEGORY_STATUS, Notification.CATEGORY_PROGRESS));
    private final Sistema s; private final WindowManager wm; private final Handler mano = new Handler(Looper.getMainLooper()); private WindowManager.LayoutParams lp; private boolean puesto, seVa, llamada;
    private final Paint p = U.pinta(-1), tit = U.texto(15, U.semi, -1), chico = U.texto(12, U.media, 0x99FFFFFF), filo = U.pinta(0x24FFFFFF); private final TextPaint cuerpo = new TextPaint(U.texto(13.5f, U.normal, 0xD9FFFFFF)); private final RectF t = new RectF(); private final int slop;
    private Avisos.Uno u; private String titulo = ""; private StaticLayout texto; private float an, al, dx, dy, dx0, dy0; private final float mg = U.dp(10);
    private final Resorte ap = new Resorte(0, 260, .80f, this::va), vuelta = new Resorte(0, 340, .86f, x -> { dx = dx0 * x; dy = dy0 * x; invalidate(); }); private final Runnable fuera = this::fuera;

    Asoma(Sistema s) { super(s); this.s = s; wm = (WindowManager) s.getSystemService(Sistema.WINDOW_SERVICE); slop = ViewConfiguration.get(s).getScaledTouchSlop(); filo.setStyle(Paint.Style.STROKE); filo.setStrokeWidth(U.dp(1)); }

    // ---- llegó uno: ¿lo mostró Android?
    private StatusBarNotification pend; private Avisos.Uno listo; private boolean alto; private long cuando; private int veces, suyos, nuestros, callados, bajos;
    private final LinkedHashMap<String, String> vistos = new LinkedHashMap<String, String>() { @Override protected boolean removeEldestEntry(Map.Entry<String, String> e) { return size() > 80; } }; private final Runnable revisa = this::revisa;
    /** Solo mira lo necesario para saber si es un aviso de los que se muestran; se lee entero (título, texto e ícono) después. */
    void llega(Avisos a, StatusBarNotification n, NotificationListenerService.Ranking k) {
        Notification x = n.getNotification(); Bundle e = x.extras; boolean ll = x.fullScreenIntent != null || Notification.CATEGORY_CALL.equals(x.category);
        if (!U.si("asoma", true) || n.getPackageName().equals(s.getPackageName()) || (x.flags & Notification.FLAG_GROUP_SUMMARY) != 0 || e.containsKey(Notification.EXTRA_MEDIA_SESSION) || e.getInt(Notification.EXTRA_PROGRESS_MAX) > 0 || e.getBoolean(Notification.EXTRA_PROGRESS_INDETERMINATE)) return;
        if (!ll && ((x.flags & (Notification.FLAG_ONGOING_EVENT | Notification.FLAG_FOREGROUND_SERVICE)) != 0 || NO.contains(x.category))) return;
        String que = e.getCharSequence(Notification.EXTRA_TITLE) + "\n" + e.getCharSequence(Notification.EXTRA_TEXT), antes = vistos.put(n.getKey(), que); if (que.equals(antes) || antes != null && (x.flags & Notification.FLAG_ONLY_ALERT_ONCE) != 0) return;          // el mismo otra vez, o uno que cambia sin querer molestar
        if (k.getImportance() < NotificationManager.IMPORTANCE_DEFAULT) { bajos++; return; }
        if (!k.matchesInterruptionFilter() || Build.VERSION.SDK_INT >= 28 && (k.getSuppressedVisualEffects() & NotificationManager.Policy.SUPPRESSED_EFFECT_PEEK) != 0) { callados++; return; }
        pend = n; listo = null; llamada = ll; alto = k.getImportance() >= NotificationManager.IMPORTANCE_HIGH; cuando = SystemClock.uptimeMillis(); veces = 0; a.uno(n, r -> { if (pend == n) listo = r; }); mano.removeCallbacks(revisa); mano.postDelayed(revisa, ESPERA);
    }
    void seFue(String clave) { vistos.remove(clave); if (pend != null && pend.getKey().equals(clave)) pend = null; if (u != null && u.clave.equals(clave)) fuera(); }
    /** ¿Es el aviso que se espera? Hay celulares que lo muestran en una ventana aparte, sin decir que es su panel. */
    boolean espera(String t) { return pend != null && listo != null && listo.titulo.length() > 1 && t.contains(listo.titulo); }
    private void revisa() {
        StatusBarNotification n = pend; if (n == null) return; if (s.noAsoma()) { pend = null; return; }
        if (alto && (Build.VERSION.SDK_INT < 30 || s.loAsomo(cuando))) { suyos++; pend = null; return; }          // antes de Android 11 no siempre lo cuenta: se le cree
        if (!Sistema.enInicio && n.getPackageName().equals(s.debajo()) || !alto && s.llena()) { pend = null; return; }          // la app que lo manda ya está a la vista; y en un juego o un video a pantalla completa, solo los urgentes
        if (listo == null || s.asomando()) { if (++veces < 12) mano.postDelayed(revisa, listo == null ? 100 : 900); else pend = null; return; }
        pend = null; nuestros++; U.nota("aviso que Android no asomó (" + (alto ? "urgente" : "común") + "): lo asoma MoonOS"); muestra(listo);
    }

    // ---- mostrarlo
    private void muestra(Avisos.Uno q) {
        u = q; float w = getResources().getDisplayMetrics().widthPixels; an = Math.min(w - 2 * mg, U.dp(440)); String z = u.app.equals(u.titulo) ? "ahora" : u.app; if (chico.measureText(z) > an * .34f) z = TextUtils.ellipsize(z, new TextPaint(chico), an * .34f, TextUtils.TruncateAt.END).toString(); de = z;
        titulo = TextUtils.ellipsize(u.titulo, new TextPaint(tit), an - U.dp(88) - chico.measureText(z), TextUtils.TruncateAt.END).toString(); texto = u.texto.isEmpty() ? null : StaticLayout.Builder.obtain(u.texto, 0, u.texto.length(), cuerpo, Math.round(an - U.dp(76))).setMaxLines(2).setEllipsize(TextUtils.TruncateAt.END).build();
        al = texto == null ? U.dp(62) : Math.max(U.dp(62), U.dp(33) + texto.getHeight() + U.dp(14)); setContentDescription(u.app + ": " + u.titulo + ". " + u.texto);
        if (lp == null) { lp = Tira.ventana(0, WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL); lp.setTitle("MoonOS: aviso"); } lp.width = Math.round(an + 2 * mg); lp.height = Math.round(al + 2 * mg); lp.y = Math.round(s.bajoLaBarra() + U.dp(5) - mg);
        dx = dy = 0; vuelta.fija(0); if (!puesto) { puesto = true; ap.fija(0); wm.addView(this, lp); } else wm.updateViewLayout(this, lp); seVa = false; ap.a(1); cuenta(); invalidate();
    }
    private String de = ""; private void cuenta() { mano.removeCallbacks(fuera); mano.postDelayed(fuera, llamada ? 30000 : 5500); }
    void fuera() { mano.removeCallbacks(fuera); if (!puesto || seVa) return; seVa = true; ap.a(0); }
    /** Ya: el celular se bloqueó o se apagó la pantalla. */
    void saca() { pend = null; mano.removeCallbacks(revisa); quita(); }
    /** Solo la ventana: si mientras se iba llegó otro aviso, ese sigue en camino. */
    private void quita() { mano.removeCallbacks(fuera); if (!puesto) return; puesto = seVa = false; u = null; ap.fija(0); wm.removeViewImmediate(this); }
    private void va(float x) { if (seVa && puesto && x <= .01f) { mano.post(() -> { if (seVa) quita(); }); return; } invalidate(); }

    /** Sale desde la isla: crece y baja un poco. */
    @Override protected void onDraw(Canvas c) {
        if (u == null) return; float x = Math.max(0, ap.x), a = U.lim(x * 1.25f) * (1 - U.lim(Math.abs(dx) / an)), e = U.mez(.72f, 1, Math.min(1.03f, x)); c.save(); c.translate(dx, Math.min(0, dy) + Math.max(0, dy) * .3f - (1 - Math.min(1, x)) * U.dp(26)); c.scale(e, e, getWidth() / 2f, mg);
        t.set(mg, mg, mg + an, mg + al); p.setColor(U.alfa(0xFA121119, a)); c.drawRoundRect(t, U.dp(26), U.dp(26), p); t.inset(U.dp(.5f), U.dp(.5f)); filo.setColor(U.alfa(0x24FFFFFF, a)); c.drawRoundRect(t, U.dp(25.5f), U.dp(25.5f), filo);
        if (u.icono.color != null) { p.setColor(-1); p.setAlpha((int) (255 * a)); t.set(mg + U.dp(13), mg + U.dp(12), mg + U.dp(51), mg + U.dp(50)); c.drawBitmap(u.icono.color, null, t, p); }
        float x0 = mg + U.dp(62); tit.setColor(U.alfa(-1, a)); c.drawText(titulo, x0, mg + U.dp(texto == null ? 36 : 26), tit); chico.setColor(U.alfa(0x99FFFFFF, a)); c.drawText(de, mg + an - U.dp(16) - chico.measureText(de), mg + U.dp(25.5f), chico);
        if (texto != null) { cuerpo.setColor(U.alfa(0xD9FFFFFF, a)); c.translate(x0, mg + U.dp(33)); texto.draw(c); } c.restore();
    }

    // ---- tocarlo lo abre, hacia arriba o a un lado se va, hacia abajo trae el panel
    private float x0, y0; private int modo; private VelocityTracker vel;
    @SuppressLint("ClickableViewAccessibility") @Override public boolean onTouchEvent(MotionEvent e) {
        float x = e.getRawX(), y = e.getRawY(); if (vel == null) vel = VelocityTracker.obtain(); MotionEvent k = MotionEvent.obtain(e); k.offsetLocation(x - e.getX(), y - e.getY()); vel.addMovement(k); k.recycle();
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: if (seVa || u == null) return false; x0 = x; y0 = y; modo = 0; mano.removeCallbacks(fuera); return true;
            case MotionEvent.ACTION_MOVE: if (modo == 0 && Math.hypot(x - x0, y - y0) > slop) modo = Math.abs(x - x0) > Math.abs(y - y0) ? 1 : 2; if (modo == 1) dx = x - x0; else if (modo == 2) dy = y - y0; invalidate(); return true;
            default:
                vel.computeCurrentVelocity(1000); float vx = vel.getXVelocity(), vy = vel.getYVelocity(); vel.recycle(); vel = null; if (u == null) return true; boolean suelta = e.getActionMasked() == MotionEvent.ACTION_UP;
                if (suelta && modo == 0) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); Avisos.Uno q = u; fuera(); Avisos.abre(s, q); return true; }
                if (suelta && modo == 2 && dy > U.dp(34)) { fuera(); s.panel.abre(); return true; }
                if (suelta && (modo == 2 && (dy < -U.dp(14) || vy < -U.dp(300)) || modo == 1 && (Math.abs(dx) > an * .28f || Math.abs(vx) > U.dp(700)))) { fuera(); return true; }
                dx0 = dx; dy0 = dy; vuelta.fija(1); vuelta.a(0); cuenta(); return true;
        }
    }
    /** Para la prueba y el diagnóstico. */
    String estado() { return " asoma=" + (puesto && !seVa ? 1 : 0) + " suyos=" + suyos + " nuestros=" + nuestros + " callados=" + callados + " bajos=" + bajos + (puesto ? " cartel=" + Math.round(getResources().getDisplayMetrics().widthPixels / 2f) + "," + Math.round(lp.y + mg + al / 2) : ""); }
}
