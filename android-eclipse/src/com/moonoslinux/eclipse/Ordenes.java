package com.moonoslinux.eclipse;

import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Las órdenes, con reglas fijas y sin IA: así son instantáneas y no se inventan. No usa nada de Android, para poder probarla sola. */
final class Ordenes {
    enum Que { ABRIR, ALARMA, TEMPORIZADOR, LINTERNA, BUSCAR, HORA, FECHA, CUENTA }
    static final class Orden { final Que que; final String dato; final int a, b; Orden(Que q, String d, int a, int b) { que = q; dato = d; this.a = a; this.b = b; } @Override public String toString() { return que + " " + dato + " " + a + " " + b; } }

    static String limpio(String s) { return Normalizer.normalize(s.toLowerCase(Locale.ROOT), Normalizer.Form.NFD).replaceAll("\\p{M}+", "").replaceAll("[¿?¡!.,;]+(?=\\s|$)|[¿¡]", " ").replaceAll("\\s+", " ").trim(); }
    private static final String[] N = {"cero", "una", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce", "trece", "catorce", "quince", "dieciseis", "diecisiete", "dieciocho", "diecinueve", "veinte"};
    private static final String[] D = {"treinta", "cuarenta", "cincuenta", "sesenta"};
    /** Pasa los números escritos con letras a cifras. */
    static String cifras(String s) {
        s = s.replace("un minuto", "1 minuto").replace("un segundo", "1 segundo").replace("media hora", "30 minutos").replace("veinticinco", "25");
        for (int i = 0; i < D.length; i++) { for (int j = 1; j < 10; j++) s = s.replaceAll("\\b" + D[i] + " y " + (j == 1 ? "un[oa]?" : N[j]) + "\\b", "" + ((i + 3) * 10 + j)); s = s.replaceAll("\\b" + D[i] + "\\b", "" + (i + 3) * 10); }
        for (int i = N.length - 1; i > 0; i--) s = s.replaceAll("\\b" + N[i] + "\\b", "" + i); return s;
    }
    private static Matcher es(String p, String s) { Matcher m = Pattern.compile(p).matcher(s); return m.matches() ? m : null; }

    /** La orden que pide el texto, o null si no es una orden (entonces contesta la IA). */
    static Orden entiende(String t) {
        String o = limpio(t); Matcher m; if (o.isEmpty() || o.length() > 120) return null;
        o = o.replaceAll("^(oye |hola )?(eclipse )?", "").replaceAll("^(por favor|porfa|porfis|puedes|podrias|quiero que|necesito que) ", "").replaceAll(" (por favor|porfa|porfis|gracias)$", "");
        if (es("(que hora es|dime la hora|la hora|que hora tienes)( ahora)?", o) != null) return new Orden(Que.HORA, "", 0, 0);
        if (es("(que (dia|fecha) es( hoy)?|dime la fecha|la fecha|que dia estamos|a que dia estamos)", o) != null) return new Orden(Que.FECHA, "", 0, 0);
        if (es("(no veo nada )?(prende|enciende|prender|encender|activa|pon|prendeme|enciendeme)(me)? (la )?(linterna|luz)( del (celular|telefono))?", o) != null) return new Orden(Que.LINTERNA, "", 1, 0);
        if (es("(apaga|apagar|desactiva|quita)(me)? (la )?(linterna|luz)( del (celular|telefono))?", o) != null) return new Orden(Que.LINTERNA, "", 0, 0);
        String c = cifras(o);
        if ((m = es("(pon|ponme|poner|inicia|crea|programa|haz)?(me)? ?(un |el |una )?(temporizador|cronometro|cuenta regresiva|avisame|timer)( de| en| por| para)? (\\d{1,4}) (segundo|minuto|hora)s?", c)) != null || (m = es("()()()(avisame)( en| dentro de)() ?(\\d{1,4}) (segundo|minuto|hora)s?", c)) != null) {
            int g = m.groupCount(), n = Integer.parseInt(m.group(g - 1)), x = m.group(g).startsWith("s") ? 1 : m.group(g).startsWith("m") ? 60 : 3600; return n > 0 && n * (long) x <= 86400 ? new Orden(Que.TEMPORIZADOR, "", n * x, 0) : null; }
        if ((m = es("(?:(?:pon|ponme|poner|crea|programa|activa|quiero)(?:me)? (?:una |1 |la )?alarma|despiertame|levantame|alarma)(?: (?:manana|hoy))?(?: (?:a|para|de))? (?:las |la )?(.+)", c)) != null) { int[] h = hora(m.group(1)); if (h != null) return new Orden(Que.ALARMA, "", h[0], h[1]); }
        if ((m = es("(?:busca|buscame|buscar|googlea|investiga)(?: en (?:internet|google|la web))? (.+?)(?: en (?:internet|google|la web))?", o)) != null) return new Orden(Que.BUSCAR, original(t, m.group(1)), 0, 0);
        if ((m = es("(?:abre|abreme|abrir|abri|lanza|ejecuta|inicia)(?:me)? (?:(?:la|el|los|las) )?(?:(?:app|aplicacion)(?: de)? )?(.{2,40})", o)) != null) return new Orden(Que.ABRIR, m.group(1), 0, 0);
        String q = c.replaceAll("^(cuanto es|cuanto da|calcula|calculame|resuelve) ", "").replace(" por ciento de ", "/100*").replace("% de ", "/100*").replaceAll(" ?(dividido por|dividido entre|dividido|entre) ?", "/").replaceAll("(?<=\\d) ?(por|x|×) ?(?=[\\d(])", "*").replaceAll("(?<=\\d) mas (?=[\\d(])", "+").replaceAll("(?<=\\d) menos (?=[\\d(])", "-").replace("÷", "/").replace(" ", "").replaceAll("(?<=\\d),(?=\\d)", ".");
        if (q.matches("[-(]*\\d[\\d.()+*/-]*") && q.matches(".*\\d\\)*[+*/-].*\\d.*") && !q.matches("\\d{1,2}[/-]\\d{1,2}[/-]\\d{2,4}")) try { double r = new Cuenta(q).todo(); if (!Double.isNaN(r) && !Double.isInfinite(r)) return new Orden(Que.CUENTA, numero(r), 0, 0); } catch (RuntimeException e) { /* no era una cuenta: que conteste la IA */ }
        return null;
    }
    /** Lo buscado, con sus tildes y mayúsculas como lo escribió la persona. */
    private static String original(String t, String limpio) { String[] p = t.trim().replaceAll("[¿?¡!]", "").split("\\s+"); int n = limpio.split(" ").length; for (int i = 0; i + n <= p.length; i++) { String j = String.join(" ", java.util.Arrays.copyOfRange(p, i, i + n)); if (limpio(j).equals(limpio)) return j; } return limpio; }
    /** «7», «7:30», «6 y media de la tarde», «8 menos 15», «19 h». null si no es una hora. */
    static int[] hora(String s) {
        Matcher m = Pattern.compile("(\\d{1,2})(?:(?::| y | con )(\\d{1,2}|media|cuarto)| menos (\\d{1,2}|cuarto))?(?: ?(?:h|hrs|horas|en punto))?(?: ?(?:de|en|por) la (manana|tarde|noche|madrugada)| ?(am|pm|a m|p m|a\\.m|p\\.m))?(?: (?:manana|hoy))?").matcher(s); if (!m.matches()) return null;
        int h = Integer.parseInt(m.group(1)), q = 0; String y = m.group(2), r = m.group(3), p = m.group(4) != null ? m.group(4) : m.group(5) == null ? "" : m.group(5); if (y != null) q = y.equals("media") ? 30 : y.equals("cuarto") ? 15 : Integer.parseInt(y); if (r != null) { q = 60 - (r.equals("cuarto") ? 15 : Integer.parseInt(r)); h--; }
        boolean t = p.startsWith("p") || p.equals("tarde") || p.equals("noche"); if (t && h < 12) h += p.equals("noche") && h == 0 ? 0 : 12; else if (t && p.equals("noche") && h == 12) h = 0; else if (!t && !p.isEmpty() && h == 12) h = 0; if (h < 0) h += 24; return h < 24 && q >= 0 && q < 60 ? new int[]{h, q} : null;
    }
    static String numero(double r) { java.math.BigDecimal b = new java.math.BigDecimal(r).setScale(6, java.math.RoundingMode.HALF_UP).stripTrailingZeros(); return (b.signum() == 0 ? "0" : b.toPlainString()).replace('.', ','); }

    private static final class Cuenta {
        private final String s; private int i; Cuenta(String s) { this.s = s; }
        double todo() { double r = suma(); if (i != s.length()) throw new IllegalArgumentException(); return r; }
        private double suma() { double r = mult(); while (i < s.length() && (s.charAt(i) == '+' || s.charAt(i) == '-')) { char c = s.charAt(i++); double x = mult(); r = c == '+' ? r + x : r - x; } return r; }
        private double mult() { double r = uno(); while (i < s.length() && (s.charAt(i) == '*' || s.charAt(i) == '/')) { char c = s.charAt(i++); double x = uno(); r = c == '*' ? r * x : r / x; } return r; }
        private double uno() { char c = s.charAt(i); if (c == '-') { i++; return -uno(); } if (c == '(') { i++; double r = suma(); if (s.charAt(i++) != ')') throw new IllegalArgumentException(); return r; } int a = i; while (i < s.length() && (Character.isDigit(s.charAt(i)) || s.charAt(i) == '.')) i++; return Double.parseDouble(s.substring(a, i)); }
    }
}
