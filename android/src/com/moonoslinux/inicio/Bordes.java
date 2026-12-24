package com.moonoslinux.inicio;

import android.annotation.SuppressLint;
import android.content.Context;
import android.graphics.Rect;
import android.graphics.RectF;
import android.os.Build;
import android.view.WindowInsets;

/** Lo que ocupan arriba la barra del celular y la cámara. */
final class Bordes {
    @SuppressLint("InternalInsetResource") static float arriba(Context c, WindowInsets i) {
        int id = c.getResources().getIdentifier("status_bar_height", "dimen", "android"); float s = id > 0 ? c.getResources().getDimensionPixelSize(id) : U.dp(24);
        return Build.VERSION.SDK_INT >= 30 && i != null ? Math.max(s, i.getInsetsIgnoringVisibility(WindowInsets.Type.statusBars() | WindowInsets.Type.displayCutout()).top) : s;
    }
    /** La cámara, solo si está arriba y al centro. */
    static RectF muesca(WindowInsets i, float ancho) {
        if (Build.VERSION.SDK_INT >= 28 && i.getDisplayCutout() != null) for (Rect r : i.getDisplayCutout().getBoundingRects()) if (r.top <= U.dp(4) && r.centerX() > ancho * .3f && r.centerX() < ancho * .7f && r.width() < ancho * .5f) return new RectF(r);
        return null;
    }
}
