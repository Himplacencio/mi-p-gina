package com.moonoslinux.inicio;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.DownloadManager;
import android.content.*;
import android.graphics.*;
import android.net.Uri;
import android.net.http.SslError;
import android.view.*;
import android.view.inputmethod.EditorInfo;
import android.webkit.*;
import android.widget.*;
import java.net.URLEncoder;
import java.util.*;

/**
 * El navegador de MoonOS. Las páginas las dibuja el mismo motor web que ya trae Android; lo demás (portada, favoritos, descargas) es nuestro.
 * Con una Pagina es la ventana de una página puesta como app: sin portada, y la barra de la dirección sale solo si se fue a otro sitio.
 */
@SuppressLint("ViewConstructor") final class Navegador extends Interna {
    private static final String[][] SITIOS = {{"MoonOS", "https://moonoslinux.com/"}, {"YouTube", "https://m.youtube.com/"}, {"Wikipedia", "https://es.wikipedia.org/"}, {"GitHub", "https://github.com/"}, {"Discord", "https://discord.gg/aM3cs5Bpw"}, {"Mapas", "https://www.openstreetmap.org/"}};
    private final Pagina de; private final LinearLayout arriba; private String iconoUrl, pendiente; private final EditText dir; private final ImageView vuelve, recarga, mas; private final View avance; private final FrameLayout cuerpo; private final ScrollView portada; private LinearLayout falla; private TextView fallaQue; private WebView web; private boolean cargando, enPortada = true, pc, adelante, mal; private String movil, url;
    Navegador(Inicio in) { this(in, null); }
    Navegador(Inicio in, Pagina de) {
        super(in); this.de = de; LinearLayout b = arriba = Pieza.fila(in); b.setPadding(U.r(4), U.r(6), U.r(4), U.r(8)); vuelve = Pieza.icono(in, R.drawable.ic_vuelve, de == null ? "Página anterior" : "Volver a " + de.nombre, () -> { if (de != null) abre(de.url); else if (!atras()) in.mesa.casa(); }); b.addView(vuelve); dir = Pieza.campo(in, "Busca en internet"); dir.setContentDescription("Dirección"); dir.setInputType(android.text.InputType.TYPE_CLASS_TEXT | android.text.InputType.TYPE_TEXT_VARIATION_URI); dir.setImeOptions(EditorInfo.IME_ACTION_GO | EditorInfo.IME_FLAG_NO_EXTRACT_UI | EditorInfo.IME_FLAG_NO_FULLSCREEN);  dir.setOnEditorActionListener((v, a, e) -> { va(dir.getText().toString()); return true; });
        // al tocarla queda la dirección completa y ya elegida: lo que se escriba la reemplaza
        dir.setOnFocusChangeListener((v, f) -> { if (!f) { pon(); return; } dir.setText(enPortada || url == null ? "" : url); dir.post(() -> { if (dir.hasFocus()) dir.selectAll(); }); }); b.addView(dir, Pieza.lp(0, U.r(44), 1)); recarga = Pieza.icono(in, R.drawable.ic_recargar, "Recargar", () -> { if (web == null || enPortada) return; if (cargando) web.stopLoading(); else recarga(); }); b.addView(recarga); mas = Pieza.icono(in, R.drawable.ic_puntos, "Opciones", this::menu); b.addView(mas); if (de != null) { mas.setVisibility(View.GONE); b.setPadding(U.r(4), U.r(6), U.r(8), U.r(8)); b.setVisibility(View.GONE); dir.setFocusable(false); dir.setFocusableInTouchMode(false); dir.setInputType(0); } raiz.addView(b, Pieza.lp(-1, -2, 0));
        avance = new View(in); avance.setBackgroundColor(U.LILA); avance.setPivotX(0); avance.setScaleX(0); raiz.addView(avance, Pieza.lp(-1, U.r(2), 0)); cuerpo = new FrameLayout(in); raiz.addView(cuerpo, Pieza.lp(-1, 0, 1)); portada = new ScrollView(in); portada.setVerticalScrollBarEnabled(false); cuerpo.addView(portada, -1, -1); String s = in.restaura ? U.pref.getString(guarda(), null) : null; if (de != null) { portada.setVisibility(View.GONE); enPortada = false; abre(s != null ? s : de.url); return; } armaPortada(); muestraPortada(); if (s != null) abre(s);
    }

    /** Dónde se anota la última página, por si Android cierra MoonOS por memoria. */
    private String guarda() { return de == null ? "web" : de.id(); }

    // ---- la portada
    private void armaPortada() {
        LinearLayout l = Pieza.columna(in); l.setPadding(U.r(20), U.r(34), U.r(20), U.r(30)); l.setGravity(Gravity.CENTER_HORIZONTAL); ImageView i = new ImageView(in); i.setImageResource(R.drawable.luna_icono); l.addView(i, U.r(76), U.r(76)); TextView t = Pieza.texto(in, "Navegador", 24, U.negrita, -1); l.addView(t, Pieza.lp(-2, -2, 0, 0, 12, 0, 0)); TextView d = Pieza.texto(in, "Las búsquedas van a DuckDuckGo", 13, U.normal, Pieza.GRIS); l.addView(d, Pieza.lp(-2, -2, 0, 0, 7, 0, 26)); rejilla(l, Arrays.asList(SITIOS), false); List<String[]> f = favoritos(); if (!f.isEmpty()) { l.addView(Pieza.texto(in, "Favoritos", 13, U.semi, Pieza.GRIS), Pieza.lp(-1, -2, 0, 6, 26, 0, 12)); rejilla(l, f, true); } portada.removeAllViews(); portada.addView(l);
    }
    private void rejilla(LinearLayout l, List<String[]> s, boolean quita) {
        int col = in.ancho() > U.dp(560) ? 5 : 3; for (int k = 0; k < s.size(); k += col) { LinearLayout f = Pieza.fila(in); for (int j = k; j < k + col; j++) { if (j >= s.size()) { f.addView(new Space(in), Pieza.lp(0, 1, 1, 5, 0, 5, 0)); continue; } String[] x = s.get(j); LinearLayout c = Pieza.columna(in); c.setGravity(Gravity.CENTER); c.setPadding(U.r(6), U.r(14), U.r(6), U.r(12)); int[] tonos = {0xFF5238C9, 0xFFB3273A, 0xFF4B4A58, 0xFF26252F, 0xFF4453C9, 0xFF2B8A4B, 0xFF0B7A8C, 0xFFB8791B}; TextView q = Pieza.texto(in, x[0].substring(0, 1).toUpperCase(Locale.ROOT), 19, U.negrita, -1); q.setGravity(Gravity.CENTER); q.setBackground(Pieza.fondo(tonos[quita ? Math.floorMod(x[1].hashCode(), tonos.length) : j % tonos.length], 15)); c.addView(q, U.r(46), U.r(46)); TextView n = Pieza.linea(in, x[0], 13, U.media, 0xE6FFFFFF); n.setGravity(Gravity.CENTER); c.addView(n, Pieza.lp(-1, -2, 0, 0, 9, 0, 0)); Pieza.toca(c, Pieza.CARTA, 20, () -> abre(x[1])); c.setContentDescription(x[0]); c.setOnLongClickListener(v -> { ArrayList<Menu.Cosa> m = new ArrayList<>(); m.add(new Menu.Cosa(R.drawable.ic_mas, "Poner como app", -1, () -> in.nombraPagina(x[1], x[0], null))); if (quita) m.add(new Menu.Cosa(R.drawable.ic_quitar, "Quitar de favoritos", -1, () -> { List<String[]> g = favoritos(); g.removeIf(y -> y[1].equals(x[1])); guarda(g); })); menu(c, x[0], m); return true; }); f.addView(c, Pieza.lp(0, -2, 1, 5, 0, 5, 0)); } l.addView(f, Pieza.lp(-1, -2, 0, 0, 0, 0, 10)); }
    }
    private static List<String[]> favoritos() { ArrayList<String[]> l = new ArrayList<>(); for (String s : U.pref.getString("favoritos", "").split("\n")) { String[] q = s.split("\t"); if (q.length == 2 && !q[0].isEmpty()) l.add(q); } return l; }
    private void guarda(List<String[]> l) { StringBuilder s = new StringBuilder(); for (String[] q : l) s.append(q[0]).append('\t').append(q[1]).append('\n'); U.pref.edit().putString("favoritos", s.toString()).apply(); armaPortada(); }
    private void muestraPortada() { enPortada = true; url = pendiente = null; in.teclado(false); if (web != null) { web.stopLoading(); web.setVisibility(View.GONE); web.onPause(); } if (falla != null) falla.setVisibility(View.GONE); portada.setVisibility(View.VISIBLE); pon(); }

    // ---- ir a una página
    /** Lo que escribió la persona: una dirección o algo para buscar. */
    static boolean esDireccion(String s) { String u = direccion(s); return u != null && !u.startsWith("https://duckduckgo.com/?q="); }
    static String direccion(String s) {
        s = s.trim(); if (s.isEmpty()) return null; if (s.matches("(?i)https?://\\S+")) try { new java.net.URL(s); return s; } catch (java.net.MalformedURLException e) { /* no es una dirección: se busca */ } if (!s.contains(" ") && s.matches("(?i)(localhost|\\d{1,3}(\\.\\d{1,3}){3})(:\\d+)?(/\\S*)?")) return "http://" + s; if (!s.contains(" ") && s.matches("(?i)[\\p{L}\\d-]+(\\.[\\p{L}\\d-]+)*\\.\\p{L}{2,}(:\\d+)?([/?#]\\S*)?")) return "https://" + s;
        try { return "https://duckduckgo.com/?q=" + URLEncoder.encode(s, "UTF-8"); } catch (java.io.UnsupportedEncodingException e) { return null; }
    }
    private void va(String s) { String u = direccion(s); if (u != null) abre(u); else in.teclado(false); }
    private void abre(String u) { in.teclado(false); if (!prepara()) return; enPortada = false; mal = false; url = u; iconoUrl = pendiente = null; web.setVisibility(View.VISIBLE); if (adelante) web.onResume(); portada.setVisibility(View.GONE); if (falla != null) falla.setVisibility(View.GONE); web.loadUrl(u); pon(); }
    void deNuevo() { if (web == null) abre(url == null ? de.url : url); else recarga(); }
    private void recarga() { if (mal && url != null) abre(url); else web.reload(); }
    private void pon() { if (de != null) arriba.setVisibility(url == null || de.suya(url) ? View.GONE : View.VISIBLE); vuelve.setAlpha(enPortada ? .4f : 1); recarga.setAlpha(enPortada ? .4f : 1); if (dir.hasFocus()) return; String h = url == null ? "" : url; if (!h.isEmpty()) { Uri x = Uri.parse(h); String o = x.getHost(); if (o != null) h = (h.startsWith("http:") ? "http://" : "") + (o.startsWith("www.") ? o.substring(4) : o); } dir.setText(h); }
    private void carga(int p) { cargando = p < 100; avance.animate().cancel(); if (cargando) { avance.setAlpha(1); avance.setScaleX(Math.max(.06f, p / 100f)); } else { avance.setScaleX(1); avance.animate().alpha(0).setDuration(260).withEndAction(() -> avance.setScaleX(0)).start(); } Pieza.cambia(recarga, cargando ? R.drawable.ic_cerrar : R.drawable.ic_recargar, cargando ? "Detener" : "Recargar"); }
    private void falla(String s) { mal = true; if (falla == null) { falla = Pieza.columna(in); falla.setGravity(Gravity.CENTER); falla.setBackgroundColor(Pieza.NOCHE); falla.setPadding(U.r(40), 0, U.r(40), U.r(60)); falla.setClickable(true); TextView t = Pieza.texto(in, "No se pudo abrir la página", 19, U.semi, -1); t.setGravity(Gravity.CENTER); falla.addView(t); fallaQue = Pieza.texto(in, "", 14.5f, U.normal, Pieza.GRIS); fallaQue.setGravity(Gravity.CENTER); fallaQue.setLineSpacing(U.dp(3), 1); falla.addView(fallaQue, Pieza.lp(-1, -2, 0, 0, 10, 0, 22)); falla.addView(Pieza.boton(in, "Probar otra vez", 0xFF7C68F0, -1, this::recarga), Pieza.lp(-2, U.r(46), 0)); cuerpo.addView(falla, -1, -1); } fallaQue.setText(s); falla.setVisibility(View.VISIBLE); carga(100); }

    @SuppressLint("SetJavaScriptEnabled") private boolean prepara() {
        if (web != null) return true; try { web = new WebView(in); } catch (RuntimeException e) { web = null; in.cuadro.dice("El navegador no está listo", "Falta «Android System WebView», o se está actualizando. Revísalo en la tienda de tu celular y prueba otra vez."); return false; }
        WebSettings s = web.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW); s.setUseWideViewPort(true); s.setLoadWithOverviewMode(true); s.setBuiltInZoomControls(true); s.setDisplayZoomControls(false); s.setMediaPlaybackRequiresUserGesture(true); s.setSafeBrowsingEnabled(true); movil = s.getUserAgentString(); CookieManager.getInstance().setAcceptThirdPartyCookies(web, false); web.setBackgroundColor(-1); web.setDefaultFocusHighlightEnabled(false); cuerpo.addView(web, 1, new FrameLayout.LayoutParams(-1, -1));
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { String e = String.valueOf(r.getUrl().getScheme()).toLowerCase(Locale.ROOT); if (e.equals("http") || e.equals("https")) return false; if (r.isForMainFrame() && r.hasGesture()) afuera(r.getUrl()); return true; }
            @Override public void onPageStarted(WebView v, String u, Bitmap f) { if (enPortada) return; mal = false; url = u; iconoUrl = null; if (falla != null) falla.setVisibility(View.GONE); carga(8); pon(); }
            @Override public void doUpdateVisitedHistory(WebView v, String u, boolean r) { if (!enPortada && !mal) { url = u; U.pref.edit().putString(guarda(), u).apply(); pon(); } }
            @Override public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) { if (!r.isForMainFrame() || enPortada) return; int c = e.getErrorCode(); url = r.getUrl().toString(); falla(c == ERROR_HOST_LOOKUP || c == ERROR_CONNECT ? "Revisa tu conexión a internet y que la dirección esté bien escrita." : c == ERROR_TIMEOUT ? "La página se demoró demasiado en contestar." : "La página no contestó bien. Prueba otra vez en un rato."); }
            @Override public void onReceivedSslError(WebView v, SslErrorHandler h, SslError e) { h.cancel(); if (e.getUrl().equals(url)) falla("La conexión con esta página no es segura, así que no se abrió: alguien podría estar haciéndose pasar por ella."); }
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { String u = url; suelta(); if (!enPortada && !adelante) pendiente = u; else if (!enPortada) { url = u; falla("Al celular le faltó memoria para esta página."); } return true; }          // sin esto, Android cerraría MoonOS entero
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public void onProgressChanged(WebView v, int p) { if (!enPortada && !mal) carga(p); }
            @Override public void onReceivedTouchIconUrl(WebView v, String u, boolean p) { iconoUrl = u; if (de != null && de.suya(url)) de.trae(in, u, v.getSettings().getUserAgentString()); }
            @Override public void onReceivedIcon(WebView v, Bitmap b) { if (de != null && b != null && de.suya(url)) raiz.postDelayed(() -> de.reserva(in, b), 5000); }
            @Override public void onShowCustomView(View v, CustomViewCallback c) { in.entraVideo(v, c::onCustomViewHidden); }
            @Override public void onHideCustomView() { in.saleVideo(); }
            @Override public void onGeolocationPermissionsShowPrompt(String o, GeolocationPermissions.Callback c) { c.invoke(o, false, false); }
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> c, FileChooserParams p) { boolean s = in.pide(p.createIntent(), (r, d) -> { Uri[] l = null; if (r == Activity.RESULT_OK && d != null && d.getClipData() != null) { l = new Uri[d.getClipData().getItemCount()]; for (int k = 0; k < l.length; k++) l[k] = d.getClipData().getItemAt(k).getUri(); } else l = FileChooserParams.parseResult(r, d); c.onReceiveValue(l); }); if (!s) c.onReceiveValue(null); return true; }
            @Override public Bitmap getDefaultVideoPoster() { return Bitmap.createBitmap(1, 1, Bitmap.Config.ARGB_8888); }
        });
        web.setDownloadListener((u, ua, dis, tipo, largo) -> baja(u, ua, dis, tipo)); if (pc) agente(); return true;
    }
    /** Un enlace que no es una página (teléfono, correo, otra app): se pregunta antes de salir de MoonOS. */
    private void afuera(Uri u) {
        Intent i; try { if ("intent".equalsIgnoreCase(u.getScheme())) { i = Intent.parseUri(u.toString(), Intent.URI_INTENT_SCHEME); i.addCategory(Intent.CATEGORY_BROWSABLE); i.setComponent(null); i.setSelector(null); i.setFlags(0); i.setClipData(null); } else { String e = u.getScheme(); if (e == null || e.matches("(?i)file|content|javascript|data|about|blob")) return; i = new Intent(Intent.ACTION_VIEW, u).addCategory(Intent.CATEGORY_BROWSABLE); } } catch (java.net.URISyntaxException e) { return; }
        String otra = i.getStringExtra("browser_fallback_url"); i.replaceExtras((android.os.Bundle) null); in.cuadro.pregunta("¿Abrir en una app de Android?", "Esta página quiere abrir otra app de tu celular.", "Abrir", false, () -> { try { in.startActivity(i); } catch (Exception e) { if (otra != null && otra.startsWith("https://")) abre(otra); else in.aviso("No hay ninguna app para abrirlo"); } });
    }
    private void baja(String u, String ua, String dis, String tipo) {
        if (!u.startsWith("http")) { in.aviso("Este tipo de descarga todavía no se puede guardar"); return; } String n = Archivos.limpio(URLUtil.guessFileName(u, dis, tipo)); in.cuadro.pregunta("¿Descargar «" + n + "»?", "Se guarda en Archivos, en la carpeta Descargas.", "Descargar", false, () -> { try { java.io.File d = in.getExternalFilesDir("Descargas"); String m = d == null ? n : Archivos.libre(d, n).getName(); DownloadManager.Request r = new DownloadManager.Request(Uri.parse(u)); String c = CookieManager.getInstance().getCookie(u); if (c != null) r.addRequestHeader("Cookie", c); r.addRequestHeader("User-Agent", ua); r.setMimeType(tipo); r.setTitle(m); r.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED); r.setDestinationInExternalFilesDir(in, "Descargas", m); in.getSystemService(DownloadManager.class).enqueue(r); in.aviso("Descargando " + m); } catch (RuntimeException e) { in.aviso("No se pudo descargar"); } });
    }

    // ---- opciones
    private void agente() { web.getSettings().setUserAgentString(pc ? "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36" : movil); }
    private void menu(View v, String s, List<Menu.Cosa> l) { int[] q = new int[2], r = new int[2]; v.getLocationInWindow(q); in.raiz.getLocationInWindow(r); in.menu.muestra(q[0] - r[0] + v.getWidth() / 2f, q[1] - r[1] + v.getHeight(), s, l.toArray(new Menu.Cosa[0])); }
    private void menu() {
        in.teclado(false); ArrayList<Menu.Cosa> l = new ArrayList<>(); if (!enPortada) { if (web != null && web.canGoForward()) l.add(new Menu.Cosa(R.drawable.ic_sigue, "Página siguiente", -1, () -> web.goForward())); l.add(new Menu.Cosa(R.drawable.ic_casa, "Portada", -1, this::muestraPortada)); l.add(new Menu.Cosa(R.drawable.ic_estrella, "Guardar en favoritos", -1, this::favorito)); l.add(new Menu.Cosa(R.drawable.ic_mas, "Poner como app", -1, this::comoApp)); l.add(new Menu.Cosa(R.drawable.ic_compartir, "Compartir", -1, () -> in.startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, url), "Compartir la página")))); l.add(new Menu.Cosa(R.drawable.ic_celular, pc ? "Versión para celular" : "Versión para computador", -1, () -> { pc = !pc; if (web != null) { agente(); web.reload(); } })); }
        l.add(new Menu.Cosa(R.drawable.ic_quitar, "Borrar historial y sesiones", -1, () -> in.cuadro.pregunta("¿Borrar lo que guardó el navegador?", "Se cierran tus sesiones, también las de tus páginas puestas como apps, y se borran el historial, las cookies y lo guardado de las páginas. Tus favoritos se quedan.", "Borrar", true, () -> { CookieManager.getInstance().removeAllCookies(null); WebStorage.getInstance().deleteAllData(); if (web != null) { web.clearCache(true); web.clearHistory(); web.clearFormData(); } U.pref.edit().remove("web").apply(); muestraPortada(); suelta(); in.aviso("Listo"); }))); menu(mas, null, l);
    }
    /** La página que se está viendo, a un ícono propio. */
    private void comoApp() { String i = iconoUrl, a = web == null ? "" : web.getSettings().getUserAgentString(); in.nombraPagina(url, Pagina.sugiere(url), p -> { if (i != null) p.trae(in, i, a); }); }
    private void favorito() { String u = url, t = web == null || web.getTitle() == null || web.getTitle().trim().isEmpty() ? Uri.parse(u).getHost() : web.getTitle(); t = String.valueOf(t).replaceAll("[\\t\\n]+", " ").trim(); List<String[]> l = favoritos(); l.removeIf(x -> x[1].equals(u)); l.add(new String[]{t.length() > 40 ? t.substring(0, 40) : t, u}); guarda(l); in.aviso("Guardado en la portada"); }
    private void suelta() { if (web == null) return; if (in.hayVideo()) in.saleVideo(); cuerpo.removeView(web); web.destroy(); web = null; }

    @Override boolean atras() { if (in.teclado > 0 && dir.hasFocus()) { in.teclado(false); return true; } if (enPortada) return false; if (web != null && !mal && web.canGoBack()) web.goBack(); else if (web != null && mal && web.canGoBack()) { mal = false; falla.setVisibility(View.GONE); web.goBack(); } else if (de != null) return false; else muestraPortada(); return true; }
    /** Cerró el teclado sin escribir nada: la dirección se suelta, para que al tocarla otra vez quede elegida entera. */
    @Override void sinTeclado() { if (dir.hasFocus() && dir.getText().toString().equals(enPortada || url == null ? "" : url)) in.teclado(false); }
    @Override void muestra() { adelante = true; if (pendiente != null) { abre(pendiente); return; } if (web != null && !enPortada) web.onResume(); }
    @Override void oculta() { adelante = false; if (web != null) web.onPause(); }
    @Override void termina() { suelta(); }
    String estado() { return url == null ? "portada" : url; }
}
