package com.moonoslinux.inicio;

import java.math.*;

/** Hace las cuentas de la calculadora con decimales exactos: 0,1 + 0,2 da 0,3. No usa nada de Android, para poder probarla sola. */
final class Cuenta {
    static final class Mal extends RuntimeException { Mal(String s) { super(s); } }
    private static final MathContext M = new MathContext(34, RoundingMode.HALF_EVEN); private final String s; private int i;
    private Cuenta(String s) { this.s = s; }

    /** «s» usa . para los decimales y + - * / ( ) %. Lo que quedó a medias al final («5+») se ignora y los paréntesis abiertos se cierran solos. */
    static BigDecimal haz(String s) {
        s = s.replaceAll("[-+*/(.]+$", ""); if (s.isEmpty()) return null; int a = 0; for (char c : s.toCharArray()) a += c == '(' ? 1 : c == ')' ? -1 : 0; StringBuilder b = new StringBuilder(s); while (a-- > 0) b.append(')'); Cuenta q = new Cuenta(b.toString()); BigDecimal r = q.suma(); if (q.i < q.s.length()) throw new Mal("Revisa la cuenta"); return r;
    }
    private char ve() { return i < s.length() ? s.charAt(i) : 0; }
    private BigDecimal suma() {
        BigDecimal a = por(); while (ve() == '+' || ve() == '-') { char o = s.charAt(i++); boolean[] pc = {false}; BigDecimal b = por(pc); if (pc[0]) b = a.multiply(b, M); a = o == '+' ? a.add(b, M) : a.subtract(b, M); } return a;          // 200 + 10 % es 220, como en cualquier calculadora
    }
    private BigDecimal por() { return por(new boolean[1]); }
    /** pc: dice si era solo un porcentaje («10 %»), porque sumado o restado se calcula sobre lo que está antes. */
    private BigDecimal por(boolean[] pc) {
        BigDecimal a = signo(pc); while (ve() == '*' || ve() == '/' || ve() == '(' || Character.isDigit(ve())) { char o = ve(); if (o == '*' || o == '/') i++; BigDecimal b = signo(new boolean[1]); pc[0] = false; if (o == '/') { if (b.signum() == 0) throw new Mal("No se puede dividir por cero"); a = a.divide(b, M); } else a = a.multiply(b, M); if (a.precision() - a.scale() > 400) throw new Mal("El número es demasiado grande"); } return a;
    }
    private BigDecimal signo(boolean[] pc) { if (ve() == '-') { i++; return signo(pc).negate(); } if (ve() == '+') { i++; return signo(pc); } BigDecimal a = num(); while (ve() == '%') { i++; a = a.movePointLeft(2); pc[0] = true; } return a; }
    private BigDecimal num() {
        if (ve() == '(') { i++; BigDecimal a = suma(); if (ve() != ')') throw new Mal("Falta cerrar un paréntesis"); i++; return a; }
        int d = i; while (Character.isDigit(ve()) || ve() == '.') i++; String n = s.substring(d, i); if (n.isEmpty() || n.equals(".")) throw new Mal("Revisa la cuenta"); try { return new BigDecimal(n); } catch (NumberFormatException e) { throw new Mal("Revisa la cuenta"); }
    }
    /** El resultado como se lee: hasta 12 cifras, separado de a miles; los muy grandes o muy chicos, con potencia de diez. */
    static String lee(BigDecimal r, char coma, char mil) {
        if (r.signum() == 0) return "0"; r = r.round(new MathContext(12, RoundingMode.HALF_UP)).stripTrailingZeros(); int e = r.precision() - r.scale() - 1; if (e >= 15 || e < -9) { BigDecimal m = r.movePointLeft(e).stripTrailingZeros(); return m.toPlainString().replace('.', coma).replace("-", "−") + " × 10^" + e; }
        return agrupa(r.toPlainString(), coma, mil).replace("-", "−");
    }
    static String agrupa(String n, char coma, char mil) { boolean neg = n.startsWith("-"); if (neg) n = n.substring(1); int p = n.indexOf('.'); String a = p < 0 ? n : n.substring(0, p), d = p < 0 ? "" : coma + n.substring(p + 1); StringBuilder b = new StringBuilder(); for (int k = 0; k < a.length(); k++) { if (k > 0 && (a.length() - k) % 3 == 0) b.append(mil); b.append(a.charAt(k)); } return (neg ? "-" : "") + b + d; }
    /** La cuenta como se muestra mientras se escribe. */
    static String muestra(String s, char coma, char mil) { StringBuilder b = new StringBuilder(); int k = 0; while (k < s.length()) { char c = s.charAt(k); if (Character.isDigit(c) || c == '.') { int d = k; while (k < s.length() && (Character.isDigit(s.charAt(k)) || s.charAt(k) == '.')) k++; b.append(agrupa(s.substring(d, k), coma, mil)); } else { b.append(c == '*' ? "×" : c == '/' ? "÷" : c == '-' ? "−" : "" + c); k++; } } return b.toString(); }
    /** Agrega una tecla sin dejar que la cuenta quede mal escrita. */
    static String agrega(String s, char c) {
        char u = s.isEmpty() ? 0 : s.charAt(s.length() - 1); boolean op = "+-*/".indexOf(u) >= 0 && u != 0; int ab = 0; for (char x : s.toCharArray()) ab += x == '(' ? 1 : x == ')' ? -1 : 0;
        if (Character.isDigit(c)) { if (u == ')' || u == '%') s += "*"; int d = s.length(); while (d > 0 && (Character.isDigit(s.charAt(d - 1)) || s.charAt(d - 1) == '.')) d--; String n = s.substring(d); if (n.equals("0")) s = s.substring(0, d); else if (n.length() >= 20) return s; return s + c; }
        if (c == '.') { if (u == ')' || u == '%') s += "*"; int d = s.length(); while (d > 0 && (Character.isDigit(s.charAt(d - 1)) || s.charAt(d - 1) == '.')) d--; String n = s.substring(d); return n.contains(".") ? s : n.isEmpty() ? s + "0." : s + "."; }
        if (c == '%') return u == 0 || op || u == '(' || u == '%' ? s : (u == '.' ? s.substring(0, s.length() - 1) : s) + "%";
        if (c == '(') { if (u == '.') s = s.substring(0, s.length() - 1); if (ab > 0 && u != 0 && !op && u != '(') return s + ")"; return u != 0 && !op && u != '(' ? s + "*(" : s + "("; }          // una sola tecla para los dos: abre o cierra según lo que falte
        if (u == '.') { s = s.substring(0, s.length() - 1); }
        if (u == 0 || u == '(') return c == '-' ? s + "-" : s; if (op) { if (c == '-' && (u == '*' || u == '/')) return s + "-"; while (!s.isEmpty() && "+-*/".indexOf(s.charAt(s.length() - 1)) >= 0) s = s.substring(0, s.length() - 1); if (s.isEmpty() || s.endsWith("(")) return c == '-' ? s + "-" : s; } return s + c;
    }
}
