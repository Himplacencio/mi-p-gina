package com.moonoslinux.inicio;

import android.app.ActivityManager;
import android.content.*;
import android.graphics.*;
import android.media.AudioManager;
import android.media.AudioPlaybackConfiguration;
import android.os.BatteryManager;
import android.os.SystemClock;
import android.view.HapticFeedbackConstants;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import java.util.Calendar;
import java.util.Date;
import java.util.List;
import java.util.Locale;

/** La barra de arriba y la isla. Si el celular tiene la cámara al centro, la isla la abraza y crece desde ahí. */
final class Barra extends View {
    private final Casa in; private final AudioManager audio; private final ActivityManager act;
    private final Paint hora = U.texto(14.5f, U.semi, -1), chico = U.texto(12, U.media, -1), titulo = U.texto(15.5f, U.semi, -1), sub = U.texto(12.5f, U.normal, 0xB3FFFFFF), num = U.texto(27, U.dia, -1), p = U.pinta(-1);
    private final Bitmap luna; private final RectF r = new RectF(), t = new RectF(), isla = new RectF(), der = new RectF(), izq = new RectF(); private final Path corte = new Path();
    int bateria = 100; float grados; boolean carga, musica, abierta; private String ram = "", reloj = "", ramLarga = ""; private float giro; private long antes; private int apretado = -1; int tinta = -1;
    private final Resorte crece = new Resorte(0, 210, .78f, x -> invalidate()), late = new Resorte(0, 240, .6f, x -> invalidate()), suena = new Resorte(0, 160, .85f, x -> invalidate());
    private final Runnable cadaRato = new Runnable() { public void run() { if (!iphone() || ram.isEmpty()) mideRam(); if (musica) musica(suenaYa()); postDelayed(this, 5000); } }, cierraSola = () -> abre(false), gira = this::invalidate;
    private final AudioManager.AudioPlaybackCallback oido = new AudioManager.AudioPlaybackCallback() { @Override public void onPlaybackConfigChanged(List<AudioPlaybackConfiguration> l) { postDelayed(() -> musica(suenaYa()), 250); } };
    private final BroadcastReceiver avisos = new BroadcastReceiver() { @Override public void onReceive(Context c, Intent i) {
        if (Intent.ACTION_BATTERY_CHANGED.equals(i.getAction())) { int n = i.getIntExtra(BatteryManager.EXTRA_LEVEL, 100) * 100 / Math.max(1, i.getIntExtra(BatteryManager.EXTRA_SCALE, 100)); boolean k = i.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) != 0; if (k && !carga && visible) { late.v = 9; late.a(0); } bateria = n; carga = k; grados = i.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, 0) / 10f; }
        else in.minuto(); reloj(); } };
    private boolean visible; private final Red red; private final Paint grande = U.texto(16.5f, U.semi, -1), dentro_ = U.texto(11.5f, U.negrita, -1); private final Path cuerpo = new Path();
    static boolean hayIsla() { return U.si("isla", true); }
    static boolean iphone() { return U.si("iphone", true); }

    Barra(Context x, Casa in) {
        super(x); this.in = in; audio = (AudioManager) x.getSystemService(Context.AUDIO_SERVICE); act = (ActivityManager) x.getSystemService(Context.ACTIVITY_SERVICE); luna = BitmapFactory.decodeResource(getResources(), R.drawable.luna_barra);
        red = new Red(x, this::postInvalidate); grande.setTextAlign(Paint.Align.CENTER); grande.setFontFeatureSettings("tnum"); dentro_.setTextAlign(Paint.Align.CENTER); dentro_.setFontFeatureSettings("tnum");
        num.setTextAlign(Paint.Align.CENTER); hora.setFontFeatureSettings("tnum"); chico.setFontFeatureSettings("tnum");
    }
    void empieza() { visible = true; IntentFilter f = new IntentFilter(Intent.ACTION_BATTERY_CHANGED); f.addAction(Intent.ACTION_TIME_TICK); f.addAction(Intent.ACTION_TIME_CHANGED); f.addAction(Intent.ACTION_TIMEZONE_CHANGED); f.addAction(Intent.ACTION_DATE_CHANGED); getContext().registerReceiver(avisos, f); audio.registerAudioPlaybackCallback(oido, getHandler()); removeCallbacks(cadaRato); cadaRato.run(); musica(suenaYa()); reloj(); red.empieza(); }
    void termina() { visible = false; getContext().unregisterReceiver(avisos); audio.unregisterAudioPlaybackCallback(oido); removeCallbacks(cadaRato); red.termina(); abre(false); }

    private void reloj() { reloj = android.text.format.DateFormat.getTimeFormat(getContext()).format(new Date()); invalidate(); }
    private void mideRam() { ActivityManager.MemoryInfo m = new ActivityManager.MemoryInfo(); act.getMemoryInfo(m); ram = String.format(new Locale("es"), "%.1f GB", (m.totalMem - m.availMem) / 1073741824.0); invalidate(); }
    /** Android sigue diciendo que hay música unos segundos después de la pausa: también se mira si alguna app está sonando de verdad. */
    private boolean suenaYa() { return audio.isMusicActive() && !audio.getActivePlaybackConfigurations().isEmpty(); }
    private void musica(boolean s) { if (s != musica) { musica = s; suena.a(s ? 1 : 0); antes = 0; invalidate(); } }
    void abre(boolean s) { s &= hayIsla(); removeCallbacks(cierraSola); if (s) { postDelayed(cierraSola, 7000); in.cierraCentro(); } if (s != abierta) { abierta = s; crece.a(s ? 1 : 0); in.capas(); } }
    /** Encima de otras apps, o en el inicio si nadie toca la pantalla, la isla cerrada no se mueve: animarla todo el rato que suena algo (un video también cuenta) gasta batería. */
    private boolean quieta() { return !abierta && crece.x < .02f && (!(in instanceof Inicio) || SystemClock.uptimeMillis() - ((Inicio) in).toque > 8000); }
    void tinta() { r.set(0, 0, getWidth(), alto()); tinta = in.claro(r) > .47f ? 0xFF16141F : -1; invalidate(); }

    float alto() { return Math.max(in.arriba(), U.dp(32)); }
    /** El año que viene, y cuánto falta para que llegue: días, horas, minutos, segundos y el total en segundos. */
    static int viene() { return Calendar.getInstance().get(Calendar.YEAR) + 1; }
    static long[] falta() {
        Calendar c = Calendar.getInstance(); c.set(viene(), Calendar.JANUARY, 1, 0, 0, 0); c.set(Calendar.MILLISECOND, 0); long s = Math.max(1, (c.getTimeInMillis() - System.currentTimeMillis() + 999) / 1000); return new long[]{s / 86400, s / 3600 % 24, s / 60 % 60, s % 60, s};
    }
    /** La isla lleva la cuenta solo en diciembre; los primeros tres días de enero, saluda al año nuevo. */
    static boolean cuenta() { return Calendar.getInstance().get(Calendar.MONTH) == Calendar.DECEMBER && U.si("cuenta", true); }
    static boolean feliz() { return Calendar.getInstance().get(Calendar.DAY_OF_YEAR) <= 3; }

    @Override protected void onDraw(Canvas c) {
        U.CUENTA[in instanceof Inicio ? 1 : 0]++;
        int w = getWidth(); float h = alto(), cy = h / 2 + U.dp(1), m = U.dp(16); int col = in.capasOscuras() ? -1 : tinta; float libre = in.muesca() == null ? U.dp(14) : in.muesca().width() + U.dp(8), mcx = in.muesca() == null ? w / 2f : in.muesca().centerX();
        boolean cuenta = cuenta(), ip = iphone(); float s = U.lim(suena.x, 0, 1.1f), lado = U.dp(cuenta || musica ? 40 : 14) + U.dp(4) * s, g = crece.x, wc = libre + 2 * lado + U.dp(14) * late.x;
        if (ip) comoIphone(c, w, cy, col, mcx - wc / 2, mcx + wc / 2); else {
        // izquierda: la luna y la RAM
        float l = U.dp(19); t.set(m, cy - l / 2, m + l, cy + l / 2); p.setColor(-1); c.drawBitmap(luna, null, t, p); chico.setColor(U.alfa(col, .92f)); float x = m + l + U.dp(8), a = chico.measureText(ram); pildora(c, x, cy, a + U.dp(16), col); texto(c, ram, x + U.dp(8), cy, chico); izq.set(0, 0, x + a + U.dp(20), h + U.dp(6));
        // derecha: la hora y la batería
        hora.setColor(col); float hx = w - m - hora.measureText(reloj); texto(c, reloj, hx, cy, hora); String b = bateria + "%"; float bw = chico.measureText(b), pw = bw + U.dp(16) + (carga ? U.dp(9) : 0), px = hx - U.dp(8) - pw; pildora(c, px, cy, pw, col);
        r.set(px, cy - U.dp(10), px + pw, cy + U.dp(10)); corte.rewind(); corte.addRoundRect(r, U.dp(10), U.dp(10), Path.Direction.CW); c.save(); c.clipPath(corte); p.setColor(carga ? U.alfa(U.VERDE, .34f) : bateria <= 15 ? U.alfa(U.ROJO, .6f) : U.alfa(col, .13f)); c.drawRect(px, r.top, px + pw * bateria / 100f, r.bottom, p); c.restore(); texto(c, b, px + U.dp(8), cy, chico);
        if (carga) rayo(c, px + pw - U.dp(11), cy, col); der.set(px - U.dp(8), 0, w, h + U.dp(8)); }
        // la isla, si la persona no la quitó
        if (!hayIsla()) { isla.setEmpty(); return; }
        boolean pegada = ip && in.muesca() != null; float ha = Math.min(h - U.dp(3), U.dp(34)), wa = Math.min(w - U.dp(20), U.dp(350)), hAb = h + U.dp(musica ? 104 : 94);
        float iw = U.mez(wc, wa, g), ih = U.mez(ha, hAb, g), ic = U.mez(mcx, w / 2f, U.lim(g)), top = U.dp(2); if (in.muesca() != null) { top = Math.min(U.dp(2), in.muesca().bottom - ha + U.dp(3)); top = Math.max(0, top); } if (pegada) { top = 0; ha = Math.max(ha, in.muesca().bottom + U.dp(2)); ih = U.mez(ha, hAb, g); }
        isla.set(ic - iw / 2, top, ic + iw / 2, top + ih); float ra = U.mez(ha / 2, U.dp(32), U.lim(g)); p.setColor(0xFF000000); if (g > .02f) p.setShadowLayer(U.dp(22) * U.lim(g), 0, U.dp(8), 0x66000000); if (pegada) { cejas(ra); c.drawPath(cuerpo, p); } else c.drawRoundRect(isla, ra, ra, p); p.clearShadowLayer();
        corte.rewind(); if (pegada) corte.set(cuerpo); else corte.addRoundRect(isla, ra, ra, Path.Direction.CW); c.save(); c.clipPath(corte);
        float ce = 1 - U.suave(0, .35f, g), icy = top + ha / 2;
        if (ce > .01f && lado > U.dp(20)) {
            float iz = mcx - libre / 2 - lado / 2 + U.dp(2), de = mcx + libre / 2 + lado / 2 - U.dp(2);
            if (s > .02f) { disco(c, iz, icy, U.dp(11.5f) * U.lim(s), ce * U.lim(s)); ondas(c, de, icy, ce * U.lim(s)); }
            if (s < .98f && cuenta) { long[] f = falta(); float e = ce * (1 - U.lim(s)); U.icono(c, getContext(), R.drawable.ic_chispa, iz, icy, U.dp(17), U.alfa(0xFFFFCF7A, e)); chico.setColor(U.alfa(-1, e)); String q = f[0] > 0 ? f[0] + " d" : f[1] > 0 ? f[1] + " h" : f[2] > 0 ? f[2] + " m" : f[3] + ""; texto(c, q, de - chico.measureText(q) / 2, icy, chico); }
        }
        float ab = U.suave(.55f, 1, g);
        if (ab > .01f) { float y = h + U.dp(6), k = (1 - ab) * U.dp(10); c.translate(0, k);
            if (musica) {
                disco(c, isla.left + U.dp(50), y + U.dp(40), U.dp(29), ab); titulo.setColor(U.alfa(-1, ab)); c.drawText("Sonando ahora", isla.left + U.dp(94), y + U.dp(24), titulo);
                for (int i = 0; i < 3; i++) { float bx = isla.left + U.dp(114) + i * U.dp(60), by = y + U.dp(56); boolean ap = apretado == i; p.setColor(U.alfa(ap ? 0x40FFFFFF : i == 1 ? 0x26FFFFFF : 0x00FFFFFF, ab)); c.drawCircle(bx, by, U.dp(ap ? 24 : 22), p); U.icono(c, getContext(), i == 0 ? R.drawable.ic_atras : i == 1 ? R.drawable.ic_pausa : R.drawable.ic_sigue, bx, by, U.dp(24), U.alfa(-1, ab)); }
            } else if (cuenta) { long[] f = falta();
                String[] n = {"DÍAS", "HORAS", "MIN", "SEG"}; sub.setTextAlign(Paint.Align.CENTER); for (int i = 0; i < 4; i++) { float bx = isla.left + isla.width() * (i + .5f) / 4; num.setColor(U.alfa(i == 3 ? 0xFFFFCF7A : -1, ab)); c.drawText(String.format(Locale.ROOT, "%02d", f[i]), bx, y + U.dp(32), num); sub.setColor(U.alfa(0x99FFFFFF, ab)); sub.setTextSize(U.dp(10.5f)); c.drawText(n[i], bx, y + U.dp(50), sub); }
                sub.setTextSize(U.dp(12.5f)); sub.setColor(U.alfa(0xCCFFFFFF, ab)); c.drawText("para " + viene() + (viene() == 2027 ? ", el año de MoonOS completo" : ""), isla.centerX(), y + U.dp(74), sub); sub.setTextAlign(Paint.Align.LEFT); if (abierta) postInvalidateDelayed(1000 - System.currentTimeMillis() % 1000 + 8);
            } else {
                Locale es = new Locale("es"); String d = new java.text.SimpleDateFormat("EEEE d 'de' MMMM", es).format(new Date()); d = d.substring(0, 1).toUpperCase(es) + d.substring(1); titulo.setColor(U.alfa(-1, ab)); titulo.setTextAlign(Paint.Align.CENTER); c.drawText(feliz() ? "Feliz " + (viene() - 1) : d, isla.centerX(), y + U.dp(38), titulo); titulo.setTextAlign(Paint.Align.LEFT);
                sub.setTextAlign(Paint.Align.CENTER); sub.setTextSize(U.dp(12.5f)); sub.setColor(U.alfa(0xB3FFFFFF, ab)); c.drawText("Batería " + bateria + " %" + (carga ? ", cargando" : "") + (grados > 0 ? " · " + Math.round(grados) + " °C" : ""), isla.centerX(), y + U.dp(60), sub); sub.setTextAlign(Paint.Align.LEFT); }
        }
        c.restore();
        if (musica && visible && !quieta()) { long n = SystemClock.uptimeMillis(); if (antes > 0) giro += Math.min(100, n - antes) * .11f; antes = n; removeCallbacks(gira); postDelayed(gira, U.mov() ? 33 : 1000); }          // uno solo a la vez: si no, cada redibujo de más dejaba otra vuelta andando para siempre
    }
    /** La muesca de siempre: pegada al borde de arriba, con las esquinas curvas hacia afuera. */
    private void cejas(float ra) { float e = Math.min(U.dp(9), isla.left), r = Math.min(ra, isla.height() - e - 1); cuerpo.rewind(); cuerpo.moveTo(isla.left - e, 0); cuerpo.quadTo(isla.left, 0, isla.left, e); cuerpo.lineTo(isla.left, isla.bottom - r); cuerpo.quadTo(isla.left, isla.bottom, isla.left + r, isla.bottom); cuerpo.lineTo(isla.right - r, isla.bottom); cuerpo.quadTo(isla.right, isla.bottom, isla.right, isla.bottom - r); cuerpo.lineTo(isla.right, e); cuerpo.quadTo(isla.right, 0, isla.right + e, 0); cuerpo.close(); }
    /** Barra al estilo iPhone: la hora a un lado; la señal, el Wi-Fi y la batería al otro. Los íconos son dibujos propios. */
    private void comoIphone(Canvas c, int w, float cy, int col, float iz, float de) {
        String b = reloj.replaceAll("[^0-9:]", ""); grande.setColor(col); texto(c, b, iz / 2 + U.dp(4), cy, grande); izq.set(0, 0, iz - U.dp(4), alto() + U.dp(8)); der.set(de + U.dp(4), 0, w, alto() + U.dp(8));
        boolean wi = red.wifi >= 0; float sw = red.avion ? U.dp(17) : U.dp(18), ww = wi ? U.dp(17) + U.dp(6) : 0, bw = U.dp(27), tot = sw + ww + U.dp(6) + bw, x = de + (w - de - tot) / 2 - U.dp(3);
        if (red.avion) avion(c, x + sw / 2, cy, col); else for (int i = 0; i < 4; i++) { float al = U.dp(4.6f + i * 2.5f), l = x + i * U.dp(4.8f); r.set(l, cy + U.dp(6) - al, l + U.dp(3.3f), cy + U.dp(6)); p.setColor(U.alfa(col, !red.sinChip && i < red.barras ? 1 : .30f)); c.drawRoundRect(r, U.dp(1.1f), U.dp(1.1f), p); }
        x += sw + U.dp(6);
        if (wi) { float cx = x + U.dp(8.5f), by = cy + U.dp(6); p.setStyle(Paint.Style.STROKE); p.setStrokeCap(Paint.Cap.BUTT); for (int i = 2; i > 0; i--) { float ra = U.dp(4.6f * i + 1.2f); p.setStrokeWidth(U.dp(2.7f)); p.setColor(U.alfa(col, red.wifi > i ? 1 : .30f)); r.set(cx - ra, by - ra, cx + ra, by + ra); c.drawArc(r, 225, 90, false, p); } p.setStyle(Paint.Style.FILL); p.setColor(col); float ra = U.dp(4.1f); r.set(cx - ra, by - ra, cx + ra, by + ra); c.drawArc(r, 225, 90, true, p); x += ww; }
        // la batería: se llena de a poco, con el número adentro
        float bh = U.dp(13.4f); r.set(x, cy - bh / 2, x + bw - U.dp(3), cy + bh / 2); corte.rewind(); corte.addRoundRect(r, U.dp(4.4f), U.dp(4.4f), Path.Direction.CW); int lleno = carga ? 0xFF34C759 : bateria <= 20 ? 0xFFFF453A : col; c.save(); c.clipPath(corte); p.setColor(U.alfa(col, .36f)); c.drawRect(r, p); p.setColor(lleno); c.drawRect(r.left, r.top, r.left + r.width() * bateria / 100f, r.bottom, p); c.restore();
        p.setColor(U.alfa(bateria >= 99 ? lleno : col, bateria >= 99 ? 1 : .40f)); t.set(r.right + U.dp(1), cy - U.dp(2.2f), r.right + U.dp(2.6f), cy + U.dp(2.2f)); c.drawRoundRect(t, U.dp(1), U.dp(1), p); boolean claro = lleno == -1; dentro_.setColor(claro ? 0xFF000000 : -1); if (bateria == 100) dentro_.setTextSize(U.dp(10)); else dentro_.setTextSize(U.dp(11.3f)); texto(c, "" + bateria, r.centerX(), cy, dentro_);
    }
    private void avion(Canvas c, float x, float y, int col) { float e = U.dp(1); corte.rewind(); corte.moveTo(x + 8 * e, y); corte.quadTo(x + 7.5f * e, y - 1.5f * e, x + 5 * e, y - 1.5f * e); corte.lineTo(x + 2.5f * e, y - 1.5f * e); corte.lineTo(x - 1.8f * e, y - 7.4f * e); corte.lineTo(x - 3.6f * e, y - 7.4f * e); corte.lineTo(x - 1.6f * e, y - 1.5f * e); corte.lineTo(x - 5 * e, y - 1.4f * e); corte.lineTo(x - 6.6f * e, y - 3.6f * e); corte.lineTo(x - 7.9f * e, y - 3.6f * e); corte.lineTo(x - 7.1f * e, y); corte.lineTo(x - 7.9f * e, y + 3.6f * e); corte.lineTo(x - 6.6f * e, y + 3.6f * e); corte.lineTo(x - 5 * e, y + 1.4f * e); corte.lineTo(x - 1.6f * e, y + 1.5f * e); corte.lineTo(x - 3.6f * e, y + 7.4f * e); corte.lineTo(x - 1.8f * e, y + 7.4f * e); corte.lineTo(x + 2.5f * e, y + 1.5f * e); corte.lineTo(x + 5 * e, y + 1.5f * e); corte.quadTo(x + 7.5f * e, y + 1.5f * e, x + 8 * e, y); corte.close(); p.setColor(col); c.drawPath(corte, p); }
    private void pildora(Canvas c, float x, float cy, float w, int col) { r.set(x, cy - U.dp(10), x + w, cy + U.dp(10)); p.setColor(U.alfa(col, .15f)); c.drawRoundRect(r, U.dp(10), U.dp(10), p); }
    private static void texto(Canvas c, String s, float x, float cy, Paint q) { Paint.FontMetrics f = q.getFontMetrics(); c.drawText(s, x, cy - (f.ascent + f.descent) / 2 - q.getTextSize() * .02f, q); }
    private void rayo(Canvas c, float x, float y, int col) { corte.rewind(); float e = U.dp(1); corte.moveTo(x + 1.2f * e, y - 5.4f * e); corte.lineTo(x - 3 * e, y + .8f * e); corte.lineTo(x - .3f * e, y + .8f * e); corte.lineTo(x - 1.2f * e, y + 5.4f * e); corte.lineTo(x + 3 * e, y - .8f * e); corte.lineTo(x + .3f * e, y - .8f * e); corte.close(); p.setColor(col); c.drawPath(corte, p); }
    private void disco(Canvas c, float x, float y, float r0, float a) {
        c.save(); c.rotate(giro, x, y); p.setShader(new SweepGradient(x, y, new int[]{0xFF15141C, 0xFF4A4658, 0xFF15141C, 0xFF4A4658, 0xFF15141C}, null)); p.setAlpha((int) (255 * a)); c.drawCircle(x, y, r0, p); p.setShader(null); p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(U.dp(.6f)); p.setColor(U.alfa(0x22FFFFFF, a)); for (int i = 0; i < 3; i++) c.drawCircle(x, y, r0 * (.62f + .14f * i), p); p.setStyle(Paint.Style.FILL);
        t.set(x - r0 * .46f, y - r0 * .46f, x + r0 * .46f, y + r0 * .46f); p.setColor(-1); p.setAlpha((int) (255 * a)); c.drawBitmap(luna, null, t, p); c.restore();
    }
    private void ondas(Canvas c, float x, float y, float a) { for (int i = 0; i < 4; i++) { float v = U.dp(3) + U.dp(8) * Math.abs((float) Math.sin(giro * .06f * (1 + i * .23f) + i * 1.7f)); r.set(x - U.dp(9) + i * U.dp(5), y - v / 2, x - U.dp(6) + i * U.dp(5), y + v / 2); p.setColor(U.alfa(U.LILA, a)); c.drawRoundRect(r, U.dp(1.5f), U.dp(1.5f), p); } }

    private void tecla(int k) { long n = SystemClock.uptimeMillis(); audio.dispatchMediaKeyEvent(new KeyEvent(n, n, KeyEvent.ACTION_DOWN, k, 0)); audio.dispatchMediaKeyEvent(new KeyEvent(n, n, KeyEvent.ACTION_UP, k, 0)); }
    private int boton(float x, float y) { if (!abierta || !musica) return -1; for (int i = 0; i < 3; i++) if (Math.hypot(x - (isla.left + U.dp(114) + i * U.dp(60)), y - (alto() + U.dp(62))) < U.dp(29)) return i; return -1; }
    private float y0, x0; private boolean dentro;
    @Override public boolean onTouchEvent(MotionEvent e) {
        float x = e.getX(), y = e.getY();
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: x0 = x; y0 = y; t.set(isla); t.inset(-U.dp(6), -U.dp(8)); dentro = hayIsla() && t.contains(x, y); if (!dentro && !der.contains(x, y) && !izq.contains(x, y)) { if (abierta) abre(false); return false; } apretado = boton(x, y); if (dentro && !abierta) { late.a(1); } invalidate(); return true;
            case MotionEvent.ACTION_MOVE: if (y - y0 > U.dp(26) && !dentro) { if (x0 > getWidth() * .6f) in.centro(-1); else in.avisos(); e.setAction(MotionEvent.ACTION_CANCEL); y0 = 1e9f; }
                else if (dentro && Math.abs(y - y0) > U.dp(18) && y0 < 1e8f) { if (y < y0 && abierta) abre(false); late.a(0); apretado = -1; y0 = 1e9f; } return true;          // deslizar sobre la isla no es tocarla; hacia arriba la cierra
            case MotionEvent.ACTION_UP: late.a(0); if (y0 > 1e8f) return true;
                if (apretado >= 0) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); tecla(apretado == 0 ? KeyEvent.KEYCODE_MEDIA_PREVIOUS : apretado == 1 ? KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE : KeyEvent.KEYCODE_MEDIA_NEXT); apretado = -1; abre(true); }
                else if (dentro) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); if (abierta && !musica) { abre(false); if (cuenta() || feliz()) in.fiesta(); } else abre(!abierta); }
                else in.centro(izq.contains(x, y) ? 1 : 0); invalidate(); return true;
            case MotionEvent.ACTION_CANCEL: late.a(0); apretado = -1; invalidate(); return true;
        }
        return true;
    }
}
