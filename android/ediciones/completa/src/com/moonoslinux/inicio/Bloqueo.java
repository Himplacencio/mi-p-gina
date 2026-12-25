package com.moonoslinux.inicio;

import android.app.Activity;
import android.app.KeyguardManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.*;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraManager;
import android.os.*;
import android.provider.MediaStore;
import android.provider.Settings;
import android.text.TextPaint;
import android.text.TextUtils;
import android.view.*;
import android.widget.FrameLayout;
import java.text.SimpleDateFormat;
import java.util.*;

/**
 * La pantalla de bloqueo de MoonOS: el reloj, el día, la música y los avisos antes de la clave. Va encima de la de Android, que sigue puesta
 * debajo: para entrar se le pide a ella que se abra, y es ella la que muestra el PIN, el patrón o la huella (MoonOS nunca los ve). Si algo
 * falla aquí, esta pantalla se quita y queda la de Android.
 */
public final class Bloqueo extends Activity implements Casa {
    static Bloqueo yo; private boolean alaVista; private Fondo fondo; private Barra barra; private Cara cara; private float arriba, abajo; private RectF muesca; private KeyguardManager llave; private Runnable luego; private final Handler mano = new Handler(Looper.getMainLooper());

    /** Se pone cuando se apaga la pantalla, para que ya esté lista al encenderla. */
    static void pon(Sistema s) {
        if (yo != null) yo.anda(false);          // con la pantalla apagada no se mira ni la señal, ni la música, ni los avisos
        if (!U.si("bloqueo", true)) return; KeyguardManager k = (KeyguardManager) s.getSystemService(KEYGUARD_SERVICE); boolean con = k.isKeyguardLocked(); if (con && !U.si("conbloqueo", false)) U.pon("conbloqueo", true);
        if (!con && !k.isDeviceSecure() && !U.si("conbloqueo", false)) return;                             // este celular no usa bloqueo
        if (((android.media.AudioManager) s.getSystemService(AUDIO_SERVICE)).getMode() != 0) return;          // en una llamada, nada encima
        try { s.startActivity(new Intent(s, Bloqueo.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_NO_ANIMATION | Intent.FLAG_ACTIVITY_EXCLUDE_FROM_RECENTS)); } catch (RuntimeException e) { U.nota("sin pantalla de bloqueo: " + e); }
    }
    /** La pantalla se encendió: si Android ya está abierto, la nuestra sobra. */
    static void enciende(Sistema s) { boolean con = s.bloqueado(); if (con) U.pon("conbloqueo", true); if (yo != null) if (con) { if (yo.alaVista) yo.anda(true); yo.cara.entra(); } else { if (!yo.llave.isDeviceSecure()) U.pon("conbloqueo", false); yo.listo(); } }          // si no alcanzó a ponerse, no se pone ahora: podría tapar una alarma
    static void abierto() { if (yo != null) yo.listo(); }
    static String estado() { return " bloqueo=" + (yo == null ? 0 : yo.alaVista ? 2 : 1) + (yo == null ? "" : yo.cara.estado()); }

    @SuppressWarnings("deprecation") @Override protected void onCreate(Bundle b) {
        super.onCreate(b); U.prepara(this); yo = this; llave = (KeyguardManager) getSystemService(KEYGUARD_SERVICE); Window w = getWindow(); if (Build.VERSION.SDK_INT >= 27) setShowWhenLocked(true); else w.addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED);
        if (Build.VERSION.SDK_INT >= 30) w.setDecorFitsSystemWindows(false); fondo = new Fondo(this); cara = new Cara(); barra = new Barra(this, this); fondo.cambio = () -> { barra.tinta(); cara.tinta(); }; FrameLayout r = new FrameLayout(this); r.setClipChildren(false); r.addView(fondo, -1, -1); r.addView(cara, -1, -1); r.addView(barra, new FrameLayout.LayoutParams(-1, U.r(170), Gravity.TOP)); if (Build.VERSION.SDK_INT >= 29) r.setForceDarkAllowed(false);
        r.setOnApplyWindowInsetsListener((v, i) -> { arriba = Bordes.arriba(this, i); muesca = Bordes.muesca(i, v.getWidth() > 0 ? v.getWidth() : getResources().getDisplayMetrics().widthPixels); abajo = Build.VERSION.SDK_INT >= 30 ? i.getInsetsIgnoringVisibility(WindowInsets.Type.navigationBars()).bottom : i.getStableInsetBottom(); barra.invalidate(); cara.invalidate(); return i; });
        setContentView(r); esconde();
    }
    @SuppressWarnings("deprecation") private void esconde() {
        if (Build.VERSION.SDK_INT >= 30) { WindowInsetsController k = getWindow().getInsetsController(); if (k != null) { k.setSystemBarsBehavior(2); k.hide(WindowInsets.Type.systemBars()); } }
        else { getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN); getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY); }          // sin esconder los botones de abajo: Android taparía el bloqueo con su aviso de pantalla completa
    }
    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); luego = null; cara.empieza(); }
    @Override protected void onStart() { super.onStart(); alaVista = true; if (((PowerManager) getSystemService(POWER_SERVICE)).isInteractive()) anda(true); }
    private boolean anda; private void anda(boolean s) { if (s == anda) return; anda = s; if (s) barra.empieza(); else barra.termina(); cara.oye(s); espera(); }
    @Override protected void onResume() { super.onResume(); if (((PowerManager) getSystemService(POWER_SERVICE)).isInteractive()) { if (!llave.isKeyguardLocked()) { listo(); return; } anda(true); cara.entra(); } }
    @Override protected void onStop() { alaVista = false; mano.removeCallbacks(apaga); anda(false); cara.empieza(); super.onStop(); }
    @Override protected void onDestroy() { if (yo == this) yo = null; fondo.cierra(); super.onDestroy(); }
    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) { esconde(); espera(); } else mano.removeCallbacks(apaga); }
    @Override public void onBackPressed() { /* en el bloqueo no hay adónde volver */ }
    @Override public void onUserInteraction() { espera(); }

    /** Como la de Android, se apaga sola a los 10 segundos si nadie la toca. */
    private final Runnable apaga = () -> { if (alaVista && hasWindowFocus() && llave.isKeyguardLocked() && Sistema.yo != null && Build.VERSION.SDK_INT >= 28) Sistema.yo.performGlobalAction(8); };
    private void espera() { mano.removeCallbacks(apaga); if (anda) mano.postDelayed(apaga, 10000); }

    /** Le pide a Android que abra: él muestra la clave si hay una. */
    void abre(Runnable r) {
        luego = r; if (!llave.isKeyguardLocked()) { listo(); return; }
        llave.requestDismissKeyguard(this, new KeyguardManager.KeyguardDismissCallback() {
            @Override public void onDismissSucceeded() { listo(); }
            @Override public void onDismissCancelled() { luego = null; cara.vuelve(); }
            @Override public void onDismissError() { luego = null; if (llave.isKeyguardLocked()) quita(); else listo(); }
        });
    }
    private void listo() { Runnable r = luego; luego = null; if (isFinishing()) return; if (r != null) r.run(); quita(); }
    @SuppressWarnings("deprecation") private void quita() { finish(); overridePendingTransition(R.anim.quieto, R.anim.se_va); }

    // ---- la casa de la barra
    @Override public float arriba() { return arriba; }
    @Override public RectF muesca() { return muesca; }
    @Override public boolean capasOscuras() { return cara != null && cara.sube.x > .5f; }
    @Override public float claro(RectF r) { return fondo.claridad(r)[0]; }
    @Override public void capas() { }
    @Override public void minuto() { cara.invalidate(); }
    @Override public void centro(int pes) { }
    @Override public void cierraCentro() { }
    @Override public void fiesta() { }
    @Override public void avisos() { }

    /** Todo lo que se ve encima del fondo. Con la pantalla quieta no se dibuja nada: solo cambia con el minuto, un aviso o el dedo. */
    private final class Cara extends View {
        private final class Fila { Apps.App a; Avisos.Uno u; int n; String t1, t2; float y, al; }
        final Resorte sube = new Resorte(0, 170, .92f, x -> mueve()), llega = new Resorte(U.mov() ? 0 : 1, 60, .95f, x -> mueve()); private final ArrayList<Fila> filas = new ArrayList<>(); private int mas; private boolean conMusica;
        private final Paint hora = U.texto(96, U.dia, -1), dia = U.texto(18, U.media, -1), tit = U.texto(15, U.semi, -1), sub = U.texto(13, U.normal, 0xB3FFFFFF), chico = U.texto(12, U.media, 0x99FFFFFF), pie = U.texto(13, U.media, 0xCCFFFFFF), p = U.pinta(-1); private final RectF t = new RectF(), luz = new RectF(), foto = new RectF(), cancion = new RectF(); private final Path corte = new Path(); private boolean oscuras, prendida, oyendo;
        private CameraManager camara; private String flash; private final CameraManager.TorchCallback oyeLuz = new CameraManager.TorchCallback() { @Override public void onTorchModeChanged(String id, boolean q) { if (id.equals(flash)) { prendida = q; invalidate(); } } };
        Cara() {
            super(Bloqueo.this); hora.setTextAlign(Paint.Align.CENTER); hora.setFontFeatureSettings("tnum"); dia.setTextAlign(Paint.Align.CENTER); pie.setTextAlign(Paint.Align.CENTER); camara = (CameraManager) getSystemService(CAMERA_SERVICE);
            try { for (String q : camara.getCameraIdList()) if (Boolean.TRUE.equals(camara.getCameraCharacteristics(q).get(CameraCharacteristics.FLASH_INFO_AVAILABLE))) { flash = q; break; } } catch (Exception e) { /* sin linterna */ }
        }
        @Override public boolean hasOverlappingRendering() { return false; }
        void oye(boolean s) {
            if (s == oyendo) return; oyendo = s; Avisos.enBloqueo = s ? this::arma : null; if (s) { Avisos.mira(); arma(); }
            if (flash != null) try { if (s) camara.registerTorchCallback(oyeLuz, mano); else camara.unregisterTorchCallback(oyeLuz); } catch (RuntimeException e) { /* la cámara está ocupada */ }
        }
        /** Con la pantalla apagada queda lista a oscuras, y al encender aparece de a poco. */
        void empieza() { sube.fija(0); en = -1; llega.fija(U.mov() ? 0 : 1); }
        void entra() { sube.fija(0); if (llega.meta != 1) llega.a(1); arma(); }
        void vuelve() { sube.a(0); }
        private void mueve() { if (cara == null) return; float s = U.lim(sube.x), k = U.lim(llega.x); fondo.zoom(1 + .07f * (1 - k) + .05f * s); fondo.velo(s, .10f + .42f * (1 - k) + .22f * s); barra.setAlpha(U.lim(.2f + k)); barra.invalidate(); invalidate(); }
        void tinta() { t.set(getWidth() * .12f, getHeight() * .10f, getWidth() * .88f, getHeight() * .30f); oscuras = fondo.claridad(t)[0] > .62f; int k = oscuras ? 0xFF17151F : -1; hora.setColor(k); dia.setColor(U.alfa(k, .92f)); if (oscuras) { hora.clearShadowLayer(); dia.clearShadowLayer(); } else { hora.setShadowLayer(U.dp(18), 0, U.dp(3), 0x47000000); dia.setShadowLayer(U.dp(9), 0, U.dp(1), 0x59000000); } invalidate(); }
        @Override protected void onSizeChanged(int w, int h, int a, int b) { arma(); tinta(); mueve(); post(barra::tinta); }

        /** Qué avisos se pueden mostrar aquí: manda lo que la persona ya eligió en los ajustes del celular. Sin el permiso de MoonOS para mostrar lo que dicen, solo va la app y cuántos son. */
        private void arma() {
            filas.clear(); mas = 0; conMusica = Avisos.musica != null && !Avisos.cancion.isEmpty(); float W = getWidth(), H = getHeight(); if (W == 0) return; float an = Math.min(W - U.dp(32), U.dp(440)), x0 = (W - an) / 2, y = H * .36f, abajoDe = H - abajo - U.dp(116);
            if (conMusica) { cancion.set(x0, y, x0 + an, y + U.dp(76)); y += U.dp(86); } boolean deja = ajuste("lock_screen_allow_private_notifications", 0) == 1; LinkedHashMap<String, Fila> l = new LinkedHashMap<>();
            if (ajuste("lock_screen_show_notifications", 1) == 1) for (Avisos.Uno u : Avisos.lista) { if (!u.borrable || u.secreto) continue; Fila f = l.get(u.app); if (f == null) { f = new Fila(); f.a = u.icono; f.u = u; l.put(u.app, f); } if (u.hora > f.u.hora) f.u = u; f.n++; }
            for (Fila f : l.values()) { f.al = U.dp(62); if (y + f.al > abajoDe) { mas++; continue; } boolean ve = U.si("bloqueodice", false) && (deja || f.u.publico); float q = an - U.dp(74); f.t1 = TextUtils.ellipsize(ve ? f.u.titulo : f.u.app, new TextPaint(tit), q - U.dp(52), TextUtils.TruncateAt.END).toString(); f.t2 = TextUtils.ellipsize(ve && !f.u.texto.isEmpty() ? f.u.texto : f.n == 1 ? "1 aviso nuevo" : f.n + " avisos nuevos", new TextPaint(sub), q, TextUtils.TruncateAt.END).toString(); f.y = y; y += f.al + U.dp(8); filas.add(f); }
            invalidate();
        }
        private int ajuste(String k, int de) { try { return Settings.Secure.getInt(getContentResolver(), k, de); } catch (RuntimeException e) { return 0; } }          // si no se puede saber, se muestra lo mínimo

        @Override protected void onDraw(Canvas c) {
            float W = getWidth(), H = getHeight(), s = U.lim(sube.x), k = U.lim(llega.x), a = (.15f + .85f * k) * (1 - U.lim(s * 1.7f)); if (a < .01f) return; Date ya = new Date(); Locale es = new Locale("es"); c.save(); c.translate(0, -sube.x * H * .22f);
            float y = Math.max(arriba + U.dp(46), H * .105f); U.icono(c, getContext(), R.drawable.ic_candado, W / 2, y - U.dp(10), U.dp(19), U.alfa(oscuras ? 0xFF17151F : -1, .85f * a)); int d0 = dia.getColor(), h0 = hora.getColor(); dia.setColor(U.alfa(d0, a)); c.drawText(new SimpleDateFormat("EEEE d 'de' MMMM", es).format(ya), W / 2, y + U.dp(26), dia); dia.setColor(d0);
            String z = new SimpleDateFormat(android.text.format.DateFormat.is24HourFormat(getContext()) ? "HH:mm" : "h:mm", es).format(ya); hora.setTextSize(100); float tz = Math.min(W * .70f, U.dp(330)) / hora.measureText("00:00") * 100; hora.setTextSize(tz); c.save(); float e = .94f + .06f * k; c.scale(e, e, W / 2, y + U.dp(60)); hora.setColor(U.alfa(h0, a)); c.drawText(z, W / 2, y + U.dp(40) + tz * .80f, hora); hora.setColor(h0); c.restore();
            float b = a * U.suave(.15f, .9f, k); c.translate(0, (1 - k) * U.dp(22)); if (conMusica) musica(c, b); long n = System.currentTimeMillis();
            for (int i = 0; i < filas.size(); i++) { Fila f = filas.get(i); t.set((W - Math.min(W - U.dp(32), U.dp(440))) / 2, f.y, 0, f.y + f.al); t.right = W - t.left; float l = t.left, r = t.right, m = t.centerY(); vidrio(c, U.dp(22), en == 10 + i, b); if (f.a.color != null) { p.setColor(-1); p.setAlpha((int) (255 * b)); t.set(l + U.dp(13), m - U.dp(18), l + U.dp(49), m + U.dp(18)); c.drawBitmap(f.a.color, null, t, p); }
                tit.setColor(U.alfa(-1, b)); c.drawText(f.t1, l + U.dp(62), m - U.dp(3), tit); sub.setColor(U.alfa(0xB3FFFFFF, b)); c.drawText(f.t2, l + U.dp(62), m + U.dp(16), sub); String q = Panel.hace(n - f.u.hora); chico.setColor(U.alfa(0x99FFFFFF, b)); c.drawText(q, r - U.dp(14) - chico.measureText(q), m - U.dp(3), chico); }
            if (mas > 0) { pie.setColor(U.alfa(0xB3FFFFFF, b)); c.drawText(mas == 1 ? "y 1 app más" : "y " + mas + " apps más", W / 2, H - abajo - U.dp(98), pie); }
            c.restore();
            // abajo: linterna, cámara y cómo entrar
            float r = U.dp(26), cy = H - abajo - U.dp(52); luz.set(U.dp(34), cy - r, U.dp(34) + 2 * r, cy + r); foto.set(W - U.dp(34) - 2 * r, cy - r, W - U.dp(34), cy + r); if (flash != null) boton(c, luz, R.drawable.ic_linterna, prendida, en == 1, b); boton(c, foto, R.drawable.ic_camara, false, en == 2, b);
            pie.setColor(U.alfa(-1, .80f * b)); pie.setShadowLayer(U.dp(6), 0, U.dp(1), U.alfa(0x80000000, b)); c.drawText(barra.carga ? "Cargando, " + barra.bateria + " %" : "Desliza hacia arriba", W / 2, cy + U.dp(5) - s * U.dp(60), pie); pie.clearShadowLayer(); if (Build.VERSION.SDK_INT < 30) return; p.setColor(U.alfa(0xD9FFFFFF, b)); t.set(W / 2 - U.dp(66), H - U.dp(13), W / 2 + U.dp(66), H - U.dp(8)); c.drawRoundRect(t, U.dp(3), U.dp(3), p);
        }
        private void vidrio(Canvas c, float radio, boolean ap, float a) { c.save(); fondo.vidrio(c, t, radio, ap ? 0x8C2A2837 : 0x73141320, a); c.restore(); }
        private void boton(Canvas c, RectF z, int ic, boolean si, boolean ap, float a) { t.set(z); if (ap) t.inset(-U.dp(4), -U.dp(4)); if (si) { p.setColor(U.alfa(0xF2FFFFFF, a)); c.drawOval(t, p); } else vidrio(c, t.width() / 2, ap, a); U.icono(c, getContext(), ic, z.centerX(), z.centerY(), U.dp(24), U.alfa(si ? 0xFF15131F : -1, a)); }
        private void musica(Canvas c, float a) {
            t.set(cancion); vidrio(c, U.dp(24), false, a); t.set(cancion.left + U.dp(11), cancion.top + U.dp(11), cancion.left + U.dp(65), cancion.bottom - U.dp(11)); corte.rewind(); corte.addRoundRect(t, U.dp(14), U.dp(14), Path.Direction.CW); c.save(); c.clipPath(corte); if (Avisos.caratula != null) { p.setColor(-1); p.setAlpha((int) (255 * a)); c.drawBitmap(Avisos.caratula, null, t, p); } else { p.setColor(U.alfa(0xFF7C67F2, a)); c.drawRect(t, p); U.icono(c, getContext(), R.drawable.ic_volumen, t.centerX(), t.centerY(), U.dp(24), U.alfa(-1, a)); } c.restore();
            float an = cancion.width() - U.dp(78) - U.dp(142), x = cancion.left + U.dp(78), m = cancion.centerY(); tit.setColor(U.alfa(-1, a)); c.drawText(TextUtils.ellipsize(Avisos.cancion, new TextPaint(tit), an, TextUtils.TruncateAt.END).toString(), x, m - U.dp(2), tit); sub.setColor(U.alfa(0xB3FFFFFF, a)); c.drawText(TextUtils.ellipsize(Avisos.artista, new TextPaint(sub), an, TextUtils.TruncateAt.END).toString(), x, m + U.dp(16), sub);
            int[] ic = {R.drawable.ic_atras, Avisos.suena ? R.drawable.ic_pausa : R.drawable.ic_tocar, R.drawable.ic_sigue}; for (int i = 0; i < 3; i++) U.icono(c, getContext(), ic[i], cancion.right - U.dp(116) + i * U.dp(45), m, U.dp(i == 1 ? 27 : 23) * (en == 3 + i ? .85f : 1), U.alfa(-1, a));
        }

        // ---- toques.  en: 1 linterna, 2 cámara, 3-5 música, 10… avisos
        private int en = -1; private float x0, y0; private boolean tira; private VelocityTracker vel;
        private int cual(float x, float y) {
            if (flash != null && Math.hypot(x - luz.centerX(), y - luz.centerY()) < U.dp(38)) return 1; if (Math.hypot(x - foto.centerX(), y - foto.centerY()) < U.dp(38)) return 2; if (conMusica && cancion.contains(x, y)) for (int i = 0; i < 3; i++) if (Math.abs(x - (cancion.right - U.dp(116) + i * U.dp(45))) < U.dp(22)) return 3 + i;
            for (int i = 0; i < filas.size(); i++) { Fila f = filas.get(i); if (y >= f.y && y < f.y + f.al && x > U.dp(16) && x < getWidth() - U.dp(16)) return 10 + i; } return -1;
        }
        @Override public boolean onTouchEvent(MotionEvent e) {
            float x = e.getX(), y = e.getY(); if (vel == null) vel = VelocityTracker.obtain(); vel.addMovement(e);
            switch (e.getActionMasked()) {
                case MotionEvent.ACTION_DOWN: x0 = x; y0 = y; tira = false; en = cual(x, y); invalidate(); return true;
                case MotionEvent.ACTION_MOVE: sigue(y, x); return true;
                case MotionEvent.ACTION_UP: sigue(y, x); vel.computeCurrentVelocity(1000); float vy = vel.getYVelocity(); fin(); if (tira) { if (sube.x > .26f && vy < U.dp(300) || vy < -U.dp(700)) entrar(null, -vy); else sube.a(0, U.lim(-vy / (getHeight() * .5f), -6, 6)); } else if (en >= 0) toca(en); en = -1; invalidate(); return true;
                case MotionEvent.ACTION_CANCEL: fin(); en = -1; sube.a(0); invalidate(); return true;
            }
            return true;
        }
        private void sigue(float y, float x) { if (!tira && Math.hypot(x - x0, y - y0) > U.dp(10)) { en = -1; if (y < y0 && Math.abs(y - y0) > Math.abs(x - x0)) { tira = true; y0 -= U.dp(10); } invalidate(); } if (tira) sube.fija(U.lim((y0 - y) / (getHeight() * .5f), 0, 1.1f)); }
        private void fin() { if (vel != null) { vel.recycle(); vel = null; } }
        private void entrar(Runnable r, float v) { sube.a(1, U.lim(v / (getHeight() * .5f), 0, 8)); abre(r); }
        private void toca(int i) {
            performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
            if (i == 1) try { camara.setTorchMode(flash, !prendida); } catch (Exception e) { /* la cámara está ocupada */ }
            else if (i == 2) try { startActivity(new Intent(llave.isKeyguardSecure() ? MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA_SECURE : MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (RuntimeException e) { /* sin cámara para el bloqueo */ }
            else if (i < 6) Avisos.musica(i - 4); else if (i - 10 < filas.size()) { final Avisos.Uno u = filas.get(i - 10).u; entrar(() -> Avisos.abre(Bloqueo.this, u), 0); }
        }
        String estado() { return " sube=" + Math.round(sube.x * 100) + " cartas=" + filas.size() + " suena=" + (conMusica ? Avisos.suena ? 2 : 1 : 0) + " pausabloqueo=" + Math.round(cancion.right - U.dp(71)) + "," + Math.round(cancion.centerY()) + (filas.isEmpty() ? "" : " carta=" + Math.round(getWidth() / 2f) + "," + Math.round(filas.get(0).y + filas.get(0).al / 2)); }
    }
}
