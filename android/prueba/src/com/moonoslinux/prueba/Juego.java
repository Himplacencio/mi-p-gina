package com.moonoslinux.prueba;

import android.app.Activity;
import android.graphics.*;
import android.media.MediaMetadata;
import android.media.session.*;
import android.os.*;
import android.view.*;

/** Pantalla completa de un solo color, con una sesión de música que obedece los botones de otros. Con «--ez escribe true» abre el teclado sin salir de la pantalla completa. Con «--ez avisa true» abre un cuadro propio a los 6 segundos. Con «--ez asoma true», a los 4 segundos manda un aviso de los que se asoman arriba, aunque ya no esté a la vista. Con «--ez normal true» es una app común (con la barra a la vista) que hace sonar algo de verdad, muy bajito. */
public final class Juego extends Activity {
    private MediaSession s; private String cancion = "Noche de luna"; private boolean suena = true, normal; private android.media.AudioTrack nota;
    @SuppressWarnings("deprecation") @Override protected void onCreate(Bundle b) {
        super.onCreate(b); normal = getIntent().getBooleanExtra("normal", false); if (normal) toca(); View v = new View(this); v.setBackgroundColor(0xFF2E7D5B); setContentView(v); Window w = getWindow(); if (getIntent().getBooleanExtra("escribe", false)) { android.widget.EditText e = new android.widget.EditText(this); setContentView(e); e.setBackgroundColor(0xFF2E7D5B); w.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_VISIBLE | WindowManager.LayoutParams.SOFT_INPUT_ADJUST_NOTHING); e.requestFocus(); v = e; } final View u = v; if (Build.VERSION.SDK_INT >= 28) { WindowManager.LayoutParams l = w.getAttributes(); l.layoutInDisplayCutoutMode = 1; w.setAttributes(l); }
        if (Build.VERSION.SDK_INT >= 30 && !normal) { w.setDecorFitsSystemWindows(false); u.post(() -> { WindowInsetsController k = w.getInsetsController(); k.setSystemBarsBehavior(2); k.hide(WindowInsets.Type.systemBars()); }); }
        if (getIntent().getBooleanExtra("avisa", false)) v.postDelayed(() -> new android.app.AlertDialog.Builder(this).setMessage("Hola").show(), 6000);
        if (getIntent().getBooleanExtra("asoma", false)) new Handler(Looper.getMainLooper()).postDelayed(() -> {
            android.app.NotificationManager m = (android.app.NotificationManager) getSystemService(NOTIFICATION_SERVICE); m.createNotificationChannel(new android.app.NotificationChannel("chat", "Chat", android.app.NotificationManager.IMPORTANCE_HIGH));
            m.notify(7, new android.app.Notification.Builder(this, "chat").setSmallIcon(android.R.drawable.ic_dialog_email).setContentTitle("Ana").setContentText("¿Jugamos en la noche?").setCategory("msg").setPriority(1).setDefaults(-1).build()); }, 4000);
        s = new MediaSession(this, "prueba"); s.setCallback(new MediaSession.Callback() { @Override public void onPlay() { suena = true; if (nota != null) nota.play(); pon(); } @Override public void onPause() { suena = false; if (nota != null) nota.pause(); pon(); } @Override public void onSkipToNext() { cancion = "Una canción con un nombre larguísimo que no cabe"; pon(); } });
        s.setFlags(3); pon(); s.setActive(true);
    }
    /** Como lo hacen los juegos de verdad: la pantalla completa se vuelve a pedir cada vez que recupera el foco. */
    @SuppressWarnings("deprecation") @Override public void onWindowFocusChanged(boolean f) {
        super.onWindowFocusChanged(f); if (f && !normal && Build.VERSION.SDK_INT < 30) getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }
    private void toca() {
        int n = 44100; short[] d = new short[n]; for (int i = 0; i < n; i++) d[i] = (short) (60 * Math.sin(i * 2 * Math.PI * 220 / n)); nota = new android.media.AudioTrack(new android.media.AudioAttributes.Builder().setUsage(android.media.AudioAttributes.USAGE_MEDIA).setContentType(android.media.AudioAttributes.CONTENT_TYPE_MUSIC).build(),
            new android.media.AudioFormat.Builder().setEncoding(android.media.AudioFormat.ENCODING_PCM_16BIT).setSampleRate(n).setChannelMask(android.media.AudioFormat.CHANNEL_OUT_MONO).build(), n * 2, android.media.AudioTrack.MODE_STATIC, 0); nota.write(d, 0, n); nota.setLoopPoints(0, n, -1); nota.play();
    }
    private void pon() {
        Bitmap a = Bitmap.createBitmap(256, 256, Bitmap.Config.ARGB_8888); Canvas c = new Canvas(a); c.drawColor(0xFFE0533D); Paint p = new Paint(3); p.setColor(0xFFFFE6A8); c.drawCircle(150, 110, 70, p);
        s.setMetadata(new MediaMetadata.Builder().putString(MediaMetadata.METADATA_KEY_TITLE, cancion).putString(MediaMetadata.METADATA_KEY_ARTIST, "Grupo de prueba").putBitmap(MediaMetadata.METADATA_KEY_ALBUM_ART, a).build());
        s.setPlaybackState(new PlaybackState.Builder().setActions(PlaybackState.ACTION_PLAY | PlaybackState.ACTION_PAUSE | PlaybackState.ACTION_SKIP_TO_NEXT | PlaybackState.ACTION_SKIP_TO_PREVIOUS).setState(suena ? PlaybackState.STATE_PLAYING : PlaybackState.STATE_PAUSED, 0, 1).build());
    }
    @Override protected void onDestroy() { if (nota != null) nota.release(); s.release(); super.onDestroy(); }
}
