package com.moonoslinux.inicio;

import android.graphics.*;
import android.text.Editable;
import android.text.InputType;
import android.text.TextWatcher;
import android.view.*;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.widget.EditText;
import java.util.ArrayList;
import java.util.List;

/** «Launchpad»: todas las apps en páginas, con buscador. */
final class Cajon extends Capa {
    private int col = 4; final EditText busca; private ArrayList<Apps.App> ver = new ArrayList<>(); private final android.text.TextPaint nom = new android.text.TextPaint(U.texto(12, U.media, -1)); private final Paint nada = U.texto(15, U.media, 0xCCFFFFFF), pista = U.texto(15.5f, U.media, 0x99FFFFFF); private final Desliza hoja = new Desliza(this::invalidate);
    private int fil = 5, pag = 1; private float cel, celH, arr, ico, cabe; private Apps.App tocada; private final Resorte hunde = new Resorte(0, 420, .7f, x -> invalidate()), cambia = new Resorte(1, 260, .9f, x -> invalidate()); private float x0, y0, ax; private int modo; private VelocityTracker vel; private final int slop; private final Runnable largo = this::sostiene; private float suelto; private final RectF caja = new RectF();

    Cajon(Inicio in) {
        super(in, 130, .94f); slop = ViewConfiguration.get(in).getScaledTouchSlop(); nom.setTextAlign(Paint.Align.CENTER); nada.setTextAlign(Paint.Align.CENTER); nom.setShadowLayer(U.dp(4), 0, U.dp(1), 0x77000000);
        busca = new EditText(in); busca.setBackground(new android.graphics.drawable.ColorDrawable(0)); busca.setStateListAnimator(null); busca.setImportantForAutofill(IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS); busca.setHighlightColor(0x55A996FF); busca.setContentDescription("Buscar apps"); busca.setTextColor(-1); busca.setTypeface(U.media); busca.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX, U.dp(15.5f)); busca.setSingleLine(true); busca.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS); busca.setImeOptions(EditorInfo.IME_ACTION_GO | EditorInfo.IME_FLAG_NO_EXTRACT_UI | EditorInfo.IME_FLAG_NO_FULLSCREEN); busca.setPadding(U.r(44), 0, U.r(16), 0); busca.setVisibility(INVISIBLE); busca.setGravity(Gravity.CENTER_VERTICAL);
        busca.addTextChangedListener(new TextWatcher() { public void beforeTextChanged(CharSequence s, int a, int b, int c) { } public void onTextChanged(CharSequence s, int a, int b, int c) { } public void afterTextChanged(Editable s) { filtra(); } });
        busca.setOnEditorActionListener((v, a, e) -> { if (!ver.isEmpty() && busca.length() > 0) lanza(0); return true; });
    }
    void filtra() {
        String q = Apps.limpio(busca.getText().toString().trim()); ArrayList<Apps.App> n = new ArrayList<>(); if (q.isEmpty()) n.addAll(in.apps.todas); else { in.apps.conIconos(); List<Apps.App> de = in.apps.conCelular(); for (Apps.App a : de) if (a.busca.startsWith(q)) n.add(a); for (Apps.App a : de) if (!a.busca.startsWith(q) && a.busca.contains(q)) n.add(a); }
        if (!n.equals(ver)) { boolean f = !ver.isEmpty() && getVisibility() == VISIBLE && !q.isEmpty(); ver = n; if (f) { cambia.fija(.55f); cambia.a(1); } } mide(); if (hoja.x > hoja.max || !q.isEmpty()) { hoja.para(); hoja.x = q.isEmpty() ? hoja.max : 0; } invalidate();
    }
    void mide() {
        int w = getWidth(), h = getHeight(); if (w == 0) return; float m = U.dp(14); arr = in.barra.alto() + U.dp(12) + U.dp(46) + U.dp(16); float ab = in.dock.arribaDe() - U.dp(34), hay = ab - arr; boolean gr = w > U.dp(560), ch = U.chicos(); col = gr ? ch ? 8 : 6 : ch ? 5 : 4; fil = (int) U.lim((float) Math.floor(hay / U.dp(gr ? ch ? 98 : 124 : ch ? 78 : 94)), 3, gr ? ch ? 10 : 8 : ch ? 8 : 6); celH = hay / fil; cel = (w - 2 * m) / col; ico = Math.min(U.dp(ch ? 46 : 60), cel * .72f); nom.setTextSize(U.dp(ch ? 11 : 12)); cabe = Math.min(U.dp(80), cel - U.dp(3)); pag = Math.max(1, (ver.size() + col * fil - 1) / (col * fil)); hoja.max = (pag - 1) * w;
        android.widget.FrameLayout.LayoutParams l = (android.widget.FrameLayout.LayoutParams) busca.getLayoutParams(); int an = Math.min(w - U.r(56), U.r(360)), y = Math.round(in.barra.alto() + U.dp(12)); if (l != null && (l.width != an || l.topMargin != y)) { l.width = an; l.height = U.r(46); l.topMargin = y; l.gravity = Gravity.TOP | Gravity.CENTER_HORIZONTAL; busca.setLayoutParams(l); } caja.set((w - an) / 2f, y, (w + an) / 2f, y + U.dp(46));
    }
    @Override protected void onSizeChanged(int w, int h, int a, int b) { mide(); }

    // ---- abrir siguiendo el dedo
    void toma() { suelto = ap.x; ap.fija(ap.x); setVisibility(VISIBLE); mide(); }
    void arrastra(float d) { float x = suelto + d; if (x > 1) x = 1 + (x - 1) * .10f; if (x < 0) x = 0; abierta = true; ap.fija(x); }
    void suelta(float v) { boolean si = v > 1.2f || v > -1.2f && ap.x > .38f; abierta = si; if (si) ap.a(1, U.lim(v, -6, 9)); else { ap.a(0, U.lim(v, -9, 3)); teclado(false); } }
    @Override void abre() { mide(); super.abre(); }
    @Override void cierra() { teclado(false); super.cierra(); }
    @Override void alCerrar() { busca.setText(""); hoja.para(); hoja.x = 0; busca.setVisibility(INVISIBLE); }
    @Override void mueve(float x) { busca.setVisibility(x > .02f ? VISIBLE : INVISIBLE); busca.setAlpha(U.suave(.35f, .95f, x)); busca.setTranslationY((1 - U.lim(x)) * U.dp(26)); }
    void teclado(boolean s) { InputMethodManager m = (InputMethodManager) in.getSystemService(android.content.Context.INPUT_METHOD_SERVICE); if (s) { busca.requestFocus(); m.showSoftInput(busca, 0); } else { m.hideSoftInputFromWindow(getWindowToken(), 0); busca.clearFocus(); } }

    @Override protected void onDraw(Canvas c) {
        int w = getWidth(); float x = ap.x, a = U.suave(.35f, .95f, x); if (w == 0 || x <= .002f) return; float m = U.dp(14); c.save(); c.translate(0, (1 - U.lim(x)) * U.dp(26)); in.fondo.vidrio(c, caja, caja.height() / 2, 0x4A000000, a); U.icono(c, getContext(), R.drawable.ic_buscar, caja.left + U.dp(24), caja.centerY(), U.dp(20), U.alfa(0xB3FFFFFF, a));
        if (busca.length() == 0) { pista.setColor(U.alfa(0x99FFFFFF, a)); c.drawText("Buscar apps", caja.left + U.dp(44), caja.centerY() - (pista.ascent() + pista.descent()) / 2, pista); } c.restore();          // la pista propia del campo salía corrida, debajo de la lupa
        if (ver.isEmpty()) { nada.setColor(U.alfa(0xCCFFFFFF, a)); c.drawText(in.apps.todas.isEmpty() ? "Buscando tus apps…" : "No hay ninguna app con ese nombre", w / 2f, arr + U.dp(80), nada); return; }
        int por = col * fil, p0 = (int) Math.floor(hoja.x / w), n = ver.size(); float en = cambia.x;
        for (int g = Math.max(0, p0); g <= Math.min(pag - 1, p0 + 1); g++) for (int i = g * por; i < Math.min(n, (g + 1) * por); i++) {
            int k = i - g * por, f = k / col, q = k % col; Apps.App o = ver.get(i); if (in.burbuja.tapa(o)) continue; float dx = g * w - hoja.x; if (dx >= w) break; float cx = m + cel * (q + .5f), cy = arr + celH * f + U.dp(6) + ico / 2;
            // cada fila llega un poco después que la de arriba, y las columnas se abren desde el centro. Al pasar de página se separan un poco a medio camino; quietas, cada una en su lugar: si no, la página de al lado se asoma por el borde
            float t0 = f * .055f, e = U.lim((x - t0) / (1 - t0)), ez = x > 1 ? 1 + (x - 1) * .5f : e, z = (.62f + .38f * ez) * (en < 1 ? .8f + .2f * en : 1) * (o == tocada ? 1 - .13f * hunde.x : 1), al = U.suave(.12f, .85f, e) * U.lim(en); cx = w / 2f + (cx - w / 2f) * (.72f + .28f * ez) + dx + dx * .12f * (1 - Math.abs(dx) / w) * (q - (col - 1) / 2f); cy += (1 - e) * U.dp(64);
            if (al < .01f) continue; float l = ico * z; this.t.set(cx - l / 2, cy - l / 2, cx + l / 2, cy + l / 2); p.setAlpha((int) (255 * al)); if (o.color != null) c.drawBitmap(o.color, null, this.t, p); nom.setColor(U.alfa(-1, al)); if (o.cabe != cabe) { o.corto = android.text.TextUtils.ellipsize(o.nombre, nom, cabe, android.text.TextUtils.TruncateAt.END).toString(); o.cabe = cabe; } c.drawText(o.corto, cx, cy + ico / 2 + U.dp(18), nom);
        }
        p.setAlpha(255); if (pag > 1) { float y = in.dock.arribaDe() - U.dp(17), d = U.dp(12), xx = w / 2f - (pag - 1) * d / 2, pos = U.lim(hoja.x / w, 0, pag - 1); for (int i = 0; i < pag; i++) { float v = Math.max(0, 1 - Math.abs(pos - i)); p.setColor(U.alfa(-1, a * (.35f + .65f * v))); this.t.set(xx + i * d - U.dp(2.6f) - v * U.dp(3), y - U.dp(2.6f), xx + i * d + U.dp(2.6f) + v * U.dp(3), y + U.dp(2.6f)); c.drawRoundRect(this.t, U.dp(3), U.dp(3), p); } p.setColor(-1); }
    }

    private int cual(float x, float y) { int w = getWidth(), por = col * fil, g = Math.round(hoja.x / w), f = (int) Math.floor((y - arr) / celH), q = (int) Math.floor((x - U.dp(14)) / cel); if (f < 0 || f >= fil || q < 0 || q >= col) return -1; int i = g * por + f * col + q; return i < ver.size() ? i : -1; }
    private RectF lugar(int i) { int k = i % (col * fil); float cx = U.dp(14) + cel * (k % col + .5f), cy = arr + celH * (k / col) + U.dp(6) + ico / 2; return new RectF(cx - ico / 2, cy - ico / 2, cx + ico / 2, cy + ico / 2); }
    /** Para la prueba: los íconos que se ven y dónde están. */
    String lugares() { StringBuilder s = new StringBuilder(); if (abierta) for (int i = Math.round(hoja.x / Math.max(1, getWidth())) * col * fil, k = 0; i < ver.size() && k < col * fil; i++, k++) { RectF r = lugar(i); s.append(" [").append(ver.get(i).nombre).append("]=").append(Math.round(r.centerX())).append(',').append(Math.round(r.centerY())); } return s.toString(); }
    private void lanza(int i) { teclado(false); in.lanza(ver.get(i), lugar(i), null, -1); }
    private void sostiene() { if (modo != 0 || tocada == null) return; modo = 9; performHapticFeedback(HapticFeedbackConstants.LONG_PRESS); int i = ver.indexOf(tocada); teclado(false); RectF l = lugar(i); in.menuApp(tocada, l.centerX(), l.bottom); hunde.a(0); }
    @Override public boolean onTouchEvent(MotionEvent e) {
        float x = e.getX(), y = e.getY(); int w = getWidth(); if (vel == null) vel = VelocityTracker.obtain(); vel.addMovement(e);
        switch (e.getActionMasked()) {
            case MotionEvent.ACTION_DOWN: if (!abierta) { fin(); return false; } x0 = ax = x; y0 = y; modo = Math.abs(hoja.v) > U.dp(60) ? 2 : 0; hoja.para(); int i = modo == 0 ? cual(x, y) : -1; tocada = i < 0 ? null : ver.get(i); if (tocada != null) { hunde.a(1); postDelayed(largo, 420); } return true;
            case MotionEvent.ACTION_MOVE: if (modo == 0 && Math.hypot(x - x0, y - y0) > slop) { removeCallbacks(largo); hunde.a(0); if (Math.abs(x - x0) > Math.abs(y - y0)) modo = 2; else if (y > y0) { modo = 1; y0 = y; teclado(false); toma(); } else modo = 3; ax = x0 + Math.copySign(Math.min(slop, Math.abs(x - x0)), x - x0); }
                if (modo == 1) arrastra(-(y - y0) / (getHeight() * .42f)); if (modo == 2) { hoja.mueve(ax - x); ax = x; } return true;
            case MotionEvent.ACTION_UP: removeCallbacks(largo); hunde.a(0); vel.computeCurrentVelocity(1000); if (modo == 0 && Math.hypot(x - x0, y - y0) > slop * 2) modo = 3; float vx = -vel.getXVelocity(), vy = -vel.getYVelocity() / (getHeight() * .42f);
                if (modo == 1) { arrastra(-(y - y0) / (getHeight() * .42f)); suelta(vy); } else if (modo == 2) { float d = Math.abs(vx) > U.dp(260) ? (vx > 0 ? (float) Math.floor(hoja.x / w) + 1 : (float) Math.ceil(hoja.x / w) - 1) : Math.round(hoja.x / w); hoja.ve(U.lim(d, 0, pag - 1) * w, vx); } else if (modo == 0) { if (tocada != null) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); lanza(ver.indexOf(tocada)); } else cierra(); } fin(); return true;
            case MotionEvent.ACTION_CANCEL: removeCallbacks(largo); hunde.a(0); if (modo == 1) suelta(0); if (modo == 2) hoja.ve(U.lim(Math.round(hoja.x / w), 0, pag - 1) * w, 0); fin(); return true;
        }
        return true;
    }
    private void fin() { if (vel != null) { vel.recycle(); vel = null; } }
}
