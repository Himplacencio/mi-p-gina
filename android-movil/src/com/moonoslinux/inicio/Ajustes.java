package com.moonoslinux.inicio;

import android.content.Intent;
import android.provider.Settings;
import android.view.*;
import android.widget.*;

/** Los ajustes de MoonOS Móvil. */
final class Ajustes extends Interna {
    private final LinearLayout l; private LinearLayout grupo;
    Ajustes(Inicio in) {
        super(in); cabecera("Ajustes"); ScrollView s = new ScrollView(in); s.setVerticalScrollBarEnabled(false); l = Pieza.columna(in); l.setPadding(U.r(18), 0, U.r(18), U.r(24)); s.addView(l); raiz.addView(s, Pieza.lp(-1, 0, 1));
        grupo("Aspecto"); toca(R.drawable.ic_fondos, 0xFFC03A78, "Fondo de pantalla", "Nueve de MoonOS, o una foto tuya", () -> { in.mesa.casa(); in.fondos.abre(); }); pal(R.drawable.ic_reloj, 0xFF1C5BD8, "Día gigante", "Día, fecha y hora en el inicio", "dia", true, null); pal(R.drawable.ic_gris, 0xFF4B4A58, "Dock en gris", "Con color al pasar el dedo", "gris", true, null); pal(R.drawable.ic_iconos, 0xFF2F6F5E, "Íconos pequeños", "Más apps por página y un dock más bajo", "chicos", false, null);
        grupo("Barra de arriba"); pal(R.drawable.ic_isla, 0xFF26252F, "Isla", "Música, fecha y cuenta regresiva", "isla", true, null); pal(R.drawable.ic_chispa, 0xFFB8791B, "Cuenta regresiva", "En diciembre, los días para el año nuevo", "cuenta", true, null); pal(R.drawable.ic_celular, 0xFF0B7A8C, "Barra compacta", "Hora, señal, Wi-Fi y batería", "iphone", true, null);
        grupo("Inicio"); pal(R.drawable.ic_candado, 0xFF5238C9, "Pantalla de bloqueo", "Al abrir MoonOS y al apagar la pantalla. No reemplaza tu PIN", "cerrojo", true, null); pal(R.drawable.ic_casa, 0xFF2B8A4B, "Mezclar las apps del celular", "También en «Todas las apps». Si no, quedan solo en «Celular»", "celular", false, () -> { in.apps.delCelular = U.si("celular", false); if (in.apps.delCelular) in.apps.conIconos(); in.apps.cambianPropias(); });
        toca(R.drawable.ic_info, 0xFF3A2F86, "Cómo moverte en MoonOS", "Los gestos, en pocas palabras", in::comoSeUsa);
        grupo("Celular"); toca(R.drawable.ic_ajustes, 0xFF4B4A58, "Ajustes de Android", "Wi-Fi, pantalla, sonido y lo demás", () -> Apps.ir(in, Settings.ACTION_SETTINGS)); toca(R.drawable.ic_salir, 0xFF9A3140, "Salir a Android", "MoonOS queda como lo dejaste", in::sale);
        grupo("Acerca de"); toca(R.drawable.ic_luna, 0xFF3A2F86, "MoonOS Móvil " + in.version(), "Versión de prueba · software libre, sin anuncios", () -> in.cuadro.dice("MoonOS Móvil " + in.version(), "Es MoonOS adentro de una app: no cambia nada de tu celular y funciona encima de Android.\n\nTus notas y archivos se quedan en este celular. Si desinstalas la app, se borran con ella: antes, guarda en el celular los que quieras conservar.\n\nLicencia GPL-3.0 o posterior.")); toca(R.drawable.ic_info, 0xFF4B4A58, "Copiar diagnóstico", "Para arreglar fallas; no lleva datos tuyos", in::diagnostico);
    }
    private void grupo(String s) { TextView t = Pieza.texto(in, s, 13, U.semi, Pieza.GRIS); l.addView(t, Pieza.lp(-2, -2, 0, 8, l.getChildCount() == 0 ? 6 : 24, 0, 10)); grupo = Pieza.columna(in); grupo.setBackground(Pieza.fondo(Pieza.CARTA, 24)); grupo.setClipToOutline(true); l.addView(grupo, Pieza.lp(-1, -2, 0)); }
    private LinearLayout fila(int ic, int color, String s, String d) {
        LinearLayout f = Pieza.fila(in); f.setPadding(U.r(14), U.r(12), U.r(16), U.r(12)); f.setMinimumHeight(U.r(66)); f.addView(Pieza.dibujo(in, ic, color, -1)); LinearLayout t = Pieza.columna(in); t.addView(Pieza.texto(in, s, 15.5f, U.media, -1)); TextView q = Pieza.texto(in, d, 13, U.normal, Pieza.GRIS); q.setLineSpacing(U.dp(1.5f), 1); t.addView(q, Pieza.lp(-2, -2, 0, 0, 4, 0, 0)); f.addView(t, Pieza.lp(0, -2, 1, 14, 0, 10, 0)); grupo.addView(f, Pieza.lp(-1, -2, 0)); return f;
    }
    private void toca(int ic, int color, String s, String d, Runnable r) { Pieza.toca(fila(ic, color, s, d), 0, 0, r); }
    private void pal(int ic, int color, String s, String d, String k, boolean de, Runnable luego) {
        LinearLayout f = fila(ic, color, s, d); Palanca p = new Palanca(in, U.si(k, de)); f.addView(p); f.setAccessibilityDelegate(new View.AccessibilityDelegate() { @Override public void onInitializeAccessibilityNodeInfo(View v, android.view.accessibility.AccessibilityNodeInfo i) { super.onInitializeAccessibilityNodeInfo(v, i); i.setClassName("android.widget.Switch"); i.setCheckable(true); i.setChecked(U.si(k, de)); } });
        Pieza.toca(f, 0, 0, () -> { boolean v = !U.si(k, de); U.pon(k, v); p.pon(v); if (luego != null) luego.run(); in.repinta(); });
    }
}
