package com.moonoslinux.inicio;

import android.view.Choreographer;
import java.util.*;

/** Solo para grabar: el tiempo avanza cuando se le pide, así cada cuadro sale parejo aunque dibujarlo demore. */
final class Reloj {
    static long ns = 100_000_000_000L, base; private static final Reloj YO = new Reloj(); private final ArrayList<Choreographer.FrameCallback> cola = new ArrayList<>();
    static Reloj yo() { return YO; }
    static long ms() { return ns / 1_000_000; }
    static long ahora() { return base + ns / 1_000_000 - 100_000; }
    static Calendar cal() { Calendar c = Calendar.getInstance(TimeZone.getDefault()); c.setTimeInMillis(ahora()); return c; }
    void postFrameCallback(Choreographer.FrameCallback c) { if (!cola.contains(c)) cola.add(c); }
    void removeFrameCallback(Choreographer.FrameCallback c) { cola.remove(c); }
    static void paso(double s) { ns += Math.round(s * 1e9); ArrayList<Choreographer.FrameCallback> v = new ArrayList<>(YO.cola); YO.cola.clear(); for (Choreographer.FrameCallback c : v) c.doFrame(ns); }
}
