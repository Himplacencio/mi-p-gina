package com.moonoslinux.inicio;

import java.math.BigDecimal;

/** Lo que se puede probar sin celular: las cuentas de la calculadora. */
public class Pruebas {
    static int mal; static void es(String que, String da, String debe) { if (!debe.equals(da)) { mal++; System.out.println("MAL " + que + ": da «" + da + "» y debe ser «" + debe + "»"); } }
    static String haz(String s) { try { BigDecimal r = Cuenta.haz(s); return r == null ? "nada" : Cuenta.lee(r, ',', '.'); } catch (Cuenta.Mal e) { return "! " + e.getMessage(); } }
    static String teclas(String s) { String r = ""; for (char c : s.toCharArray()) r = Cuenta.agrega(r, c); return r; }
    public static void main(String[] a) {
        String[][] c = {{"0.1+0.2", "0,3"}, {"1+2*3", "7"}, {"(1+2)*3", "9"}, {"200+10%", "220"}, {"200-10%", "180"}, {"200*10%", "20"}, {"50%", "0,5"}, {"100+10%*2", "100,2"}, {"1/3", "0,333333333333"}, {"2/3", "0,666666666667"}, {"5/0", "! No se puede dividir por cero"}, {"5+", "5"}, {"(5+3", "8"}, {"", "nada"}, {"-", "nada"}, {"-5+2", "−3"}, {"5*-3", "−15"}, {"--5", "5"}, {"1234567.891", "1.234.567,891"}, {"999999999999*999999999999", "9,99999999998 × 10^23"}, {"0.0000000001", "1 × 10^-10"}, {"0.001", "0,001"}, {"10/4", "2,5"}, {"2(3)", "6"}, {"1000000*1000000", "1.000.000.000.000"}, {"100/3*3", "100"}, {"7-7", "0"}, {"5.", "5"}, {"(", "nada"}, {"8/(4-4)", "! No se puede dividir por cero"}};
        for (String[] x : c) es(x[0], haz(x[0]), x[1]);
        String[][] t = {{"007", "7"}, {"0.5", "0.5"}, {".5", "0.5"}, {"5++3", "5+3"}, {"5+*3", "5*3"}, {"5*-3", "5*-3"}, {"5*-+3", "5+3"}, {"1.2.3", "1.23"}, {"(5+3(", "(5+3)"}, {"5(", "5*("}, {"%5", "5"}, {"5%5", "5%*5"}, {"*5", "5"}, {"-5", "-5"}, {"5.+3", "5+3"}, {"(-5(", "(-5)"}, {"((5(", "((5)"}, {"5%%", "5%"}, {"(*", "("}};
        for (String[] x : t) es("teclas " + x[0], teclas(x[0]), x[1]);
        es("muestra", Cuenta.muestra("12345.6*-2", ',', '.'), "12.345,6×−2");
        java.util.Random z = new java.util.Random(7); String k = "0123456789.+-*/(%"; for (int i = 0; i < 60000; i++) { String s = ""; int n = 1 + z.nextInt(14); for (int j = 0; j < n; j++) s = Cuenta.agrega(s, k.charAt(z.nextInt(k.length()))); try { BigDecimal r = Cuenta.haz(s); if (r != null) Cuenta.lee(r, ',', '.'); } catch (Cuenta.Mal e) { if (e.getMessage().startsWith("Revisa") || e.getMessage().startsWith("Falta")) { mal++; System.out.println("MAL con las teclas se pudo escribir «" + s + "»: " + e.getMessage()); if (mal > 12) break; } } }
        System.out.println(mal == 0 ? "La calculadora está bien" : mal + " cosas mal"); System.exit(mal == 0 ? 0 : 1);
    }
}
