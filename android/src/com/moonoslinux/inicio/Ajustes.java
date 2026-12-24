package com.moonoslinux.inicio;

import android.graphics.*;
import android.net.Uri;
import android.provider.Settings;
import android.view.*;

/** La hoja de ajustes de MoonOS. */
final class Ajustes extends Capa {
    private static final class Fila { int ic; String s, d, clave; boolean de; Runnable r; Resorte pos; Fila(int ic, String s, String d) { this.ic = ic; this.s = s; this.d = d; } }
    private final Fila[] f; private final RectF hoja = new RectF(); private final Paint tit = U.texto(21, U.semi, -1), ver = U.texto(13, U.normal, 0x99FFFFFF), tx = U.texto(15, U.media, -1), de = U.texto(12.5f, U.normal, 0x8CFFFFFF); private float alF, x0, y0, tira; private int en = -1; private boolean baja; private final Path corte = new Path(); private VelocityTracker vel;
    Ajustes(Inicio in) {
        super(in, 170, .92f); f = new Fila[]{pal(R.drawable.ic_reloj, "Día gigante", "El día, la fecha y la hora en el escritorio", "dia", true), pal(R.drawable.ic_gris, "Dock en gris", "Los íconos se colorean al pasar el dedo", "gris", true), pal(R.drawable.ic_chispa, "Cuenta regresiva a 2027", "Los días que faltan, en la isla", "cuenta", true), pal(R.drawable.ic_celular, "Barra estilo iPhone", "Hora, señal, Wi-Fi y batería arriba", "iphone", true), pal(R.drawable.ic_campana, "Barra del celular", "Usar la de Android en vez de la de MoonOS", "barra", false),
            acc(R.drawable.ic_fondos, "Fondos", "Nueve de MoonOS, o una foto tuya", () -> { cierra(); in.fondos.abre(); }), acc(R.drawable.ic_casa, "Pantalla de inicio", "Elegir MoonOS o volver a la de antes", in::pideInicio), acc(R.drawable.ic_ajustes, "Ajustes del celular", "Los de Android", () -> Apps.ir(in, Settings.ACTION_SETTINGS)), acc(R.drawable.ic_globo, "moonoslinux.com", "El sistema operativo para tu PC", () -> { try { in.startActivity(new android.content.Intent(android.content.Intent.ACTION_VIEW, Uri.parse("https://moonoslinux.com"))); } catch (Exception e) { in.aviso("No hay ningún navegador instalado"); } })};
    }
    private Fila pal(int ic, String s, String d, String k, boolean def) { Fila x = new Fila(ic, s, d); x.clave = k; x.de = def; x.pos = new Resorte(U.si(k, def) ? 1 : 0, 320, .8f, v -> invalidate()); return x; }
    private Fila acc(int ic, String s, String d, Runnable r) { Fila x = new Fila(ic, s, d); x.r = r; return x; }
    private void mide() { float W = getWidth(), H = getHeight(); alF = Math.min(U.dp(62), (H - in.arriba - in.abajo - U.dp(150)) / f.length); float al = U.dp(94) + alF * f.length + in.abajo + U.dp(14), an = Math.min(W, U.dp(520)); hoja.set((W - an) / 2, H - al, (W + an) / 2, H + U.dp(60)); }
    @Override protected void onDraw(Canvas c) {
        mide(); float x = ap.x, d = (1 - x) * (getHeight() - hoja.top) + tira; c.save(); c.translate(0, d); t.set(hoja); c.save(); c.translate(0, -d); t.offset(0, d); in.fondo.vidrio(c, t, U.dp(32), 0xE0121119, 1); c.restore(); p.setColor(0x44FFFFFF); t.set(hoja.centerX() - U.dp(20), hoja.top + U.dp(10), hoja.centerX() + U.dp(20), hoja.top + U.dp(14)); c.drawRoundRect(t, U.dp(2), U.dp(2), p);
        c.drawText("MoonOS para Android", hoja.left + U.dp(24), hoja.top + U.dp(48), tit); c.drawText("Versión " + in.version() + " · gratis, sin anuncios y sin internet", hoja.left + U.dp(24), hoja.top + U.dp(70), ver);
        for (int i = 0; i < f.length; i++) { Fila q = f[i]; float y = hoja.top + U.dp(88) + i * alF, m = y + alF / 2, v = U.suave(.25f + i * .05f, .85f + i * .02f, x); if (i == en) { p.setColor(0x16FFFFFF); t.set(hoja.left + U.dp(10), y, hoja.right - U.dp(10), y + alF); c.drawRoundRect(t, U.dp(18), U.dp(18), p); } p.setColor(U.alfa(0x1CFFFFFF, v)); c.drawCircle(hoja.left + U.dp(42), m, U.dp(19), p); U.icono(c, getContext(), q.ic, hoja.left + U.dp(42), m, U.dp(20), U.alfa(-1, v)); tx.setColor(U.alfa(-1, v)); de.setColor(U.alfa(0x8CFFFFFF, v)); c.drawText(q.s, hoja.left + U.dp(74), m - U.dp(3), tx); c.drawText(q.d, hoja.left + U.dp(74), m + U.dp(15), de);
            if (q.clave != null) { float k = q.pos.x, sw = U.dp(48), sh = U.dp(29), sx = hoja.right - U.dp(24) - sw; t.set(sx, m - sh / 2, sx + sw, m + sh / 2); p.setColor(U.alfa(U.mezcla(0x30FFFFFF, 0xFF8F7BFF, k), v)); c.drawRoundRect(t, sh / 2, sh / 2, p); float r = sh / 2 - U.dp(3.2f), e = Math.min(U.dp(4), Math.abs(q.pos.v) * U.dp(.7f)), bx = sx + sh / 2 + U.lim(k, -.06f, 1.06f) * (sw - sh); t.set(bx - r - e, m - r, bx + r + e, m + r); p.setColor(U.alfa(-1, v)); c.drawRoundRect(t, r, r, p); } }
        c.restore();
    }
    @Override void alCerrar() { tira = 0; }
    @Override public boolean onTouchEvent(MotionEvent e) {
        float x = e.getX(), y = e.getY(); int i = (int) Math.floor((y - hoja.top - U.dp(88)) / alF); if (i < 0 || i >= f.length) i = -1; if (vel == null) vel = VelocityTracker.obtain(); vel.addMovement(e);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: if (!abierta) return false; if (y < hoja.top) { cierra(); return true; } x0 = x; y0 = y; baja = false; en = i; invalidate(); return true;
            case MotionEvent.ACTION_MOVE: if (!baja && y - y0 > U.dp(10)) { baja = true; en = -1; y0 = y; } if (baja && abierta) { tira = Math.max(0, y - y0); invalidate(); } return true;
            case MotionEvent.ACTION_UP: vel.computeCurrentVelocity(1000); if (baja && abierta) { if (tira > U.dp(110) || vel.getYVelocity() > U.dp(700)) cierra(); else { final Resorte r = new Resorte(tira, 260, .95f, v -> { tira = v; invalidate(); }); r.a(0); } } else if (en >= 0 && en == i && abierta) toca(f[i]); en = -1; vel.recycle(); vel = null; invalidate(); return true;
            case MotionEvent.ACTION_CANCEL: en = -1; tira = 0; vel.recycle(); vel = null; invalidate(); return true;
        }
        return true;
    }
    private void toca(Fila q) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); if (q.r != null) { q.r.run(); return; } boolean n = !U.si(q.clave, q.de); U.pon(q.clave, n); q.pos.a(n ? 1 : 0); in.repinta(); }
    /** Alguien cambió un ajuste desde otro menú. */
    void sincroniza() { for (Fila q : f) if (q.clave != null) q.pos.fija(U.si(q.clave, q.de) ? 1 : 0); }
}
