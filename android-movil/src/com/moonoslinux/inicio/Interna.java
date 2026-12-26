package com.moonoslinux.inicio;

import android.view.*;
import android.widget.*;

/** Una app de MoonOS: vive adentro de una ventana (Ventana) y no sale a Android. */
abstract class Interna {
    final Inicio in; final LinearLayout raiz; private LinearLayout cab; TextView titulo; ImageView atras;
    Interna(Inicio in) { this.in = in; raiz = Pieza.columna(in); raiz.setBackgroundColor(Pieza.NOCHE); raiz.setFocusableInTouchMode(true); }
    /** El título grande de arriba, con sus botones a la derecha. */
    LinearLayout cabecera(String s, View... botones) {
        cab = Pieza.fila(in); cab.setPadding(U.r(20), 0, U.r(8), 0); atras = Pieza.icono(in, R.drawable.ic_vuelve, "Volver", () -> in.atras()); atras.setVisibility(View.GONE); cab.addView(atras, Pieza.lp(U.r(46), U.r(46), 0, -12, 0, 0, 0)); titulo = Pieza.linea(in, s, 25, U.negrita, -1); cab.addView(titulo, Pieza.lp(0, -2, 1)); for (View b : botones) cab.addView(b); raiz.addView(cab, Pieza.lp(-1, U.r(60), 0)); return cab;
    }
    void titulo(String s, boolean vuelve) { titulo.setText(s); atras.setVisibility(vuelve ? View.VISIBLE : View.GONE); }
    void bordes(int arriba, int abajo) { if (raiz.getPaddingTop() != arriba || raiz.getPaddingBottom() != abajo) raiz.setPadding(0, arriba, 0, abajo); }
    /** Volver un paso adentro de la app. Si no hay a dónde volver, se va al inicio. */
    boolean atras() { return false; }
    /** Se cerró el teclado. */
    void sinTeclado() { }
    /** Queda adelante (puede llamarse más de una vez seguida). */
    void muestra() { }
    /** Deja de estar adelante: aquí se guarda lo que esté a medias. */
    void oculta() { }
    /** Cambió la lista de apps: se agregó o se quitó una, o llegaron sus íconos. */
    void cambiaron() { }
    /** Se cierra del todo. */
    void termina() { }
}
