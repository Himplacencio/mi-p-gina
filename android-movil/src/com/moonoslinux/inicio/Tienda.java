package com.moonoslinux.inicio;

import android.view.*;
import android.webkit.WebSettings;
import android.widget.*;

/** Páginas conocidas que se agregan con un toque y se abren adentro de MoonOS, en su ventana. Aquí van solo sus nombres y direcciones: el ícono lo pone cada página. */
final class Tienda extends Interna {
    /** Sección (con lo demás vacío) o nombre, dirección y para qué sirve. */
    static final String[][] COSAS = {
        {"Videos y música"}, {"YouTube", "https://m.youtube.com/", "Videos y Shorts"}, {"TikTok", "https://www.tiktok.com/", "Videos cortos"}, {"Twitch", "https://m.twitch.tv/", "Transmisiones en vivo"}, {"SoundCloud", "https://m.soundcloud.com/", "Música"},
        {"Redes"}, {"Instagram", "https://www.instagram.com/", "Fotos y reels"}, {"Facebook", "https://m.facebook.com/", "Amigos y grupos"}, {"X", "https://x.com/", "Noticias y opiniones"}, {"Reddit", "https://www.reddit.com/", "Comunidades"}, {"Pinterest", "https://www.pinterest.com/", "Ideas y fotos"}, {"Telegram", "https://web.telegram.org/k/", "Mensajes, con tu número"},
        {"Útiles y juegos"}, {"MoonOS", "https://moonoslinux.com/", "Nuestra página"}, {"Wikipedia", "https://www.wikipedia.org/", "La enciclopedia libre"}, {"Mapas", "https://www.openstreetmap.org/", "OpenStreetMap, el mapa libre"}, {"Ajedrez", "https://lichess.org/", "Lichess: gratis y sin anuncios"}};
    private final LinearLayout l; private LinearLayout grupo;
    Tienda(Inicio in) { super(in); cabecera("Tienda", Pieza.icono(in, R.drawable.ic_mas, "Agregar otra página", in::agregaPagina)); ScrollView s = new ScrollView(in); s.setVerticalScrollBarEnabled(false); l = Pieza.columna(in); l.setPadding(U.r(18), 0, U.r(18), U.r(24)); s.addView(l); raiz.addView(s, Pieza.lp(-1, 0, 1)); arma(); }
    private void arma() {
        l.removeAllViews(); nota("Se abren dentro de MoonOS, en su propia ventana y con la barra de MoonOS.", 10);
        for (String[] c : COSAS) { if (c.length == 1) { l.addView(Pieza.texto(in, c[0], 13, U.semi, Pieza.GRIS), Pieza.lp(-2, -2, 0, 8, 18, 0, 10)); grupo = Pieza.columna(in); grupo.setBackground(Pieza.fondo(Pieza.CARTA, 24)); grupo.setClipToOutline(true); l.addView(grupo, Pieza.lp(-1, -2, 0)); } else fila(c); }
        nota("¿Falta una? Toca el + de arriba y escribe su dirección.\n\nSon páginas de sus dueños. Google no deja iniciar sesión dentro de otras apps, así que YouTube se ve sin tu cuenta. WhatsApp y los juegos no funcionan así: están en «Celular» y se abren en Android.", 22);
    }
    private void nota(String s, int arriba) { TextView t = Pieza.texto(in, s, 13.5f, U.normal, Pieza.GRIS); t.setLineSpacing(U.dp(2.5f), 1); l.addView(t, Pieza.lp(-1, -2, 0, 4, arriba == 10 ? 0 : arriba, 4, 0)); }
    /** La que ya se agregó con esa dirección, o null. */
    private Pagina puesta(String url) { for (Pagina p : in.paginas) if (String.valueOf(Pagina.casa(p.url)).equals(Pagina.casa(url))) return p; return null; }
    private void fila(String[] c) {
        Pagina p = puesta(c[1]); LinearLayout f = Pieza.fila(in); f.setPadding(U.r(14), U.r(10), U.r(12), U.r(10)); f.setMinimumHeight(U.r(66)); ImageView d = new ImageView(in); if (p != null && p.app.color != null) d.setImageBitmap(p.app.color); else { Pagina q = new Pagina(0, c[0], c[1]); Apps.App a = new Apps.App(); Apps.dibuja(a, q.letra(), U.r(44)); d.setImageBitmap(a.color); } f.addView(d, U.r(44), U.r(44));
        LinearLayout t = Pieza.columna(in); t.addView(Pieza.linea(in, c[0], 15.5f, U.media, -1)); TextView q = Pieza.texto(in, c[2], 13, U.normal, Pieza.GRIS); t.addView(q, Pieza.lp(-2, -2, 0, 0, 4, 0, 0)); f.addView(t, Pieza.lp(0, -2, 1, 14, 0, 10, 0));
        TextView b = Pieza.boton(in, p == null ? "Agregar" : "Abrir", p == null ? 0xFF7C68F0 : 0x24FFFFFF, -1, () -> { if (p == null) agrega(c); else in.lanza(p.app, in.dock.lugar(in.apps.dock.indexOf(p.app) + 1), null, -1); }); b.setPadding(U.r(16), 0, U.r(16), 0); b.setContentDescription((p == null ? "Agregar " : "Abrir ") + c[0]); f.addView(b, Pieza.lp(-2, U.r(40), 0)); grupo.addView(f, Pieza.lp(-1, -2, 0));
    }
    private void agrega(String[] c) {
        Pagina p = in.ponPagina(c[0], c[1]); String a = null; try { a = WebSettings.getDefaultUserAgent(in); } catch (RuntimeException e) { /* sin navegador en este celular: el ícono llega después */ } if (a != null) p.trae(in, "https://" + android.net.Uri.parse(c[1]).getHost() + "/apple-touch-icon.png", a); in.aviso(in.apps.dock.contains(p.app) ? "Ya está en el dock" : "Ya está en «Todas las apps»");
    }
    @Override void cambiaron() { arma(); }
}
