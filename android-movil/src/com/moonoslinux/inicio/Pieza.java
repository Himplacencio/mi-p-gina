package com.moonoslinux.inicio;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Typeface;
import android.graphics.drawable.*;
import android.text.InputType;
import android.text.TextUtils;
import android.util.TypedValue;
import android.view.*;
import android.widget.*;

/** Las piezas con que se arman las apps de MoonOS: letras, tarjetas, botones y campos, todos con el mismo aspecto. */
final class Pieza {
    static final int NOCHE = 0xFF0B0A14, CARTA = 0xFF191823, CAMPO = 0xFF1E1D29, GRIS = 0x99FFFFFF, TENUE = 0x66FFFFFF;
    static TextView texto(Context c, String s, float sp, Typeface t, int color) { TextView v = new TextView(c); v.setText(s); v.setTextSize(TypedValue.COMPLEX_UNIT_SP, sp); v.setTypeface(t); v.setTextColor(color); v.setIncludeFontPadding(false); return v; }
    static TextView linea(Context c, String s, float sp, Typeface t, int color) { TextView v = texto(c, s, sp, t, color); v.setSingleLine(true); v.setEllipsize(TextUtils.TruncateAt.END); return v; }
    static GradientDrawable fondo(int color, float dp) { GradientDrawable g = new GradientDrawable(); g.setColor(color); g.setCornerRadius(U.dp(dp)); return g; }
    /** Un fondo que se ilumina al tocarlo. */
    static Drawable toque(int color, float dp) { return new RippleDrawable(ColorStateList.valueOf(0x2EFFFFFF), color == 0 ? null : fondo(color, dp), fondo(-1, dp)); }
    static void toca(View v, int color, float dp, Runnable r) { v.setBackground(toque(color, dp)); v.setDefaultFocusHighlightEnabled(false); if (r != null) v.setOnClickListener(x -> { x.performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); r.run(); }); }
    /** Un ícono que se toca; lo que dice «que» lo lee en voz alta el celular a quien lo necesita. */
    static ImageView icono(Context c, int id, String que, Runnable r) { ImageView v = new ImageView(c); v.setImageDrawable(c.getDrawable(id).mutate()); v.setImageTintList(ColorStateList.valueOf(-1)); v.setScaleType(ImageView.ScaleType.FIT_CENTER); int m = U.r(12); v.setPadding(m, m, m, m); v.setContentDescription(que); v.setMinimumWidth(U.r(46)); v.setMinimumHeight(U.r(46)); toca(v, 0, 23, r); v.setLayoutParams(new LinearLayout.LayoutParams(U.r(46), U.r(46))); return v; }
    static void cambia(ImageView v, int id, String que) { v.setImageDrawable(v.getContext().getDrawable(id).mutate()); v.setContentDescription(que); }
    /** El círculo de color con un dibujo, a la izquierda de una fila. */
    static ImageView dibujo(Context c, int id, int fondo, int color) { ImageView v = new ImageView(c); v.setImageDrawable(c.getDrawable(id).mutate()); v.setImageTintList(ColorStateList.valueOf(color)); int m = U.r(10); v.setPadding(m, m, m, m); v.setBackground(fondo(fondo, 14)); v.setLayoutParams(new LinearLayout.LayoutParams(U.r(42), U.r(42))); return v; }
    static EditText campo(Context c, String pista) {
        EditText e = new EditText(c); e.setBackground(fondo(CAMPO, 22)); e.setHint(pista); e.setHintTextColor(TENUE); e.setTextColor(-1); e.setTypeface(U.media); e.setTextSize(TypedValue.COMPLEX_UNIT_SP, 15.5f); e.setSingleLine(true); e.setInputType(InputType.TYPE_CLASS_TEXT); e.setPadding(U.r(18), 0, U.r(18), 0); e.setGravity(Gravity.CENTER_VERTICAL); e.setImeOptions(android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI | android.view.inputmethod.EditorInfo.IME_FLAG_NO_FULLSCREEN | android.view.inputmethod.EditorInfo.IME_ACTION_DONE); e.setDefaultFocusHighlightEnabled(false); return e;
    }
    static TextView boton(Context c, String s, int fondo, int color, Runnable r) { TextView v = texto(c, s, 14.5f, U.semi, color); v.setGravity(Gravity.CENTER); v.setPadding(U.r(20), 0, U.r(20), 0); toca(v, fondo, 22, r); return v; }
    static LinearLayout fila(Context c) { LinearLayout l = new LinearLayout(c); l.setGravity(Gravity.CENTER_VERTICAL); return l; }
    static LinearLayout columna(Context c) { LinearLayout l = new LinearLayout(c); l.setOrientation(LinearLayout.VERTICAL); return l; }
    static LinearLayout.LayoutParams lp(int an, int al, float peso, int iz, int ar, int de, int ab) { LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(an, al, peso); p.setMargins(U.r(iz), U.r(ar), U.r(de), U.r(ab)); return p; }
    static LinearLayout.LayoutParams lp(int an, int al, float peso) { return new LinearLayout.LayoutParams(an, al, peso); }
    /** Un mensaje grande al centro, para cuando no hay nada que mostrar. */
    static View vacio(Context c, int id, String s, String d) { LinearLayout l = columna(c); l.setGravity(Gravity.CENTER); ImageView i = new ImageView(c); i.setImageDrawable(c.getDrawable(id).mutate()); i.setImageTintList(ColorStateList.valueOf(0x55FFFFFF)); l.addView(i, U.r(56), U.r(56)); TextView t = texto(c, s, 17, U.semi, -1); t.setGravity(Gravity.CENTER); l.addView(t, lp(-1, -2, 0, 32, 16, 32, 0)); TextView q = texto(c, d, 14, U.normal, GRIS); q.setGravity(Gravity.CENTER); q.setLineSpacing(U.dp(3), 1); l.addView(q, lp(-1, -2, 0, 40, 8, 40, 60)); return l; }
}

/** El interruptor de MoonOS. */
final class Palanca extends View {
    private final android.graphics.Paint p = U.pinta(-1); private final android.graphics.RectF t = new android.graphics.RectF(); private final Resorte pos;
    Palanca(Context c, boolean si) { super(c); pos = new Resorte(si ? 1 : 0, 320, .8f, x -> invalidate()); setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO); setLayoutParams(new LinearLayout.LayoutParams(U.r(50), U.r(30))); }
    void pon(boolean si) { pos.a(si ? 1 : 0); }
    @Override protected void onDraw(android.graphics.Canvas c) { float w = getWidth(), h = getHeight(), k = pos.x, r = h / 2 - U.dp(3.4f), e = Math.min(U.dp(4), Math.abs(pos.v) * U.dp(.7f)), x = h / 2 + U.lim(k, -.06f, 1.06f) * (w - h); t.set(0, 0, w, h); p.setColor(U.mezcla(0x30FFFFFF, 0xFF8F7BFF, k)); c.drawRoundRect(t, h / 2, h / 2, p); t.set(x - r - e, h / 2 - r, x + r + e, h / 2 + r); p.setColor(-1); c.drawRoundRect(t, r, r, p); }
}
