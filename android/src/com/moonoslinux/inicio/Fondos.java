package com.moonoslinux.inicio;

import android.graphics.*;
import android.os.Handler;
import android.os.Looper;
import android.view.*;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.HashMap;

/** El carrusel inclinado de fondos, con filtro por color. */
final class Fondos extends Capa {
    private static final String[] COLOR = {"todos", "gris", "azul", "verde", "naranjo", "rojo"}; private static final int[] TONO = {0, 0xFFB9B8BF, 0xFF4F7BFF, 0xFF43C59E, 0xFFFF9B54, 0xFFE4384B};
    private final HashMap<String, Bitmap> mini = new HashMap<>(); private final ArrayList<String[]> ver = new ArrayList<>(); private int color; private final Desliza pos = new Desliza(this::invalidate); private float cw, ch, paso, cy, x0, ax; private boolean mueve; private VelocityTracker vel; private final int slop; private int en = -1;
    private final Paint tit = U.texto(20, U.semi, -1), sub = U.texto(13, U.media, 0xB3FFFFFF), bot = U.texto(14, U.semi, -1), im = U.pinta(-1), bo = U.pinta(-1); private final Path forma = new Path(); private final RectF b1 = new RectF(), b2 = new RectF(); private float filY; private final Handler mano = new Handler(Looper.getMainLooper());
    Fondos(Inicio in) { super(in, 120, .92f); slop = ViewConfiguration.get(in).getScaledTouchSlop(); for (Paint q : new Paint[]{tit, sub, bot}) q.setTextAlign(Paint.Align.CENTER); bo.setStyle(Paint.Style.STROKE); }
    @Override void abre() { filtra(0); for (int i = 0; i < ver.size(); i++) if (ver.get(i)[0].equals(in.fondo.actual)) pos.x = (vueltas() + i) * paso; super.abre();
        if (mini.isEmpty()) new Thread(() -> { for (String[] f : Fondo.LISTA) try (InputStream i = in.getAssets().open("mini/" + f[0] + ".jpg")) { Bitmap b = BitmapFactory.decodeStream(i); mano.post(() -> { mini.put(f[0], b); invalidate(); }); } catch (Exception e) { /* sin miniatura */ }
            if (in.fondo.propia().exists()) { BitmapFactory.Options o = new BitmapFactory.Options(); o.inSampleSize = 3; Bitmap b = BitmapFactory.decodeFile(in.fondo.propia().getPath(), o); if (b != null) mano.post(() -> { mini.put("propio", b); invalidate(); }); } }).start(); }
    @Override void alCerrar() { mini.clear(); pos.para(); }
    private void filtra(int c) { color = c; ver.clear(); if (in.fondo.propia().exists() && c == 0) ver.add(new String[]{"propio", "Tu foto", "todos"}); for (String[] f : Fondo.LISTA) if (c == 0 || f[2].equals(COLOR[c])) ver.add(f); mide(); pos.max = ultimo() * paso; }
    // con cinco o más, el carrusel da la vuelta: se empieza lejos del borde y cada lugar repite la lista
    private boolean gira() { return ver.size() >= 5; }
    private int vueltas() { return gira() ? ver.size() * 40 : 0; }
    private int ultimo() { return gira() ? ver.size() * 80 : Math.max(0, ver.size() - 1); }
    private String[] en(int i) { return ver.get(Math.floorMod(i, ver.size())); }
    private void mide() { float w = in.ancho(), h = in.alto(); ch = h * .50f; cw = ch * .46f; paso = cw * .84f; cy = h * .44f; filY = cy + ch / 2 + U.dp(92); float bw = (Math.min(w, U.dp(400)) - U.dp(56)) / 2, y = filY + U.dp(34); b1.set(w / 2 - bw - U.dp(6), y, w / 2 - U.dp(6), y + U.dp(48)); b2.set(w / 2 + U.dp(6), y, w / 2 + bw + U.dp(6), y + U.dp(48)); if (Inicio.MOVIL) { b1.offsetTo((w - b1.width()) / 2, y); b2.setEmpty(); } }
    @Override protected void onSizeChanged(int w, int h, int a, int b) { mide(); }
    private float filX(int i) { return in.ancho() / 2f + (i - (COLOR.length - 1) / 2f) * U.dp(44); }

    @Override protected void onDraw(Canvas c) {
        float x = ap.x, W = getWidth(), a = U.suave(.2f, .9f, x), p0 = pos.x / paso; int n = ver.size(), cen = (int) U.lim(Math.round(p0), 0, ultimo());
        // primero las de los lados y al final la del centro, que va encima
        for (int d = 4; d >= 0; d--) for (int s = -1; s <= 1; s += 2) { int i = cen + s * d; if (n == 0 || i < 0 || i > ultimo() || d == 0 && s > 0) continue; float o = i - p0, ao = Math.abs(o), k = Math.min(1, ao), e = U.lim((x - .06f * ao) / (1 - Math.min(.5f, .06f * ao))), z = (1 - .20f * k - .05f * Math.max(0, ao - 1)) * (.7f + .3f * e), cx = W / 2 + o * paso * (.55f + .45f * e) + (1 - e) * W * .5f * (o >= 0 ? 1 : 1), hw = cw * z / 2, hh = ch * z / 2, sk = hh * .13f; if (cx + hw + sk < 0 || cx - hw - sk > W) continue;
            float r = U.dp(24) * z; c.save(); c.translate(cx, cy); c.skew(-.13f, 0); t.set(-hw, -hh, hw, hh); forma.rewind(); forma.addRoundRect(t, r, r, Path.Direction.CW); Bitmap b = mini.get(en(i)[0]); im.setAlpha(255); im.setShadowLayer(U.dp(22), 0, U.dp(12), U.alfa(0x80000000, e)); im.setColor(U.alfa(0xFF1B1926, e)); c.drawRoundRect(t, r, r, im); im.clearShadowLayer();
            if (b != null) { BitmapShader sh = new BitmapShader(b, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP); float f = Math.max((2 * hw + 2 * sk) / b.getWidth(), 2 * hh / b.getHeight()); Matrix m = new Matrix(); m.setScale(f, f); m.postTranslate(-b.getWidth() * f / 2 - o * U.dp(16), -b.getHeight() * f / 2); m.postSkew(.13f, 0); sh.setLocalMatrix(m); im.setShader(sh); im.setColor(-1); im.setAlpha((int) (255 * e)); c.drawRoundRect(t, r, r, im); im.setShader(null); }
            if (k > .01f) { p.setColor(U.alfa(0xFF07060D, .42f * k * e)); c.drawRoundRect(t, r, r, p); } bo.setStrokeWidth(U.dp(1 + 1.4f * (1 - k))); bo.setColor(U.alfa(-1, e * (.16f + .74f * (1 - k)))); c.drawRoundRect(t, r, r, bo); c.restore(); }
        if (n > 0) { String[] f = en(cen); float v = a * (1 - Math.min(1, Math.abs(cen - p0) * 2)); tit.setColor(U.alfa(-1, v)); sub.setColor(U.alfa(0xB3FFFFFF, v)); c.drawText(f[1], W / 2, cy + ch / 2 + U.dp(40), tit); c.drawText(f[0].equals(in.fondo.actual) ? "Es tu fondo ahora" : "Toca para ponerlo", W / 2, cy + ch / 2 + U.dp(60), sub); }
        for (int i = 0; i < COLOR.length; i++) { float fx = filX(i), r = U.dp(i == color ? 12.5f : 10); if (i == 0) { p.setShader(new SweepGradient(fx, filY, new int[]{TONO[5], TONO[4], TONO[3], TONO[2], 0xFFB07BFF, TONO[5]}, null)); p.setAlpha((int) (255 * a)); c.drawCircle(fx, filY, r, p); p.setShader(null); } else { p.setColor(U.alfa(TONO[i], a)); c.drawCircle(fx, filY, r, p); } if (i == color) { bo.setStrokeWidth(U.dp(1.8f)); bo.setColor(U.alfa(-1, a)); c.drawCircle(fx, filY, U.dp(16.5f), bo); } }
        boton(c, b1, R.drawable.ic_fondos, "Mis fotos", a, en == 1); if (!b2.isEmpty()) boton(c, b2, R.drawable.ic_luna, "En el bloqueo", a, en == 2);
    }
    private void boton(Canvas c, RectF r, int ic, String s, float a, boolean ap) { in.fondo.vidrio(c, r, r.height() / 2, ap ? 0x55FFFFFF : 0x66100F16, a); float w = bot.measureText(s); U.icono(c, getContext(), ic, r.centerX() - w / 2 - U.dp(8), r.centerY(), U.dp(19), U.alfa(-1, a)); bot.setColor(U.alfa(-1, a)); c.drawText(s, r.centerX() + U.dp(8), r.centerY() + U.dp(5), bot); }

    @Override public boolean onTouchEvent(MotionEvent e) {
        float x = e.getX(), y = e.getY(); if (vel == null) vel = VelocityTracker.obtain(); vel.addMovement(e);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: if (!abierta) return false; x0 = ax = x; mueve = false; pos.para(); en = b1.contains(x, y) ? 1 : b2.contains(x, y) ? 2 : -1; invalidate(); return true;
            case MotionEvent.ACTION_MOVE: if (!mueve && Math.abs(x - x0) > slop) { mueve = true; en = -1; ax = x0 + Math.copySign(slop, x - x0); } if (mueve) { pos.mueve(ax - x); ax = x; } return true;
            case MotionEvent.ACTION_UP: vel.computeCurrentVelocity(1000); float vx = -vel.getXVelocity(); if (!mueve && Math.abs(x - x0) > slop) { mueve = true; pos.mueve(x0 - x); } if (mueve) pos.ve(U.lim(Math.round((pos.x + vx * .16f) / paso), 0, ultimo()) * paso, vx); else toca(x, y); en = -1; invalidate(); vel.recycle(); vel = null; return true;
            case MotionEvent.ACTION_CANCEL: pos.ve(U.lim(Math.round(pos.x / paso), 0, ultimo()) * paso, 0); en = -1; vel.recycle(); vel = null; return true;
        }
        return true;
    }
    private void toca(float x, float y) {
        if (en == 1) { in.pideFoto(); return; } if (en == 2) { in.fondo.bloqueo(() -> in.aviso("Listo: también está en la pantalla de bloqueo"), () -> in.aviso("Este celular no deja cambiar el fondo de bloqueo desde aquí")); return; }
        for (int i = 0; i < COLOR.length; i++) if (Math.hypot(x - filX(i), y - filY) < U.dp(21)) { performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK); pos.para(); filtra(i); pos.x = vueltas() * paso; ap.fija(.45f); ap.a(1); return; }
        if (Math.abs(y - cy) > ch / 2 + U.dp(10)) { cierra(); return; } int cen = Math.round(pos.x / paso); float dx = x - getWidth() / 2f; if (Math.abs(dx) > cw / 2) { int i = (int) U.lim(cen + (dx > 0 ? 1 : -1) * Math.max(1, Math.round(Math.abs(dx) / paso)), 0, ultimo()); pos.ve(i * paso, 0); return; }
        if (!ver.isEmpty()) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); in.fondo.elige(en(cen)[0], getWidth() / 2f, cy); cierra(); }
    }
}
