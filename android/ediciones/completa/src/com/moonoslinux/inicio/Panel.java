package com.moonoslinux.inicio;

import android.app.ActivityOptions;
import android.app.PendingIntent;
import android.bluetooth.BluetoothAdapter;
import android.bluetooth.BluetoothManager;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.graphics.*;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraManager;
import android.media.AudioManager;
import android.net.wifi.WifiManager;
import android.os.*;
import android.provider.Settings;
import android.text.*;
import android.view.*;
import java.io.*;
import java.util.*;

/** El panel de MoonOS: controles, música y avisos en una sola hoja que baja con el dedo. Reemplaza al de Android. */
final class Panel extends View {
    private static final String[] RED = {"Linterna", "Silencio", "Giro", "Datos", "Captura", "Bloquear"}; private static final int[] ICO = {R.drawable.ic_linterna, R.drawable.ic_luna, R.drawable.ic_girar, R.drawable.ic_datos, R.drawable.ic_captura, R.drawable.ic_candado};
    private final Sistema s; private final WindowManager wm; private final AudioManager audio; private final WifiManager wifi; private final BluetoothAdapter bt; private final CameraManager camara; private String flash; private boolean luz; private WindowManager.LayoutParams lp; private final int slop;
    private final Resorte ap = new Resorte(0, 190, .94f, this::va); private final Desliza hoja = new Desliza(this::invalidate); boolean abierto; private boolean puesto, agarrado; private long desde; private float suelto;
    private Bitmap fondo; private String deFondo = ""; private final Handler mano = new Handler(Looper.getMainLooper());
    private float W, H, arriba, abajo, m, yLista; private final RectF[] zona = new RectF[12]; private final RectF t = new RectF(), brillo = new RectF(), volumen = new RectF(), cancion = new RectF(), borra = new RectF(), engranaje = new RectF(); private final Path corte = new Path(); private float vB = .5f, vV; private boolean esWifi, esBt, giro, callado, conRed; private int bateria = 100; private boolean carga; private final Red red;
    private final Paint p = U.pinta(-1), hora = U.texto(44, U.dia, -1), dia = U.texto(13.5f, U.media, 0xB3FFFFFF), tit = U.texto(15, U.semi, -1), sub = U.texto(12.5f, U.normal, 0xA6FFFFFF), mini = U.texto(11, U.media, 0xCCFFFFFF), chico = U.texto(12, U.media, 0x99FFFFFF); private final TextPaint cuerpo = new TextPaint(U.texto(13.5f, U.normal, 0xD9FFFFFF));
    /** Un aviso ya medido: dónde va, cuánto lo corrió el dedo y su texto partido en líneas. */
    private static final class Carta { Avisos.Uno u; float y = -1, al, dx, meta, ve = 1; StaticLayout tx; String ti; boolean sale; Resorte r; }
    private final ArrayList<Carta> cartas = new ArrayList<>(); private float altoLista;

    Panel(Sistema s) {
        super(s); this.s = s; wm = (WindowManager) s.getSystemService(Context.WINDOW_SERVICE); audio = (AudioManager) s.getSystemService(Context.AUDIO_SERVICE); wifi = (WifiManager) s.getSystemService(Context.WIFI_SERVICE); BluetoothManager b = (BluetoothManager) s.getSystemService(Context.BLUETOOTH_SERVICE); bt = b == null ? null : b.getAdapter(); camara = (CameraManager) s.getSystemService(Context.CAMERA_SERVICE); slop = ViewConfiguration.get(s).getScaledTouchSlop(); red = new Red(s, this::postInvalidate);
        for (int i = 0; i < zona.length; i++) zona[i] = new RectF(); mini.setTextAlign(Paint.Align.CENTER); hora.setFontFeatureSettings("tnum"); setFocusableInTouchMode(true); setDefaultFocusHighlightEnabled(false); m = U.dp(16);
        try { for (String q : camara.getCameraIdList()) if (Boolean.TRUE.equals(camara.getCameraCharacteristics(q).get(CameraCharacteristics.FLASH_INFO_AVAILABLE))) { flash = q; break; } if (flash != null) camara.registerTorchCallback(oyeLuz, mano); } catch (Exception e) { /* sin linterna */ }
        Avisos.cambio = () -> { if (puesto) { arma(); invalidate(); } }; pideFondo();
    }
    private final CameraManager.TorchCallback oyeLuz = new CameraManager.TorchCallback() { @Override public void onTorchModeChanged(String id, boolean q) { if (id.equals(flash)) { luz = q; invalidate(); } } };
    void termina() { Avisos.cambio = null; if (flash != null) try { camara.unregisterTorchCallback(oyeLuz); } catch (RuntimeException e) { /* ya estaba suelto */ } }

    // ---- abrir y cerrar
    /** Toda la pantalla; si el celular usa los tres botones de abajo, quedan a la vista para poder usarlos. */
    @SuppressWarnings("deprecation") private int altoVentana() {
        android.util.DisplayMetrics d = new android.util.DisplayMetrics(); Display q = wm.getDefaultDisplay(); q.getRealMetrics(d); android.content.res.Resources r = android.content.res.Resources.getSystem(); int botones = 0;
        if (Build.VERSION.SDK_INT >= 30) { WindowInsets i = wm.getMaximumWindowMetrics().getWindowInsets(); arriba = Bordes.arriba(s, i); int b = i.getInsetsIgnoringVisibility(WindowInsets.Type.navigationBars()).bottom; if (i.isVisible(WindowInsets.Type.navigationBars()) && i.getInsetsIgnoringVisibility(WindowInsets.Type.tappableElement()).bottom > 0) botones = b; abajo = b - botones; }
        else { arriba = Bordes.arriba(s, null); Point p2 = new Point(); q.getSize(p2); int id = r.getIdentifier("navigation_bar_height", "dimen", "android"), gestos = r.getIdentifier("config_navBarInteractionMode", "integer", "android"), b = id == 0 ? 0 : r.getDimensionPixelSize(id); if (d.heightPixels - p2.y < b * .9f) b = 0; if (gestos == 0 || s.getResources().getInteger(gestos) != 2) botones = b; abajo = b - botones; }
        return d.heightPixels - botones;
    }
    @Override protected void onConfigurationChanged(android.content.res.Configuration c) { super.onConfigurationChanged(c); if (puesto) { lp.height = altoVentana(); wm.updateViewLayout(this, lp); post(this::mide); } }
    private void pon() {
        if (puesto) return; puesto = true; desde = SystemClock.uptimeMillis(); lp = Tira.ventana(altoVentana(), 0); if (Build.VERSION.SDK_INT < 30) setSystemUiVisibility(Sistema.sinBarra() ? SYSTEM_UI_FLAG_FULLSCREEN | SYSTEM_UI_FLAG_IMMERSIVE_STICKY | SYSTEM_UI_FLAG_LAYOUT_STABLE : 0); lp.setTitle("MoonOS: panel"); setVisibility(VISIBLE); pideFondo(); hoja.para(); hoja.x = 0; red.empieza(); lee(); arma(); wm.addView(this, lp); if (Build.VERSION.SDK_INT >= 30) getWindowInsetsController().setSystemBarsBehavior(2); requestFocus(); mano.removeCallbacks(cadaRato); mano.postDelayed(cadaRato, 700);
    }
    void saca() { mano.removeCallbacks(cadaRato); abierto = agarrado = false; if (!puesto) return; puesto = false; ap.fija(0); red.termina(); wm.removeViewImmediate(this); }
    private void toque(boolean si) { int f = si ? lp.flags & ~(WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE | WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE) : lp.flags | WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE | WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE; if (puesto && f != lp.flags) { lp.flags = f; wm.updateViewLayout(this, lp); } }
    void abre() { agarrado = false; if (abierto) return; pon(); toque(true); abierto = true; ap.a(1); }
    private long cerro; boolean recienCerrado() { return !abierto && SystemClock.uptimeMillis() - cerro < 1200; }
    void cierra() { if (!puesto) return; cerro = SystemClock.uptimeMillis(); if (abierto) toque(false); abierto = false; ap.a(0); }
    void toma() { if (s.bloqueado()) return; agarrado = true; pon(); suelto = ap.x; ap.fija(ap.x); }
    /** El borde de la hoja sigue al dedo. */
    void arrastra(float d) { if (!puesto) return; float x = suelto + d / alto(); if (x > 1) x = 1 + (x - 1) * .10f; ap.fija(Math.max(0, x)); }
    void suelta(float v) { agarrado = false; if (!puesto) return; float q = v / alto(); boolean si = q > .5f || q > -.5f && ap.x > (suelto > .5f ? .86f : .30f);          // para abrirlo basta un tercio; para cerrarlo, empujarlo un poco
         if (!si) cerro = SystemClock.uptimeMillis(); toque(si); abierto = si; if (si) desde = Math.min(desde, SystemClock.uptimeMillis()); ap.a(si ? 1 : 0, U.lim(q, -8, 8)); }
    /** Se abrió otra app: el panel se quita solo. */
    void otraVentana() { if (abierto && SystemClock.uptimeMillis() - desde > 500) cierra(); }
    private float alto() { return Math.max(1, (H > 0 ? H : getResources().getDisplayMetrics().heightPixels) * .78f); }
    private void va(float x) { if (!abierto && x <= .002f && puesto && !tocando && !agarrado) { mano.post(() -> { if (!abierto && !agarrado && ap.x <= .002f) saca(); }); return; } invalidate(); }
    @Override public boolean dispatchKeyEvent(KeyEvent e) { if (e.getKeyCode() == KeyEvent.KEYCODE_BACK) { if (e.getAction() == KeyEvent.ACTION_UP) cierra(); return true; } return super.dispatchKeyEvent(e); }

    // ---- el estado del celular
    private final Runnable cadaRato = new Runnable() { public void run() { lee(); invalidate(); if (puesto) mano.postDelayed(this, 700); } };
    private void lee() {
        vV = audio.getStreamVolume(AudioManager.STREAM_MUSIC) / (float) Math.max(1, audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC)); int b = Settings.System.getInt(s.getContentResolver(), Settings.System.SCREEN_BRIGHTNESS, 128); if (en != 100) vB = (float) Math.pow(U.lim(b / (float) topeBrillo()), 1 / 2.2); giro = Settings.System.getInt(s.getContentResolver(), Settings.System.ACCELEROMETER_ROTATION, 0) != 0; callado = Avisos.callado(); conRed = red.wifi >= 0;
        try { esWifi = wifi != null && wifi.isWifiEnabled(); esBt = bt != null && bt.isEnabled(); } catch (SecurityException e) { esBt = false; } Intent i = s.registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED)); if (i != null) { bateria = i.getIntExtra(BatteryManager.EXTRA_LEVEL, 100) * 100 / Math.max(1, i.getIntExtra(BatteryManager.EXTRA_SCALE, 100)); carga = i.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) != 0; }
    }
    private static int topeBrillo() { int id = android.content.res.Resources.getSystem().getIdentifier("config_screenBrightnessSettingMaximum", "integer", "android"); int n = id == 0 ? 255 : android.content.res.Resources.getSystem().getInteger(id); return n < 100 ? 255 : n; }
    private void pideFondo() {          // el fondo de MoonOS, desenfocado: el panel se ve igual encima de cualquier app
        String n = U.pref.getString("fondo", "dunas"); File f = new File(s.getFilesDir(), "mi-fondo.jpg"); String q = n + (n.equals("propio") ? f.lastModified() : 0); if (q.equals(deFondo)) return; deFondo = q;
        new Thread(() -> { try (InputStream i = n.equals("propio") ? new FileInputStream(f) : s.getAssets().open("mini/" + n + ".jpg")) {
            BitmapFactory.Options o = new BitmapFactory.Options(); o.inSampleSize = n.equals("propio") ? 8 : 1; Bitmap b = BitmapFactory.decodeStream(i, null, o); if (b == null) return; int w = 54, h = 120; Bitmap c = Bitmap.createScaledBitmap(b, w, h, true); int[] px = new int[w * h]; c.getPixels(px, 0, w, 0, 0, w, h); for (int k = 0; k < 3; k++) Fondo.desenfoca(px, w, h, 4);
            Bitmap g = Bitmap.createScaledBitmap(Bitmap.createBitmap(px, w, h, Bitmap.Config.ARGB_8888), w * 4, h * 4, true); mano.post(() -> { fondo = g; invalidate(); }); } catch (IOException | RuntimeException e) { /* queda el color liso */ } }, "fondo del panel").start();
    }

    private static String en(String n, RectF z) { return " " + n + "=" + Math.round(z.centerX()) + "," + Math.round(z.centerY()); }
    String estado() { return "panel=" + (abierto ? 1 : 0) + " x=" + Math.round(ap.x * 100) + " puesto=" + (puesto ? 1 : 0) + en("wifi", zona[0]) + en("bluetooth", zona[1]) + en("giro", zona[4]) + en("brillo", brillo) + " musica=" + (conMusica ? Avisos.suena ? 2 : 1 : 0) + " pausa=" + Math.round(cancion.right - U.dp(71)) + "," + Math.round(cancion.centerY()) + " tirador=" + Math.round(W / 2) + "," + Math.round(H - abajo - U.dp(20)) + " aviso=" + Math.round(cancion.centerX()) + "," + Math.round(yLista + U.dp(26)); }

    // ---- medidas
    @Override protected void onSizeChanged(int w, int h, int a, int b) { mide(); }
    private void mide() {
        W = getWidth(); H = getHeight(); if (W == 0) return; boolean lado = W > H * 1.15f;          // con el celular de lado: los controles a la izquierda y los avisos a la derecha
        float an = lado ? Math.min(W / 2 - U.dp(54), U.dp(420)) : Math.min(W - 2 * m, U.dp(440)), x0 = lado ? W / 2 - U.dp(14) - an : (W - an) / 2, g = U.dp(10), y = lado ? U.dp(22) : Math.max(arriba, U.dp(30)) + U.dp(12); engranaje.set(x0 + an - U.dp(44), y + U.dp(6), x0 + an, y + U.dp(50)); y += U.dp(84);
        for (int i = 0; i < 2; i++) zona[i].set(x0 + i * (an + g) / 2, y, x0 + i * (an + g) / 2 + (an - g) / 2, y + U.dp(66)); y += U.dp(66) + U.dp(16);
        float c = an / 6; for (int i = 0; i < 6; i++) zona[2 + i].set(x0 + i * c, y, x0 + (i + 1) * c, y + U.dp(74)); y += U.dp(74) + U.dp(12);
        brillo.set(x0, y, x0 + (an - g) / 2, y + U.dp(50)); volumen.set(x0 + (an + g) / 2, y, x0 + an, y + U.dp(50)); y += U.dp(50) + U.dp(12); if (lado) { x0 = W / 2 + U.dp(14); y = engranaje.top; } cancion.set(x0, y, x0 + an, y + U.dp(72)); if (hayMusica()) y += U.dp(72) + U.dp(12); borra.set(x0 + an - U.dp(96), y, x0 + an, y + U.dp(34)); yLista = y + U.dp(38); arma();
    }
    private boolean hayMusica() { return Avisos.musica != null && !Avisos.cancion.isEmpty(); }
    private boolean conMusica;
    private void arma() {
        if (W == 0) return; if (conMusica != hayMusica()) { conMusica = !conMusica; mide(); return; } HashMap<String, Carta> antes = new HashMap<>(); for (Carta c : cartas) antes.put(c.u.clave, c); cartas.clear(); int an = Math.round(borra.right - cancion.left - U.dp(70)); float y = 0;
        for (Avisos.Uno u : Avisos.lista) {
            Carta c = antes.get(u.clave); if (c == null || c.sale) { c = new Carta(); if (!antes.isEmpty()) c.ve = 0; } boolean igual = c.u != null && c.u.texto.equals(u.texto) && c.u.titulo.equals(u.titulo); c.u = u; if (!igual) { c.ti = TextUtils.ellipsize(u.titulo, new TextPaint(tit), an - U.dp(58), TextUtils.TruncateAt.END).toString(); c.tx = u.texto.isEmpty() ? null : StaticLayout.Builder.obtain(u.texto, 0, u.texto.length(), cuerpo, an).setMaxLines(2).setEllipsize(TextUtils.TruncateAt.END).setLineSpacing(U.dp(1.5f), 1).build(); c.al = c.tx == null ? U.dp(60) : U.dp(48) + c.tx.getHeight(); }
            c.meta = y; if (c.y < 0) c.y = y; y += c.al + U.dp(8); cartas.add(c);
        }
        altoLista = y; hoja.max = Math.max(0, y - (H - abajo - U.dp(26) - yLista)); if (hoja.x > hoja.max && !tocando) hoja.x = hoja.max;
    }

    // ---- dibujo
    private float e(int i) { return U.suave(.22f + i * .055f, .72f + i * .045f, ap.x); }
    @Override protected void onDraw(Canvas c) {
        if (W == 0) return; float x = Math.max(0, ap.x), yb = Math.min(1.04f, x) * H, r = U.dp(38) * (1 - U.suave(.90f, 1, x)); c.drawColor(U.alfa(0xFF000000, .55f * U.lim(x))); c.save(); corte.rewind(); corte.addRoundRect(0, -U.dp(60), W, yb, r, r, Path.Direction.CW); c.clipPath(corte);
        t.set(0, 0, W, H); if (fondo != null) { p.setColor(-1); c.drawBitmap(fondo, null, t, p); } else c.drawColor(0xFF15131F); c.drawColor(0x9C0A0912); c.translate(0, (yb - H) * .42f); int col = -1;
        // la hora y el día
        float v = e(0), y = engranaje.top; Date ya = new Date(); String h = android.text.format.DateFormat.getTimeFormat(s).format(ya).replaceAll("[^0-9:]", ""); hora.setColor(U.alfa(-1, v)); c.drawText(h, brillo.left, y + U.dp(36), hora); Locale es = new Locale("es"); dia.setColor(U.alfa(0xB3FFFFFF, v)); c.drawText(new java.text.SimpleDateFormat("EEEE d 'de' MMMM", es).format(ya) + "  ·  " + bateria + " %" + (carga ? ", cargando" : ""), brillo.left + U.dp(1), y + U.dp(60), dia);
        p.setColor(U.alfa(en == 20 ? 0x40FFFFFF : 0x1FFFFFFF, v)); c.drawOval(engranaje, p); U.icono(c, s, R.drawable.ic_ajustes, engranaje.centerX(), engranaje.centerY(), U.dp(22), U.alfa(-1, v));
        grande(c, 0, R.drawable.ic_wifi, "Wi-Fi", !esWifi ? "Apagado" : conRed ? "Conectado" : "Encendido", esWifi, e(1)); grande(c, 1, R.drawable.ic_bluetooth, "Bluetooth", bt == null ? "No tiene" : esBt ? "Encendido" : "Apagado", esBt, e(1));
        boolean[] on = {luz, callado, giro, false, false, false}; for (int i = 0; i < 6; i++) { RectF z = zona[2 + i]; float a = e(2) * (i > 3 && Build.VERSION.SDK_INT < 28 ? .35f : 1), l = U.dp(25) * (en == 2 + i ? .90f : 1), cx = z.centerX(), cy = z.top + U.dp(25); p.setColor(U.alfa(on[i] ? 0xF2FFFFFF : 0x21FFFFFF, a)); c.drawCircle(cx, cy, l, p); U.icono(c, s, ICO[i], cx, cy, U.dp(22), U.alfa(on[i] ? 0xFF15131F : -1, a)); mini.setColor(U.alfa(0xCCFFFFFF, a)); c.drawText(RED[i], cx, z.top + U.dp(68), mini); }
        barra(c, brillo, vB, R.drawable.ic_sol, e(3)); barra(c, volumen, vV, R.drawable.ic_volumen, e(3)); if (conMusica) musica(c, e(4)); lista(c, e(conMusica ? 5 : 4)); c.restore();
        // el tirador, siempre en el borde de la hoja
        p.setColor(U.alfa(0x66FFFFFF, U.suave(.05f, .3f, x))); t.set(W / 2 - U.dp(22), yb - U.dp(12) - Math.max(0, abajo - U.dp(8)) * U.suave(.9f, 1, x), W / 2 + U.dp(22), 0); t.bottom = t.top + U.dp(4.5f); c.drawRoundRect(t, U.dp(3), U.dp(3), p);
    }
    private void grande(Canvas c, int i, int ic, String n, String d, boolean si, float a) { RectF z = zona[i]; t.set(z); if (en == i) t.inset(U.dp(3), U.dp(3)); p.setColor(U.alfa(si ? 0xF2FFFFFF : 0x21FFFFFF, a)); c.drawRoundRect(t, U.dp(24), U.dp(24), p); int k = si ? 0xFF15131F : -1; p.setColor(U.alfa(si ? 0xFF7C67F2 : 0x26FFFFFF, a)); c.drawCircle(z.left + U.dp(33), z.centerY(), U.dp(20), p); U.icono(c, s, ic, z.left + U.dp(33), z.centerY(), U.dp(21), U.alfa(-1, a)); tit.setColor(U.alfa(k, a)); c.drawText(n, z.left + U.dp(63), z.centerY() - U.dp(2), tit); sub.setColor(U.alfa(si ? 0xB315131F : 0xA6FFFFFF, a)); c.drawText(d, z.left + U.dp(63), z.centerY() + U.dp(16), sub); }
    private void barra(Canvas c, RectF z, float v, int ic, float a) { corte.rewind(); corte.addRoundRect(z, U.dp(20), U.dp(20), Path.Direction.CW); c.save(); c.clipPath(corte); p.setColor(U.alfa(0x21FFFFFF, a)); c.drawRect(z, p); p.setColor(U.alfa(0xF2FFFFFF, a)); c.drawRect(z.left, z.top, z.left + z.width() * U.lim(v), z.bottom, p); c.restore(); U.icono(c, s, ic, z.left + U.dp(26), z.centerY(), U.dp(22), U.alfa(v * z.width() > U.dp(26) ? 0xFF15131F : -1, a)); }
    private void musica(Canvas c, float a) {
        p.setColor(U.alfa(0x21FFFFFF, a)); c.drawRoundRect(cancion, U.dp(24), U.dp(24), p); t.set(cancion.left + U.dp(10), cancion.top + U.dp(10), cancion.left + U.dp(62), cancion.bottom - U.dp(10)); corte.rewind(); corte.addRoundRect(t, U.dp(14), U.dp(14), Path.Direction.CW); c.save(); c.clipPath(corte); if (Avisos.caratula != null) { p.setColor(-1); p.setAlpha((int) (255 * a)); c.drawBitmap(Avisos.caratula, null, t, p); } else { p.setColor(U.alfa(0xFF7C67F2, a)); c.drawRect(t, p); U.icono(c, s, R.drawable.ic_volumen, t.centerX(), t.centerY(), U.dp(24), U.alfa(-1, a)); } c.restore();
        float an = cancion.width() - U.dp(74) - U.dp(142); tit.setColor(U.alfa(-1, a)); c.drawText(TextUtils.ellipsize(Avisos.cancion, new TextPaint(tit), an, TextUtils.TruncateAt.END).toString(), cancion.left + U.dp(74), cancion.centerY() - U.dp(2), tit); sub.setColor(U.alfa(0xA6FFFFFF, a)); c.drawText(TextUtils.ellipsize(Avisos.artista, new TextPaint(sub), an, TextUtils.TruncateAt.END).toString(), cancion.left + U.dp(74), cancion.centerY() + U.dp(16), sub);
        int[] ic = {R.drawable.ic_atras, Avisos.suena ? R.drawable.ic_pausa : R.drawable.ic_tocar, R.drawable.ic_sigue}; for (int i = 0; i < 3; i++) U.icono(c, s, ic[i], cancion.right - U.dp(116) + i * U.dp(45), cancion.centerY(), U.dp(i == 1 ? 27 : 23) * (en == 30 + i ? .85f : 1), U.alfa(-1, a));
    }
    private void lista(Canvas c, float a) {
        float x0 = cancion.left, x1 = cancion.right; boolean falta = Avisos.yo == null; int n = 0; for (Carta k : cartas) if (k.u.borrable) n++; tit.setColor(U.alfa(-1, a)); c.drawText("Avisos", x0 + U.dp(2), borra.centerY() + U.dp(5), tit); if (n > 0) { chico.setColor(U.alfa(en == 21 ? -1 : 0xFFB9A8FF, a)); c.drawText("Borrar todo", borra.right - U.dp(4) - chico.measureText("Borrar todo"), borra.centerY() + U.dp(4.5f), chico); }
        if (cartas.isEmpty()) { p.setColor(U.alfa(0x14FFFFFF, a)); t.set(x0, yLista, x1, yLista + U.dp(58)); c.drawRoundRect(t, U.dp(22), U.dp(22), p); String z = falta ? "Toca aquí para que tus avisos salgan en este panel" : "No tienes avisos"; sub.setColor(U.alfa(0xB3FFFFFF, a)); c.drawText(z, (x0 + x1 - sub.measureText(z)) / 2, t.centerY() + U.dp(4.5f), sub); return; }
        c.save(); c.clipRect(0, yLista - U.dp(4), W, H - Math.max(U.dp(22), abajo + U.dp(4)) + (ap.x < 1 ? H : 0)); long ya = System.currentTimeMillis(); boolean sigue = false;
        for (Carta k : cartas) {
            if (Math.abs(k.y - k.meta) > .5f) { k.y += (k.meta - k.y) * .22f; sigue = true; } else k.y = k.meta; if (k.ve < 1) { k.ve = Math.min(1, k.ve + .07f); sigue = true; } float y = yLista + k.y - hoja.x; if (y > H || y + k.al < yLista - U.dp(8)) continue; float b = a * U.suave(.2f, 1, k.ve) * (1 - U.lim(Math.abs(k.dx) / W)); c.save(); c.translate(k.dx, 0); t.set(x0, y, x1, y + k.al); p.setColor(U.alfa(k == carta && !mueve ? 0x33FFFFFF : 0x21FFFFFF, b)); c.drawRoundRect(t, U.dp(22), U.dp(22), p);
            if (k.u.icono.color != null) { p.setColor(-1); p.setAlpha((int) (255 * b)); t.set(x0 + U.dp(12), y + U.dp(13), x0 + U.dp(46), y + U.dp(47)); c.drawBitmap(k.u.icono.color, null, t, p); } tit.setColor(U.alfa(-1, b)); c.drawText(k.ti, x0 + U.dp(58), y + U.dp(k.tx == null ? 35 : 26), tit); String z = hace(ya - k.u.hora); chico.setColor(U.alfa(0x99FFFFFF, b)); c.drawText(z, x1 - U.dp(14) - chico.measureText(z), y + U.dp(26), chico);
            if (k.tx != null) { cuerpo.setColor(U.alfa(0xD9FFFFFF, b)); c.translate(x0 + U.dp(58), y + U.dp(34)); k.tx.draw(c); } c.restore();
        }
        c.restore(); if (sigue) postInvalidateOnAnimation();
    }
    private static String hace(long ms) { long n = ms / 60000; return n < 1 ? "ahora" : n < 60 ? n + " min" : n < 1440 ? n / 60 + " h" : n / 1440 + " d"; }

    // ---- toques.  en: 0-1 grandes, 2-7 redondos, 20 ajustes, 21 borrar, 30-32 música, 100 brillo, 101 volumen
    private int en = -1; private float x0, y0, ax, ay; private boolean mueve, tocando; private int modo; private Carta carta; private VelocityTracker vel; private final Runnable largo = this::sostiene;
    private int cual(float x, float y) {
        for (int i = 0; i < 8; i++) if (zona[i].contains(x, y)) return i; if (engranaje.contains(x, y)) return 20; if (borra.contains(x, y)) return 21; if (brillo.contains(x, y)) return 100; if (volumen.contains(x, y)) return 101;
        if (conMusica && cancion.contains(x, y)) for (int i = 0; i < 3; i++) if (Math.abs(x - (cancion.right - U.dp(116) + i * U.dp(45))) < U.dp(22)) return 30 + i; return -1;
    }
    @Override public boolean onTouchEvent(MotionEvent e) {
        float x = e.getX(), y = e.getY(); if (vel == null) vel = VelocityTracker.obtain(); vel.addMovement(e);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: if (!abierto) return false; tocando = true; x0 = ax = x; y0 = ay = y; mueve = false; modo = 0; hoja.para(); en = cual(x, y); carta = null; if (y > yLista && x > cancion.left && en < 0) for (Carta k : cartas) { float q = yLista + k.y - hoja.x; if (y >= q && y < q + k.al) carta = k; } if (en >= 100) pone(x); if (en >= 0 && en < 8) mano.postDelayed(largo, 450); invalidate(); return true;
            case MotionEvent.ACTION_MOVE: sigue(x, y); return true;
            case MotionEvent.ACTION_UP: sigue(x, y); tocando = false; mano.removeCallbacks(largo); vel.computeCurrentVelocity(1000); float vx = vel.getXVelocity(), vy = vel.getYVelocity(); fin();
                if (modo == 1) { final Carta k = carta; boolean va = k.u.borrable && (Math.abs(k.dx) > W * .32f || Math.abs(vx) > U.dp(900) && vx * k.dx > 0); if (va) k.sale = true; k.r = new Resorte(k.dx, va ? 160 : 300, va ? 1 : .8f, v -> { k.dx = v; invalidate(); }); k.r.a(va ? Math.signum(k.dx) * W * 1.1f : 0, vx); if (va) mano.postDelayed(() -> { Avisos.borra(k.u); arma(); invalidate(); }, 170); }
                else if (modo == 2) hoja.suelta(-vy); else if (modo == 3) suelta(vy); else if (!mueve) toca(); en = -1; carta = null; invalidate(); return true;
            case MotionEvent.ACTION_CANCEL: tocando = false; mano.removeCallbacks(largo); fin(); if (modo == 1) carta.dx = 0; if (modo == 3) suelta(0); en = -1; carta = null; invalidate(); return true;
        }
        return true;
    }
    /** El dedo va por aquí. También se usa al soltar: en un celular lento, un gesto rápido puede llegar sin puntos de por medio. */
    private void sigue(float x, float y) {
        if (en >= 100) { pone(x); return; }
        if (!mueve && Math.hypot(x - x0, y - y0) > slop) { mueve = true; mano.removeCallbacks(largo); en = -1; boolean lado = Math.abs(x - x0) > Math.abs(y - y0); modo = lado && carta != null ? 1 : lado ? 9 : y0 > yLista && y0 < H - abajo - U.dp(44) && hoja.max > 0 && !(y < y0 && hoja.x >= hoja.max) ? 2 : 3;          // desde el tirador de abajo siempre se cierra
            ay = y0 + (y > y0 ? slop : -slop); ax = x0 + (x > x0 ? slop : -slop); if (modo == 3) { suelto = ap.x; ap.fija(ap.x); y0 = ay; } }
        if (modo == 1) { carta.dx = (x - ax) * (carta.u.borrable ? 1 : .22f); invalidate(); } else if (modo == 2) { hoja.mueve(ay - y); ay = y; } else if (modo == 3) arrastra(Math.min(0, y - y0) + Math.max(0, y - y0) * .2f);
    }
    private void fin() { if (vel != null) { vel.recycle(); vel = null; } }
    private void pone(float x) {
        RectF z = en == 100 ? brillo : volumen; float v = U.lim((x - z.left) / z.width());
        if (en == 101) { vV = v; int n = Math.round(v * audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC)); if (n != audio.getStreamVolume(AudioManager.STREAM_MUSIC)) try { audio.setStreamVolume(AudioManager.STREAM_MUSIC, n, 0); } catch (SecurityException e) { /* «No molestar» no deja */ } }
        else if (!Settings.System.canWrite(s)) { en = -1; permiso(); } else { vB = v; int n = Math.max(1, Math.round((float) Math.pow(Math.max(.02f, v), 2.2) * topeBrillo())); Settings.System.putInt(s.getContentResolver(), Settings.System.SCREEN_BRIGHTNESS_MODE, 0); Settings.System.putInt(s.getContentResolver(), Settings.System.SCREEN_BRIGHTNESS, n); }
        invalidate();
    }
    private void permiso() { cierra(); try { s.startActivity(new Intent(Settings.ACTION_MANAGE_WRITE_SETTINGS, android.net.Uri.fromParts("package", s.getPackageName(), null)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Exception e) { /* este celular no tiene esa página */ } }
    /** Dejar el dedo puesto lleva a los ajustes de eso mismo. */
    private void sostiene() { int i = en; if (i < 0) return; performHapticFeedback(HapticFeedbackConstants.LONG_PRESS); mueve = true; modo = 9; en = -1; ajustes(i); }
    private void ajustes(int i) { String[] a = {Settings.ACTION_WIFI_SETTINGS, Settings.ACTION_BLUETOOTH_SETTINGS, null, "android.settings.ZEN_MODE_SETTINGS", Settings.ACTION_DISPLAY_SETTINGS, "android.settings.NETWORK_OPERATOR_SETTINGS", null, Settings.ACTION_SECURITY_SETTINGS}; if (a[i] != null) s.va(a[i], Settings.ACTION_SETTINGS); }
    @SuppressWarnings({"deprecation", "MissingPermission"}) private void toca() {
        if (en >= 0) performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
        switch (en) {
            case 0: if (wifi == null || !wifi.setWifiEnabled(!esWifi)) ajustes(0); else esWifi = !esWifi; return;
            case 1: try { if (bt == null || !(esBt ? bt.disable() : bt.enable())) ajustes(1); else esBt = !esBt; } catch (SecurityException e) { ajustes(1); } return;
            case 2: if (flash != null) try { camara.setTorchMode(flash, !luz); } catch (Exception e) { /* la cámara está ocupada */ } return;
            case 3: if (Avisos.yo == null) { s.va("android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS"); return; } callado = !callado; Avisos.calla(callado); return;
            case 4: if (!Settings.System.canWrite(s)) { permiso(); return; } giro = !giro; Settings.System.putInt(s.getContentResolver(), Settings.System.ACCELEROMETER_ROTATION, giro ? 1 : 0); return;
            case 5: ajustes(5); return;
            case 6: if (Build.VERSION.SDK_INT < 28) return; cierra(); mano.postDelayed(() -> s.performGlobalAction(9), 700); return;          // captura
            case 7: if (Build.VERSION.SDK_INT < 28) return; saca(); s.performGlobalAction(8); return;                                       // bloquear
            case 20: s.va(Settings.ACTION_SETTINGS); return;
            case 21: Avisos.borraTodo(); arma(); return;
            case 30: case 31: case 32: if (Avisos.musica != null) { android.media.session.MediaController.TransportControls q = Avisos.musica.getTransportControls(); if (en == 30) q.skipToPrevious(); else if (en == 32) q.skipToNext(); else if (Avisos.suena) q.pause(); else q.play(); } return;
        }
        if (carta != null) { Avisos.Uno u = carta.u; if (u.abre == null) return; performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); cierra(); try { ActivityOptions o = ActivityOptions.makeBasic(); if (Build.VERSION.SDK_INT >= 34) o.setPendingIntentBackgroundActivityStartMode(ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOWED); u.abre.send(s, 0, null, null, null, null, o.toBundle()); if (u.seVa) Avisos.borra(u); } catch (PendingIntent.CanceledException e) { Avisos.borra(u); } }
        else if (cartas.isEmpty() && Avisos.yo == null && y0 > yLista && y0 < yLista + U.dp(58)) s.va("android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS");
        else if (y0 > yLista + altoLista && y0 > H * .6f) cierra();
    }
}
