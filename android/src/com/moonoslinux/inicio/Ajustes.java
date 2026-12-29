package com.moonoslinux.inicio;

import android.graphics.*;
import android.net.Uri;
import android.provider.Settings;
import android.view.*;
import java.util.ArrayList;
import java.util.function.BooleanSupplier;

/** Una hoja que sube desde abajo con una lista: los ajustes de MoonOS y, en la edición completa, la guía del panel. */
final class Ajustes extends Capa {
    static final class Fila { int ic; String s, d, clave; boolean de; Runnable r, luego; BooleanSupplier listo, falta; Resorte pos; Fila(int ic, String s, String d) { this.ic = ic; this.s = s; this.d = d; } }
    private Fila[] f = {}; private final String titulo, bajada; private final RectF hoja = new RectF(); private final Paint tit = U.texto(21, U.semi, -1), ver = U.texto(13, U.normal, 0x99FFFFFF), tx = U.texto(15, U.media, -1), de = U.texto(12.5f, U.normal, 0x8CFFFFFF), ch = U.texto(13, U.semi, -1); private float alF, x0, y0, tira, ve; private final Path flecha = new Path(); private int en = -1; private boolean baja, corre; private final Desliza lista = new Desliza(this::invalidate); private final Path corte = new Path(); private VelocityTracker vel;
    Ajustes(Inicio in, String titulo, String bajada) { super(in, 170, .92f); this.titulo = titulo; this.bajada = bajada; }
    Ajustes con(Fila... f) { ArrayList<Fila> l = new ArrayList<>(); for (Fila q : f) if (q != null) l.add(q); this.f = l.toArray(new Fila[0]); return this; }
    static Ajustes deMoonOS(Inicio in) {
        Ajustes a = new Ajustes(in, "MoonOS para Android", "Versión " + in.version() + (Sistema.hay() ? " completa" : "") + " · sin anuncios ni internet"); a.falta = () -> Sistema.hay() && !Sistema.activo(); a.pide = "Falta activar la barra y el panel"; a.activa = () -> { a.cierra(); in.guia.abre(); };
        return a.con(Sistema.hay() ? a.acc(R.drawable.ic_celular, "Panel de MoonOS", "En vez del panel de Android, en todo el celular", () -> { a.cierra(); in.guia.abre(); }) : null, Sistema.gestos(in, a),
            a.pal(R.drawable.ic_reloj, "Día gigante", "Día, fecha y hora en el inicio", "dia", true), a.pal(R.drawable.ic_gris, "Dock en gris", "Con color al pasar el dedo", "gris", true), a.pal(R.drawable.ic_iconos, "Íconos pequeños", "Más apps por página y un dock más bajo", "chicos", false), a.pal(R.drawable.ic_isla, "Isla", "Música, fecha y cuenta regresiva, arriba", "isla", true), a.pal(R.drawable.ic_chispa, "Cuenta regresiva", "En diciembre, los días para el año nuevo", "cuenta", true), a.pal(R.drawable.ic_celular, Sistema.TIENDA ? "Barra de MoonOS" : "Barra estilo iPhone", "Hora, señal, Wi-Fi y batería arriba", "iphone", true), a.pal(R.drawable.ic_campana, "Barra del celular", "Usar la de Android", "barra", false),
            a.acc(R.drawable.ic_fondos, "Fondos", "Nueve de MoonOS, o una foto tuya", () -> { a.cierra(); in.fondos.abre(); }), a.acc(R.drawable.ic_casa, "Pantalla de inicio", "Elegir MoonOS o volver a la de antes", in::pideInicio), a.acc(R.drawable.ic_pluma, "Aligerar el celular", "Qué apps pesan más, para quitarlas", () -> { a.cierra(); in.ligero.abre(); }), a.acc(R.drawable.ic_ajustes, "Ajustes del celular", "Los de Android", () -> Apps.ir(in, Settings.ACTION_SETTINGS)), Sistema.TIENDA ? null : a.acc(R.drawable.ic_globo, "Buscar actualización", "Se abre moonoslinux.com y te lo dice", () -> { try { in.startActivity(new android.content.Intent(android.content.Intent.ACTION_VIEW, Uri.parse("https://moonoslinux.com/?app=" + in.version() + (Sistema.hay() ? "-completa" : "") + "#android"))); } catch (Exception e) { in.aviso("No hay ningún navegador instalado"); } }), a.acc(R.drawable.ic_info, "Copiar diagnóstico", "Para arreglar fallas; no lleva datos tuyos", in::diagnostico));
    }
    /** Lo que se lee bajo el título mientras falta un permiso, y si falta. */
    String pide; BooleanSupplier falta;
    /** El botón «Activar» del título: no se desliza con la lista, así que siempre está a la vista mientras falta el permiso. */
    Runnable activa; private final RectF bot = new RectF(); private boolean cab;
    private boolean pide() { return falta != null && falta.getAsBoolean(); }
    /** Un interruptor que no hace nada hasta que se dé un permiso: mientras falta, se ve apagado y lo dice. */
    static Fila tras(Fila x, BooleanSupplier falta) { x.falta = falta; return x; }
    Fila pal(int ic, String s, String d, String k, boolean def) { Fila x = new Fila(ic, s, d); x.clave = k; x.de = def; x.pos = new Resorte(U.si(k, def) ? 1 : 0, 320, .8f, v -> invalidate()); return x; }
    /** Un permiso: dice «Listo» cuando ya está dado. */
    Fila paso(int ic, String s, String d, BooleanSupplier listo, Runnable r) { Fila x = acc(ic, s, d, r); x.listo = listo; return x; }
    Fila acc(int ic, String s, String d, Runnable r) { Fila x = new Fila(ic, s, d); x.r = r; return x; }
    private void mide() { float W = getWidth(), H = getHeight(); float hay = H - in.arriba - in.abajo - U.dp(150); alF = U.lim(hay / f.length, U.dp(50), U.dp(62)); ve = Math.min(hay, alF * f.length); lista.max = Math.max(0, alF * f.length - ve); float al = U.dp(94) + ve + in.abajo + U.dp(14), an = Math.min(W, U.dp(520)); hoja.set((W - an) / 2, H - al, (W + an) / 2, H + U.dp(60)); }
    @Override protected void onDraw(Canvas c) {
        mide(); float x = ap.x, d = (1 - x) * (getHeight() - hoja.top) + tira; c.save(); c.translate(0, d); t.set(hoja); c.save(); c.translate(0, -d); t.offset(0, d); in.fondo.vidrio(c, t, U.dp(32), 0xE0121119, 1); c.restore(); p.setColor(0x44FFFFFF); t.set(hoja.centerX() - U.dp(20), hoja.top + U.dp(10), hoja.centerX() + U.dp(20), hoja.top + U.dp(14)); c.drawRoundRect(t, U.dp(2), U.dp(2), p);
        c.drawText(titulo, hoja.left + U.dp(24), hoja.top + U.dp(48), tit); boolean pd = pide(); bot.setEmpty(); if (pd && activa != null) { boton(c, "Activar", hoja.top + U.dp(57), 0xFF8F7BFF, -1); bot.set(t); }
        ver.setColor(pd ? 0xFFFFC46B : 0x99FFFFFF); U.cabe(c, pd ? pide : bajada, hoja.left + U.dp(24), hoja.top + U.dp(70), (bot.isEmpty() ? hoja.right - U.dp(20) : bot.left - U.dp(10)) - hoja.left - U.dp(24), ver);
        if (lista.max > U.dp(4)) { float q = U.lim(lista.x / U.dp(18)), z = U.lim((lista.max - lista.x) / U.dp(18)); punta(c, hoja.top + U.dp(80), -1, q * U.lim(x)); punta(c, hoja.top + U.dp(97) + ve, 1, z * U.lim(x)); }          // hay más filas hacia ese lado
        if (lista.max > 1) c.clipRect(hoja.left, hoja.top + U.dp(84), hoja.right, hoja.top + U.dp(88) + ve);
        for (int i = 0; i < f.length; i++) { Fila q = f[i]; boolean fa = q.falta != null && q.falta.getAsBoolean(); float y = hoja.top + U.dp(88) + i * alF - lista.x, m = y + alF / 2, v = U.suave(.25f + i * .05f, .85f + i * .02f, x) * (fa ? .45f : 1); if (i == en) { p.setColor(0x16FFFFFF); t.set(hoja.left + U.dp(10), y, hoja.right - U.dp(10), y + alF); c.drawRoundRect(t, U.dp(18), U.dp(18), p); } p.setColor(U.alfa(0x1CFFFFFF, v)); c.drawCircle(hoja.left + U.dp(42), m, U.dp(19), p); U.icono(c, getContext(), q.ic, hoja.left + U.dp(42), m, U.dp(20), U.alfa(-1, v)); tx.setColor(U.alfa(-1, v)); de.setColor(U.alfa(0x8CFFFFFF, v)); c.drawText(q.s, hoja.left + U.dp(74), m - U.dp(3), tx); float an = hoja.right - U.dp(q.clave != null ? 82 : 20) - hoja.left - U.dp(74); if (q.listo != null) an -= ch.measureText("Activar") + U.dp(36); U.cabe(c, fa ? "Falta activar «Panel y barra»" : q.d, hoja.left + U.dp(74), m + U.dp(15), an, de);
            if (q.listo != null) { boolean l = q.listo.getAsBoolean(); boton(c, l ? "Listo" : "Activar", m, U.alfa(l ? 0x267DFFA8 : 0xFF8F7BFF, v), U.alfa(l ? U.VERDE : -1, v)); }
            if (q.clave != null) { float k = fa ? 0 : q.pos.x, sw = U.dp(48), sh = U.dp(29), sx = hoja.right - U.dp(24) - sw; t.set(sx, m - sh / 2, sx + sw, m + sh / 2); p.setColor(U.alfa(U.mezcla(0x30FFFFFF, 0xFF8F7BFF, k), v)); c.drawRoundRect(t, sh / 2, sh / 2, p); float r = sh / 2 - U.dp(3.2f), e = Math.min(U.dp(4), Math.abs(q.pos.v) * U.dp(.7f)), bx = sx + sh / 2 + U.lim(k, -.06f, 1.06f) * (sw - sh); t.set(bx - r - e, m - r, bx + r + e, m + r); p.setColor(U.alfa(-1, v)); c.drawRoundRect(t, r, r, p); } }
        c.restore();
    }
    private void boton(Canvas c, String z, float m, int fondo, int letra) { float aw = ch.measureText(z) + U.dp(26), rx = hoja.right - U.dp(20); t.set(rx - aw, m - U.dp(15), rx, m + U.dp(15)); p.setColor(fondo); c.drawRoundRect(t, U.dp(15), U.dp(15), p); ch.setColor(letra); c.drawText(z, rx - aw + U.dp(13), m + U.dp(4.6f), ch); }
    /** Una punta de flecha al medio: hacia arriba (-1) o hacia abajo (1). */
    private void punta(Canvas c, float y, int s, float v) { if (v <= 0) return; float m = hoja.centerX(); flecha.rewind(); flecha.moveTo(m - U.dp(8), y - s * U.dp(2)); flecha.lineTo(m, y + s * U.dp(2)); flecha.lineTo(m + U.dp(8), y - s * U.dp(2)); p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(U.dp(2.4f)); p.setStrokeCap(Paint.Cap.ROUND); p.setStrokeJoin(Paint.Join.ROUND); p.setColor(U.alfa(0xB3FFFFFF, v)); c.drawPath(flecha, p); p.setStyle(Paint.Style.FILL); }
    @Override void alCerrar() { tira = 0; lista.para(); lista.x = 0; }
    /** La lista (o la hoja) va con el dedo. En un celular lento el primer aviso llega con el dedo ya lejos, y el último, al soltar: los dos cuentan. */
    private void sigue(float y) { if (!baja && !corre) { if (y - y0 > U.dp(10) && lista.x <= 0) { baja = true; en = -1; y0 += U.dp(10); } else if (lista.max > 1 && Math.abs(y - y0) > U.dp(10)) { corre = true; en = -1; y0 += U.dp(y > y0 ? 10 : -10); } } if (corre) { lista.mueve(y0 - y); y0 = y; } if (baja && abierta) { tira = Math.max(0, y - y0); invalidate(); } }
    @Override public boolean onTouchEvent(MotionEvent e) {
        float x = e.getX(), y = e.getY(); int i = (int) Math.floor((y - hoja.top - U.dp(88) + lista.x) / alF); if (y < hoja.top + U.dp(84) || i < 0 || i >= f.length) i = -1; if (vel == null) vel = VelocityTracker.obtain(); vel.addMovement(e);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: if (!abierta) return false; if (y < hoja.top) { cierra(); return true; } lista.para(); x0 = x; y0 = y; baja = corre = false; en = i; cab = y < hoja.top + U.dp(84) && !bot.isEmpty(); invalidate(); return true;
            case MotionEvent.ACTION_MOVE: sigue(y); return true;
            case MotionEvent.ACTION_UP: sigue(y); vel.computeCurrentVelocity(1000); if (corre) lista.suelta(-vel.getYVelocity()); if (baja && abierta) { if (tira > U.dp(110) || vel.getYVelocity() > U.dp(700)) cierra(); else { final Resorte r = new Resorte(tira, 260, .95f, v -> { tira = v; invalidate(); }); r.a(0); } } else if (en >= 0 && en == i && abierta) toca(f[i]); else if (cab && !corre && abierta && y < hoja.top + U.dp(84)) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); activa.run(); } en = -1; vel.recycle(); vel = null; invalidate(); return true;
            case MotionEvent.ACTION_CANCEL: en = -1; tira = 0; vel.recycle(); vel = null; invalidate(); return true;
        }
        return true;
    }
    private void toca(Fila q) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); if (q.r != null) { q.r.run(); return; } if (q.falta != null && q.falta.getAsBoolean()) { in.aviso("Primero toca «Activar» en «Panel y barra»"); return; } boolean n = !U.si(q.clave, q.de); U.pon(q.clave, n); q.pos.a(n ? 1 : 0); in.repinta(); if (q.luego != null) q.luego.run(); }
    /** Para la prueba: dónde quedó cada fila. */
    String estado() { StringBuilder s = new StringBuilder(); if (abierta && !bot.isEmpty()) s.append(" «Activar arriba»=").append(Math.round(bot.centerX())).append(",").append(Math.round(bot.centerY())); if (abierta) for (int i = 0; i < f.length; i++) s.append(" «").append(f[i].s).append("»=").append(Math.round(hoja.centerX())).append(",").append(Math.round(hoja.top + U.dp(88) + (i + .5f) * alF - lista.x)); return s.toString(); }
    /** Alguien cambió un ajuste desde otro menú. */
    void sincroniza() { for (Fila q : f) if (q.clave != null) q.pos.fija(U.si(q.clave, q.de) ? 1 : 0); }
}
