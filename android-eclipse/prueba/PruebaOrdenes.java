package com.moonoslinux.eclipse;

public class PruebaOrdenes {
    public static void main(String[] x) {
        String[][] q = {{"abre la calculadora", "ABRIR calculadora 0 0"}, {"Ábreme WhatsApp por favor", "ABRIR whatsapp 0 0"}, {"pon una alarma a las seis y media de la mañana", "ALARMA  6 30"}, {"despiértame a las 7", "ALARMA  7 0"}, {"Pon una alarma para las 8 de la noche", "ALARMA  20 0"},
            {"ponme una alarma a las 7:45 pm", "ALARMA  19 45"}, {"despiértame mañana a las ocho menos cuarto", "ALARMA  7 45"}, {"alarma a las 12 de la noche", "ALARMA  0 0"}, {"alarma a las doce de la tarde", "ALARMA  12 0"}, {"pon una alarma", "null"}, {"pon una alarma a las 28", "null"},
            {"no veo nada, prende la linterna", "LINTERNA  1 0"}, {"apaga la luz del celular", "LINTERNA  0 0"}, {"búscame recetas de Pan Francés", "BUSCAR recetas de Pan Francés 0 0"}, {"pon un temporizador de diez minutos", "TEMPORIZADOR  600 0"}, {"temporizador de treinta y cinco segundos", "TEMPORIZADOR  35 0"}, {"avísame en media hora", "TEMPORIZADOR  1800 0"},
            {"¿Qué hora es?", "HORA  0 0"}, {"qué día es hoy", "FECHA  0 0"}, {"cuánto es 12 x 3 - 7", "CUENTA 29 0 0"}, {"15% de 200", "CUENTA 30 0 0"}, {"10 dividido por 4", "CUENTA 2,5 0 0"}, {"5/0", "null"}, {"cuánto es (2+3)*4", "CUENTA 20 0 0"},
            {"estoy aburrido", "null"}, {"¿Quién ganó el mundial de 2010?", "null"}, {"escribe un mensaje para Ana", "null"}, {"cómo abro un archivo rar", "null"}, {"24/12/2026", "null"}, {"", "null"}, {"2026", "null"}, {"¿por qué se apaga la linterna?", "null"}};
        int mal = 0; for (String[] p : q) { String r = String.valueOf(Ordenes.entiende(p[0])); if (!r.equals(p[1])) { mal++; System.out.println("MAL «" + p[0] + "»: " + r + " en vez de " + p[1]); } } System.out.println(q.length - mal + " de " + q.length + " órdenes bien"); System.exit(mal == 0 ? 0 : 1);
    }
}
