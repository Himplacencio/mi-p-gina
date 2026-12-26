package com.moonoslinux.eclipse;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.*;
import android.graphics.*;
import android.graphics.drawable.*;
import android.hardware.camera2.*;
import android.net.Uri;
import android.os.*;
import android.provider.AlarmClock;
import android.text.*;
import android.text.style.StyleSpan;
import android.view.*;
import android.view.inputmethod.EditorInfo;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.*;
import org.json.*;

/** Eclipse en el celular: el chat, las órdenes y los ajustes. Lo que contesta la IA solo se muestra: las órdenes salen únicamente de lo que escribe la persona. */
public final class Chat extends Activity {
    static final int NOCHE = 0xFF0B0A14, CAJA = 0xFF17151F, BORDE = 0xFF2A2735, MIA = 0xFF252033, SOL = 0xFFF5B65A, GRIS = 0xFF908C9E, BLANCO = 0xFFF1EFF6;
    private static final String FICHA = "Eres Eclipse, el asistente de MoonOS en el celular. Respondes en español, corto y claro. Si no sabes algo con seguridad, dilo en vez de inventarlo. No puedes ver la pantalla ni manejar el celular.\n"
        + "Datos de MoonOS para Android: es una pantalla de inicio gratis y sin anuncios. En Ajustes de MoonOS (deja el dedo en el fondo y toca Ajustes) están: Fondos, para cambiar el fondo; Isla, para quitar o poner la isla de arriba; Pantalla de inicio, para volver a la de antes; y Buscar actualización.\n"
        + "MoonOS para PC es un Linux gratis para jugar, basado en Arch Linux: moonoslinux.com.\nLa persona puede escribirte órdenes como «abre la calculadora», «pon una alarma a las 7», «prende la linterna» o «busca recetas de pan».";
    private SharedPreferences pref; private Modelo modelo; private float d; private Typeface normal, media, semi, negrita; private final Handler h = new Handler(Looper.getMainLooper());
    private LinearLayout lista, todo; private ScrollView hoja; private EditText pide; private ImageView manda; private TextView donde, abajo; private View otra;
    private JSONArray charla = new JSONArray(); private String archivo; private boolean ocupado; private int turno; private Api api; private TextView escribe; private final StringBuilder junta = new StringBuilder(); private final ByteArrayOutputStream nada = new ByteArrayOutputStream();
    private Messenger motor; private boolean unido; private Message espera; private String gasto = ""; private boolean pinta;
    private final Runnable suelta = this::suelta;

    private int r(float x) { return Math.round(x * d); }
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b); d = getResources().getDisplayMetrics().density; pref = getSharedPreferences("eclipse", MODE_PRIVATE); modelo = new Modelo(this); normal = letra("regular"); media = letra("medium"); semi = letra("semibold"); negrita = letra("bold");
        FrameLayout raiz = new FrameLayout(this); raiz.setBackgroundColor(NOCHE); setContentView(raiz); todo = columna(); raiz.addView(todo, -1, -1);
        if (Build.VERSION.SDK_INT >= 30) { getWindow().setDecorFitsSystemWindows(false); raiz.setOnApplyWindowInsetsListener((v, i) -> { Insets q = i.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime()); v.setPadding(q.left, q.top, q.right, q.bottom); if (i.isVisible(WindowInsets.Type.ime())) alFinal(); return WindowInsets.CONSUMED; }); }
        LinearLayout alto = fila(); alto.setPadding(r(16), r(10), r(8), r(6)); ImageView sol = new ImageView(this); sol.setImageResource(R.drawable.eclipse); alto.addView(sol, r(34), r(34)); LinearLayout t = columna(); t.setPadding(r(10), 0, 0, 0); t.addView(texto("Eclipse", 18, negrita, BLANCO)); donde = texto("", 12, media, GRIS); t.addView(donde); alto.addView(t, new LinearLayout.LayoutParams(0, -2, 1));
        alto.addView(boton("mas", "Chat nuevo", v -> nuevo()), r(44), r(44)); alto.addView(boton("lista", "Tus chats", v -> chats()), r(44), r(44)); alto.addView(boton("rueda", "Ajustes", v -> ajustes()), r(44), r(44)); todo.addView(alto);
        hoja = new ScrollView(this); hoja.setFillViewport(true); hoja.setVerticalScrollBarEnabled(false); lista = columna(); lista.setPadding(r(16), r(8), r(16), r(12)); hoja.addView(lista, -1, -2); todo.addView(hoja, new LinearLayout.LayoutParams(-1, 0, 1));
        LinearLayout caja = fila(); caja.setBackground(fondo(CAJA, 26, BORDE)); caja.setPadding(r(18), r(5), r(6), r(5)); caja.setGravity(Gravity.BOTTOM); pide = campo("Escríbele a Eclipse…", 15.5f); pide.setBackground(null); pide.setMaxLines(5); pide.setPadding(0, r(10), r(8), r(10)); pide.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES | InputType.TYPE_TEXT_FLAG_MULTI_LINE); pide.setFilters(new InputFilter[]{new InputFilter.LengthFilter(4000)});
        pide.setOnEditorActionListener((v, a, e) -> { if (a == EditorInfo.IME_ACTION_SEND) { envia(); return true; } return false; }); caja.addView(pide, new LinearLayout.LayoutParams(0, -2, 1)); manda = new ImageView(this); manda.setBackground(fondo(SOL, 22, 0)); manda.setScaleType(ImageView.ScaleType.CENTER); manda.setOnClickListener(v -> { if (ocupado) para(); else envia(); }); caja.addView(manda, r(44), r(44));
        LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(-1, -2); l.setMargins(r(12), 0, r(12), 0); todo.addView(caja, l); abajo = texto("", 11, normal, GRIS); abajo.setGravity(Gravity.CENTER); abajo.setPadding(r(12), r(6), r(12), r(8)); todo.addView(abajo);
        archivo = b != null ? b.getString("archivo") : null; if (archivo != null) lee(archivo); if (b != null) { android.util.Log.i("Eclipse", "Android volvió a crear la pantalla"); pide.setText(b.getString("escrito", "")); pide.setSelection(pide.length()); } boton(); muestra(); llega(getIntent());
    }
    private Typeface letra(String n) { try { return Typeface.createFromAsset(getAssets(), "letra/inter-" + n + ".otf"); } catch (RuntimeException e) { return Typeface.DEFAULT; } }
    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); llega(i); }
    /** Texto que viene del launcher o de «Compartir»: queda escrito y lo manda la persona, para que otra app no pueda dar órdenes. */
    private void llega(Intent i) { String s = i == null ? null : i.getStringExtra(Intent.EXTRA_TEXT); if (s == null) return; android.util.Log.i("Eclipse", "llegó un texto"); i.removeExtra(Intent.EXTRA_TEXT); cierraOtra(); pide.setText(s.length() > 4000 ? s.substring(0, 4000) : s); pide.setSelection(pide.length()); pide.requestFocus(); }
    @Override protected void onSaveInstanceState(Bundle b) { super.onSaveInstanceState(b); b.putString("escrito", pide.getText().toString()); if (charla.length() > 0) b.putString("archivo", archivo); }
    @Override protected void onStart() { super.onStart(); h.removeCallbacks(suelta); mira(); }
    @Override protected void onStop() { super.onStop(); h.removeCallbacks(mira); if (!ocupado) { h.removeCallbacks(suelta); h.postDelayed(suelta, 30000); } }          // fuera de la app no queda nada encendido
    @Override protected void onDestroy() { super.onDestroy(); turno++; h.removeCallbacksAndMessages(null); if (api != null) api.para(); suelta(); }
    @SuppressWarnings("deprecation") @Override public void onBackPressed() { if (otra != null) cierraOtra(); else super.onBackPressed(); }

    // ---- piezas
    private LinearLayout columna() { LinearLayout l = new LinearLayout(this); l.setOrientation(LinearLayout.VERTICAL); return l; }
    private LinearLayout fila() { LinearLayout l = new LinearLayout(this); l.setGravity(Gravity.CENTER_VERTICAL); return l; }
    private TextView texto(String s, float z, Typeface f, int c) { TextView t = new TextView(this); t.setText(s); t.setTextSize(z); t.setTypeface(f); t.setTextColor(c); t.setLineSpacing(r(2), 1); return t; }
    private EditText campo(String pista, float z) { EditText e = new EditText(this); e.setHint(pista); e.setHintTextColor(GRIS); e.setTextColor(BLANCO); e.setTextSize(z); e.setTypeface(normal); e.setBackground(fondo(CAJA, 14, BORDE)); e.setPadding(r(14), r(12), r(14), r(12)); e.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO); return e; }
    private Drawable fondo(int c, float radio, int borde) { GradientDrawable g = new GradientDrawable(); g.setColor(c); g.setCornerRadius(r(radio)); if (borde != 0) g.setStroke(r(1), borde); return new RippleDrawable(android.content.res.ColorStateList.valueOf(0x22FFFFFF), g, null); }
    private ImageView boton(String ic, String nombre, View.OnClickListener f) { ImageView i = new ImageView(this); i.setImageDrawable(new Icono(ic, BLANCO, d)); i.setScaleType(ImageView.ScaleType.CENTER); i.setContentDescription(nombre); i.setBackground(new RippleDrawable(android.content.res.ColorStateList.valueOf(0x33FFFFFF), null, null)); i.setOnClickListener(f); return i; }
    private TextView grande(String s, boolean lleno, View.OnClickListener f) { TextView t = texto(s, 15, semi, lleno ? 0xFF1A1206 : BLANCO); t.setGravity(Gravity.CENTER); t.setPadding(r(16), r(13), r(16), r(13)); t.setBackground(fondo(lleno ? SOL : CAJA, 16, lleno ? 0 : BORDE)); t.setOnClickListener(f); return t; }
    private static LinearLayout.LayoutParams sep(int arriba) { LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(-1, -2); l.topMargin = arriba; return l; }
    private void boton() { manda.setImageDrawable(new Icono(ocupado ? "para" : "sube", 0xFF1A1206, d)); manda.setContentDescription(ocupado ? "Parar" : "Enviar"); }
    /** Negritas y viñetas: lo poco de formato que usan las IA en un chat. */
    private static CharSequence bonito(String s) {
        SpannableStringBuilder b = new SpannableStringBuilder(s.replaceAll("(?m)^#{1,4} +(.+)$", "**$1**").replaceAll("(?m)^(\\s*)[*-] +", "$1• ").replace("`", "")); int i;
        while ((i = TextUtils.indexOf(b, "**")) >= 0) { int f = TextUtils.indexOf(b, "**", i + 2); if (f < 0) { b.delete(i, i + 2); break; } b.setSpan(new StyleSpan(Typeface.BOLD), i, f, 0); b.delete(f, f + 2); b.delete(i, i + 2); } return b;
    }
    private boolean conApi() { return pref.getBoolean("api", false) && !pref.getString("url", "").isEmpty(); }
    private void muestra() {
        String s = conApi() ? pref.getString("servicio", "Mi API") + " · con internet" : modelo.listo() ? "En tu celular · sin internet" : "Solo órdenes por ahora"; donde.setText(s);
        abajo.setText(conApi() ? "Lo que escribes se manda a tu servicio. La IA puede equivocarse." : modelo.listo() ? "Funciona dentro de tu celular. Puede equivocarse: revisa lo importante." : "Las órdenes funcionan sin IA y sin internet.");
        if (charla.length() == 0) bienvenida();
    }

    // ---- el chat
    private void nuevo() { if (ocupado) para(); turno++; ocupado = false; boton(); charla = new JSONArray(); archivo = null; cierraOtra(); muestra(); }
    private void bienvenida() {
        lista.removeAllViews(); lista.setGravity(Gravity.CENTER); ImageView sol = new ImageView(this); sol.setImageResource(R.drawable.eclipse); LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(r(96), r(96)); l.gravity = Gravity.CENTER; lista.addView(sol, l); TextView t = texto("¿En qué te ayudo?", 22, negrita, BLANCO); t.setGravity(Gravity.CENTER); lista.addView(t, sep(r(10)));
        if (!conApi() && !modelo.listo()) {
            float v = modelo.va(this::mira); LinearLayout c = columna(); c.setPadding(r(16), r(16), r(16), r(16)); c.setBackground(fondo(CAJA, 20, BORDE)); c.setClickable(false);
            c.addView(texto(v == 2 ? "Revisando que llegó bien…" : v == 3 ? "Esperando el Wi-Fi…" : v >= 0 ? "Bajando la IA: " + (int) (v * 100) + " %" : "Para conversar, elige una IA", 16, semi, BLANCO)); c.addView(texto(v >= 0 ? "Puedes salir de Eclipse: Android sigue con la descarga." : "Las órdenes de abajo ya funcionan sin ella.", 13, normal, GRIS), sep(r(4)));
            if (v >= 0) { if (v <= 1) { ProgressBar p = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal); p.setMax(1000); p.setProgress((int) (v * 1000)); p.setProgressTintList(android.content.res.ColorStateList.valueOf(SOL)); c.addView(p, sep(r(10))); } if (v != 2) c.addView(grande("Cancelar", false, x -> { modelo.cancela(); muestra(); }), sep(r(12))); }
            else { if (modelo.mal != null) c.addView(texto(modelo.mal, 13, media, SOL), sep(r(8))); c.addView(grande("Usar mi API (recomendado)", true, x -> ajustes()), sep(r(14))); c.addView(texto("Contesta mejor y no exige a tu celular. Necesita internet y una llave tuya.", 12.5f, normal, GRIS), sep(r(6))); c.addView(grande("IA en tu celular (1 GB)", false, x -> ofrece()), sep(r(14))); c.addView(texto("Funciona sin internet y lo que escribes no sale de aquí. Mejor con 8 GB de memoria.", 12.5f, normal, GRIS), sep(r(6))); }
            lista.addView(c, sep(r(20)));
        }
        String[] q = conApi() || modelo.listo() ? new String[]{"¿Cómo quito la isla de MoonOS?", "Escribe un mensaje de cumpleaños para una amiga", "Pon un temporizador de 5 minutos"} : new String[]{"Abre la calculadora", "Prende la linterna", "Pon un temporizador de 5 minutos"};
        for (String s : q) { TextView e = texto(s, 14, media, BLANCO); e.setPadding(r(16), r(12), r(16), r(12)); e.setBackground(fondo(CAJA, 16, BORDE)); e.setOnClickListener(x -> { pide.setText(s); envia(); }); lista.addView(e, sep(r(q[0].equals(s) ? 20 : 8))); }
    }
    private final Runnable mira = this::mira;
    private void mira() { h.removeCallbacks(mira); boolean b = modelo.bajando(); if (b || pinta) { modelo.va(this::mira); muestra(); } pinta = b; if (modelo.bajando()) h.postDelayed(mira, 1500); else if (b) muestra(); }
    private void ofrece() {
        float g = Modelo.memoria(this); String s = "Se baja una sola vez (1 GB) y funciona sin internet: lo que escribes no sale de tu celular.\n\nTu celular tiene " + Math.round(g) + " GB de memoria. " + (g < 5.5 ? "Es poca para esta IA: puede ir muy lenta o cerrarse sola. Te conviene más «Mi API»." : g < 7.5 ? "Debería funcionar, aunque puede ir lenta si tienes muchas apps abiertas." : "Alcanza bien.") + "\n\nSe puede borrar cuando quieras en Ajustes.";
        new AlertDialog.Builder(this).setTitle("IA en tu celular").setMessage(s).setPositiveButton("Bajar con Wi-Fi", (x, y) -> baja(false)).setNeutralButton("También con datos", (x, y) -> baja(true)).setNegativeButton("Ahora no", null).show();
    }
    private void baja(boolean datos) { String mal = modelo.baja(datos); if (mal != null) aviso(mal); cierraOtra(); mira(); muestra(); }
    private void aviso(String s) { Toast.makeText(this, s, Toast.LENGTH_LONG).show(); }

    private TextView burbuja(boolean mia, String s) {
        if (mia) { TextView t = texto(s, 15.5f, normal, BLANCO); t.setTextIsSelectable(true); t.setPadding(r(15), r(10), r(15), r(11)); t.setBackground(fondo(MIA, 20, 0)); t.setMaxWidth(getResources().getDisplayMetrics().widthPixels * 4 / 5); LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(-2, -2); l.gravity = Gravity.END; l.topMargin = r(16); lista.addView(t, l); return t; }
        LinearLayout f = new LinearLayout(this); ImageView sol = new ImageView(this); sol.setImageResource(R.drawable.eclipse); f.addView(sol, r(26), r(26)); TextView t = texto("", 15.5f, normal, BLANCO); t.setText(bonito(s)); t.setTextIsSelectable(true); t.setPadding(r(10), r(3), 0, 0); f.addView(t, new LinearLayout.LayoutParams(0, -2, 1)); lista.addView(f, sep(r(16))); return t;
    }
    private void rehace() { lista.removeAllViews(); lista.setGravity(Gravity.TOP); for (int i = 0; i < charla.length(); i++) { JSONObject m = charla.optJSONObject(i); burbuja("user".equals(m.optString("role")), m.optString("content")); } alFinal(); }
    private void alFinal() { hoja.post(() -> hoja.scrollTo(0, lista.getHeight())); }
    private boolean abajoDelTodo() { return hoja.getScrollY() + hoja.getHeight() >= lista.getHeight() - r(60); }
    private void anota(String quien, String s) { try { charla.put(new JSONObject().put("role", quien).put("content", s)); } catch (JSONException e) { throw new IllegalStateException(e); } guarda(); }

    private void envia() {
        String s = pide.getText().toString().trim(); if (s.isEmpty() || ocupado) return; if (charla.length() == 0) { lista.removeAllViews(); lista.setGravity(Gravity.TOP); } pide.setText(""); burbuja(true, s); anota("user", s);
        Ordenes.Orden o = Ordenes.entiende(s); if (o != null) { String c = haz(o); burbuja(false, c); anota("assistant", c); alFinal(); return; }
        if (!conApi() && !modelo.listo()) { String c = modelo.bajando() ? "Todavía se está bajando la IA. Mientras tanto puedo hacer órdenes, como «abre la calculadora»." : "Para conversar hace falta una IA: elige una en Ajustes. Sin ella puedo hacer órdenes, como «abre la calculadora» o «pon una alarma a las 7»."; burbuja(false, c); anota("assistant", c); alFinal(); return; }
        ocupado = true; boton(); int t = ++turno; junta.setLength(0); nada.reset(); escribe = burbuja(false, conApi() ? "Pensando…" : "Despertando la IA…"); escribe.setTextColor(GRIS); alFinal(); if (conApi()) alServicio(t); else alMotor(t);
    }
    private void pedazo(int t, String s) { if (t != turno || escribe == null) return; junta.append(s); boolean a = abajoDelTodo(); escribe.setTextColor(BLANCO); escribe.setText(bonito(junta.toString().trim())); if (a) alFinal(); }
    private void acaba(int t, String mal) {
        if (t != turno || escribe == null) return; String s = junta.toString().trim(); ocupado = false; boton(); if (!s.isEmpty()) anota("assistant", s); else charla.remove(charla.length() - 1);
        if (mal != null || s.isEmpty()) { TextView e = escribe; if (!s.isEmpty()) { e = texto("", 13, media, SOL); lista.addView(e, sep(r(8))); } e.setTextColor(SOL); e.setText(mal != null ? mal : "Sin respuesta."); } escribe = null; guarda(); if (abajoDelTodo()) alFinal(); h.removeCallbacks(suelta); h.postDelayed(suelta, hasWindowFocus() ? 180000 : 30000);
    }
    private void para() { if (!ocupado) return; if (api != null) api.para(); if (motor != null) manda(Message.obtain(null, Motor.PARA)); acaba(turno, junta.length() == 0 ? "Parado." : null); turno++; }

    private void alServicio(int t) {
        JSONArray c = new JSONArray(); try { c.put(new JSONObject().put("role", "system").put("content", FICHA)); for (int i = Math.max(0, charla.length() - 20); i < charla.length(); i++) c.put(charla.getJSONObject(i)); } catch (JSONException e) { acaba(t, "No se pudo preparar la pregunta."); return; }
        String u = pref.getString("url", ""), m = pref.getString("nombre", ""), k = pref.getString("llave", ""); Api a = api = new Api(); new Thread(() -> { String mal = a.pregunta(u, m, k, c, s -> h.post(() -> pedazo(t, s))); h.post(() -> { if (t == turno) acaba(t, mal); }); }, "api").start();
    }

    // ---- la IA del celular
    private static String sin(String s) { return s.replace("<|", "< |").replace("<think>", "").replace("</think>", ""); }
    /** La charla en el formato del modelo. Cuando ya no cabe, se olvida de una vez la mitad más vieja: así no hay que releer todo en cada pregunta. */
    private String pedido() {
        int de = 0, z = 0, n = charla.length(); for (int i = 0; i < n; i++) { z += largo(i); if (z > 5200) while (de < i && z > 2600) z -= largo(de++); }
        StringBuilder s = new StringBuilder("<|im_start|>system\n").append(FICHA).append("<|im_end|>\n"); for (int i = de; i < n; i++) { JSONObject m = charla.optJSONObject(i); boolean y = "user".equals(m.optString("role")); s.append("<|im_start|>").append(y ? "user\n" : "assistant\n<think>\n\n</think>\n\n").append(sin(m.optString("content"))).append("<|im_end|>\n"); } return s.append("<|im_start|>assistant\n<think>\n\n</think>\n\n").toString();
    }
    private int largo(int i) { return charla.optJSONObject(i).optString("content").length() + 12; }
    private final Messenger oido = new Messenger(new Handler(Looper.getMainLooper()) { @Override public void handleMessage(Message m) {
        int t = m.arg1; if (t != turno) return; Bundle b = m.getData();
        if (m.what == Motor.PEDAZO) pedazo(t, new String(b.getByteArray("p"), StandardCharsets.UTF_8));
        else if (m.what == Motor.FIN) { float[] n = b.getFloatArray("n"); if (n != null) { gasto = String.format(Locale.ROOT, "leyó %.0f en %.1f s, escribió %.0f en %.1f s (%.1f por segundo), %d núcleos", n[0], n[1], n[2], n[3], n[2] / Math.max(.01f, n[3]), Motor.hilos()); android.util.Log.i("Eclipse", "IA: " + gasto); } acaba(t, null); }
        else if (m.what == Motor.FALLA) { android.util.Log.i("Eclipse", "falla: " + b.getString("t")); acaba(t, "No pude contestar: " + b.getString("t") + "."); } } });
    private final ServiceConnection union = new ServiceConnection() {
        @Override public void onServiceConnected(ComponentName n, IBinder b) { motor = new Messenger(b); if (espera != null) { Message m = espera; espera = null; manda(m); } }
        @Override public void onServiceDisconnected(ComponentName n) { motor = null; espera = null; boolean o = ocupado && api == null; suelta(); if (o || ocupado && !conApi()) acaba(turno, "Android cerró la IA, casi siempre por falta de memoria. Cierra otras apps y prueba otra vez."); }
    };
    private void alMotor(int t) {
        h.removeCallbacks(suelta); Message m = Message.obtain(null, Motor.PREGUNTA); Bundle b = new Bundle(); b.putInt("id", t); b.putString("archivo", modelo.archivo().getPath()); b.putString("pedido", pedido()); m.setData(b); m.replyTo = oido; api = null;
        if (motor != null) manda(m); else { espera = m; if (!unido) unido = bindService(new Intent(this, Motor.class), union, BIND_AUTO_CREATE); if (!unido) acaba(t, "No se pudo encender la IA."); }
    }
    private void manda(Message m) { try { motor.send(m); } catch (RemoteException e) { motor = null; if (ocupado) acaba(turno, "La IA se cerró. Prueba otra vez."); } }
    /** Suelta la IA: su proceso termina y devuelve la memoria. */
    private void suelta() { h.removeCallbacks(suelta); if (unido) { unido = false; motor = null; espera = null; try { unbindService(union); } catch (IllegalArgumentException e) { /* ya estaba suelta */ } } }

    // ---- las órdenes
    private String haz(Ordenes.Orden o) {
        try { switch (o.que) {
            case HORA: return "Son las " + android.text.format.DateFormat.getTimeFormat(this).format(new Date()) + ".";
            case FECHA: return "Hoy es " + new java.text.SimpleDateFormat("EEEE d 'de' MMMM 'de' yyyy", new Locale("es")).format(new Date()) + ".";
            case CUENTA: return "Da **" + o.dato + "**.";
            case LINTERNA: { CameraManager c = (CameraManager) getSystemService(CAMERA_SERVICE); for (String id : c.getCameraIdList()) if (Boolean.TRUE.equals(c.getCameraCharacteristics(id).get(CameraCharacteristics.FLASH_INFO_AVAILABLE))) { c.setTorchMode(id, o.a == 1); return o.a == 1 ? "Listo, prendí la linterna." : "Listo, apagué la linterna."; } return "Este celular no tiene linterna."; }
            case ALARMA: startActivity(new Intent(AlarmClock.ACTION_SET_ALARM).putExtra(AlarmClock.EXTRA_HOUR, o.a).putExtra(AlarmClock.EXTRA_MINUTES, o.b).putExtra(AlarmClock.EXTRA_MESSAGE, "Eclipse").putExtra(AlarmClock.EXTRA_SKIP_UI, true)); return String.format(Locale.ROOT, "Le pedí a tu reloj una alarma para las **%02d:%02d**.", o.a, o.b);
            case TEMPORIZADOR: startActivity(new Intent(AlarmClock.ACTION_SET_TIMER).putExtra(AlarmClock.EXTRA_LENGTH, o.a).putExtra(AlarmClock.EXTRA_MESSAGE, "Eclipse").putExtra(AlarmClock.EXTRA_SKIP_UI, true)); return "Le pedí a tu reloj un temporizador de **" + (o.a % 60 == 0 ? o.a / 60 + (o.a == 60 ? " minuto" : " minutos") : o.a + " segundos") + "**.";
            case BUSCAR: startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("https://duckduckgo.com/?q=" + Uri.encode(o.dato)))); return "Busqué «" + o.dato + "» en tu navegador.";
            default: return abre(o.dato);
        } } catch (ActivityNotFoundException | SecurityException e) { return "Tu celular no tiene una app que pueda hacer eso."; } catch (CameraAccessException | RuntimeException e) { return "No pude hacerlo: otra app está usando la cámara o Android no lo permitió."; }
    }
    /** Nombres que la gente usa y que en el celular pueden estar en otro idioma. */
    private static final String[][] OTROS = {{"calculadora", "calculator"}, {"camara", "camera"}, {"reloj", "clock"}, {"ajustes", "configuracion", "settings"}, {"telefono", "phone", "llamadas"}, {"mensajes", "messages"}, {"contactos", "contacts"}, {"fotos", "galeria", "photos", "gallery", "album"}, {"calendario", "calendar"}, {"archivos", "files"}, {"navegador", "internet", "chrome"}, {"correo", "gmail", "email"}, {"musica", "music"}, {"mapas", "maps"}, {"tienda", "play store"}};
    private String abre(String que) {
        LinkedHashSet<String> b = new LinkedHashSet<>(); b.add(que); for (String[] g : OTROS) if (Arrays.asList(g).contains(que)) b.addAll(Arrays.asList(g)); List<android.content.pm.ResolveInfo> apps = getPackageManager().queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0);
        for (int modo = 0; modo < 3; modo++) for (String q : b) for (android.content.pm.ResolveInfo a : apps) { String n = String.valueOf(a.loadLabel(getPackageManager())), l = Ordenes.limpio(n); if (modo == 0 ? l.equals(q) : modo == 1 ? l.startsWith(q) : q.length() > 2 && (" " + l).contains(" " + q)) { startActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER).setClassName(a.activityInfo.packageName, a.activityInfo.name).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED)); return "Listo, abrí **" + n + "**."; } }
        return "No encontré una app que se llame «" + que + "».";
    }

    // ---- chats guardados, solo en este celular
    private File carpeta() { File f = new File(getFilesDir(), "chats"); f.mkdirs(); return f; }
    private void guarda() { if (charla.length() == 0) { if (archivo != null) new File(carpeta(), archivo).delete(); return; } if (archivo == null) archivo = System.currentTimeMillis() + ".json"; try { File t = new File(carpeta(), "nuevo.tmp"); Files.write(t.toPath(), charla.toString().getBytes(StandardCharsets.UTF_8)); Files.move(t.toPath(), new File(carpeta(), archivo).toPath(), StandardCopyOption.REPLACE_EXISTING); } catch (IOException e) { android.util.Log.w("Eclipse", "no se guardó el chat", e); } }
    private static JSONArray carga(File f) { try { return new JSONArray(new String(Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8)); } catch (IOException | JSONException e) { return new JSONArray(); } }
    private void lee(String n) { charla = carga(new File(carpeta(), n)); archivo = charla.length() > 0 ? n : null; if (charla.length() > 0) rehace(); }

    // ---- las otras pantallas
    private LinearLayout pantalla(String titulo) {
        cierraOtra(); ScrollView s = new ScrollView(this); s.setBackgroundColor(NOCHE); s.setClickable(true); s.setFillViewport(true); LinearLayout c = columna(); c.setPadding(r(18), r(10), r(18), r(24)); LinearLayout f = fila(); f.addView(boton("atras", "Volver", v -> cierraOtra()), r(44), r(44)); f.addView(texto(titulo, 20, negrita, BLANCO)); c.addView(f); s.addView(c); ((ViewGroup) todo.getParent()).addView(s, -1, -1); todo.setVisibility(View.INVISIBLE); otra = s; teclado(false); return c;
    }
    private void teclado(boolean s) { ((android.view.inputmethod.InputMethodManager) getSystemService(INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(todo.getWindowToken(), 0); }
    private void cierraOtra() { if (otra == null) return; teclado(false); ((ViewGroup) otra.getParent()).removeView(otra); otra = null; todo.setVisibility(View.VISIBLE); muestra(); }
    private void chats() {
        LinearLayout c = pantalla("Tus chats"); File[] f = carpeta().listFiles((x, n) -> n.endsWith(".json")); if (f == null || f.length == 0) { c.addView(texto("Aquí quedan tus conversaciones. Se guardan solo en este celular.", 14, normal, GRIS), sep(r(16))); return; } Arrays.sort(f, (a, b) -> b.getName().compareTo(a.getName()));
        for (File x : f) { JSONObject p = carga(x).optJSONObject(0); if (p == null) continue; LinearLayout l = fila(); l.setPadding(r(16), r(6), r(4), r(6)); l.setBackground(fondo(CAJA, 16, BORDE)); TextView t = texto(p.optString("content"), 14.5f, media, BLANCO); t.setSingleLine(); t.setEllipsize(TextUtils.TruncateAt.END); l.addView(t, new LinearLayout.LayoutParams(0, -2, 1)); l.addView(boton("cruz", "Borrar este chat", v -> { x.delete(); if (x.getName().equals(archivo)) { nuevo(); } chats(); }), r(44), r(44)); l.setOnClickListener(v -> { if (ocupado) para(); lee(x.getName()); cierraOtra(); }); c.addView(l, sep(r(8))); }
    }
    private void ajustes() {
        LinearLayout c = pantalla("Ajustes"); boolean l = modelo.listo(), b = modelo.bajando();
        c.addView(texto("Mi API (recomendado)", 16, semi, BLANCO), sep(r(18))); c.addView(texto("Usa un servicio de internet con tu propia llave: contesta mejor y no gasta la memoria del celular. Lo que escribas se manda a ese servicio. La llave queda guardada solo aquí.", 13.5f, normal, GRIS), sep(r(4)));
        EditText url = campo("Dirección (https://…)", 14), nom = campo("Modelo", 14), llave = campo("Tu llave", 14); url.setSingleLine(); nom.setSingleLine(); llave.setSingleLine(); url.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI); nom.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS); llave.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD); llave.setTypeface(normal); llave.setImeOptions(EditorInfo.IME_ACTION_DONE); url.setText(pref.getString("url", "")); nom.setText(pref.getString("nombre", "")); llave.setText(pref.getString("llave", "")); String[] cual = {pref.getString("servicio", "Mi API")};
        HorizontalScrollView hs = new HorizontalScrollView(this); hs.setHorizontalScrollBarEnabled(false); LinearLayout f = fila(); for (String[] s : Api.SERVICIOS) { TextView t = texto(s[0], 13.5f, semi, BLANCO); t.setPadding(r(14), r(9), r(14), r(9)); t.setBackground(fondo(CAJA, 14, BORDE)); t.setOnClickListener(v -> { if (!s[1].equals(url.getText().toString())) llave.setText(""); url.setText(s[1]); nom.setText(s[2]); cual[0] = s[0]; }); LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-2, -2); p.rightMargin = r(8); f.addView(t, p); } hs.addView(f); c.addView(hs, sep(r(12)));
        TextView pasos = texto("", 13, normal, GRIS); pasos.setVisibility(View.GONE); c.addView(pasos, sep(r(10)));
        c.addView(grande("Conseguir mi llave", false, v -> {
            String[] s = null; for (String[] x : Api.SERVICIOS) if (x[1].equals(url.getText().toString().trim())) s = x; if (s == null) { aviso("Primero toca un servicio de arriba"); return; } String[] e = s; pasos.setVisibility(View.VISIBLE); String t = "1. Entra con tu cuenta en la página de " + e[0] + ".\n2. Toca el botón para crear una llave (dice «Create API key» o parecido).\n3. Cópiala, vuelve aquí y pégala en «Tu llave».\n\nEs como una contraseña: no la compartas. Algunos servicios son gratis con límites y otros cobran por uso: míralo en su página."; pasos.setText(t);
            new AlertDialog.Builder(this).setTitle("Tu llave de " + e[0]).setMessage(t).setPositiveButton("Abrir la página", (x, y) -> { try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(e[3]))); } catch (ActivityNotFoundException q) { aviso("No hay un navegador para abrirla"); } }).setNegativeButton("Ahora no", null).show(); }), sep(r(8)));
        c.addView(llave, sep(r(8))); c.addView(url, sep(r(8))); c.addView(nom, sep(r(8)));
        c.addView(grande("Ver modelos", false, v -> { String u = url.getText().toString().trim(), k = llave.getText().toString().trim(); if (!Api.sirve(u)) { aviso("Primero toca un servicio de arriba"); return; } aviso("Buscando los modelos…"); teclado(false); View esta = otra;
            new Thread(() -> { List<String> m = Api.modelos(u, k); h.post(() -> { if (otra != esta || isFinishing()) return; if (m == null || m.isEmpty()) { aviso("El servicio no mostró sus modelos. Revisa la llave."); return; } String[] q = m.toArray(new String[0]); new AlertDialog.Builder(this).setTitle("Elige un modelo").setItems(q, (x, y) -> nom.setText(q[y])).show(); }); }, "modelos").start(); }), sep(r(8)));
        c.addView(grande("Guardar y usar mi API", true, v -> { String u = url.getText().toString().trim(), n = nom.getText().toString().trim(), s = cual[0]; if (!Api.sirve(u)) { aviso("La dirección tiene que empezar con https://"); return; } if (n.isEmpty()) { aviso("Falta el modelo"); return; } for (String[] x : Api.SERVICIOS) if (x[0].equals(s) && !x[1].equals(u)) s = "Mi API"; pref.edit().putString("url", u).putString("nombre", n).putString("llave", llave.getText().toString().trim()).putString("servicio", s).putBoolean("api", true).apply(); cierraOtra(); aviso("Listo: Eclipse usa " + s); }), sep(r(12)));
        if (conApi()) c.addView(grande(l ? "Volver a la IA de mi celular" : "Dejar de usar mi API", false, v -> { pref.edit().putBoolean("api", false).apply(); cierraOtra(); }), sep(r(8)));
        if (!pref.getString("llave", "").isEmpty()) c.addView(grande("Borrar mi llave", false, v -> { pref.edit().remove("llave").putBoolean("api", false).apply(); ajustes(); }), sep(r(8)));
        c.addView(texto("IA en tu celular", 16, semi, BLANCO), sep(r(28))); 
        c.addView(texto(l ? "Lista. Funciona sin internet y se apaga sola cuando no la usas." : b ? "Se está bajando." : "Se baja una vez (1 GB) y después funciona sin internet. Recomendada para celulares con 8 GB de memoria o más; el tuyo tiene " + Math.round(Modelo.memoria(this)) + ".", 13.5f, normal, GRIS), sep(r(4)));
        c.addView(grande(l ? "Borrar la IA (libera 1 GB)" : b ? "Cancelar la descarga" : "Bajar la IA", !l && !b, v -> { if (l) new AlertDialog.Builder(this).setTitle("¿Borrar la IA?").setMessage("Tus chats se quedan. Para volver a usarla hay que bajarla otra vez.").setPositiveButton("Borrar", (x, y) -> { suelta(); modelo.borra(); ajustes(); }).setNegativeButton("Cancelar", null).show(); else if (b) { modelo.cancela(); ajustes(); } else ofrece(); }), sep(r(10)));
        String v = ""; try { v = getPackageManager().getPackageInfo(getPackageName(), 0).versionName; } catch (android.content.pm.PackageManager.NameNotFoundException e) { /* somos nosotros: siempre está */ } String ver = v;
        c.addView(grande("Copiar diagnóstico", false, x -> { ((android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("Eclipse", "Eclipse " + ver + "\n" + Build.MANUFACTURER + " " + Build.MODEL + ", Android " + Build.VERSION.RELEASE + ", " + String.format(Locale.ROOT, "%.1f", Modelo.memoria(this)) + " GB\nIA lista: " + l + ", API: " + conApi() + "\nÚltima respuesta: " + (gasto.isEmpty() ? "ninguna" : gasto))); aviso("Copiado: no lleva tus chats ni tu llave"); }), sep(r(28)));
        c.addView(texto("Eclipse " + ver + " · versión de prueba. Usa llama.cpp (MIT) y Qwen3.5 2B (Apache 2.0).", 12, normal, GRIS), sep(r(12)));
    }
}

/** Íconos propios, dibujados con líneas. */
final class Icono extends Drawable {
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG); private final Path q = new Path(); private final float d; private final boolean lleno;
    Icono(String n, int color, float d) {
        this.d = d; lleno = n.equals("para"); p.setColor(color); p.setStyle(lleno ? Paint.Style.FILL : Paint.Style.STROKE); p.setStrokeWidth(2); p.setStrokeCap(Paint.Cap.ROUND); p.setStrokeJoin(Paint.Join.ROUND);
        switch (n) {
            case "mas": l(12, 5, 12, 19); l(5, 12, 19, 12); break; case "cruz": l(7, 7, 17, 17); l(17, 7, 7, 17); break; case "atras": l(15, 5, 8, 12); q.lineTo(15, 19); break; case "sube": l(12, 19, 12, 5); l(6, 11, 12, 5); q.lineTo(18, 11); break;
            case "lista": l(5, 7, 19, 7); l(5, 12, 19, 12); l(5, 17, 14, 17); break; case "para": q.addRoundRect(7, 7, 17, 17, 2, 2, Path.Direction.CW); break;
            default: l(4, 8, 20, 8); l(4, 16, 20, 16); q.addCircle(9, 8, 2.4f, Path.Direction.CW); q.addCircle(15, 16, 2.4f, Path.Direction.CW);
        }
    }
    private void l(float a, float b, float c, float e) { q.moveTo(a, b); q.lineTo(c, e); }
    @Override public void draw(Canvas c) { Rect b = getBounds(); c.save(); c.translate(b.left, b.top); c.scale(b.width() / 24f, b.height() / 24f); c.drawPath(q, p); c.restore(); }
    @Override public int getIntrinsicWidth() { return Math.round(24 * d); }
    @Override public int getIntrinsicHeight() { return Math.round(24 * d); }
    @Override public void setAlpha(int a) { p.setAlpha(a); }
    @Override public void setColorFilter(ColorFilter f) { p.setColorFilter(f); }
    @Override public int getOpacity() { return PixelFormat.TRANSLUCENT; }
}
