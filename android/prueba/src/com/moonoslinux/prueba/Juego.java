package com.moonoslinux.prueba;

import android.app.Activity;
import android.graphics.*;
import android.media.MediaMetadata;
import android.media.session.*;
import android.os.*;
import android.view.*;

/** Pantalla completa de un solo color, con una sesión de música que obedece los botones de otros. */
public final class Juego extends Activity {
    private MediaSession s; private String cancion = "Noche de luna"; private boolean suena = true;
    @SuppressWarnings("deprecation") @Override protected void onCreate(Bundle b) {
        super.onCreate(b); View v = new View(this); v.setBackgroundColor(0xFF2E7D5B); setContentView(v); Window w = getWindow(); if (Build.VERSION.SDK_INT >= 28) { WindowManager.LayoutParams l = w.getAttributes(); l.layoutInDisplayCutoutMode = 1; w.setAttributes(l); }
        if (Build.VERSION.SDK_INT >= 30) { w.setDecorFitsSystemWindows(false); v.post(() -> { WindowInsetsController k = w.getInsetsController(); k.setSystemBarsBehavior(2); k.hide(WindowInsets.Type.systemBars()); }); }
        s = new MediaSession(this, "prueba"); s.setCallback(new MediaSession.Callback() { @Override public void onPlay() { suena = true; pon(); } @Override public void onPause() { suena = false; pon(); } @Override public void onSkipToNext() { cancion = "Una canción con un nombre larguísimo que no cabe"; pon(); } });
        s.setFlags(3); pon(); s.setActive(true);
    }
    /** Como lo hacen los juegos de verdad: la pantalla completa se vuelve a pedir cada vez que recupera el foco. */
    @SuppressWarnings("deprecation") @Override public void onWindowFocusChanged(boolean f) {
        super.onWindowFocusChanged(f); if (f && Build.VERSION.SDK_INT < 30) getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }
    private void pon() {
        Bitmap a = Bitmap.createBitmap(256, 256, Bitmap.Config.ARGB_8888); Canvas c = new Canvas(a); c.drawColor(0xFFE0533D); Paint p = new Paint(3); p.setColor(0xFFFFE6A8); c.drawCircle(150, 110, 70, p);
        s.setMetadata(new MediaMetadata.Builder().putString(MediaMetadata.METADATA_KEY_TITLE, cancion).putString(MediaMetadata.METADATA_KEY_ARTIST, "Grupo de prueba").putBitmap(MediaMetadata.METADATA_KEY_ALBUM_ART, a).build());
        s.setPlaybackState(new PlaybackState.Builder().setActions(PlaybackState.ACTION_PLAY | PlaybackState.ACTION_PAUSE | PlaybackState.ACTION_SKIP_TO_NEXT | PlaybackState.ACTION_SKIP_TO_PREVIOUS).setState(suena ? PlaybackState.STATE_PLAYING : PlaybackState.STATE_PAUSED, 0, 1).build());
    }
    @Override protected void onDestroy() { s.release(); super.onDestroy(); }
}
