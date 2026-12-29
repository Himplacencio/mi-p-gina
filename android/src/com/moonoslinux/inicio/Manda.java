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
 * y la nuestra le deja el lugar hasta el próximo cambio, que es cuando la devuelve. En Android 11 siempre dice que lo presta, así que ahí no se sabe.
 *
 * Pedirlo cuando ya es nuestro no es gratis: Android da la barra por visible un instante. Por eso no se pregunta si el cambio lo causamos nosotros
 * (el teclado, volver al inicio, esconder la barra), y mientras se pregunta no se le hace caso a lo que diga de ella («probando»). Y aunque no la
 * preste, desde Android 14 la pregunta cuenta como pedirle que la muestre: hay que volver a pedir que la esconda, o se queda puesta después.
 *
 * El «no» llega ahí mismo, antes de que la pregunta termine («pidiendo»). Si llega más tarde, fue otra orden nuestra la que la interrumpió: no dice nada
 * de quién la maneja, y pedirle algo a Android en ese momento cierra la app.
 */
final class Manda implements WindowInsetsController.OnControllableInsetsChangedListener, WindowInsetsAnimationControlListener {
    private final Activity in; private final BooleanSupplier vale; private final Consumer<Boolean> dice; private final Handler mano = new Handler(Looper.getMainLooper()); private final Runnable mira = this::mira, listo = () -> { probando = false; }; private boolean puesto, pidiendo, negada; private long nuestro, desde;
    boolean ajena, probando;          // ajena: la está mostrando Android
    Manda(Activity in, BooleanSupplier vale, Consumer<Boolean> dice) { this.in = in; this.vale = vale; this.dice = dice; }
    void empieza() { WindowInsetsController k = in.getWindow().getInsetsController(); if (puesto || k == null) return; puesto = true; causa(); k.addOnControllableInsetsChangedListener(this); }
    /** Lo que viene ahora lo causamos nosotros. */
    void causa() { nuestro = SystemClock.uptimeMillis(); }
    void olvida() { causa(); mano.removeCallbacks(mira); ajena = false; }
    private void pronto(long ms) { mano.removeCallbacks(mira); mano.postDelayed(mira, ms); }
    @Override public void onControllableInsetsChanged(WindowInsetsController k, int tipos) { if (probando || !vale.getAsBoolean()) return; long ya = SystemClock.uptimeMillis(); if (ajena) { if (ya - desde > 300) pone(false); else pronto(500); } else if (ya - nuestro > 900) pronto(60); }
    private void mira() { WindowInsetsController k = in.getWindow().getInsetsController(); if (k == null || !vale.getAsBoolean()) return; probando = true; mano.removeCallbacks(listo); mano.postDelayed(listo, 500); pidiendo = true; negada = false; k.controlWindowInsetsAnimation(WindowInsets.Type.statusBars(), 0, null, null, this); pidiendo = false; if (negada) { k.hide(WindowInsets.Type.statusBars()); pone(true); } }
    @Override public void onReady(WindowInsetsAnimationController c, int tipos) { c.finish(false); pone(false); }          // es nuestra: sigue escondida
    @Override public void onFinished(WindowInsetsAnimationController c) { }
    @Override public void onCancelled(WindowInsetsAnimationController c) { if (c != null) return; mano.removeCallbacks(listo); probando = false; if (pidiendo) negada = true; else pronto(900); }
    private void pone(boolean s) { mano.removeCallbacks(mira); if (s) { pronto(10000); desde = SystemClock.uptimeMillis(); } if (s == ajena) return; ajena = s; causa(); U.nota(s ? "Android muestra su barra" : "Android devolvió su barra"); dice.accept(s); }          // si pasa mucho rato sin que avise que la devolvió, se vuelve a preguntar
}
