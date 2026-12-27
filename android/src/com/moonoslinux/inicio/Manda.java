package com.moonoslinux.inicio;

import android.app.Activity;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.view.*;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;

/**
 * ¿Quién maneja la barra de Android? Cuando se asoma un aviso, Android muestra su barra por su cuenta y a la app no le dice que se ve: quedaba mezclada
 * con la nuestra. Lo que sí avisa es que algo cambió en quién la maneja, sin decir qué. Ahí se le pide el control: si no lo presta, la está mostrando él,
 * y la nuestra le deja el lugar hasta que la devuelva. Solo existe desde Android 11.
 *
 * Pedirlo cuando ya es nuestro no es gratis: Android da la barra por visible un instante. Por eso no se pregunta si el cambio lo causamos nosotros
 * (el teclado, volver al inicio, esconder la barra), y mientras se pregunta no se le hace caso a lo que diga de ella («probando»).
 */
final class Manda implements WindowInsetsController.OnControllableInsetsChangedListener, WindowInsetsAnimationControlListener {
    private final Activity in; private final BooleanSupplier vale; private final Consumer<Boolean> dice; private final Handler mano = new Handler(Looper.getMainLooper()); private final Runnable mira = this::mira, listo = () -> { probando = false; }; private boolean puesto; private long nuestro;
    boolean ajena, probando;          // ajena: la está mostrando Android
    Manda(Activity in, BooleanSupplier vale, Consumer<Boolean> dice) { this.in = in; this.vale = vale; this.dice = dice; }
    void empieza() { WindowInsetsController k = in.getWindow().getInsetsController(); if (puesto || k == null) return; puesto = true; causa(); k.addOnControllableInsetsChangedListener(this); }
    /** Lo que viene ahora lo causamos nosotros. */
    void causa() { nuestro = SystemClock.uptimeMillis(); }
    void olvida() { causa(); mano.removeCallbacks(mira); ajena = false; }
    private void pronto(long ms) { mano.removeCallbacks(mira); mano.postDelayed(mira, ms); }
    @Override public void onControllableInsetsChanged(WindowInsetsController k, int tipos) { android.util.Log.i("MoonOS", "la barra cambió de manos: ajena=" + ajena + " probando=" + probando + " vale=" + vale.getAsBoolean() + " hace=" + (SystemClock.uptimeMillis() - nuestro)); if (!probando && vale.getAsBoolean() && (ajena || SystemClock.uptimeMillis() - nuestro > 900)) pronto(60); }
    private void mira() { WindowInsetsController k = in.getWindow().getInsetsController(); if (k == null || !vale.getAsBoolean()) return; probando = true; mano.removeCallbacks(listo); mano.postDelayed(listo, 500); k.controlWindowInsetsAnimation(WindowInsets.Type.statusBars(), 0, null, null, this); }
    @Override public void onReady(WindowInsetsAnimationController c, int tipos) { c.finish(false); pone(false); }          // es nuestra: sigue escondida
    @Override public void onFinished(WindowInsetsAnimationController c) { }
    @Override public void onCancelled(WindowInsetsAnimationController c) { if (c == null) { mano.removeCallbacks(listo); probando = false; pone(true); } }
    private void pone(boolean s) { if (s) pronto(12000); if (s == ajena) return; ajena = s; causa(); U.nota(s ? "Android muestra su barra" : "Android devolvió su barra"); dice.accept(s); }          // por si no avisa al devolverla, se vuelve a preguntar
}
