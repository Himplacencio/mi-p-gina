package com.moonoslinux.eclipse;

import android.app.ActivityManager;
import android.app.DownloadManager;
import android.content.Context;
import android.content.SharedPreferences;
import android.database.Cursor;
import android.net.Uri;
import java.io.*;
import java.security.MessageDigest;

/** La IA que se baja una vez: Qwen3.5 2B (Apache 2.0), comprimida a 1 GB. La baja Android y se revisa su huella antes de usarla. */
final class Modelo {
    static final String NOMBRE = "eclipse-qwen3.5-2b.gguf", HUELLA = "dbcf28421dece9c86884f9da5a2291c8214be7920623f1fcb663ed8f58b38ccb"; static final long PESO = 966533376L;
    static final String DE = "https://huggingface.co/unsloth/Qwen3.5-2B-GGUF/resolve/f6d5376be1edb4d416d56da11e5397a961aca8ae/Qwen3.5-2B-UD-Q2_K_XL.gguf";
    private final Context c; private final SharedPreferences p; private boolean revisando; String mal;
    Modelo(Context c) { this.c = c.getApplicationContext(); p = c.getSharedPreferences("eclipse", Context.MODE_PRIVATE); }
    File archivo() { File d = c.getExternalFilesDir("ia"); return new File(d == null ? c.getFilesDir() : d, NOMBRE); }
    boolean listo() { return p.getBoolean("modelo", false) && archivo().length() == PESO; }
    boolean bajando() { return p.getLong("bajada", -1) >= 0; }
    static float memoria(Context c) { ActivityManager.MemoryInfo m = new ActivityManager.MemoryInfo(); ((ActivityManager) c.getSystemService(Context.ACTIVITY_SERVICE)).getMemoryInfo(m); return m.totalMem / 1e9f; }
    /** Falta de espacio, dicha en palabras; null si alcanza. */
    String baja(boolean datos) {
        mal = null; File f = archivo(); if (f.getParentFile() == null || f.getParentFile().getUsableSpace() < PESO + 300_000_000L) return "Falta espacio: libera al menos 1,3 GB y prueba otra vez."; f.delete(); p.edit().putBoolean("modelo", false).apply();
        DownloadManager.Request r = new DownloadManager.Request(Uri.parse(DE)).setTitle("Eclipse: la IA de tu celular").setAllowedOverMetered(datos).setAllowedOverRoaming(false).setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE).setDestinationInExternalFilesDir(c, "ia", NOMBRE);
        try { p.edit().putLong("bajada", dm().enqueue(r)).apply(); return null; } catch (RuntimeException e) { return "Este celular tiene apagadas las descargas de Android."; }
    }
    private DownloadManager dm() { return (DownloadManager) c.getSystemService(Context.DOWNLOAD_SERVICE); }
    void cancela() { long id = p.getLong("bajada", -1); if (id >= 0) dm().remove(id); p.edit().remove("bajada").apply(); }
    void borra() { cancela(); archivo().delete(); p.edit().putBoolean("modelo", false).apply(); }
    /** Cómo va: de 0 a 1 bajando, 2 revisando, 3 esperando el Wi-Fi, -1 nada (y «mal» dice por qué, si falló). */
    float va(Runnable cambio) {
        long id = p.getLong("bajada", -1); if (id < 0) return -1; if (revisando) return 2;
        try (Cursor q = dm().query(new DownloadManager.Query().setFilterById(id))) {
            if (q == null || !q.moveToFirst()) { p.edit().remove("bajada").apply(); return -1; }
            int e = q.getInt(q.getColumnIndexOrThrow(DownloadManager.COLUMN_STATUS)); long n = q.getLong(q.getColumnIndexOrThrow(DownloadManager.COLUMN_BYTES_DOWNLOADED_SO_FAR));
            if (e == DownloadManager.STATUS_FAILED) { cancela(); mal = "La descarga falló. Revisa tu internet y prueba otra vez."; return -1; }
            if (e == DownloadManager.STATUS_SUCCESSFUL) { revisando = true; new Thread(() -> { boolean b = igual(); new android.os.Handler(android.os.Looper.getMainLooper()).post(() -> { revisando = false; if (b) p.edit().putBoolean("modelo", true).remove("bajada").apply(); else { borra(); mal = "El archivo llegó dañado y se borró. Prueba otra vez."; } cambio.run(); }); }, "huella").start(); return 2; }
            if (e == DownloadManager.STATUS_PAUSED && q.getInt(q.getColumnIndexOrThrow(DownloadManager.COLUMN_REASON)) == DownloadManager.PAUSED_QUEUED_FOR_WIFI) return 3; return Math.min(1, n / (float) PESO);
        }
    }
    private boolean igual() {
        File f = archivo(); if (f.length() != PESO) return false;
        try (InputStream i = new FileInputStream(f)) { MessageDigest d = MessageDigest.getInstance("SHA-256"); byte[] b = new byte[1 << 20]; int n; while ((n = i.read(b)) > 0) d.update(b, 0, n); StringBuilder s = new StringBuilder(); for (byte x : d.digest()) s.append(String.format("%02x", x)); return HUELLA.contentEquals(s); } catch (IOException | java.security.NoSuchAlgorithmException e) { return false; }
    }
}
