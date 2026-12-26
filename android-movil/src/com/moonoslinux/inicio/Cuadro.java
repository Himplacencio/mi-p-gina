package com.moonoslinux.inicio;

import android.graphics.Color;
import android.view.*;
import android.widget.*;
import java.util.function.Consumer;

/** Las preguntas de MoonOS: confirmar algo o escribir un nombre. Es una vista propia: las ventanas de Android mostrarían sus barras. */
final class Cuadro extends FrameLayout {
    private final Inicio in; private LinearLayout carta; private EditText campo; boolean abierta; private final Resorte ap;
    Cuadro(Inicio in) { super(in); this.in = in; setVisibility(GONE); setDefaultFocusHighlightEnabled(false); ap = new Resorte(0, 330, .86f, x -> { setBackgroundColor(Color.argb((int) (150 * U.lim(x)), 7, 6, 13)); if (carta != null) { carta.setAlpha(U.lim(x * 1.4f)); carta.setScaleX(.9f + .1f * x); carta.setScaleY(.9f + .1f * x); } if (!abierta && x <= .002f) { setVisibility(GONE); removeAllViews(); carta = null; campo = null; } }); setOnClickListener(v -> cierra()); }
    private void arma(String t, String d, String no, String si, int color, Runnable r) {
        removeAllViews(); campo = null; carta = Pieza.columna(in); carta.setBackground(Pieza.fondo(0xFF1B1A26, 28)); carta.setPadding(U.r(24), U.r(24), U.r(24), U.r(18)); carta.setClickable(true); TextView a = Pieza.texto(in, t, 19, U.semi, -1); a.setLineSpacing(U.dp(2), 1); carta.addView(a, Pieza.lp(-1, -2, 0));
        if (d != null) { TextView b = Pieza.texto(in, d, 14.5f, U.normal, Pieza.GRIS); b.setLineSpacing(U.dp(3), 1); b.setMaxLines(14); b.setMovementMethod(new android.text.method.ScrollingMovementMethod()); carta.addView(b, Pieza.lp(-1, -2, 0, 0, 10, 0, 0)); }
        LinearLayout f = Pieza.fila(in); f.setGravity(Gravity.END); if (no != null) f.addView(Pieza.boton(in, no, 0, 0xCCFFFFFF, this::cierra), Pieza.lp(-2, U.r(44), 0)); f.addView(Pieza.boton(in, si, color, -1, r), Pieza.lp(-2, U.r(44), 0, 6, 0, 0, 0)); carta.addView(f, Pieza.lp(-1, -2, 0, 0, 22, 0, 0));
        FrameLayout.LayoutParams p = new FrameLayout.LayoutParams(Math.min(in.raiz.getWidth() - U.r(48), U.r(400)), -2, Gravity.CENTER); addView(carta, p); acomoda(); abierta = true; setVisibility(VISIBLE); ap.fija(0); ap.a(1);
    }
    void pregunta(String t, String d, String si, boolean peligro, Runnable r) { in.teclado(false); arma(t, d, "Cancelar", si, peligro ? U.ROJO : 0xFF7C68F0, () -> { cierra(); r.run(); }); }
    void dice(String t, String d) { in.teclado(false); arma(t, d, null, "Entendido", 0xFF7C68F0, this::cierra); }
    /** Pide un texto. «revisa» devuelve qué está mal, o null si sirve. */
    void escribe(String t, String antes, String si, java.util.function.Function<String, String> revisa, Consumer<String> r) {
        TextView mal = Pieza.texto(in, "", 13, U.media, 0xFFFF8A97); Runnable listo = () -> { String s = campo.getText().toString().trim(), m = revisa.apply(s); if (m != null) { mal.setText(m); return; } cierra(); r.accept(s); };
        arma(t, null, "Cancelar", si, 0xFF7C68F0, listo); campo = Pieza.campo(in, ""); campo.setBackground(Pieza.fondo(0xFF2F2C42, 22)); campo.setText(antes); campo.setContentDescription(t); int p = antes.lastIndexOf('.'); campo.setSelection(0, p > 0 ? p : antes.length()); campo.setOnEditorActionListener((v, a, e) -> { listo.run(); return true; }); carta.addView(campo, 1, Pieza.lp(-1, U.r(48), 0, 0, 16, 0, 0)); carta.addView(mal, 2, Pieza.lp(-1, -2, 0, 6, 8, 0, 0)); campo.requestFocus(); in.abreTeclado(campo);
    }
    void pista(String s) { if (campo != null) campo.setHint(s); }
    /** Lo que ya venía escrito queda elegido entero (un archivo deja afuera su «.txt»; un nombre no). */
    void entero() { if (campo != null) campo.selectAll(); }
    void cierra() { if (!abierta) return; abierta = false; in.teclado(false); ap.a(0); }
    void acomoda() { setPadding(0, Math.round(in.arriba), 0, Math.round(in.teclado)); }
}
