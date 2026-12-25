package com.moonoslinux.inicio;

import android.app.ActivityOptions;
import android.app.Notification;
import android.app.PendingIntent;
import android.content.ComponentName;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.media.MediaMetadata;
import android.media.session.*;
import android.os.*;
import android.service.notification.*;
import java.util.*;

/** Los avisos del celular y la música que suena, para mostrarlos en el panel de MoonOS. Quedan solo en la memoria: no se guardan ni salen del celular. */
public final class Avisos extends NotificationListenerService {
    static final class Uno { String clave, app, titulo, texto; long hora; boolean borrable, seVa, secreto, publico; PendingIntent abre; Apps.App icono; }
    static Avisos yo; static Runnable cambio, enBloqueo; static List<Uno> lista = new ArrayList<>(); static MediaController musica; static String cancion = "", artista = ""; static Bitmap caratula; static boolean suena;
    private final Handler mano = new Handler(Looper.getMainLooper()); private Handler fondo; private HandlerThread hilo; private final HashMap<String, Apps.App> iconos = new HashMap<>(); private final Runnable lee = this::lee; private MediaSessionManager sesiones;
    private final MediaSessionManager.OnActiveSessionsChangedListener oye = l -> elige(l);
    private final MediaController.Callback oyeMusica = new MediaController.Callback() { @Override public void onPlaybackStateChanged(PlaybackState s) { boolean q = s != null && s.getState() == PlaybackState.STATE_PLAYING; if (q != suena) { suena = q; avisa(); } } @Override public void onMetadataChanged(MediaMetadata m) { cancionNueva(); } @Override public void onSessionDestroyed() { elige(null); } };

    @Override public void onListenerConnected() {
        U.prepara(this); yo = this; if (hilo == null) { hilo = new HandlerThread("avisos"); hilo.start(); fondo = new Handler(hilo.getLooper()); } pide(0);
        try { sesiones = (MediaSessionManager) getSystemService(MEDIA_SESSION_SERVICE); ComponentName k = new ComponentName(this, Avisos.class); sesiones.removeOnActiveSessionsChangedListener(oye); sesiones.addOnActiveSessionsChangedListener(oye, k, mano); elige(sesiones.getActiveSessions(k)); } catch (SecurityException e) { /* sin música */ }
    }
    @Override public void onListenerDisconnected() { suelta(); }
    @Override public void onDestroy() { suelta(); if (hilo != null) hilo.quitSafely(); super.onDestroy(); }
    private void suelta() { if (yo == this) { yo = null; lista = new ArrayList<>(); if (sesiones != null) sesiones.removeOnActiveSessionsChangedListener(oye); elige(null); avisa(); } }
    static long llego = -99999; private final Ranking puesto = new Ranking(); @Override public void onNotificationPosted(StatusBarNotification n, RankingMap r) { llego = SystemClock.uptimeMillis(); if (r != null && r.getRanking(n.getKey(), puesto)) { if (puesto.getImportance() >= android.app.NotificationManager.IMPORTANCE_HIGH) asoma(n); if (Sistema.yo != null) Sistema.yo.cartel.llega(this, n, puesto); } pide(90); }
    @Override public void onNotificationRemoved(StatusBarNotification n) { if (Sistema.yo != null) Sistema.yo.cartel.seFue(n.getKey()); if (n.getKey().equals(llamada)) { llamada = ""; Sistema.seFue(); } pide(90); }
    /** Un aviso común se asoma unos 5 segundos; el de una llamada, hasta que se contesta. */
    private String llamada = ""; private void asoma(StatusBarNotification n) { Notification a = n.getNotification(); boolean larga = a.fullScreenIntent != null || Notification.CATEGORY_CALL.equals(a.category); if (larga) llamada = n.getKey(); if (larga || llamada.isEmpty()) Sistema.seAsoma(larga ? 60000 : 7000); }
    @Override public void onNotificationRankingUpdate(RankingMap r) { pide(200); }
    /** Con el panel cerrado y sin la pantalla de bloqueo, los avisos nuevos no se leen: se anota que hay algo y se lee al abrirlos. Así un aviso que cambia a cada rato no gasta batería. */
    static boolean panel; private boolean sucio, sucia; private static boolean miran() { return panel || enBloqueo != null; }
    static void mira() { Avisos y = yo; if (y == null) return; y.sucio = false; y.lee(0); if (y.sucia) { y.sucia = false; y.musica(); } }
    private void pide(long ms) { if (!miran()) { sucio = true; return; } lee(ms); }
    private void lee(long ms) { if (fondo == null) return; fondo.removeCallbacks(lee); fondo.postDelayed(lee, ms); }
    private static void avisa() { if (cambio != null) cambio.run(); if (enBloqueo != null) enBloqueo.run(); }

    private void lee() {
        U.CUENTA[2]++;
        StatusBarNotification[] t; RankingMap orden; try { t = getActiveNotifications(); orden = getCurrentRanking(); } catch (RuntimeException e) { U.nota("no se pudieron leer los avisos: " + e); return; } if (t == null) return; HashMap<String, Integer> grupo = new HashMap<>(); for (StatusBarNotification n : t) if (!resumen(n)) grupo.merge(n.getGroupKey(), 1, Integer::sum);
        final ArrayList<Uno> l = new ArrayList<>(); Ranking k = new Ranking();
        for (StatusBarNotification n : t) {
            Notification a = n.getNotification(); Bundle x = a.extras; if (n.getPackageName().equals(getPackageName()) || resumen(n) && grupo.containsKey(n.getGroupKey()) || x.containsKey(Notification.EXTRA_MEDIA_SESSION)) continue; if (orden != null && orden.getRanking(n.getKey(), k) && k.getImportance() <= android.app.NotificationManager.IMPORTANCE_MIN) continue;
            Uno u = new Uno(); u.clave = n.getKey(); u.titulo = una(x.getCharSequence(Notification.EXTRA_TITLE)); CharSequence g = x.getCharSequence(Notification.EXTRA_BIG_TEXT); u.texto = una(g != null && g.length() > 0 ? g : x.getCharSequence(Notification.EXTRA_TEXT)); u.icono = icono(n.getPackageName()); u.app = u.icono.nombre; if (u.titulo.isEmpty()) { u.titulo = u.app; if (u.texto.isEmpty()) continue; }
            u.hora = n.getPostTime(); u.borrable = n.isClearable(); u.seVa = (a.flags & Notification.FLAG_AUTO_CANCEL) != 0; u.abre = a.contentIntent; int v = a.visibility; if (orden != null && orden.getRanking(n.getKey(), k)) { int w = -1000; if (Build.VERSION.SDK_INT >= 31) w = k.getLockscreenVisibilityOverride(); else if (k.getChannel() != null) w = k.getChannel().getLockscreenVisibility(); if (w != -1000) v = Math.min(v, w); } u.secreto = v == Notification.VISIBILITY_SECRET; u.publico = v == Notification.VISIBILITY_PUBLIC; l.add(u);          // lo que la app y la persona dejan ver con el celular bloqueado
        }
        mano.post(() -> { if (yo == this) { lista = l; avisa(); } });
    }
    /** Uno solo, para el cartel que se asoma arriba: así los demás se siguen leyendo recién al abrir el panel. */
    void uno(StatusBarNotification n, java.util.function.Consumer<Uno> r) {
        if (fondo != null) fondo.post(() -> { Notification a = n.getNotification(); Uno u = new Uno(); u.clave = n.getKey(); u.titulo = una(a.extras.getCharSequence(Notification.EXTRA_TITLE)); u.texto = una(a.extras.getCharSequence(Notification.EXTRA_TEXT)); if (u.texto.isEmpty()) u.texto = una(a.extras.getCharSequence(Notification.EXTRA_BIG_TEXT));
            u.icono = icono(n.getPackageName()); u.app = u.icono.nombre; if (u.titulo.isEmpty()) u.titulo = u.app; u.hora = n.getPostTime(); u.borrable = n.isClearable(); u.seVa = (a.flags & Notification.FLAG_AUTO_CANCEL) != 0; u.abre = a.contentIntent; mano.post(() -> r.accept(u)); });
    }
    private static boolean resumen(StatusBarNotification n) { return (n.getNotification().flags & Notification.FLAG_GROUP_SUMMARY) != 0; }
    private static String una(CharSequence s) { return s == null ? "" : s.toString().replaceAll("\\s+", " ").trim(); }
    private Apps.App icono(String p) {
        Apps.App a = iconos.get(p); if (a != null) return a; a = new Apps.App(); PackageManager m = getPackageManager(); int l = U.r(40);
        try { a.nombre = String.valueOf(m.getApplicationLabel(m.getApplicationInfo(p, 0))); Apps.dibuja(a, m.getApplicationIcon(p), l); } catch (Exception e) { a.nombre = "Celular"; Apps.dibuja(a, m.getDefaultActivityIcon(), l); } iconos.put(p, a); return a;
    }
    static void borra(Uno u) { lista.remove(u); if (yo != null) yo.cancelNotification(u.clave); }
    static void borraTodo() { lista.removeIf(u -> u.borrable); if (yo != null) yo.cancelAllNotifications(); }

    /** Abre el aviso, como al tocarlo en el panel de Android. */
    static void abre(android.content.Context c, Uno u) {
        if (u.abre == null) return; try { ActivityOptions o = ActivityOptions.makeBasic(); if (Build.VERSION.SDK_INT >= 34) o.setPendingIntentBackgroundActivityStartMode(ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOWED); u.abre.send(c, 0, null, null, null, null, o.toBundle()); if (u.seVa) borra(u); } catch (PendingIntent.CanceledException e) { borra(u); }
    }

    // ---- la música
    /** −1: la anterior; 0: pausa o sigue; 1: la siguiente. */
    static void musica(int q) { if (musica == null) return; MediaController.TransportControls t = musica.getTransportControls(); if (q < 0) t.skipToPrevious(); else if (q > 0) t.skipToNext(); else if (suena) t.pause(); else t.play(); }
    private void elige(List<MediaController> l) {
        if (musica != null) musica.unregisterCallback(oyeMusica); musica = null; if (l != null) for (MediaController c : l) { PlaybackState s = c.getPlaybackState(); if (musica == null || s != null && s.getState() == PlaybackState.STATE_PLAYING) { musica = c; if (s != null && s.getState() == PlaybackState.STATE_PLAYING) break; } }
        if (musica != null) musica.registerCallback(oyeMusica, mano); cancionNueva();
    }
    /** La carátula pesa: se pide solo si alguien la está mirando. */
    private void cancionNueva() { if (musica == null || miran()) musica(); else sucia = true; }
    private void musica() {
        MediaMetadata m = musica == null ? null : musica.getMetadata(); PlaybackState s = musica == null ? null : musica.getPlaybackState(); suena = s != null && s.getState() == PlaybackState.STATE_PLAYING; cancion = m == null ? "" : una(m.getText(MediaMetadata.METADATA_KEY_TITLE)); artista = m == null ? "" : una(m.getText(MediaMetadata.METADATA_KEY_ARTIST));
        Bitmap b = m == null ? null : m.getBitmap(MediaMetadata.METADATA_KEY_ALBUM_ART); if (b == null && m != null) b = m.getBitmap(MediaMetadata.METADATA_KEY_ART); caratula = b == null ? null : b.getConfig() == Bitmap.Config.HARDWARE ? b.copy(Bitmap.Config.ARGB_8888, false) : b; avisa();
    }

    // ---- «No molestar»: lo puede cambiar quien lee los avisos
    static boolean callado() { return yo != null && yo.getCurrentInterruptionFilter() > INTERRUPTION_FILTER_ALL; }
    static void calla(boolean s) { if (yo != null) yo.requestInterruptionFilter(s ? INTERRUPTION_FILTER_PRIORITY : INTERRUPTION_FILTER_ALL); }
}
