package com.moonoslinux.inicio;

import android.graphics.RectF;
import android.text.*;
import android.view.*;
import android.widget.*;
import java.util.*;

/** Las apps del celular, todas juntas y aparte de las de MoonOS: se abren en Android, y por eso no se mezclan. */
final class Celular extends Interna {
    private final ArrayList<Apps.App> ver = new ArrayList<>(); private final EditText busca; private final TextView nada; private final GridView g;
    private final BaseAdapter ad = new BaseAdapter() {
        @Override public int getCount() { return ver.size(); } @Override public Object getItem(int i) { return ver.get(i); } @Override public long getItemId(int i) { return i; }
        @Override public View getView(int i, View v, ViewGroup p) {
            LinearLayout c = (LinearLayout) v; if (c == null) { c = Pieza.columna(in); c.setGravity(Gravity.CENTER_HORIZONTAL); c.setPadding(0, U.r(10), 0, U.r(10)); ImageView d = new ImageView(in); c.addView(d, U.r(58), U.r(58)); TextView t = Pieza.linea(in, "", 12, U.media, 0xE6FFFFFF); t.setGravity(Gravity.CENTER); t.setPadding(U.r(4), 0, U.r(4), 0); c.addView(t, Pieza.lp(-1, -2, 0, 0, 7, 0, 0)); }
            Apps.App a = ver.get(i); ((ImageView) c.getChildAt(0)).setImageBitmap(a.color); ((TextView) c.getChildAt(1)).setText(a.nombre); c.setContentDescription(a.nombre); return c;
        }
    };
    Celular(Inicio in) {
        super(in); cabecera("Celular"); TextView d = Pieza.texto(in, "Las apps de tu celular. Se abren en Android, fuera de MoonOS.", 13.5f, U.normal, Pieza.GRIS); d.setLineSpacing(U.dp(2), 1); raiz.addView(d, Pieza.lp(-1, -2, 0, 20, 0, 20, 12)); busca = Pieza.campo(in, "Buscar en tu celular"); busca.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS); raiz.addView(busca, Pieza.lp(-1, U.r(46), 0, 18, 0, 18, 8));
        busca.addTextChangedListener(new TextWatcher() { public void beforeTextChanged(CharSequence s, int a, int b, int c) { } public void onTextChanged(CharSequence s, int a, int b, int c) { } public void afterTextChanged(Editable s) { cambiaron(); g.setSelection(0); } }); busca.setOnEditorActionListener((v, a, e) -> { in.teclado(false); return true; });
        FrameLayout f = new FrameLayout(in); g = new GridView(in); g.setNumColumns(in.ancho() > U.dp(560) ? 6 : 4); g.setSelector(new android.graphics.drawable.ColorDrawable(0)); g.setVerticalScrollBarEnabled(false); g.setPadding(U.r(10), 0, U.r(10), U.r(20)); g.setClipToPadding(false); g.setAdapter(ad); f.addView(g, -1, -1); nada = Pieza.texto(in, "", 15, U.media, Pieza.GRIS); nada.setGravity(Gravity.CENTER); f.addView(nada, new FrameLayout.LayoutParams(-1, U.r(160), Gravity.TOP)); raiz.addView(f, Pieza.lp(-1, 0, 1));
        g.setOnItemClickListener((p, v, i, id) -> { v.performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); in.teclado(false); in.lanza(ver.get(i), lugar(v), null, -1); }); g.setOnItemLongClickListener((p, v, i, id) -> { in.teclado(false); RectF r = lugar(v); in.menuApp(ver.get(i), r.centerX(), r.bottom); return true; }); in.apps.conIconos(); cambiaron();
    }
    /** Dónde está el ícono en la pantalla: la burbuja sale de ahí. */
    private RectF lugar(View v) { View d = ((ViewGroup) v).getChildAt(0); int[] q = new int[2], r = new int[2]; d.getLocationInWindow(q); in.raiz.getLocationInWindow(r); float x = q[0] - r[0], y = q[1] - r[1]; return new RectF(x, y, x + d.getWidth(), y + d.getHeight()); }
    @Override void cambiaron() { String q = Apps.limpio(busca.getText().toString().trim()); ver.clear(); for (Apps.App a : in.apps.celular) if (a.busca.contains(q)) ver.add(a); nada.setText(!ver.isEmpty() ? "" : in.apps.celular.isEmpty() ? "Buscando tus apps…" : "No hay ninguna app con ese nombre"); ad.notifyDataSetChanged(); }
    @Override boolean atras() { if (busca.length() == 0) return false; busca.setText(""); in.teclado(false); return true; }
}
