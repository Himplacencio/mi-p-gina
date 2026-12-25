package com.moonoslinux.prueba;

import android.inputmethodservice.InputMethodService;
import android.view.*;

/** Un teclado de mentira que, como varios de verdad, ocupa toda la pantalla y pinta de casi blanco el lugar de la barra de arriba. */
@SuppressWarnings("deprecation") public final class Teclado extends InputMethodService {
    private void entero() { Window w = getWindow().getWindow(); w.setLayout(-1, -1); w.addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS); w.setStatusBarColor(0xFFF1F0F6); if (android.os.Build.VERSION.SDK_INT >= 30) { WindowManager.LayoutParams l = w.getAttributes(); l.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS; w.setAttributes(l); } }
    @Override public void onCreate() { super.onCreate(); entero(); }
    @Override public View onCreateInputView() { View v = new View(this) { @Override protected void onMeasure(int a, int b) { setMeasuredDimension(MeasureSpec.getSize(a), 1000); } }; v.setBackgroundColor(0xFF1F2023); return v; }
    @Override public void updateFullscreenMode() { super.updateFullscreenMode(); entero(); }
    @Override public boolean onEvaluateFullscreenMode() { return false; }
}
