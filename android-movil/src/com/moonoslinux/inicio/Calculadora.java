package com.moonoslinux.inicio;

import android.text.TextUtils;
import android.view.*;
import android.widget.*;
import java.math.BigDecimal;
import java.text.DecimalFormatSymbols;
import java.util.Locale;

/** La calculadora: el resultado aparece mientras se escribe la cuenta. */
final class Calculadora extends Interna {
    private String s = U.pref.getString("calculo", ""); private boolean lista; private final TextView cuenta, res, antes; private final HorizontalScrollView corre; private final char coma, mil;
    Calculadora(Inicio in) {
        super(in); DecimalFormatSymbols f = DecimalFormatSymbols.getInstance(Locale.getDefault()); coma = f.getDecimalSeparator() == '.' ? '.' : ','; mil = coma == '.' ? ',' : '.';
        cabecera("Calculadora", Pieza.icono(in, R.drawable.ic_copiar, "Copiar el resultado", this::copia)); LinearLayout p = Pieza.columna(in); p.setGravity(Gravity.BOTTOM | Gravity.END); p.setPadding(U.r(26), 0, U.r(26), U.r(14)); antes = Pieza.linea(in, "", 16, U.normal, Pieza.TENUE); antes.setGravity(Gravity.END); p.addView(antes, Pieza.lp(-1, -2, 0, 0, 0, 0, 14)); corre = new HorizontalScrollView(in); corre.setHorizontalScrollBarEnabled(false); corre.setFillViewport(true); cuenta = Pieza.texto(in, "", 30, U.media, 0xCCFFFFFF); cuenta.setSingleLine(true); cuenta.setGravity(Gravity.END); corre.addView(cuenta, new FrameLayout.LayoutParams(-1, -2)); p.addView(corre, Pieza.lp(-1, -2, 0)); res = Pieza.linea(in, "0", 54, U.semi, -1); res.setGravity(Gravity.END); res.setAutoSizeTextTypeUniformWithConfiguration(20, 54, 1, android.util.TypedValue.COMPLEX_UNIT_SP); p.addView(res, Pieza.lp(-1, U.r(72), 0, 0, 10, 0, 0)); raiz.addView(p, Pieza.lp(-1, 0, 1));
        String[][] t = {{"C", "( )", "%", "÷"}, {"7", "8", "9", "×"}, {"4", "5", "6", "−"}, {"1", "2", "3", "+"}, {"0", "" + coma, "<", "="}}; LinearLayout g = Pieza.columna(in); g.setPadding(U.r(14), 0, U.r(14), U.r(6));
        for (String[] q : t) { LinearLayout l = Pieza.fila(in); for (String k : q) l.addView(tecla(k), Pieza.lp(0, -1, 1, 5, 5, 5, 5)); g.addView(l, Pieza.lp(-1, 0, 1)); } raiz.addView(g, Pieza.lp(-1, 0, 1.55f)); pinta();
    }
    private View tecla(String k) {
        boolean op = "÷×−+".contains(k), ar = "C( )%".contains(k); int f = k.equals("=") ? 0xFF7C68F0 : op ? 0xFF2D2850 : ar ? 0xFF2A2935 : 0xFF17161F; String que = k.equals("C") ? "Borrar todo" : k.equals("<") ? "Borrar" : k.equals("( )") ? "Paréntesis" : k.equals("÷") ? "Dividir" : k.equals("×") ? "Por" : k.equals("−") ? "Menos" : k.equals("+") ? "Más" : k.equals("=") ? "Igual" : k;
        if (k.equals("<")) { ImageView v = new ImageView(in); v.setImageDrawable(in.getDrawable(R.drawable.ic_retroceso).mutate()); v.setImageTintList(android.content.res.ColorStateList.valueOf(-1)); v.setScaleType(ImageView.ScaleType.CENTER_INSIDE); int m = U.r(14); v.setPadding(m, m, m, m); v.setContentDescription(que); Pieza.toca(v, f, 24, () -> pulsa('<')); v.setOnLongClickListener(x -> { pulsa('C'); return true; }); return v; }
        TextView v = Pieza.texto(in, k, k.equals("( )") ? 22 : 27, U.media, op ? U.LILA : -1); v.setGravity(Gravity.CENTER); v.setContentDescription(que); Pieza.toca(v, f, 24, () -> pulsa(k.equals("( )") ? '(' : k.equals("÷") ? '/' : k.equals("×") ? '*' : k.equals("−") ? '-' : k.equals("" + coma) ? '.' : k.charAt(0))); return v;
    }
    void pulsa(char c) {
        if (c == '=') { try { BigDecimal r = Cuenta.haz(s); if (r == null) return; antes.setText(Cuenta.muestra(s, coma, mil) + " ="); String n = r.round(new java.math.MathContext(15, java.math.RoundingMode.HALF_UP)).stripTrailingZeros().toPlainString(); if (n.length() > 24) { res.setText(Cuenta.lee(r, coma, mil)); s = ""; lista = true; cuenta.setText(""); guarda(); return; } s = n; lista = true; } catch (Cuenta.Mal e) { res.setText(e.getMessage()); return; } pinta(); return; }
        if (c == 'C') { if (s.isEmpty()) antes.setText(""); s = ""; } else if (c == '<') s = s.isEmpty() ? "" : lista ? "" : s.substring(0, s.length() - 1); else { if (lista && (Character.isDigit(c) || c == '.')) s = ""; s = Cuenta.agrega(s, c); } lista = false; pinta();
    }
    private void pinta() {
        guarda(); cuenta.setText(lista ? "" : Cuenta.muestra(s, coma, mil)); corre.post(() -> corre.fullScroll(View.FOCUS_RIGHT)); try { BigDecimal r = Cuenta.haz(s); res.setText(r == null ? "0" : Cuenta.lee(r, coma, mil)); } catch (Cuenta.Mal e) { res.setText(e.getMessage().startsWith("No se") ? e.getMessage() : "…"); } res.setTextColor(lista || s.isEmpty() ? -1 : 0xE6FFFFFF);
    }
    private void guarda() { U.pref.edit().putString("calculo", s).apply(); }
    private void copia() { in.getSystemService(android.content.ClipboardManager.class).setPrimaryClip(android.content.ClipData.newPlainText("Resultado", res.getText())); in.aviso("Copiado"); }
    String resultado() { return res.getText().toString(); }
}
