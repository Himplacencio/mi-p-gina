package com.moonoslinux.eclipse;

import android.app.Service;
import android.content.Intent;
import android.os.*;
import android.os.Process;

/** La IA del celular, en un proceso aparte. Se enciende al preguntar y, cuando el chat la suelta, el proceso termina y devuelve toda la memoria. */
public final class Motor extends Service {
    static final int PREGUNTA = 1, PARA = 2, PEDAZO = 3, FIN = 4, FALLA = 5, ABRIENDO = 6;
    interface Quien { void va(byte[] pedazo); }
    private static native String abre(String carpeta, String archivo, int hilos, int memoria);
    private static native void cierra();
    private static native void para();
    private static native float[] escribe(String pedido, int tope, Quien q);

    private HandlerThread hilo; private Handler obra; private Messenger puerta; private boolean abierto; private volatile int turno, parado = -1;
    @Override public void onCreate() {
        hilo = new HandlerThread("motor", Process.THREAD_PRIORITY_DEFAULT); hilo.start(); obra = new Handler(hilo.getLooper());
        puerta = new Messenger(new Handler(Looper.getMainLooper()) { @Override public void handleMessage(Message m) {
            if (m.what == PARA) { parado = turno; if (cargada) para(); return; }
            if (m.what != PREGUNTA) return; Bundle b = m.getData(); Messenger a = m.replyTo; int t = ++turno; obra.post(() -> contesta(b, a, t)); } });
    }
    private static boolean cargada;
    private void manda(Messenger a, int que, int t, String s, byte[] p, float[] n) { Message m = Message.obtain(null, que, t, 0); Bundle b = new Bundle(); if (s != null) b.putString("t", s); if (p != null) b.putByteArray("p", p); if (n != null) b.putFloatArray("n", n); m.setData(b); try { a.send(m); } catch (RemoteException e) { parado = t; if (cargada) para(); } }
    private void contesta(Bundle b, Messenger a, int t) {
        int id = b.getInt("id");
        try {
            if (!cargada) { System.loadLibrary("eclipse"); cargada = true; }
            if (!abierto) { manda(a, ABRIENDO, id, null, null, null); String mal = abre(getApplicationInfo().nativeLibraryDir, b.getString("archivo"), hilos(), 3072); if (mal != null) { manda(a, FALLA, id, mal, null, null); return; } abierto = true; }
            if (parado == t) { manda(a, FIN, id, null, null, null); return; }
            float[] n = escribe(b.getString("pedido"), 512, p -> manda(a, PEDAZO, id, null, p, null)); if (n == null) manda(a, FALLA, id, "la pregunta es muy larga para esta IA", null, null); else manda(a, FIN, id, null, null, n);
        } catch (LinkageError | RuntimeException e) { android.util.Log.e("Eclipse", "motor", e); manda(a, FALLA, id, "este celular no puede usar la IA de adentro", null, null); }
    }
    /** Los núcleos rápidos, entre 2 y 4: usar también los chicos la hace más lenta y gasta más. */
    static int hilos() {
        int n = Runtime.getRuntime().availableProcessors(); int[] v = new int[n]; int min = Integer.MAX_VALUE, max = 0;
        for (int i = 0; i < n; i++) { try (java.io.BufferedReader r = new java.io.BufferedReader(new java.io.FileReader("/sys/devices/system/cpu/cpu" + i + "/cpufreq/cpuinfo_max_freq"))) { v[i] = Integer.parseInt(r.readLine().trim()); } catch (java.io.IOException | RuntimeException e) { v[i] = 0; } if (v[i] > 0) { min = Math.min(min, v[i]); max = Math.max(max, v[i]); } }
        int g = 0; for (int q : v) if (q > min) g++; return max == 0 || max == min ? Math.max(1, Math.min(4, n)) : Math.max(2, Math.min(4, g));
    }
    @Override public IBinder onBind(Intent i) { return puerta.getBinder(); }
    @Override public void onDestroy() { super.onDestroy(); Process.killProcess(Process.myPid()); }
}
