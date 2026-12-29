package com.moonoslinux.inicio;

import android.content.Intent;
import android.text.*;
import android.view.*;
import android.view.inputmethod.EditorInfo;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.*;

/** Las notas: cada una es un archivo de texto, y se guarda sola mientras se escribe. */
final class Notas extends Interna {
    private static final class Nota { File f; String texto; long cuando; String busca; }
    private final File dir; private final ArrayList<Nota> todas = new ArrayList<>(), ver = new ArrayList<>(); private final ImageView mas, comparte, borra; private final EditText busca, texto; private final ListView lista; private final View vacio; private final FrameLayout cuerpo; private File abierta; private boolean cambio; private final BaseAdapter lee; private final Runnable guarda = this::guarda;
    Notas(Inicio in) {
        super(in); dir = new File(in.getFilesDir(), "notas"); dir.mkdirs(); mas = Pieza.icono(in, R.drawable.ic_mas, "Nota nueva", () -> abre(null)); comparte = Pieza.icono(in, R.drawable.ic_compartir, "Compartir", this::comparte); borra = Pieza.icono(in, R.drawable.ic_quitar, "Borrar la nota", this::borra); cabecera("Notas", comparte, borra, mas); cuerpo = new FrameLayout(in); raiz.addView(cuerpo, Pieza.lp(-1, 0, 1));
        LinearLayout l = Pieza.columna(in); busca = Pieza.campo(in, "Buscar en tus notas"); busca.setContentDescription("Buscar en tus notas"); busca.setImeOptions(busca.getImeOptions() & ~EditorInfo.IME_MASK_ACTION | EditorInfo.IME_ACTION_SEARCH); busca.setOnEditorActionListener((v, a, e) -> { in.teclado(false); return true; }); l.addView(busca, Pieza.lp(-1, U.r(46), 0, 18, 4, 18, 10)); FrameLayout m = new FrameLayout(in); lista = new ListView(in); lista.setDivider(null); lista.setSelector(new android.graphics.drawable.ColorDrawable(0)); lista.setVerticalScrollBarEnabled(false); lista.setClipToPadding(false); lista.setPadding(0, 0, 0, U.r(20)); vacio = Pieza.vacio(in, R.drawable.ic_nota, "Todavía no hay notas", "Toca el + de arriba para escribir la primera. Se guardan solas."); m.addView(lista, -1, -1); m.addView(vacio, -1, -1); l.addView(m, Pieza.lp(-1, 0, 1)); cuerpo.addView(l, -1, -1);
        texto = new EditText(in); texto.setBackground(null); texto.setHint("Escribe aquí…"); texto.setHintTextColor(Pieza.TENUE); texto.setTextColor(0xF2FFFFFF); texto.setTypeface(U.normal); texto.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 17); texto.setLineSpacing(U.dp(5), 1); texto.setGravity(Gravity.TOP); texto.setPadding(U.r(22), U.r(8), U.r(22), U.r(40)); texto.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES | InputType.TYPE_TEXT_FLAG_AUTO_CORRECT); texto.setImeOptions(EditorInfo.IME_FLAG_NO_EXTRACT_UI | EditorInfo.IME_FLAG_NO_FULLSCREEN); texto.setContentDescription("Texto de la nota"); texto.setVisibility(View.GONE); texto.setDefaultFocusHighlightEnabled(false); cuerpo.addView(texto, -1, -1);
        lee = new BaseAdapter() { public int getCount() { return ver.size(); } public Object getItem(int i) { return ver.get(i); } public long getItemId(int i) { return i; } public View getView(int i, View v, ViewGroup p) { return fila(ver.get(i), v); } }; lista.setAdapter(lee);
        busca.addTextChangedListener(new Oye(this::filtra)); texto.addTextChangedListener(new Oye(() -> { if (abierta == null) return; cambio = true; raiz.removeCallbacks(guarda); raiz.postDelayed(guarda, 500); })); carga(); modo(false);
    }
    static final class Oye implements TextWatcher { private final Runnable r; Oye(Runnable r) { this.r = r; } public void beforeTextChanged(CharSequence s, int a, int b, int c) { } public void onTextChanged(CharSequence s, int a, int b, int c) { } public void afterTextChanged(Editable s) { r.run(); } }

    private void carga() { todas.clear(); File[] l = dir.listFiles((d, n) -> n.endsWith(".txt")); if (l != null) for (File f : l) try { Nota n = new Nota(); n.f = f; n.texto = lee(f); n.cuando = f.lastModified(); n.busca = Apps.limpio(n.texto); todas.add(n); } catch (IOException e) { U.nota("nota sin leer: " + e.getClass().getSimpleName()); } todas.sort((a, b) -> Long.compare(b.cuando, a.cuando)); filtra(); }
    private void filtra() { String q = Apps.limpio(busca.getText().toString().trim()); ver.clear(); for (Nota n : todas) if (q.isEmpty() || n.busca.contains(q)) ver.add(n); if (lee != null) lee.notifyDataSetChanged(); boolean v = todas.isEmpty(); vacio.setVisibility(v ? View.VISIBLE : View.GONE); busca.setVisibility(v ? View.GONE : View.VISIBLE); }
    private View fila(Nota n, View v) {
        LinearLayout t; if (v == null) { FrameLayout m = new FrameLayout(in); t = Pieza.columna(in); t.setPadding(U.r(18), U.r(15), U.r(18), U.r(15)); t.addView(Pieza.linea(in, "", 16.5f, U.semi, -1)); TextView d = Pieza.texto(in, "", 14, U.normal, Pieza.GRIS); d.setMaxLines(2); d.setEllipsize(TextUtils.TruncateAt.END); d.setLineSpacing(U.dp(2), 1); t.addView(d, Pieza.lp(-1, -2, 0, 0, 6, 0, 0)); t.addView(Pieza.texto(in, "", 12, U.media, Pieza.TENUE), Pieza.lp(-2, -2, 0, 0, 9, 0, 0)); FrameLayout.LayoutParams p = new FrameLayout.LayoutParams(-1, -2); p.setMargins(U.r(18), U.r(5), U.r(18), U.r(5)); m.addView(t, p); v = m; } else t = (LinearLayout) ((FrameLayout) v).getChildAt(0);
        String s = n.texto.trim(); int c = s.indexOf('\n'); String a = c < 0 ? s : s.substring(0, c), b = c < 0 ? "" : s.substring(c).trim().replaceAll("\\s+", " "); ((TextView) t.getChildAt(0)).setText(a.isEmpty() ? "Sin título" : a); TextView d = (TextView) t.getChildAt(1); d.setText(b.length() > 200 ? b.substring(0, 200) : b); d.setVisibility(b.isEmpty() ? View.GONE : View.VISIBLE); ((TextView) t.getChildAt(2)).setText(hace(n.cuando)); Pieza.toca(t, Pieza.CARTA, 22, () -> abre(n)); return v;
    }
    static String hace(long c) { Calendar a = Calendar.getInstance(), b = Calendar.getInstance(); b.setTimeInMillis(c); Locale es = new Locale("es"); Date d = new Date(c); if (a.get(Calendar.YEAR) != b.get(Calendar.YEAR)) return new SimpleDateFormat("d MMM yyyy", es).format(d).replace(".", ""); int q = a.get(Calendar.DAY_OF_YEAR) - b.get(Calendar.DAY_OF_YEAR); return q == 0 ? "Hoy, " + new SimpleDateFormat("HH:mm", es).format(d) : q == 1 ? "Ayer" : new SimpleDateFormat("d 'de' MMMM", es).format(d); }

    private void modo(boolean escribe) { texto.setVisibility(escribe ? View.VISIBLE : View.GONE); cuerpo.getChildAt(0).setVisibility(escribe ? View.GONE : View.VISIBLE); mas.setVisibility(escribe ? View.GONE : View.VISIBLE); comparte.setVisibility(escribe ? View.VISIBLE : View.GONE); borra.setVisibility(escribe ? View.VISIBLE : View.GONE); titulo(escribe ? "" : "Notas", escribe); }
    private void abre(Nota n) { abierta = null; texto.setText(n == null ? "" : n.texto); File f; if (n != null) f = n.f; else { long id = System.currentTimeMillis(); while ((f = new File(dir, id + ".txt")).exists()) id++; } abierta = f; cambio = false; modo(true); if (n == null) in.abreTeclado(texto); else { texto.setSelection(0); texto.scrollTo(0, 0); } }
    /** Primero se escribe aparte y después se cambia el nombre: si el celular se apaga justo ahí, la nota anterior sigue entera. */
    private void guarda() { raiz.removeCallbacks(guarda); if (abierta == null || !cambio) return; String s = texto.getText().toString(); try { if (s.trim().isEmpty()) abierta.delete(); else escribe(abierta, s); cambio = false; } catch (IOException e) { in.aviso("No se pudo guardar la nota: puede que falte espacio"); } }
    static void escribe(File f, String s) throws IOException { File t = new File(f.getPath() + ".nueva"); try (FileOutputStream o = new FileOutputStream(t)) { o.write(s.getBytes(StandardCharsets.UTF_8)); o.getFD().sync(); } if (!t.renameTo(f)) throw new IOException("no se pudo cambiar el nombre"); }
    static String lee(File f) throws IOException { try (InputStream i = new FileInputStream(f)) { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384]; for (int n; (n = i.read(b)) > 0; ) o.write(b, 0, n); return o.toString("UTF-8"); } }
    private void comparte() { String s = texto.getText().toString().trim(); if (s.isEmpty()) { in.aviso("La nota está vacía"); return; } in.startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, s), "Compartir la nota")); }
    private void borra() { File f = abierta; in.cuadro.pregunta("¿Borrar esta nota?", "No se puede recuperar.", "Borrar", true, () -> { abierta = null; cambio = false; f.delete(); cierraNota(); }); }
    private void cierraNota() { guarda(); abierta = null; in.teclado(false); carga(); modo(false); }
    @Override boolean atras() { if (abierta != null) { cierraNota(); return true; } if (busca.length() > 0) { busca.setText(""); in.teclado(false); return true; } return false; }
    @Override void oculta() { guarda(); }
    @Override void termina() { guarda(); }
    int cuantas() { return todas.size(); }
}
