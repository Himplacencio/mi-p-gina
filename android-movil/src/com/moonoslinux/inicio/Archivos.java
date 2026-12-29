package com.moonoslinux.inicio;

import android.app.Activity;
import android.content.*;
import android.database.Cursor;
import android.graphics.*;
import android.net.Uri;
import android.os.*;
import android.provider.OpenableColumns;
import android.text.format.Formatter;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.util.*;
import java.util.concurrent.*;

/** El administrador de archivos. Tiene su propia carpeta, así que no pide permiso para ver los del celular: los trae o los devuelve la persona, uno por uno. */
final class Archivos extends Interna {
    private static final String[] PRIMERAS = {"Descargas", "Documentos", "Fotos", "Música"};
    private final File base; private File dir, viendo, moviendo; private final ArrayList<File> ver = new ArrayList<>(); private final FrameLayout cuerpo; private final ListView lista; private final View vacio, cajaLista; private final LinearLayout pega; private final TextView pegaQue; private final ImageView mas; private View visor; private final BaseAdapter lee; private final ExecutorService hilo = Executors.newSingleThreadExecutor(); private final Handler mano = new Handler(Looper.getMainLooper()); private boolean cerrada;
    Archivos(Inicio in) {
        super(in); base = dir = Entrega.base(in); for (String s : PRIMERAS) new File(base, s).mkdirs(); mas = Pieza.icono(in, R.drawable.ic_mas, "Agregar", () -> menuMas()); cabecera("Archivos", mas); cuerpo = new FrameLayout(in); raiz.addView(cuerpo, Pieza.lp(-1, 0, 1)); LinearLayout l = Pieza.columna(in); cajaLista = l; FrameLayout m = new FrameLayout(in);
        lista = new ListView(in); lista.setDivider(null); lista.setSelector(new android.graphics.drawable.ColorDrawable(0)); lista.setVerticalScrollBarEnabled(false); lista.setClipToPadding(false); lista.setPadding(0, U.r(2), 0, U.r(20)); vacio = Pieza.vacio(in, R.drawable.ic_carpeta, "Esta carpeta está vacía", "Con el + de arriba puedes traer archivos del celular o crear una carpeta."); m.addView(lista, -1, -1); m.addView(vacio, -1, -1); l.addView(m, Pieza.lp(-1, 0, 1));
        pega = Pieza.fila(in); pega.setBackground(Pieza.fondo(0xFF26243A, 24)); pega.setPadding(U.r(18), U.r(8), U.r(8), U.r(8)); pegaQue = Pieza.linea(in, "", 14, U.media, -1); pega.addView(pegaQue, Pieza.lp(0, -2, 1)); pega.addView(Pieza.boton(in, "Cancelar", 0, 0xCCFFFFFF, () -> mueve(null)), Pieza.lp(-2, U.r(42), 0)); pega.addView(Pieza.boton(in, "Mover aquí", 0xFF7C68F0, -1, this::deja), Pieza.lp(-2, U.r(42), 0)); pega.setVisibility(View.GONE); l.addView(pega, Pieza.lp(-1, -2, 0, 14, 6, 14, 6)); cuerpo.addView(l, -1, -1);
        lee = new BaseAdapter() { public int getCount() { return ver.size(); } public Object getItem(int i) { return ver.get(i); } public long getItemId(int i) { return i; } public View getView(int i, View v, ViewGroup p) { return fila(ver.get(i), v); } }; lista.setAdapter(lee); carga();
    }
    private boolean enBase() { return dir.equals(base); }
    private void carga() {
        while (!dir.isDirectory() && !enBase()) dir = dir.getParentFile(); File[] f = dir.listFiles(x -> !x.getName().startsWith(".")); ver.clear(); if (f != null) ver.addAll(Arrays.asList(f)); java.text.Collator o = java.text.Collator.getInstance(); o.setStrength(java.text.Collator.PRIMARY); ver.sort((a, b) -> a.isDirectory() != b.isDirectory() ? (a.isDirectory() ? -1 : 1) : o.compare(a.getName(), b.getName())); lee.notifyDataSetChanged(); vacio.setVisibility(ver.isEmpty() ? View.VISIBLE : View.GONE); if (viendo == null) titulo(enBase() ? "Archivos" : dir.getName(), !enBase());
    }
    private void entra(File d) { dir = d; carga(); lista.setSelection(0); }
    private static int dibujo(File f) { if (f.isDirectory()) return R.drawable.ic_carpeta; String t = Entrega.tipo(f.getName()); return t.startsWith("image/") ? R.drawable.ic_foto : t.startsWith("audio/") ? R.drawable.ic_musica : t.startsWith("video/") ? R.drawable.ic_tocar : R.drawable.ic_papel; }
    private static int color(File f) { int d = dibujo(f); return d == R.drawable.ic_carpeta ? 0xFF1C5BD8 : d == R.drawable.ic_foto ? 0xFFC03A78 : d == R.drawable.ic_musica ? 0xFF5238C9 : d == R.drawable.ic_tocar ? 0xFF9A3140 : 0xFF4B4A58; }
    private View fila(File f, View v) {
        LinearLayout l; if (v == null) { l = Pieza.fila(in); l.setPadding(U.r(20), U.r(10), U.r(6), U.r(10)); l.addView(Pieza.dibujo(in, R.drawable.ic_papel, 0, -1)); LinearLayout t = Pieza.columna(in); t.addView(Pieza.linea(in, "", 15.5f, U.media, -1)); t.addView(Pieza.linea(in, "", 12.5f, U.normal, Pieza.GRIS), Pieza.lp(-1, -2, 0, 0, 4, 0, 0)); l.addView(t, Pieza.lp(0, -2, 1, 14, 0, 6, 0)); l.addView(Pieza.icono(in, R.drawable.ic_puntos, "Opciones", null)); } else l = (LinearLayout) v;
        ImageView i = (ImageView) l.getChildAt(0); Pieza.cambia(i, dibujo(f), null); i.setBackground(Pieza.fondo(color(f), 14)); LinearLayout t = (LinearLayout) l.getChildAt(1); ((TextView) t.getChildAt(0)).setText(f.getName()); String[] n = f.isDirectory() ? f.list((d, s) -> !s.startsWith(".")) : null; ((TextView) t.getChildAt(1)).setText(f.isDirectory() ? (n == null || n.length == 0 ? "Vacía" : n.length == 1 ? "1 elemento" : n.length + " elementos") : Formatter.formatShortFileSize(in, f.length()) + " · " + Notas.hace(f.lastModified()));
        View p = l.getChildAt(2); p.setContentDescription("Opciones de " + f.getName()); p.setOnClickListener(x -> menu(f, x)); Pieza.toca(l, 0, 0, () -> { if (f.isDirectory()) entra(f); else abre(f); }); l.setOnLongClickListener(x -> { menu(f, p); return true; }); return l;
    }

    // ---- lo que se puede hacer
    private void menuMas() { int[] q = donde(mas); in.menu.muestra(q[0], q[1], null, new Menu.Cosa(R.drawable.ic_traer, "Traer del celular", -1, this::trae), new Menu.Cosa(R.drawable.ic_carpeta, "Carpeta nueva", -1, () -> in.cuadro.escribe("Nombre de la carpeta", "", "Crear", s -> revisa(s, null), s -> { if (!new File(dir, s).mkdir()) in.aviso("No se pudo crear la carpeta"); carga(); }))); }
    private int[] donde(View v) { int[] q = new int[2], r = new int[2]; v.getLocationInWindow(q); in.raiz.getLocationInWindow(r); return new int[]{q[0] - r[0] + v.getWidth() / 2, q[1] - r[1] + v.getHeight()}; }
    private void menu(File f, View v) {
        ArrayList<Menu.Cosa> l = new ArrayList<>(); if (!f.isDirectory()) { l.add(new Menu.Cosa(R.drawable.ic_compartir, "Compartir", -1, () -> fuera(f, true))); l.add(new Menu.Cosa(R.drawable.ic_celular, "Guardar en el celular", -1, () -> devuelve(f))); l.add(new Menu.Cosa(R.drawable.ic_salir, "Abrir con otra app", -1, () -> fuera(f, false))); }
        if (!fija(f)) { l.add(new Menu.Cosa(R.drawable.ic_lapiz, "Cambiar el nombre", -1, () -> in.cuadro.escribe("Nombre nuevo", f.getName(), "Cambiar", s -> revisa(s, f), s -> { if (!s.equals(f.getName()) && !f.renameTo(new File(f.getParentFile(), s))) in.aviso("No se pudo cambiar el nombre"); carga(); }))); l.add(new Menu.Cosa(R.drawable.ic_mover, "Mover", -1, () -> mueve(f))); l.add(new Menu.Cosa(R.drawable.ic_quitar, "Borrar", 0xFFFF8A97, () -> borra(f))); }
        if (l.isEmpty()) l.add(new Menu.Cosa(R.drawable.ic_carpeta, "Abrir", -1, () -> entra(f))); int[] q = donde(v); in.menu.muestra(q[0], q[1], f.getName(), l.toArray(new Menu.Cosa[0]));
    }
    private boolean fija(File f) { return base.equals(f.getParentFile()) && Arrays.asList(PRIMERAS).contains(f.getName()); }
    private String revisa(String s, File antes) { if (s.isEmpty()) return "Escribe un nombre"; if (!limpio(s).equals(s)) return "Ese nombre tiene signos que no se pueden usar"; File f = new File(antes == null ? dir : antes.getParentFile(), s); return f.exists() && !f.equals(antes) ? "Ya hay algo con ese nombre" : null; }
    static String limpio(String s) { s = s.replaceAll("[/\\\\:*?\"<>|\\x00-\\x1f]", "_").trim(); while (s.startsWith(".")) s = s.substring(1); if (s.length() > 120) { int p = s.lastIndexOf('.'); String e = p > 0 && s.length() - p < 12 ? s.substring(p) : ""; s = s.substring(0, 120 - e.length()) + e; } return s.isEmpty() ? "archivo" : s; }
    static File libre(File d, String n) { File f = new File(d, n); int p = n.lastIndexOf('.'); String a = p > 0 ? n.substring(0, p) : n, e = p > 0 ? n.substring(p) : ""; for (int i = 2; f.exists(); i++) f = new File(d, a + " (" + i + ")" + e); return f; }
    private void borra(File f) { in.cuadro.pregunta("¿Borrar «" + f.getName() + "»?", f.isDirectory() ? "Se borra con todo lo que tiene adentro. No se puede recuperar." : "No se puede recuperar.", "Borrar", true, () -> hilo.execute(() -> { boolean s = quita(f); mano.post(() -> { if (cerrada) return; if (!s) in.aviso("Algo no se pudo borrar"); carga(); }); })); }
    private static boolean quita(File f) { boolean s = true; if (f.isDirectory()) { File[] l = f.listFiles(); if (l != null) for (File x : l) s &= quita(x); } return f.delete() && s; }
    private void mueve(File f) { moviendo = f; pega.setVisibility(f == null ? View.GONE : View.VISIBLE); if (f != null) pegaQue.setText(f.getName()); }
    private void deja() { File f = moviendo; if (f == null) return; if (dir.equals(f.getParentFile())) { mueve(null); return; } if ((dir.getPath() + "/").startsWith(f.getPath() + "/")) { in.aviso("Una carpeta no puede ir dentro de sí misma"); return; } if (f.renameTo(libre(dir, f.getName()))) mueve(null); else in.aviso("No se pudo mover"); carga(); }
    /** Copia archivos del celular a la carpeta abierta. */
    private void trae() {
        File d = dir; Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*").putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true); if (!in.pide(i, (r, x) -> { if (r != Activity.RESULT_OK || x == null) return; ArrayList<Uri> l = new ArrayList<>(); if (x.getClipData() != null) for (int k = 0; k < x.getClipData().getItemCount(); k++) l.add(x.getClipData().getItemAt(k).getUri()); else if (x.getData() != null) l.add(x.getData()); in.aviso(l.size() == 1 ? "Trayendo el archivo…" : "Trayendo " + l.size() + " archivos…"); hilo.execute(() -> { int mal = 0; for (Uri u : l) if (!copia(u, d)) mal++; int m = mal; mano.post(() -> { if (cerrada) return; carga(); in.aviso(m == 0 ? "Listo" : m == 1 ? "Un archivo no se pudo traer: puede que falte espacio" : m + " archivos no se pudieron traer: puede que falte espacio"); }); }); })) in.aviso("Este celular no tiene un selector de archivos");
    }
    private boolean copia(Uri u, File d) {
        String n = null; try (Cursor c = in.getContentResolver().query(u, new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null)) { if (c != null && c.moveToFirst()) n = c.getString(0); } catch (RuntimeException e) { /* sin nombre: se pone uno */ } File f = libre(d, limpio(n == null ? "archivo" : n)), t = new File(d, ".trae-" + System.nanoTime());
        try (InputStream i = in.getContentResolver().openInputStream(u); OutputStream o = new FileOutputStream(t)) { if (i == null) return false; pasa(i, o); } catch (IOException | RuntimeException e) { t.delete(); return false; } if (t.renameTo(f)) return true; t.delete(); return false;
    }
    private static void pasa(InputStream i, OutputStream o) throws IOException { byte[] b = new byte[65536]; for (int n; (n = i.read(b)) > 0; ) o.write(b, 0, n); }
    /** Guarda una copia donde la persona elija, fuera de MoonOS. */
    private void devuelve(File f) { if (!in.pide(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(Entrega.tipo(f.getName())).putExtra(Intent.EXTRA_TITLE, f.getName()), (r, x) -> { if (r != Activity.RESULT_OK || x == null || x.getData() == null) return; Uri u = x.getData(); hilo.execute(() -> { boolean s = false; try (InputStream i = new FileInputStream(f); OutputStream o = in.getContentResolver().openOutputStream(u)) { if (o != null) { pasa(i, o); s = true; } } catch (IOException | RuntimeException e) { /* se avisa abajo */ } boolean k = s; mano.post(() -> in.aviso(k ? "Guardado en el celular" : "No se pudo guardar: puede que falte espacio")); }); })) in.aviso("Este celular no tiene dónde guardarlo"); }
    /** Se lo presta a una app de Android. */
    private void fuera(File f, boolean comparte) { try { Uri u = Entrega.de(in, f); String t = Entrega.tipo(f.getName()); Intent i = comparte ? new Intent(Intent.ACTION_SEND).setType(t).putExtra(Intent.EXTRA_STREAM, u) : new Intent(Intent.ACTION_VIEW).setDataAndType(u, t); i.setClipData(ClipData.newRawUri(f.getName(), u)); i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION); in.startActivity(Intent.createChooser(i, comparte ? "Compartir" : "Abrir con")); } catch (Exception e) { in.aviso("Ninguna app pudo abrirlo"); } }

    // ---- ver adentro de MoonOS
    private void abre(File f) {
        String t = Entrega.tipo(f.getName()); if (t.startsWith("image/") && !t.contains("svg")) { Foto v = new Foto(in); muestra(f, v); hilo.execute(() -> { Bitmap b; try { b = ImageDecoderSeguro.lee(in, Uri.fromFile(f), 3000); } catch (IOException | RuntimeException | OutOfMemoryError e) { b = null; } Bitmap r = b; mano.post(() -> { if (viendo != f) return; if (r == null) { cierraVisor(); fuera(f, false); } else v.pon(r); }); }); return; }
        String n = f.getName().toLowerCase(Locale.ROOT); if ((t.startsWith("text/") || n.matches(".*\\.(json|md|log|csv|ini|conf|xml|sh|py|js|java|yml|yaml|srt)")) && f.length() < 512 * 1024) { TextView v = Pieza.texto(in, "", 14.5f, U.normal, 0xE6FFFFFF); v.setTextIsSelectable(true); v.setLineSpacing(U.dp(4), 1); v.setPadding(U.r(22), U.r(8), U.r(22), U.r(40)); ScrollView s = new ScrollView(in); s.addView(v); muestra(f, s); hilo.execute(() -> { String x; try { x = Notas.lee(f); } catch (IOException e) { x = "No se pudo leer este archivo."; } String y = x; mano.post(() -> { if (viendo == f) v.setText(y.isEmpty() ? "Este archivo está vacío." : y); }); }); return; }
        fuera(f, false);
    }
    private void muestra(File f, View v) { viendo = f; visor = v; cuerpo.addView(v, -1, -1); cajaLista.setVisibility(View.GONE); titulo(f.getName(), true); titulo.setTextSize(17); mas.setVisibility(View.GONE); }
    private void cierraVisor() { if (visor == null) return; cuerpo.removeView(visor); if (visor instanceof Foto) ((Foto) visor).pon(null); visor = null; viendo = null; cajaLista.setVisibility(View.VISIBLE); mas.setVisibility(View.VISIBLE); titulo.setTextSize(25); carga(); }
    @Override boolean atras() { if (viendo != null) { cierraVisor(); return true; } if (!enBase()) { File d = dir; dir = dir.getParentFile(); carga(); lista.setSelection(Math.max(0, ver.indexOf(d) - 2)); return true; } return false; }
    @Override void muestra() { if (viendo == null) carga(); }
    @Override void termina() { cerrada = true; hilo.shutdown(); }
}

/** Una foto que se agranda con dos dedos o con dos toques. */
final class Foto extends View {
    private Bitmap b; private final Paint p = U.pinta(-1); private float z = 1, x, y; private final ScaleGestureDetector dos; private final GestureDetector uno; private final RectF t = new RectF();
    Foto(Context c) {
        super(c); setContentDescription("Foto"); dos = new ScaleGestureDetector(c, new ScaleGestureDetector.SimpleOnScaleGestureListener() { @Override public boolean onScale(ScaleGestureDetector g) { acerca(z * g.getScaleFactor(), g.getFocusX(), g.getFocusY()); return true; } });
        uno = new GestureDetector(c, new GestureDetector.SimpleOnGestureListener() { @Override public boolean onDown(MotionEvent e) { return true; } @Override public boolean onScroll(MotionEvent a, MotionEvent e, float dx, float dy) { x -= dx; y -= dy; limita(); invalidate(); return true; } @Override public boolean onDoubleTap(MotionEvent e) { acerca(z > 1.2f ? 1 : 2.6f, e.getX(), e.getY()); return true; } });
    }
    void pon(Bitmap n) { b = n; z = 1; x = y = 0; invalidate(); }
    private float cabe() { return b == null ? 1 : Math.min(getWidth() / (float) b.getWidth(), getHeight() / (float) b.getHeight()); }
    private void acerca(float n, float fx, float fy) { n = U.lim(n, 1, 6); float cx = fx - getWidth() / 2f, cy = fy - getHeight() / 2f; x = cx - (cx - x) * n / z; y = cy - (cy - y) * n / z; z = n; limita(); invalidate(); }
    private void limita() { if (b == null) return; float w = b.getWidth() * cabe() * z, h = b.getHeight() * cabe() * z, mx = Math.max(0, (w - getWidth()) / 2), my = Math.max(0, (h - getHeight()) / 2); x = U.lim(x, -mx, mx); y = U.lim(y, -my, my); }
    @Override protected void onDraw(Canvas c) { if (b == null) return; float s = cabe() * z, w = b.getWidth() * s / 2, h = b.getHeight() * s / 2, cx = getWidth() / 2f + x, cy = getHeight() / 2f + y; t.set(cx - w, cy - h, cx + w, cy + h); c.drawBitmap(b, null, t, p); }
    @android.annotation.SuppressLint("ClickableViewAccessibility") @Override public boolean onTouchEvent(MotionEvent e) { dos.onTouchEvent(e); if (!dos.isInProgress()) uno.onTouchEvent(e); return true; }
}
