package com.moonoslinux.inicio;

import android.app.ActivityManager;
import android.content.Context;
import android.graphics.*;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraManager;
import android.media.AudioManager;
import android.os.*;
import android.provider.Settings;
import android.view.*;
import java.util.List;
import java.util.Locale;

/** Centro de control: Controles, Monitor y Juegos, como en MoonOS. */
final class Centro extends Capa {
    private static final String[] PES = {"Controles", "Monitor", "Juegos"}; private int pes; private final Resorte cam = new Resorte(0, 220, .88f, x -> invalidate()); private final RectF caja = new RectF(), fin = new RectF(), vol = new RectF(); private final Path corte = new Path();
    private final Paint pe = U.texto(13.5f, U.semi, -1), tit = U.texto(14, U.semi, -1), sub = U.texto(12, U.normal, 0x99FFFFFF), num = U.texto(21, U.semi, -1), ar = U.pinta(-1); private final AudioManager audio; private final CameraManager camara; private String flash; private boolean luz; private float volumen; private boolean arrastra; private int en = -1; private float ram, ramT, disco, discoT; private final RectF[] azul = new RectF[6];
    private final Runnable mide = new Runnable() { public void run() { mide(); if (abierta) postDelayed(this, 2000); } };
    private final CameraManager.TorchCallback oye = new CameraManager.TorchCallback() { @Override public void onTorchModeChanged(String id, boolean s) { if (id.equals(flash)) { luz = s; invalidate(); } } };
    Centro(Inicio in) {
        super(in, 230, .82f); audio = (AudioManager) in.getSystemService(Context.AUDIO_SERVICE); camara = (CameraManager) in.getSystemService(Context.CAMERA_SERVICE); ar.setStyle(Paint.Style.STROKE); ar.setStrokeCap(Paint.Cap.ROUND); pe.setTextAlign(Paint.Align.CENTER); for (int i = 0; i < 6; i++) azul[i] = new RectF();
        try { for (String s : camara.getCameraIdList()) { Boolean f = camara.getCameraCharacteristics(s).get(CameraCharacteristics.FLASH_INFO_AVAILABLE); if (f != null && f) { flash = s; break; } } } catch (Exception e) { /* sin linterna */ }
        if (flash != null) camara.registerTorchCallback(oye, new Handler(Looper.getMainLooper()));
    }
    void termina() { removeCallbacks(mide); if (flash != null) try { camara.unregisterTorchCallback(oye); } catch (RuntimeException e) { /* ya estaba suelto */ } }
    void cambia(int q) { if (abierta && pes == q) cierra(); else { pes = q; if (!abierta) cam.fija(q); else cam.a(q); abre(); } }
    @Override void abre() { volumen = audio.getStreamVolume(AudioManager.STREAM_MUSIC) / (float) audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC); if (!abierta) cam.fija(pes); super.abre(); removeCallbacks(mide); mide.run(); }
    private void mide() { ActivityManager.MemoryInfo m = new ActivityManager.MemoryInfo(); ((ActivityManager) in.getSystemService(Context.ACTIVITY_SERVICE)).getMemoryInfo(m); ramT = m.totalMem / 1073741824f; ram = (m.totalMem - m.availMem) / 1073741824f; StatFs s = new StatFs(Environment.getDataDirectory().getPath()); discoT = s.getTotalBytes() / 1e9f; disco = discoT - s.getAvailableBytes() / 1e9f; invalidate(); }

    @Override protected void onDraw(Canvas c) {
        float x = ap.x, W = getWidth(), an = Math.min(W - U.dp(24), U.dp(380)), al = U.mez(U.dp(316), U.dp(390), U.lim(cam.x)), top = in.barra.alto() + U.dp(10), a = U.suave(0, .35f, x), k = Math.max(0, x); fin.set(W - U.dp(12) - an, top, W - U.dp(12), top + al); caja.set(U.mez(fin.right - U.dp(70), fin.left, k), U.mez(fin.top - U.dp(20), fin.top, k), fin.right, U.mez(fin.top + U.dp(14), fin.bottom, k));
        float r = Math.min(U.dp(30), caja.height() / 2); in.fondo.vidrio(c, caja, r, 0xCC12111A, a); corte.rewind(); corte.addRoundRect(caja, r, r, Path.Direction.CW); c.save(); c.clipPath(corte); float e = U.suave(.35f, .95f, x), z = .9f + .1f * U.lim(x); c.scale(z, z, fin.right, fin.top);
        // pestañas
        float pw = (an - U.dp(24)) / 3, py = top + U.dp(12); t.set(fin.left + U.dp(12), py, fin.right - U.dp(12), py + U.dp(40)); p.setColor(U.alfa(0x18FFFFFF, e)); c.drawRoundRect(t, U.dp(20), U.dp(20), p); float ex = Math.min(1, Math.abs(cam.v) * .05f) * U.dp(8); t.set(fin.left + U.dp(15) + cam.x * pw - ex, py + U.dp(3), fin.left + U.dp(9) + (cam.x + 1) * pw + ex, py + U.dp(37)); p.setColor(U.alfa(0x33FFFFFF, e)); c.drawRoundRect(t, U.dp(17), U.dp(17), p);
        for (int i = 0; i < 3; i++) { pe.setColor(U.alfa(-1, e * (.55f + .45f * Math.max(0, 1 - Math.abs(cam.x - i))))); c.drawText(PES[i], fin.left + U.dp(12) + pw * (i + .5f), py + U.dp(25), pe); }
        c.clipRect(fin.left, py + U.dp(44), fin.right, fin.bottom + U.dp(10));
        for (int i = 0; i < 3; i++) { float d = i - cam.x; if (Math.abs(d) > .99f) continue; c.save(); c.translate(d * an, 0); float v = e * U.lim(1 - Math.abs(d) * 1.3f); if (i == 0) controles(c, v, py + U.dp(56)); else if (i == 1) monitor(c, v, py + U.dp(56)); else juegos(c, v, py + U.dp(56)); c.restore(); }
        c.restore();
    }
    private void controles(Canvas c, float a, float y) {
        String[] n = {"Internet", "Bluetooth", "Linterna", "Fondos", "Alarmas", "Ajustes"}; int[] ic = {R.drawable.ic_wifi, R.drawable.ic_bluetooth, R.drawable.ic_linterna, R.drawable.ic_fondos, R.drawable.ic_alarma, R.drawable.ic_ajustes}; float g = U.dp(10), w = (fin.width() - U.dp(24) - 2 * g) / 3, h = U.dp(82);
        for (int i = 0; i < 6; i++) { float x = fin.left + U.dp(12) + (i % 3) * (w + g), yy = y + (i / 3) * (h + g); RectF q = azul[i]; q.set(x, yy, x + w, yy + h); boolean si = i == 2 && luz; p.setColor(U.alfa(si ? 0xF2FFFFFF : en == i ? 0x38FFFFFF : 0x1CFFFFFF, a)); t.set(q); if (en == i) t.inset(U.dp(2), U.dp(2)); c.drawRoundRect(t, U.dp(20), U.dp(20), p); int k = si ? 0xFF17151F : -1; U.icono(c, getContext(), ic[i], x + U.dp(25), yy + U.dp(28), U.dp(23), U.alfa(k, a)); tit.setTextSize(U.dp(13)); tit.setColor(U.alfa(k, a)); c.drawText(n[i], x + U.dp(14), yy + h - U.dp(15), tit); }
        float vy = y + 2 * h + 2 * g; vol.set(fin.left + U.dp(12), vy, fin.right - U.dp(12), vy + U.dp(58)); corte.rewind(); corte.addRoundRect(vol, U.dp(22), U.dp(22), Path.Direction.CW); c.save(); c.clipPath(corte); p.setColor(U.alfa(0x1CFFFFFF, a)); c.drawRect(vol, p); p.setColor(U.alfa(0xEBFFFFFF, a)); c.drawRect(vol.left, vol.top, vol.left + vol.width() * volumen, vol.bottom, p); c.restore();
        U.icono(c, getContext(), R.drawable.ic_volumen, vol.left + U.dp(28), vol.centerY(), U.dp(23), U.alfa(volumen > .10f ? 0xFF17151F : -1, a)); String s = Math.round(volumen * 100) + "%"; float sx = vol.right - U.dp(18) - tit.measureText(s); tit.setColor(U.alfa(volumen > .92f ? 0xFF17151F : -1, a)); c.drawText(s, sx, vol.centerY() + U.dp(5), tit);
    }
    private void monitor(Canvas c, float a, float y) {
        Locale es = new Locale("es"); float w = fin.width() / 3, r = U.dp(38), cy = y + U.dp(50); String[] n = {"RAM", "Espacio", "Batería"}, v = {Math.round(ram / Math.max(.1f, ramT) * 100) + "%", Math.round(disco / Math.max(1, discoT) * 100) + "%", in.barra.bateria + "%"}, s = {String.format(es, "%.1f de %.0f GB", ram, Math.ceil(ramT)), String.format(es, "%.0f de %.0f GB", disco, discoT), in.barra.carga ? "Cargando" : "Sin cargar"}; float[] q = {ram / Math.max(.1f, ramT), disco / Math.max(1, discoT), in.barra.bateria / 100f}; int[] col = {U.LILA, 0xFF7FB0FF, in.barra.bateria <= 15 ? U.ROJO : U.VERDE};
        for (int i = 0; i < 3; i++) { float cx = fin.left + w * (i + .5f); ar.setStrokeWidth(U.dp(7)); ar.setColor(U.alfa(0x1FFFFFFF, a)); c.drawCircle(cx, cy, r, ar); t.set(cx - r, cy - r, cx + r, cy + r); ar.setColor(U.alfa(col[i], a)); c.drawArc(t, -90, 360 * U.lim(q[i]) * U.suave(0, 1, a), false, ar); num.setTextAlign(Paint.Align.CENTER); num.setTextSize(U.dp(17)); num.setColor(U.alfa(-1, a)); c.drawText(v[i], cx, cy + U.dp(6), num); sub.setTextAlign(Paint.Align.CENTER); tit.setTextAlign(Paint.Align.CENTER); tit.setTextSize(U.dp(13.5f)); tit.setColor(U.alfa(-1, a)); c.drawText(n[i], cx, cy + r + U.dp(30), tit); sub.setColor(U.alfa(0x99FFFFFF, a)); c.drawText(s[i], cx, cy + r + U.dp(48), sub); }
        tit.setTextAlign(Paint.Align.LEFT); sub.setTextAlign(Paint.Align.LEFT); float fy = cy + r + U.dp(70); fila(c, a, fy, "Temperatura de la batería", in.barra.grados > 0 ? String.format(es, "%.1f °C", in.barra.grados) : "Sin dato", in.barra.grados >= 43 ? U.ROJO : -1); long m = SystemClock.elapsedRealtime() / 60000; fila(c, a, fy + U.dp(46), "Encendido hace", m >= 1440 ? m / 1440 + " d " + m / 60 % 24 + " h" : m >= 60 ? m / 60 + " h " + m % 60 + " min" : m + " min", -1); fila(c, a, fy + U.dp(92), "Sistema", "Android " + Build.VERSION.RELEASE, -1);
    }
    private void fila(Canvas c, float a, float y, String s, String v, int col) { t.set(fin.left + U.dp(12), y, fin.right - U.dp(12), y + U.dp(40)); p.setColor(U.alfa(0x14FFFFFF, a)); c.drawRoundRect(t, U.dp(14), U.dp(14), p); tit.setTextSize(U.dp(13.5f)); tit.setColor(U.alfa(0xD9FFFFFF, a)); c.drawText(s, t.left + U.dp(14), t.centerY() + U.dp(5), tit); tit.setColor(U.alfa(col, a)); c.drawText(v, t.right - U.dp(14) - tit.measureText(v), t.centerY() + U.dp(5), tit); }
    private void juegos(Canvas c, float a, float y) {
        List<Apps.App> j = in.apps.juegos(); if (j.isEmpty()) { U.icono(c, getContext(), R.drawable.ic_mando, fin.centerX(), y + U.dp(92), U.dp(54), U.alfa(0x66FFFFFF, a)); tit.setTextAlign(Paint.Align.CENTER); tit.setTextSize(U.dp(14.5f)); tit.setColor(U.alfa(-1, a)); c.drawText("Aquí van a aparecer tus juegos", fin.centerX(), y + U.dp(152), tit); sub.setTextAlign(Paint.Align.CENTER); sub.setColor(U.alfa(0x99FFFFFF, a)); c.drawText("Instala uno y vuelve por acá", fin.centerX(), y + U.dp(174), sub); tit.setTextAlign(Paint.Align.LEFT); sub.setTextAlign(Paint.Align.LEFT); return; }
        for (int i = 0; i < Math.min(12, j.size()); i++) { RectF q = juego(i); Apps.App o = j.get(i); if (o.color == null) continue; p.setColor(-1); p.setAlpha((int) (255 * a)); c.drawBitmap(o.color, null, q, p); sub.setTextAlign(Paint.Align.CENTER); sub.setColor(U.alfa(0xE6FFFFFF, a)); String s = android.text.TextUtils.ellipsize(o.nombre, new android.text.TextPaint(sub), fin.width() / 4 - U.dp(10), android.text.TextUtils.TruncateAt.END).toString(); c.drawText(s, q.centerX(), q.bottom + U.dp(16), sub); sub.setTextAlign(Paint.Align.LEFT); }
    }
    private RectF juego(int i) { float w = (fin.width() - U.dp(20)) / 4, l = U.dp(56), x = fin.left + U.dp(10) + w * (i % 4 + .5f), y = fin.top + U.dp(74) + (i / 4) * U.dp(92); return new RectF(x - l / 2, y, x + l / 2, y + l); }

    private void volumen(float x) { float v = U.lim((x - vol.left) / vol.width()); int m = audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC), n = Math.round(v * m); volumen = v; if (n != audio.getStreamVolume(AudioManager.STREAM_MUSIC)) try { audio.setStreamVolume(AudioManager.STREAM_MUSIC, n, 0); } catch (SecurityException e) { /* «No molestar» no deja */ } invalidate(); }
    private float x0, y0; private boolean mueve;
    @Override public boolean onTouchEvent(MotionEvent e) {
        float x = e.getX(), y = e.getY();
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: if (!abierta) return false; x0 = x; y0 = y; mueve = false; if (!fin.contains(x, y)) { cierra(); return true; } en = -1; if (pes == 0) { if (vol.contains(x, y)) { arrastra = true; volumen(x); } for (int i = 0; i < 6; i++) if (azul[i].contains(x, y)) en = i; } invalidate(); return true;
            case MotionEvent.ACTION_MOVE: if (arrastra) { volumen(x); return true; } if (!mueve && abierta && Math.hypot(x - x0, y - y0) > U.dp(14)) { mueve = true; en = -1; if (y0 - y > Math.abs(x - x0)) cierra(); else if (Math.abs(x - x0) > U.dp(12)) { int q = (int) U.lim(pes + (x < x0 ? 1 : -1), 0, 2); if (q != pes) { pes = q; cam.a(q); } } invalidate(); } return true;
            case MotionEvent.ACTION_UP: if (!arrastra && !mueve && abierta) toca(x, y); arrastra = false; en = -1; invalidate(); return true;
            case MotionEvent.ACTION_CANCEL: arrastra = false; en = -1; invalidate(); return true;
        }
        return true;
    }
    private void toca(float x, float y) {
        if (y < fin.top + U.dp(54)) { int q = (int) U.lim((x - fin.left - U.dp(12)) / ((fin.width() - U.dp(24)) / 3), 0, 2); if (q != pes) { pes = q; cam.a(q); performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK); } return; }
        if (pes == 2) { List<Apps.App> j = in.apps.juegos(); for (int i = 0; i < Math.min(12, j.size()); i++) { RectF q = juego(i); q.bottom += U.dp(20); if (q.contains(x, y)) { q.bottom -= U.dp(20); in.lanza(j.get(i), q, null, -1); return; } } return; }
        if (en < 0) return; performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
        switch (en) {
            case 0: Apps.ir(in, Build.VERSION.SDK_INT >= 29 ? Settings.Panel.ACTION_INTERNET_CONNECTIVITY : Settings.ACTION_WIFI_SETTINGS, Settings.ACTION_WIFI_SETTINGS); break;
            case 1: Apps.ir(in, Settings.ACTION_BLUETOOTH_SETTINGS); break;
            case 2: if (flash == null) in.aviso("Este celular no tiene linterna"); else try { camara.setTorchMode(flash, !luz); } catch (Exception e) { in.aviso("La cámara está ocupada: ciérrala y prueba otra vez"); } break;
            case 3: cierra(); in.fondos.abre(); break;
            case 4: Apps.ir(in, android.provider.AlarmClock.ACTION_SHOW_ALARMS); break;
            case 5: cierra(); in.ajustes.abre(); break;
        }
    }
}
