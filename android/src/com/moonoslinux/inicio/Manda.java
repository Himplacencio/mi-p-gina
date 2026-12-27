package com.moonoslinux.inicio;

import android.app.Activity;
import android.os.Handler;
import android.os.Looper;
import android.view.*;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;

/**
 * ¿Quién maneja la barra de Android? Cuando se asoma un aviso o abren su panel, Android muestra su barra por su cuenta y a la app no le dice que se
 * ve: quedaba mezclada con la nuestra. Lo que sí avisa es que algo cambió en quién la maneja. Ahí se le pide el control un instante, sin mover nada:
 * si no lo presta, la está mostrando él, y la nuestra le deja el lugar hasta que la devuelva. Solo existe desde Android 11.
 */
final class Manda implements WindowInsetsController.OnControllableInsetsChangedListener, WindowInsetsAnimationControlListener {
    private final Activity in; private final BooleanSupplier vale; private final Consumer<Boolean> dice; private final Handler mano = new Handler(Looper.getMainLooper()); private final Runnable mira = this::mira; private boolean puesto;
    boolean ajena;          // la tiene Android
    Manda(Activity in, BooleanSupplier vale, Consumer<Boolean> dice) { this.in = in; this.vale = vale; this.dice = dice; }
    void empieza() { WindowInsetsController k = in.getWindow().getInsetsController(); if (puesto || k == null) return; puesto = true; k.addOnControllableInsetsChangedListener(this); }
    void olvida() { mano.removeCallbacks(mira); ajena = false; }
    private void pronto(long ms) { mano.removeCallbacks(mira); mano.postDelayed(mira, ms); }
    private void mira() { WindowInsetsController k = in.getWindow().getInsetsController(); if (k != null && vale.getAsBoolean()) k.controlWindowInsetsAnimation(WindowInsets.Type.statusBars(), 0, null, null, this); }
    @Override public void onControllableInsetsChanged(WindowInsetsController k, int tipos) { pronto(40); }
    @Override public void onReady(WindowInsetsAnimationController c, int tipos) { c.finish(false); pone(false); }          // la tenemos nosotros: sigue escondida
    @Override public void onFinished(WindowInsetsAnimationController c) { }
    @Override public void onCancelled(WindowInsetsAnimationController c) { if (c == null) pone(true); }
    private void pone(boolean s) { if (s) pronto(6000); if (s == ajena || !vale.getAsBoolean()) return; ajena = s; U.nota(s ? "Android muestra su barra" : "Android devolvió su barra"); dice.accept(s); }          // por si no avisa al devolverla, se vuelve a mirar
}
